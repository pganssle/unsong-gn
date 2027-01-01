# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "fonttools",
#   "numpy",
#   "pillow",
# ]
# ///
"""Fix the lettering of a comic page by hand, in the browser.

Usage: python3 editor.py [--port PORT] [--layouts FOLDER]

This serves editor.html on this computer only. The page shows the clean art with the lettering on top, and
saves changes back to the layout files that letter_page.py reads. letter_page.py does all the measuring and
the preview, so it stays the authority on what a page looks like.

The browser sends changes and never whole layouts. A change is one of these:

    {"item": 3, "field": "tail", "value": [640, 480]}
    {"remove": 3}
    {"insert": 3, "value": {"voice": "caption", "at": [120, 90], "lines": ["Hello"]}}

They are made in order, so each number counts the items as the changes before it left them. A value of null
removes the field. Only the text that a change is about is replaced in the file, so everything else keeps its
order and formatting. To make another field editable, add it to EDITABLE here and to FIELDS in editor.html.

The browser asks for new measurements when an item's words or type change. It works out for itself what moving an
item, resizing its bubble or changing its tail does.

Other programs may edit, move or delete the layouts while the editor is open, so nothing about them is cached.
"""

import argparse
import base64
import contextlib
import dataclasses
import functools
import hashlib
import http
import http.server
import io
import json
import math
import os
import pathlib
import re
import tempfile
import threading
import urllib.parse
from collections.abc import Callable, Collection, Iterator, Mapping, Sequence
from typing import Final

import letter_page
import plan_page
from PIL import Image

HERE: Final = pathlib.Path(__file__).resolve().parent
HOST: Final = "127.0.0.1"
LONGEST_REQUEST: Final = 1_000_000
LONGEST_TEXT: Final = 2000
OUTDATED: Final = "The editor's own files have changed since it started. Restart it to use the new version."
GOOD_WIDTH: Final[Mapping[str, float]] = {"caption": 560, "voiceover": 560}  # of a line, when the editor has to choose the breaks
WIDEST_TAIL: Final = 400
FURTHEST: Final = 10_000  # no position on a page is further out than this
FRAME_DETAIL: Final = 2  # pictures in the overlay are sent at twice their size, so that they stay sharp
SECURITY_HEADERS: Final[Mapping[str, str]] = {
    "Cache-Control": "no-store",
    "Content-Security-Policy": "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'",
    "Cross-Origin-Resource-Policy": "same-origin",
    "Referrer-Policy": "no-referrer",
    "X-Content-Type-Options": "nosniff",
}

type Value = tuple[float | str, ...] | float | str | bool


class RequestError(Exception):
    """Something to tell the user, with the HTTP status that goes with it."""

    def __init__(self, status: http.HTTPStatus, message: str) -> None:
        super().__init__(message)
        self.status = status


# --- Changing a layout file without disturbing the rest of it ---


@dataclasses.dataclass(frozen=True)
class Change:
    item: int
    field: str
    value: Value | None


@dataclasses.dataclass(frozen=True)
class Removal:
    item: int


@dataclasses.dataclass(frozen=True)
class Insertion:
    item: int
    fields: Mapping[str, Value]


@dataclasses.dataclass(frozen=True)
class Member:
    """Where one field of a JSON object is in the text."""

    key: str
    start: int
    value_start: int
    end: int


def number(value: object) -> float:
    if isinstance(value, bool) or not isinstance(value, int | float) or not math.isfinite(value) or abs(value) > FURTHEST:
        raise ValueError(f"{value!r} is not a usable number")
    return value


def point(value: object) -> tuple[float, ...]:
    if not isinstance(value, list) or len(value) != 2:
        raise ValueError(f"{value!r} is not a position")
    return tuple(map(number, value))


def between(low: float, high: float) -> Callable[[object], float]:
    def check(value: object) -> float:
        if not low <= (checked := number(value)) <= high:
            raise ValueError(f"{checked} is not between {low} and {high}")
        return checked

    return check


def whole_number(value: object) -> int:
    if (checked := number(value)) != int(checked) or checked < 0:
        raise ValueError(f"{value!r} is not a whole number")
    return int(checked)


def flag(value: object) -> bool:
    if not isinstance(value, bool):
        raise ValueError(f"{value!r} is neither true nor false")
    return value


