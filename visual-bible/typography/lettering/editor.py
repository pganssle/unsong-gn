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

The browser sends changes and never whole layouts. A change is one field of one item:

    {"item": 3, "field": "tail", "value": [640, 480]}

A value of null removes the field. Only the text of that field is replaced in the file, so everything else keeps
its order and formatting. To make another field editable, add it to EDITABLE here, and give it a handle in
editor.html. A change to "size", "lead" or "breaks" would also need new measurements from describe(). The browser
moves the measurements itself when "at" changes.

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
from collections.abc import Callable, Iterator, Mapping, Sequence
from typing import Final

import letter_page
from PIL import Image

HERE: Final = pathlib.Path(__file__).resolve().parent
HOST: Final = "127.0.0.1"
LONGEST_REQUEST: Final = 1_000_000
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

type Value = tuple[float, ...] | float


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


def tail_width(value: object) -> float:
    if not 1 <= (width := number(value)) <= WIDEST_TAIL:
        raise ValueError(f"A tail can't be {width} px wide")
    return width


# The fields that the browser may change, and how to check each one.
EDITABLE: Final[Mapping[str, Callable[[object], Value]]] = {"at": point, "tail": point, "tail_from": point, "tail_width": tail_width, "bend": number}
REQUIRED: Final = frozenset({"at"})


def parse_change(raw: object) -> Change:
    match raw:
        case {"item": int(item), "field": str(field), "value": value} if field in EDITABLE and item >= 0 and not (value is None and field in REQUIRED):
            return Change(item, field, None if value is None else EDITABLE[field](value))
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


def write_value(value: Value, example: str) -> str:
    """Write a value as JSON, with a position spaced like the example."""
    if not isinstance(value, tuple):
        return json.dumps(value)
    spans = tuple(elements(example, 0))
    if len(spans) != len(value):
        return json.dumps(value)
    edges = (0, *(edge for span in spans for edge in span), len(example))
    between = tuple(example[a:b] for a, b in zip(edges[::2], edges[1::2], strict=True))
    return "".join(gap + new for gap, new in zip(between, (*map(json.dumps, value), ""), strict=True))


def apply_change(text: str, change: Change) -> str:
    layout = {m.key: m for m in members(text, skip_space(text, 0))}
    items = tuple(elements(text, layout["items"].value_start))
    fields = tuple(members(text, items[change.item][0]))
    places = {m.key: i for i, m in enumerate(fields)}
    if (place := places.get(change.field)) is not None:
        old = fields[place]
        if change.value is None:
            if place + 1 < len(fields):
                return text[: old.start] + text[fields[place + 1].start :]
            return text[: fields[place - 1].end] + text[old.end :]
        written = text[old.value_start : old.end]
        if json.loads(written) == json.loads(json.dumps(change.value)):
            return text
        return text[: old.value_start] + write_value(change.value, written) + text[old.end :]
    if change.value is None:
        return text
    # A new field goes just before the tail that it belongs to, so that no other line changes.
    after = fields[places.get("tail", len(fields) - 1)]
    at = fields[places["at"]]
    colon = text[at.start + len('"at"') : at.value_start]
    new = f'"{change.field}"{colon}{write_value(change.value, text[at.value_start : at.end])}'
    separator = text[fields[0].end : fields[1].start]
    return text[: after.start] + new + separator + text[after.start :]


def apply_changes(text: str, changes: Sequence[Change]) -> str:
    """Make the changes in the text of a layout, and check that nothing else changed with them."""
    wanted = json.loads(text)
    for change in changes:
        if change.item >= len(wanted["items"]):
            raise ValueError(f"The layout has no item {change.item}.")
        entry = wanted["items"][change.item]
        if change.value is None:
            entry.pop(change.field, None)
        else:
            entry[change.field] = list(change.value) if isinstance(change.value, tuple) else change.value
    result = functools.reduce(apply_change, changes, text)
    if json.loads(result) != wanted:
        raise ValueError("The change could not be written cleanly, so nothing was saved.")
    return result


# --- Describing a page to the browser ---


@functools.cache
def fonts() -> Mapping[str, pathlib.Path]:
    """Every font the lettering uses, under the name that the browser asks for it by."""
    return {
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
        x = centre_x - (letter_page.line_width(line, item) if letter_page.VOICES[item.voice].centred else width) / 2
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


def describe_item(item: letter_page.Item) -> Mapping[str, object]:
    shape, box = shape_of(item), letter_page.outer_box(item)
    fill = {"balloon": letter_page.WHITE, "plaque": letter_page.IVORY}.get(shape) or letter_page.BOXES.get(item.voice)
    if item.frame:
        fill = letter_page.FRAME_FILL[item.frame]
    picture = None
    if shape == "picture":
        size = tuple(round((high - low) * FRAME_DETAIL) for low, high in zip(box[:2], box[2:], strict=True))
        source = letter_page.effect(item) if item.voice == "sfx" else letter_page.framed(item.frame)
        picture = data_url(source.resize(size, Image.Resampling.LANCZOS))
    return {
        "name": " ".join(item.lines).replace("*", "").replace("_", ""),
        "voice": item.voice,
        "shape": shape,
        "box": tuple(map(float, box)),
        "radii": tuple(map(float, letter_page.balloon_radii(item))) if shape == "balloon" else None,
        "fill": css(fill) if fill else None,
        "picture": picture,
        "words": () if item.voice == "sfx" else tuple(words(item)),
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
    lettered = page.copy()
    for item in layout.items:
        letter_page.draw_item(lettered, item)
    return letter_page.settle(page, lettered)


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


# --- The layouts folder ---


def program_time() -> int:
    return (HERE / "letter_page.py").stat().st_mtime_ns


@dataclasses.dataclass(frozen=True)
class Editor:
    folder: pathlib.Path
    # Fonts can't be used by two threads at once, and two saves mustn't overlap.
    lock: threading.Lock = dataclasses.field(default_factory=threading.Lock)
    started_with: int = dataclasses.field(default_factory=program_time)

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
        layout = read_layout(text)
        with Image.open(layout.art) as art:
            height = round(art.height * letter_page.PAGE_WIDTH / art.width)
        return {
            "name": name,
            "version": version,
            "width": letter_page.PAGE_WIDTH,
            "height": height,
            "raw": json.loads(text)["items"],
            "items": tuple(map(describe_item, layout.items)),
            "ink": css(letter_page.INK),
            "gold": css(letter_page.GOLD),
            "thinGold": css(letter_page.THIN_GOLD),
            "longestTail": letter_page.LONGEST_TAIL,
            "usualBend": letter_page.USUAL_BEND,
        }

    def save(self, name: str, version: str, changes: Sequence[Change]) -> Mapping[str, object]:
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

    def preview(self, name: str, version: str, changes: Sequence[Change]) -> Mapping[str, object]:
        text, _ = self.read(name, version)
        picture, messages = render(read_layout(apply_changes(text, changes)))
        if program_time() != self.started_with:
            messages = ({"kind": "note", "text": "letter_page.py has changed since the editor started. Restart the editor to use the new version."}, *messages)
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