def words_only(value: object) -> str:
    if not isinstance(value, str) or len(value) > LONGEST_TEXT or not (value.isprintable() or not value):
        raise ValueError(f"{value!r} is not usable text")
    return value


def one_of(options: Collection[str]) -> Callable[[object], str]:
    def check(value: object) -> str:
        if value not in options:
            raise ValueError(f"{value!r} is not one of {', '.join(options)}")
        return value

    return check


def list_of(check: Callable[[object], Value], count: int | None = None) -> Callable[[object], tuple[Value, ...]]:
    def check_all(value: object) -> tuple[Value, ...]:
        if not isinstance(value, list) or not value or (count is not None and len(value) != count):
            raise ValueError(f"{value!r} is not a list of the right length")
        return tuple(map(check, value))

    return check_all


def text_lines(value: object) -> tuple[str, ...]:
    lines = list_of(words_only)(value)
    if not all(line.strip() for line in lines):
        raise ValueError("A line has no words.")
    return lines


def script_place(value: object) -> tuple[Value, ...]:
    match value:
        case [panel, ("dialogue" | "captions" | "sfx") as kind, index]:
            return whole_number(panel), kind, whole_number(index)
    raise ValueError(f"{value!r} is not a place in the script")


# The fields that the browser may change, and how to check each one.
EDITABLE: Final[Mapping[str, Callable[[object], Value]]] = {
    "voice": one_of(letter_page.VOICES),
    "at": point,
    "lines": text_lines,
    "from": script_place,
    "breaks": list_of(whole_number),
    "split": flag,
    "shout": flag,
    "stress": list_of(whole_number),
    "stands_for": words_only,
    "size": between(6, 400),
    "lead": between(6, 400),
    "tracking": between(-0.2, 1),
    "bubble": list_of(between(10, FURTHEST), 2),
    "margin": between(0.1, 3),
    "tail": point,
    "tails": list_of(point),
    "tail_from": point,
    "tail_width": between(1, WIDEST_TAIL),
    "bend": number,
    "room": list_of(number, 4),
    "cover": list_of(number, 4),
    "frame": one_of(letter_page.FRAME_FILL),
    "angle": number,
    "colour": one_of(letter_page.EFFECTS),
    "swell": between(-1, 5),
    "join": words_only,
    "radio": flag,
    "burst": flag,
    "thought": flag,
    "sms": flag,
    "tail_behind": flag,
    "style": one_of(letter_page.BOX_STYLES),
    "fill": one_of(letter_page.SPEECH_FILLS),
    "centred": flag,
    "lowercase": flag,
    "quad": list_of(point, 4),
}
REQUIRED: Final = frozenset({"voice", "at"})


def parse_item(raw: object) -> Mapping[str, Value]:
    """Check a whole item from the browser."""
    if not isinstance(raw, dict) or raw.keys() - EDITABLE.keys() or REQUIRED - raw.keys():
        raise ValueError("This item can't be used here.")
    if "lines" not in raw and not {"from", "breaks"} <= raw.keys():
        raise ValueError("This item has no words.")
    return {field: EDITABLE[field](value) for field, value in raw.items()}


def parse_change(raw: object) -> Change | Removal | Insertion:
    match raw:
        case {"item": int(item), "field": str(field), "value": value} if field in EDITABLE and item >= 0 and not (value is None and field in REQUIRED):
            return Change(item, field, None if value is None else EDITABLE[field](value))
        case {"remove": int(item)} if item >= 0:
            return Removal(item)
        case {"insert": int(item), "value": value} if item >= 0:
            return Insertion(item, parse_item(value))
    raise ValueError("This change can't be made here.")


def skip_space(text: str, position: int) -> int:
    return re.compile(r"\s*").match(text, position).end()


def elements(text: str, start: int) -> Iterator[tuple[int, int]]:
    """The start and end of each value in the JSON list that starts here."""
    decoder = json.JSONDecoder()
    position = skip_space(text, start + 1)
    while text[position] != "]":
        _, end = decoder.raw_decode(text, position)
        yield position, end
        position = skip_space(text, end)
        if text[position] == ",":
            position = skip_space(text, position + 1)


def members(text: str, start: int) -> Iterator[Member]:
    """The fields of the JSON object that starts here."""
    decoder = json.JSONDecoder()
    position = skip_space(text, start + 1)
    while text[position] != "}":
        key, key_end = decoder.raw_decode(text, position)
        value_start = skip_space(text, skip_space(text, key_end) + 1)
        _, end = decoder.raw_decode(text, value_start)
        yield Member(key, position, value_start, end)
        position = skip_space(text, end)
        if text[position] == ",":
            position = skip_space(text, position + 1)


def as_json_text(value: object, indent: int | None = None) -> str:
    return json.dumps(value, ensure_ascii=False, indent=indent)


def write_value(value: Value, *examples: str) -> str:
    """Write a value as JSON. A list is spaced like the first of the examples that has at least two entries."""
    if not isinstance(value, tuple):
        return as_json_text(value)
    for example in examples:
        spans = tuple(elements(example, 0)) if example.startswith("[") else ()
        if len(spans) >= 2:
            opening, separator, ending = example[: spans[0][0]], example[spans[0][1] : spans[1][0]], example[spans[-1][1] :]
            return opening + separator.join(map(as_json_text, value)) + ending
    return as_json_text(value)


def write_item(text: str, fields: Mapping[str, Value], siblings: Sequence[tuple[int, int]]) -> str:
    """Write an item in the style of the ones around it."""
    if not siblings or "\n" not in text[slice(*siblings[0])]:
        return as_json_text(fields)
    start, end = siblings[0]
    margin = len(text[:start]) - len(text[:start].rstrip(" "))
    first = next(members(text, start)).start
    indent = len(text[start + 1 : first].rpartition("\n")[2]) - margin
    return as_json_text(fields, max(indent, 1)).replace("\n", "\n" + " " * margin)


def apply_removal(text: str, removal: Removal, items: Sequence[tuple[int, int]]) -> str:
    start, end = items[removal.item]
    if removal.item + 1 < len(items):
        return text[:start] + text[items[removal.item + 1][0] :]
    return text[: items[removal.item - 1][1] if removal.item else start] + text[end:]


def apply_insertion(text: str, insertion: Insertion, items: Sequence[tuple[int, int]], list_start: int) -> str:
    new = write_item(text, insertion.fields, items)
    if not items:
        return text[: list_start + 1] + new + text[skip_space(text, list_start + 1) :]
    separator = text[items[0][1] : items[1][0]] if len(items) > 1 else "," + (text[list_start + 1 : items[0][0]] or " ")
    if insertion.item == len(items):
        return text[: items[-1][1]] + separator + new + text[items[-1][1] :]
    start = items[insertion.item][0]
    return text[:start] + new + separator + text[start:]


def apply_change(text: str, change: Change | Removal | Insertion) -> str:
    layout = {m.key: m for m in members(text, skip_space(text, 0))}
    items = tuple(elements(text, layout["items"].value_start))
    match change:
        case Removal():
            return apply_removal(text, change, items)
        case Insertion():
            return apply_insertion(text, change, items, layout["items"].value_start)
    fields = tuple(members(text, items[change.item][0]))
    places = {m.key: i for i, m in enumerate(fields)}
    at = fields[places["at"]]
    example = text[at.value_start : at.end]
    if (place := places.get(change.field)) is not None:
        old = fields[place]
        if change.value is None:
            if place + 1 < len(fields):
                return text[: old.start] + text[fields[place + 1].start :]
            return text[: fields[place - 1].end] + text[old.end :]
        written = text[old.value_start : old.end]
        if json.loads(written) == json.loads(json.dumps(change.value)):
            return text
        return text[: old.value_start] + write_value(change.value, written, example) + text[old.end :]
    if change.value is None:
        return text
    # A new field goes just before the tail that it belongs to, so that no other line changes.
    after = fields[places.get("tail", len(fields) - 1)]
    colon = text[at.start + len('"at"') : at.value_start]
    new = f'"{change.field}"{colon}{write_value(change.value, example)}'
    separator = text[fields[0].end : fields[1].start]
    return text[: after.start] + new + separator + text[after.start :]


def apply_changes(text: str, changes: Sequence[Change | Removal | Insertion]) -> str:
    """Make the changes in the text of a layout, and check that nothing else changed with them."""
    wanted = json.loads(text)
    items = wanted["items"]
    rewritten = []
    for change in changes:
        if change.item >= len(items) + isinstance(change, Insertion):
            raise ValueError(f"The layout has no item {change.item}.")
        if isinstance(change, Insertion):
            items.insert(change.item, json.loads(json.dumps(change.fields)))
            continue
        if isinstance(change, Removal):
            del items[change.item]
            continue
        entry = items[change.item]
        if change.field in ("lines", "from"):
            rewritten.append(entry)
        if change.value is None:
            entry.pop(change.field, None)
        else:
            entry[change.field] = json.loads(json.dumps(change.value))
    if any("lines" not in entry and "from" not in entry for entry in rewritten):
        raise ValueError("An item would have no words.")
    result = functools.reduce(apply_change, changes, text)
    if json.loads(result) != wanted:
        raise ValueError("The change could not be written cleanly, so nothing was saved.")
    return result


# --- Describing a page to the browser ---


@functools.cache
def fonts() -> Mapping[str, pathlib.Path]:
    """Every font the lettering uses, under the name that the browser asks for it by."""
    return {"hebrew": letter_page.HEBREW_FONT, "music": letter_page.MUSIC_FONT, "sfx-lower": letter_page.LOWERCASE_SFX_FONT} | {
        f"{name}-{kind}": path
        for name, voice in letter_page.VOICES.items()
        for kind, path in (("regular", voice.regular), ("accent", voice.accent))
        if path
    }


@functools.cache
def font_names() -> Mapping[str, str]:
    return {str(path): name for name, path in fonts().items()}


def data_url(picture: Image.Image) -> str:
    file = io.BytesIO()
    picture.save(file, "PNG", compress_level=1)
    return "data:image/png;base64," + base64.b64encode(file.getvalue()).decode("ascii")


def css(colour: letter_page.Colour) -> str:
    return "rgb({}, {}, {})".format(*colour)


def words(item: letter_page.Item) -> Iterator[Mapping[str, object]]:
    """Each run of letters and where it goes, as draw_item() places it."""
    centre_x, centre_y = letter_page.text_centre(item)
    width, height = letter_page.text_size(item)
    baseline = centre_y - height / 2 + letter_page.capital_height(item)
    for line in item.lines:
        x = centre_x - (letter_page.line_width(line, item) if letter_page.is_centred(item) else width) / 2
        for piece in letter_page.pieces(line, item):
            yield {"x": x, "y": baseline, "text": piece.text, "font": font_names()[str(piece.font.path)], "size": piece.font.size / letter_page.SS}
            x += piece.advance / letter_page.SS
        baseline += letter_page.type_size(item)[1]


def shape_of(item: letter_page.Item) -> str:
    if item.voice == "speech":
        return "balloon"
    if item.voice in letter_page.BOXES:
        return "box"
    if item.voice == "uriel":
        return "plaque"
    return "picture" if item.voice == "sfx" or item.frame else "none"


@dataclasses.dataclass(frozen=True)
class Loaded:
    """An item that can be drawn, even if its place in the script or its line breaks are out of date."""

    item: letter_page.Item
    words: tuple[str, ...] = ()  # that its "breaks" should count
    problem: str | None = None
    breaks: tuple[int, ...] | None = None  # that would solve the problem


def load_anyway(raw: Mapping[str, object], script: Sequence[object] | None) -> Loaded:
    if "from" not in raw:
        return Loaded(letter_page.load_item(raw, script))
    if not script:
        raise SystemExit("An item takes its words from the script, but the layout doesn't say which page of it.")
    place, split = tuple(raw["from"]), raw.get("split", False)
    try:
        words = letter_page.script_words(tuple(script), raw["voice"], place, split=split)
    except SystemExit as missing:
        plain = {key: value for key, value in raw.items() if key not in ("from", "breaks", "split", "shout", "stress")}
        return Loaded(letter_page.load_item({**plain, "lines": ["MISSING LINE"]}, None), problem=str(missing))
    try:
        return Loaded(letter_page.load_item(raw, script), words)
    except SystemExit as mismatch:
        if sum(raw["breaks"]) == len(words):
            raise
        probe = letter_page.Item(raw["voice"], (0, 0), ("",))
        width = letter_page.line_width(" ".join(words), probe)
        count = min(max(1, round(width / GOOD_WIDTH.get(raw["voice"], 420))), len(words))
        breaks = plan_page.even_breaks(tuple(script), raw["voice"], place, count, split=split)
        return Loaded(letter_page.load_item({**raw, "breaks": breaks}, script), words, str(mismatch), breaks)


def describe_item(loaded: Loaded) -> Mapping[str, object]:
    """Measure an item as it would be without a "bubble". The browser works out what one changes."""
    item = dataclasses.replace(loaded.item, bubble=None)
    size, lead = letter_page.type_size(item)
    shape, box = shape_of(item), letter_page.outer_box(item)
    fill = {"balloon": letter_page.WHITE, "plaque": letter_page.IVORY}.get(shape) or letter_page.BOXES.get(item.voice)
    if item.frame:
        fill = letter_page.FRAME_FILL[item.frame]
    picture = None
    if shape == "picture":
        pixels = tuple(round((high - low) * FRAME_DETAIL) for low, high in zip(box[:2], box[2:], strict=True))
        source = letter_page.effect(item) if item.voice == "sfx" else letter_page.framed(item.frame)
        picture = data_url(source.resize(pixels, Image.Resampling.LANCZOS))
    return {
        "name": " ".join(item.lines).replace("*", "").replace("_", ""),
        "voice": item.voice,
        "shape": shape,
        "box": tuple(map(float, box)),
        "radii": tuple(map(float, letter_page.balloon_radii(item))) if shape == "balloon" else None,
        "fill": css(fill) if fill else None,
        "picture": picture,
        "words": () if item.voice == "sfx" else tuple(words(item)),
        "lines": item.lines,
        "room": letter_page.least_room(item),
        "least": tuple(map(float, letter_page.least_bubble(item))),
        "corners": letter_page.line_corners(item) if shape == "balloon" else (),
        "size": size,
        "lead": lead,
        "tracking": letter_page.tracking_of(item),
        "scriptWords": loaded.words,
        "problem": loaded.problem,
        "breaks": loaded.breaks,
    }


def art_path(raw: Mapping[str, object]) -> pathlib.Path:
    path = (letter_page.PROJECT / str(raw["art"])).resolve()
    if not path.is_relative_to(letter_page.PROJECT) or path.suffix.lower() not in (".png", ".jpg", ".jpeg", ".webp"):
        raise RequestError(http.HTTPStatus.FORBIDDEN, "The art must be a picture inside the repository.")
    if not path.is_file():
        raise RequestError(http.HTTPStatus.UNPROCESSABLE_ENTITY, f"The art file {raw['art']} is missing.")
    return path


def read_layout(text: str) -> letter_page.Layout:
    """Load the text of a layout with letter_page.py, which only reads files."""
    art_path(json.loads(text))
    with tempfile.TemporaryDirectory(prefix="lettering-") as folder:
        path = pathlib.Path(folder) / "layout.json"
        path.write_bytes(text.encode("utf-8"))
        return letter_page.load_layout(path)


def draw_anyway(layout: letter_page.Layout) -> Image.Image:
    """Do what letter() does for a page that it refuses, so that the user can see what is wrong."""
    art = Image.open(layout.art).convert("RGB")
    page = art.resize((letter_page.PAGE_WIDTH, round(art.height * letter_page.PAGE_WIDTH / art.width)), Image.Resampling.LANCZOS)
    return letter_page.draw_items(page, layout.items)


def render(layout: letter_page.Layout) -> tuple[Image.Image, tuple[Mapping[str, str], ...]]:
    """Draw the page, and list what letter_page.py said about it."""
    printed = io.StringIO()
    errors: tuple[str, ...] = ()
    with contextlib.redirect_stdout(printed):
        try:
            picture = letter_page.letter(layout)
        except SystemExit as refusal:
            errors = tuple(line.removeprefix("- ") for line in str(refusal).splitlines() if line != "Not saved:")
            picture = draw_anyway(layout)
    notes = tuple(line.removeprefix("Note: ") for line in printed.getvalue().splitlines())
    return picture, (*({"kind": "error", "text": e} for e in errors), *({"kind": "note", "text": n} for n in notes))


def script_text(script: Sequence[object] | None) -> tuple[str, ...] | None:
    """Every line of the page's script, or None if it has no script."""
    if not script:
        return None
    try:
        return letter_page.script_lines(*script)
    except (SystemExit, OSError):
        return ()


# --- The layouts folder ---


def program_time() -> tuple[int, ...]:
    """When each part of the editor last changed."""
    return tuple((HERE / name).stat().st_mtime_ns for name in ("editor.py", "editor.html", "letter_page.py", "plan_page.py"))


@dataclasses.dataclass(frozen=True)
class Editor:
    folder: pathlib.Path
    # Fonts can't be used by two threads at once, and two saves mustn't overlap.
    lock: threading.Lock = dataclasses.field(default_factory=threading.Lock)
    started_with: tuple[int, ...] = dataclasses.field(default_factory=program_time)

    @property
    def outdated(self) -> bool:
        return program_time() != self.started_with

    def pages(self) -> tuple[str, ...]:
        return tuple(sorted(p.stem for p in self.folder.glob("*.json") if p.is_file() and not p.is_symlink()))

    def path(self, name: str) -> pathlib.Path:
        return self.folder / f"{name}.json"

    def read(self, name: str, version: str | None = None) -> tuple[str, str]:
        """The text of a layout and its version. Given a version, refuse if the file has changed since."""
        gone = RequestError(http.HTTPStatus.NOT_FOUND, f"{name}.json isn't in the layouts folder. It may have been moved or deleted.")
        if name not in self.pages():
            raise gone
        try:
            data = self.path(name).read_bytes()
        except FileNotFoundError:
            raise gone from None
        current = hashlib.sha256(data).hexdigest()
        if version is not None and version != current:
            raise RequestError(http.HTTPStatus.CONFLICT, f"Another program changed {name}.json after you opened it. Your changes are not saved.")
        return data.decode("utf-8"), current

    def describe(self, name: str) -> Mapping[str, object]:
        text, version = self.read(name)
        raw = json.loads(text)
        script = raw.get("script")
        with Image.open(art_path(raw)) as art:
            height = round(art.height * letter_page.PAGE_WIDTH / art.width)
        return {
            "name": name,
            "version": version,
            "width": letter_page.PAGE_WIDTH,
            "height": height,
            "raw": raw["items"],
            "items": tuple(describe_item(load_anyway(item, script)) for item in raw["items"]),
            "script": script_text(script),
            "outdated": self.outdated,
            "ink": css(letter_page.INK),
            "gold": css(letter_page.GOLD),
            "thinGold": css(letter_page.THIN_GOLD),
            "longestTail": letter_page.LONGEST_TAIL,
            "usualBend": letter_page.USUAL_BEND,
        }

    def measure(self, name: str, items: Sequence[object]) -> tuple[Mapping[str, object], ...]:
        """Describe items as the browser has changed them."""
        script = json.loads(self.read(name)[0]).get("script")
        known = ({field: value for field, value in item.items() if field in EDITABLE} for item in items if isinstance(item, dict))
        return tuple(describe_item(load_anyway(parse_item(item), script)) for item in known)

    def save(self, name: str, version: str, changes: Sequence[Change | Removal | Insertion]) -> Mapping[str, object]:
        text, current = self.read(name, version)
        changed = apply_changes(text, changes)
        if changed == text:
            return {"version": current}
        path, data = self.path(name), changed.encode("utf-8")
        mode = path.stat().st_mode & 0o777
        handle, temporary = tempfile.mkstemp(prefix=f".{name}.", suffix=".tmp", dir=self.folder)
        try:
            with os.fdopen(handle, "wb") as file:
                file.write(data)
                file.flush()
                os.fsync(file.fileno())
            os.chmod(temporary, mode)
            self.read(name, version)  # look again, as late as possible, for a change or a move
            os.replace(temporary, path)
        except BaseException:
            pathlib.Path(temporary).unlink(missing_ok=True)
            raise
        return {"version": hashlib.sha256(data).hexdigest()}

    def preview(self, name: str, version: str, changes: Sequence[Change | Removal | Insertion]) -> Mapping[str, object]:
        text, _ = self.read(name, version)
        picture, messages = render(read_layout(apply_changes(text, changes)))
        if self.outdated:
            messages = ({"kind": "note", "text": OUTDATED}, *messages)
        return {"picture": data_url(picture), "messages": messages}


# --- The web server ---


class Server(http.server.ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, port: int, editor: Editor) -> None:
        super().__init__((HOST, port), Handler)
        self.editor = editor

    @property
    def hosts(self) -> tuple[str, ...]:
        return tuple(f"{name}:{self.server_port}" for name in (HOST, "localhost"))


def as_json(value: object) -> tuple[str, bytes]:
    return "application/json", json.dumps(value).encode()


class Handler(http.server.BaseHTTPRequestHandler):
    server: Server

    def do_GET(self) -> None:
        self.respond(self.get)

    def do_POST(self) -> None:
        self.respond(self.post)

    def respond(self, action: Callable[[str, str], tuple[str, bytes]]) -> None:
        status = http.HTTPStatus.OK
        try:
            if self.headers.get("Host") not in self.server.hosts:
                raise RequestError(http.HTTPStatus.FORBIDDEN, "This address is not allowed.")
            area, _, name = urllib.parse.unquote(urllib.parse.urlsplit(self.path).path).removeprefix("/").partition("/")
            kind, body = action(area, name)
        except RequestError as error:
            status, message = error.status, str(error)
        except (Exception, SystemExit) as error:  # letter_page.py exits when a layout is wrong
            status = http.HTTPStatus.UNPROCESSABLE_ENTITY
            message = str(error) if isinstance(error, SystemExit | ValueError) else f"{type(error).__name__}: {error}"
            if self.server.editor.outdated:
                message = f"{message}\n{OUTDATED}"
        if status != http.HTTPStatus.OK:
            kind, body = "application/json", json.dumps({"error": message}).encode()
        with contextlib.suppress(BrokenPipeError, ConnectionResetError):
            self.send_response(status)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            for header, value in SECURITY_HEADERS.items():
                self.send_header(header, value)
            self.end_headers()
            self.wfile.write(body)

    def get(self, area: str, name: str) -> tuple[str, bytes]:
        editor = self.server.editor
        match area:
            case "" if not name:
                return "text/html; charset=utf-8", (HERE / "editor.html").read_bytes()
            case "pages" if not name:
                return as_json(editor.pages())
            case "layout":
                with editor.lock:
                    return as_json(editor.describe(name))
            case "version":
                return as_json(editor.read(name)[1])
            case "art":
                path = art_path(json.loads(editor.read(name)[0]))
                return f"image/{path.suffix.lower().removeprefix('.').replace('jpg', 'jpeg')}", path.read_bytes()
            case "font" if name in fonts():
                return "application/octet-stream", fonts()[name].read_bytes()
        raise RequestError(http.HTTPStatus.NOT_FOUND, "There is nothing here.")

    def post(self, area: str, name: str) -> tuple[str, bytes]:
        # Browsers always say which site a POST comes from, so a request that doesn't say is refused too.
        if self.headers.get("Origin") != f"http://{self.headers['Host']}" or self.headers.get("Sec-Fetch-Site", "same-origin") != "same-origin":
            raise RequestError(http.HTTPStatus.FORBIDDEN, "Changes can only come from the editor itself.")
        if self.headers.get_content_type() != "application/json":
            raise RequestError(http.HTTPStatus.UNSUPPORTED_MEDIA_TYPE, "Changes must be sent as JSON.")
        length = self.headers.get("Content-Length", "")
        if not length.isdecimal() or int(length) > LONGEST_REQUEST:
            raise RequestError(http.HTTPStatus.REQUEST_ENTITY_TOO_LARGE, "That request has no length, or is too long.")
        match json.loads(self.rfile.read(int(length))):
            case {"items": list(items)} if area == "measure":
                with self.server.editor.lock:
                    return as_json(self.server.editor.measure(name, items))
            case {"version": str(version), "changes": list(raw)}:
                changes = tuple(map(parse_change, raw))
            case _:
                raise ValueError("That request is incomplete.")
        actions = {"save": self.server.editor.save, "preview": self.server.editor.preview}
        if area not in actions:
            raise RequestError(http.HTTPStatus.NOT_FOUND, "There is nothing here.")
        with self.server.editor.lock:
            return as_json(actions[area](name, version, changes))

    def log_message(self, format: str, *args: object) -> None:
        """Keep the terminal quiet. The browser shows every error."""


def main() -> None:
    parser = argparse.ArgumentParser(description="Fix the lettering of a comic page by hand, in the browser.")
    parser.add_argument("--port", type=int, default=8787, help="0 picks a free one (default: %(default)s)")
    parser.add_argument("--layouts", type=pathlib.Path, default=HERE / "layouts", help="the folder of layout files")
    args = parser.parse_args()
    if not args.layouts.is_dir():
        raise SystemExit(f"{args.layouts} is not a folder.")
    try:
        server = Server(args.port, Editor(args.layouts.resolve()))
    except OSError as error:
        raise SystemExit(f"Can't use port {args.port}: {error.strerror}. Try another one with --port.") from error
    print(f"Lettering editor: http://{HOST}:{server.server_port}/  (Ctrl+C stops it)", flush=True)
    with server, contextlib.suppress(KeyboardInterrupt):
        server.serve_forever()


if __name__ == "__main__":
    main()
