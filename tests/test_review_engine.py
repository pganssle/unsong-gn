"""Checks that the review tool's engine measures and draws the lettering as letter_page.py does.

The engine is a second program that has to give the same answers, so these tests run both on every layout. They run
once with the fonts that are installed here and once with the open ones that the review tool includes.

To compare with another version of letter_page.py, set UNSONG_LETTERING_ROOT to a checkout that has it.
"""

from __future__ import annotations

import dataclasses
import functools
import importlib.util
import itertools
import json
import math
import os
import pathlib
import re
import shutil
import subprocess
import types
from collections.abc import Iterator, Mapping, Sequence
from typing import Final

import pytest

for package in ("PIL", "numpy", "fontTools"):
    pytest.importorskip(package)

import numpy as np  # noqa: E402
from PIL import features  # noqa: E402

REPOSITORY: Final = pathlib.Path(__file__).resolve().parents[1]
ENGINE: Final = REPOSITORY / "review/engine"
FONTS: Final = REPOSITORY / "review/app/fonts"
CUSTOM: Final = REPOSITORY / "visual-bible/typography/fonts/custom"
ORACLE: Final = pathlib.Path(os.environ.get("UNSONG_LETTERING_ROOT", REPOSITORY)).resolve()
LETTERING: Final = ORACLE / "visual-bible/typography/lettering"

HEIGHT: Final = 3072
CLOSE: Final = 0.02  # page pixels, for anything that is only measured
DRAWN: Final = 0.05  # for outlines, which are rounded and have fewer points
# letter_page.py takes the size of a sound effect from its picture, in steps of half a pixel and with a soft edge. The
# engine works it out from the outlines of the letters. It would need a copy of Pillow's drawing to be exact.
EFFECT: Final = 0.8
INK: Final = "#1e1916"

# The numbers of the requests in review/engine/src/lib.rs.
FONT_ROLES, SCHEMA, SCENE, EVEN_BREAKS, APPLY_CHANGES = range(5)

# The variable that makes letter_page.py use another font, for each role of the engine that has one.
VARIABLES: Final[Mapping[str, str]] = {
    "caption": "UNSONG_FONT_CAPTION",
    "caption-italic": "UNSONG_FONT_CAPTION_ITALIC",
    "telepathy": "UNSONG_FONT_TELEPATHY",
    "telepathy-italic": "UNSONG_FONT_TELEPATHY_ITALIC",
    "uriel": "UNSONG_FONT_URIEL",
    "verse": "UNSONG_FONT_VERSE",
    "verse-roman": "UNSONG_FONT_VERSE_ROMAN",
    "scripture": "UNSONG_FONT_SCRIPTURE",
    "scripture-roman": "UNSONG_FONT_SCRIPTURE_ROMAN",
    "hebrew": "UNSONG_FONT_HEBREW",
    "music": "UNSONG_FONT_MUSIC",
    "sfx-lower": "UNSONG_FONT_SFX_LOWER",
}

type Json = Mapping[str, object]
type Point = tuple[float, float]


@functools.cache
def program() -> pathlib.Path:
    """The engine as an ordinary program."""
    if shutil.which("cargo") is None:
        pytest.skip("cargo isn't installed, so the engine can't be built")
    built = subprocess.run(("cargo", "build", "--quiet", "--locked", "--example", "native"), cwd=ENGINE, capture_output=True, text=True, check=False)
    if built.returncode and re.search(r"toolchain .* is not installed|could not download|failed to download|network", built.stderr):
        pytest.skip(f"The engine's toolchain or dependencies aren't available: {built.stderr.strip()[-300:]}")
    assert built.returncode == 0, built.stderr
    target = pathlib.Path(os.environ.get("CARGO_TARGET_DIR", ENGINE / "target"))
    return target / "debug/examples/native"


def ask(calls: Sequence[tuple[int, object]], fonts: Sequence[pathlib.Path] = ()) -> tuple[Json, ...]:
    request = json.dumps({"fonts": [str(font) for font in fonts], "calls": calls})
    done = subprocess.run((program(),), input=request, capture_output=True, text=True, check=False)
    assert done.returncode == 0, done.stderr
    return tuple(json.loads(line) for line in done.stdout.splitlines())


@functools.cache
def roles() -> tuple[Json, ...]:
    return tuple(ask([(FONT_ROLES, None)])[0]["ok"])


def bundled(role: Json) -> pathlib.Path:
    file = pathlib.PurePosixPath(str(role["fallback"])).name
    return (CUSTOM if role["bundled"] else FONTS) / file


@dataclasses.dataclass(frozen=True)
class Setting:
    """One version of letter_page.py with one set of fonts."""

    module: types.ModuleType
    fonts: tuple[pathlib.Path, ...]


def load(name: str) -> types.ModuleType:
    spec = importlib.util.spec_from_file_location(name, LETTERING / "letter_page.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    with pytest.MonkeyPatch.context() as patch:
        patch.setitem(__import__("sys").modules, name, module)  # dataclasses look their module up
        spec.loader.exec_module(module)
    # It measures an item again each time it needs to know, which takes minutes for all the layouts.
    for slow in ("pieces", "line_width", "text_size", "capital_height", "balloon_radii", "outer_box", "tail_points", "better_breaks"):
        setattr(module, slow, functools.cache(getattr(module, slow)))
    return module


def fonts_of(module: types.ModuleType) -> tuple[pathlib.Path, ...]:
    """The fonts that letter_page.py found, in the order of the engine's roles."""
    voices = module.VOICES
    found = {
        "speech": voices["speech"].regular,
        "speech-accent": voices["speech"].accent,
        "hebrew": module.HEBREW_FONT,
        "music": getattr(module, "MUSIC_FONT", None),
        "sfx-lower": getattr(module, "LOWERCASE_SFX_FONT", None),
    }
    for role, voice, kind in (
        ("caption", "caption", "regular"),
        ("caption-italic", "caption", "accent"),
        ("telepathy", "telepathy", "regular"),
        ("telepathy-italic", "telepathy", "accent"),
        ("uriel", "uriel", "regular"),
        ("verse", "verse", "regular"),
        ("verse-roman", "verse", "accent"),
        ("scripture", "scripture", "regular"),
        ("scripture-roman", "scripture", "accent"),
    ):
        found[role] = getattr(voices.get(voice), kind, None)
    return tuple(found[role["role"]] or bundled(role) for role in roles())


@pytest.fixture(scope="module", params=["installed fonts", "included fonts"])
def setting(request: pytest.FixtureRequest) -> Iterator[Setting]:
    if not features.check("raqm"):
        pytest.skip("Pillow has no Raqm here, so letter_page.py doesn't work either")
    if request.param == "included fonts":
        with pytest.MonkeyPatch.context() as patch:
            for role in roles():
                if variable := VARIABLES.get(str(role["role"])):
                    patch.setenv(variable, str(bundled(role)))
            module = load("letter_page_with_included_fonts")
    else:
        if shutil.which("fc-match") is None:
            pytest.skip("fontconfig isn't installed, so letter_page.py can't find fonts")
        module = load("letter_page_with_installed_fonts")
    yield Setting(module, fonts_of(module))


@dataclasses.dataclass(frozen=True)
class Page:
    name: str
    raw: Json
    script: Sequence[Json] | None
    layout: object | None  # None if letter_page.py can't load it
    scene: Json

    def items(self) -> Iterator[tuple[str, object, Json]]:
        """Each item as both programs see it."""
        if self.layout is not None:
            for index, (item, info) in enumerate(zip(self.layout.items, self.scene["items"], strict=True)):
                yield f"{self.name} item {index}, {item.name}", item, info


def load_layout(module: types.ModuleType, path: pathlib.Path) -> object | None:
    try:
        return module.load_layout(path)
    except SystemExit:  # the script has changed since
        return None


@pytest.fixture(scope="module")
def pages(setting: Setting) -> tuple[Page, ...]:
    module = setting.module
    paths = tuple(sorted((LETTERING / "layouts").glob("*.json")))
    raws = tuple(json.loads(path.read_text(encoding="utf-8")) for path in paths)
    scripts = tuple(module.script_panels(*raw["script"]) if raw.get("script") else None for raw in raws)
    scenes = ask([(SCENE, {"layout": raw, "script": script, "height": HEIGHT, "all": True}) for raw, script in zip(raws, scripts, strict=True)], setting.fonts)
    return tuple(Page(path.stem, raw, script, load_layout(module, path), expanded(scene["ok"])) for path, raw, script, scene in zip(paths, raws, scripts, scenes, strict=True))


def expanded(scene: Json) -> Json:
    """Put the parts of a scene together, as engine.js does."""
    fresh = scene["fresh"]
    groups = tuple({"items": items, "ops": fresh[str(number)]} for number, items in zip(scene["groups"], scene["members"], strict=True))
    return {**scene, "items": tuple(fresh[str(number)] for number in scene["items"]), "groups": groups}


def polygons(path: str) -> tuple[np.ndarray, ...]:
    """The points of each closed part of an SVG path of straight lines."""
    found: list[list[Point]] = []
    for letter, numbers in re.findall(r"([Mlz])([^Mlz]*)", path):
        values = tuple(map(float, re.findall(r"-?[\d.]+", numbers)))
        if letter == "M":
            found.append([(values[0], values[1])])
        elif letter == "l":
            x, y = found[-1][-1]
            found[-1].append((x + values[0], y + values[1]))
    return tuple(np.array(points) for points in found)


def furthest(points: Sequence[Point], outline: np.ndarray) -> float:
    """How far the furthest of the points is from a closed line."""
    p = np.asarray(points, float)[:, None]
    a, b = outline[None], np.roll(outline, -1, axis=0)[None]
    along = b - a
    t = np.clip(((p - a) * along).sum(-1) / np.maximum((along**2).sum(-1), 1e-12), 0, 1)
    return float(np.linalg.norm(p - a - t[..., None] * along, axis=-1).min(1).max())


def far_apart(ours: Sequence[float], theirs: Sequence[float], tolerance: float) -> bool:
    return len(ours) != len(theirs) or max(map(abs, np.subtract(ours, theirs)), default=0) > tolerance


def advice(module: types.ModuleType) -> str:
    """What to do if the two programs differ."""
    voices = ENGINE / "src/voice.rs"
    engine_is_newer = "NEWER_SHAPES: bool = true" in voices.read_text(encoding="utf-8")
    script_is_newer = hasattr(module, "radio_balloon_outline")
    if engine_is_newer != script_is_newer:
        return f"letter_page.py {'now has' if script_is_newer else 'does not have'} the shapes of PR 18. Set NEWER_SHAPES in {voices.relative_to(REPOSITORY)} to {str(script_is_newer).lower()}."
    return "letter_page.py and the engine differ. Make the same change in review/engine/src: measure.rs measures words, shapes.rs has the outlines, draw.rs the boxes and what is painted, and scene.rs the problems and notes."


def test_lines_are_as_wide(setting: Setting, pages: Sequence[Page]) -> None:
    measured = tuple((name, info["widths"], tuple(setting.module.line_width(line, item) for line in item.lines)) for page in pages for name, item, info in page.items())
    assert len(measured) > 100
    assert not [found for found in measured if far_apart(*found[1:], CLOSE)], advice(setting.module)


def test_boxes_are_in_the_same_place(setting: Setting, pages: Sequence[Page]) -> None:
    module = setting.module
    boxes = tuple((name, item.voice, info["box"], module.outer_box(item)) for page in pages for name, item, info in page.items())
    assert not [found for found in boxes if far_apart(*found[2:], EFFECT if found[1] == "sfx" else CLOSE)], advice(setting.module)


def test_balloons_are_as_large(setting: Setting, pages: Sequence[Page]) -> None:
    module = setting.module
    radii = tuple((name, info["radii"], module.balloon_radii(item)) for page in pages for name, item, info in page.items() if item.voice == "speech")
    assert not [found for found in radii if far_apart(*found[1:], CLOSE)], advice(setting.module)


def test_least_bubbles(setting: Setting, pages: Sequence[Page]) -> None:
    module = setting.module
    least = tuple((name, info["least"], module.least_bubble(item)) for page in pages for name, item, info in page.items() if item.voice != "sfx")
    assert not [found for found in least if far_apart(*found[1:], CLOSE)], advice(setting.module)


@pytest.mark.parametrize("margin", [0.05, 0.1, 0.35, 1, 1.7, 3, 9])
def test_margins_are_the_same(setting: Setting, margin: float) -> None:
    module = setting.module
    kinds = ({"voice": "speech"}, {"voice": "speech", "thought": True}, {"voice": "caption"}, {"voice": "voiceover"}, {"voice": "uriel"}, {"voice": "telepathy", "frame": "blue"})
    texts = (["No."], ["Some words that", "go on a line", "or three."])
    bubbles = (None, [500, 300], [190, 90])
    items = [{**kind, "at": [900, 900], "lines": lines, "margin": margin} | ({"bubble": bubble} if bubble else {}) for kind, lines, bubble in itertools.product(kinds, texts, bubbles)]
    (answer,) = ask([(SCENE, {"layout": {"items": items}, "script": [], "height": HEIGHT})], setting.fonts)
    scene = expanded(answer["ok"])
    unfit = {index for problem in scene["problems"] if "don't fit in its bubble" in problem["text"] for index in problem["items"]}
    for i, (raw, info) in enumerate(zip(items, scene["items"], strict=True)):
        item = module.load_item(raw, None)
        assert not far_apart(info["least"], module.least_bubble(item), CLOSE), raw
        assert not far_apart(info["box"], module.outer_box(item), CLOSE), raw
        assert (i in unfit) != module.words_fit(item), raw


def test_what_is_in_front_of_an_item(setting: Setting) -> None:
    shape, other = [[400, 400], [700, 400], [400, 700]], [[600, 300], [500, 800], [900, 800]]
    plain = {"voice": "caption", "at": [500, 500], "lines": ["A caption"]}
    joined = [{"voice": "speech", "at": [1200, y], "lines": ["Two"], "join": "a"} for y in (900, 980)]
    for behind, is_allowed in (([shape, other], True), ([[[1500, 1500], [1600, 1500], [1500, 1600]]], False), ([], False)):
        layout = {"items": [{**plain, "behind": behind}], "keep_clear": [[450, 450, 560, 560]]}
        (answer,) = ask([(SCENE, {"layout": layout, "script": None, "height": HEIGHT})], setting.fonts)
        scene = expanded(answer["ok"])
        module = setting.module
        expected = module.problems(module.Layout(art=pathlib.Path("a.png"), script=None, items=(module.load_item(layout["items"][0], None),), keep_clear=((450, 450, 560, 560),)), HEIGHT)
        assert [problem["text"] for problem in scene["problems"]] == list(expected)
        assert bool(expected) != is_allowed
        last = scene["groups"][0]["ops"][-1]
        assert (last["op"] == "behind") == bool(behind)
        assert not behind or last["d"].count("M") == len(behind)
    layout = {"items": [joined[0], {**joined[1], "behind": [shape]}]}
    (answer,) = ask([(SCENE, {"layout": layout, "script": None, "height": HEIGHT})], setting.fonts)
    (group,) = expanded(answer["ok"])["groups"]
    assert [op["op"] for op in group["ops"]].count("behind") == 1


@pytest.mark.parametrize("behind", [[[[0, 0], [1, 1]]], [[0, 0]], "all", [[[0, 0]] * 501], [[[0, 0], [1, 1], [1, None]]]])
def test_shapes_that_cant_be_used(behind: object) -> None:
    layout = {"items": [{"voice": "caption", "at": [500, 500], "lines": ["A"], "behind": behind}]}
    (answer,) = ask([(SCENE, {"layout": layout, "script": None, "height": HEIGHT})])
    (info,) = expanded(answer["ok"])["items"]
    assert "behind" in info["error"]


def shapes_of(module: types.ModuleType, item: object) -> Iterator[Sequence[Point]]:
    """Every outline that letter_page.py draws for a balloon or a radio box, tails included."""
    if item.voice in module.BOXES:
        box = module.outer_box(item)
        yield module.radio_box_outline(box)
        if item.tail:
            yield module.radio_box_tail(item, box)
        return
    plain = bool(item.join)
    if item.thought and not plain:
        yield module.thought_outline(item)
        return
    burst = getattr(item, "burst", False) and not plain
    jagged = item.radio and not plain and hasattr(module, "radio_balloon_outline")
    yield (module.burst_outline if burst else module.radio_balloon_outline if jagged else module.balloon_outline)(item)
    tails = (getattr(item, "tails", None) or ()) if not plain else ()
    for tail in tails or ((item.tail,) if item.tail else ()):
        changes = {"tail": tail} | ({"tails": None} if tails else {}) | ({"bend": item.bend or 0} if burst else {})
        yield module.balloon_tail(dataclasses.replace(item, **changes))


def test_outlines_and_tails_are_the_same(setting: Setting, pages: Sequence[Page]) -> None:
    module = setting.module
    wrong = []
    checked = 0
    for page in pages:
        items = tuple(page.items())
        for group in page.scene["groups"]:
            if not items:
                continue
            members = tuple(items[i] for i in group["items"])
            first = members[0][1]
            if first.voice != "speech" and not (first.voice in module.BOXES and first.radio and not first.sms):
                continue
            theirs = tuple(shape for _, item, _ in members for shape in shapes_of(module, item))
            ours = polygons(group["ops"][0]["d"])
            assert len(ours) == len(theirs), f"{members[0][0]}: {advice(module)}"
            distances = tuple(max(furthest(shape, outline), furthest(outline, np.asarray(shape))) for shape, outline in zip(theirs, ours, strict=True))
            checked += len(distances)
            if max(distances) > DRAWN:
                wrong.append((members[0][0], distances))
    assert checked > 100
    assert not wrong, advice(setting.module)


def test_plaque_tails_are_the_same(setting: Setting, pages: Sequence[Page]) -> None:
    module = setting.module
    wrong = []
    for page in pages:
        for name, item, info in page.items():
            if item.voice == "uriel" and item.tail:
                x0, y0, x1, y1 = module.outer_box(item)
                inner = (x0 + 5, y0 + 5, x1 - 5, y1 - 5)
                root, _, half = module.plaque_base(item, inner)
                (tail,) = info["tails"]
                if far_apart((*tail["root"], tail["width"], *tail["tip"]), (*root, 2 * half, *item.tail), CLOSE):
                    wrong.append((name, tail, root, half))
    assert not wrong, advice(setting.module)


@pytest.mark.parametrize("kind", [{"voice": "speech", "thought": True}, {"voice": "telepathy", "frame": "cream"}], ids=["thought", "frame"])
def test_trails_of_dots_are_the_same(setting: Setting, kind: Json) -> None:
    module = setting.module
    base = {**kind, "at": [900, 900], "lines": ["Some words"]}
    options = {"tail": ([1000, 1500], [300, 950], [905, 1010]), "tail_from": (None, [1400, 900], [900, 500]), "tail_width": (None, 14, 80), "bend": (None, 0, -0.4, 1)}
    variations = tuple(dict(zip(options, values, strict=True)) for values in itertools.product(*options.values()))
    layout = {"items": [base | {name: value for name, value in fields.items() if value is not None} for fields in variations]}
    (answer,) = ask([(SCENE, {"layout": layout, "script": [], "height": HEIGHT, "all": True})], setting.fonts)
    scene = expanded(answer["ok"])
    drawn = 0
    for raw, info, group in zip(layout["items"], scene["items"], scene["groups"], strict=True):
        dots = module.thought_dots(module.load_item(raw, None))
        # A circle starts at its rightmost point. The outline of a cloud is in ink too and comes first, and the words come last.
        circles = [op["d"] for op in group["ops"] if op.get("colour") == INK]
        circles = circles[1:-1] if "thought" in raw else circles[:-1]
        for ((x, y), radius), circle in zip(dots, circles, strict=True):
            start = tuple(map(float, re.findall(r"-?[\d.]+", circle)[:2]))
            assert start == pytest.approx((x + radius, y), abs=DRAWN), raw
        assert info["bend"] == raw.get("bend", 0)
        drawn += len(dots)
    assert drawn > 150


def expected_notes(module: types.ModuleType, layout: object) -> tuple[Sequence[str], Sequence[str]]:
    """What letter_page.py says about a page: the reasons to refuse it, and the notes."""
    stranded = (f"{item.name}: a new sentence starts at the end of the line {line!r}" for item in layout.items for line in module.stranded(item.lines))
    return module.problems(layout, HEIGHT), (*stranded, *module.advisories(layout, HEIGHT))


def test_problems_and_notes_are_the_same(setting: Setting, pages: Sequence[Page]) -> None:
    module = setting.module
    wrong = []
    for page in pages:
        if page.layout is None:
            continue
        for ours, theirs in zip((page.scene["problems"], page.scene["advisories"]), expected_notes(module, page.layout), strict=True):
            texts = tuple(note["text"] for note in ours)
            if sorted(texts) != sorted(theirs):
                wrong.append((page.name, {*texts} ^ {*theirs}))
    assert not wrong, advice(setting.module)


def test_items_that_need_new_breaks_say_so(pages: Sequence[Page]) -> None:
    for page in pages:
        errors = tuple(info["error"] for info in page.scene["items"] if info["error"])
        assert bool(errors) == (page.layout is None), (page.name, errors)


def test_even_breaks_are_the_same(setting: Setting, pages: Sequence[Page]) -> None:
    module = setting.module
    cases = []
    for page in pages:
        for raw, (name, item, info) in zip(page.raw["items"], page.items(), strict=False):
            words = info["scriptWords"]
            count = len(item.lines)
            if 1 < count < len(words) <= 40 and not any(mark in word for word in words for mark in "*_"):
                cases.append((name, {"item": raw, "script": page.script, "lines": count}, words, item))
    cases = tuple((name, request, module.even_breaks(words, request["lines"], item)) for name, request, words, item in cases[::15])  # letter_page.py is slow at this
    answers = ask([(EVEN_BREAKS, request) for _, request, _ in cases], setting.fonts)
    wrong = [(name, answer, theirs) for (name, _, theirs), answer in zip(cases, answers, strict=True) if tuple(answer.get("ok", ())) != tuple(theirs)]
    assert not wrong, advice(setting.module)


def test_the_schema_has_everything_that_letter_page_knows(setting: Setting) -> None:
    module = setting.module
    schema = ask([(SCHEMA, None)])[0]["ok"]
    fields = {scope: {field["name"]: field for field in schema["fields"] if field["scope"] == scope} for scope in ("item", "layout")}
    from_file = {"from", "breaks", "split", "shout", "stress"}  # load_item() turns these into lines
    assert {field.name for field in dataclasses.fields(module.Item)} | from_file <= fields["item"].keys()
    assert {field.name for field in dataclasses.fields(module.Layout)} - {"items"} <= fields["layout"].keys()
    assert module.VOICES.keys() <= set(fields["item"]["voice"]["options"])
    assert module.EFFECTS.keys() <= set(fields["item"]["colour"]["options"])
    assert module.FRAME_FILL.keys() <= set(fields["item"]["frame"]["options"])
    assert getattr(module, "BOX_STYLES", frozenset()) <= set(fields["item"]["style"]["options"])
    assert getattr(module, "SPEECH_FILLS", {}).keys() <= set(fields["item"]["fill"]["options"])
    voices = {voice["name"]: voice for voice in schema["voices"]}
    for name, voice in module.VOICES.items():
        ours = voices[name]
        assert (ours["size"], ours["lead"], ours["padding"], ours["centred"], ours["oneLineSize"]) == (voice.size, voice.lead, [voice.pad_x, voice.pad_y], voice.centred, voice.one_line_size)
        assert ours["tracking"] == module.USUAL_TRACKING.get(name, 0)
        assert ours["bend"] == module.USUAL_BEND.get(name)


def test_layout_edits_follow_the_shared_cases() -> None:
    cases = json.loads((REPOSITORY / "review/format/layout-edit-cases.json").read_text(encoding="utf-8"))
    answers = ask([(APPLY_CHANGES, {"text": case["text"], "changes": case["changes"]}) for case in cases])
    for case, answer in zip(cases, answers, strict=True):
        assert ("error" in answer) if case.get("error") else (answer["ok"] == case["expected"]), case["name"]


def test_editing_a_real_layout_changes_one_line() -> None:
    texts = tuple(path.read_bytes().decode("utf-8") for path in sorted((LETTERING / "layouts").glob("*.json")))
    answers = ask([(APPLY_CHANGES, {"text": text, "changes": [{"index": 0, "fields": {"at": [11.5, 22]}}]}) for text in texts])
    for text, answer in zip(texts, answers, strict=True):
        changed = answer["ok"]
        assert json.loads(changed)["items"][0]["at"] == [11.5, 22]
        assert len(changed.splitlines()) == len(text.splitlines())
        assert sum(old != new for old, new in zip(text.splitlines(), changed.splitlines(), strict=True)) <= 2


BROWSER_CHECK: Final = """
import fs from "node:fs";
const [module, wasm, input] = process.argv.slice(1);
const { Engine } = await import(module);
const { fonts, scene, text } = JSON.parse(fs.readFileSync(input, "utf8"));
const engine = new Engine(await WebAssembly.compile(fs.readFileSync(wasm)));
engine.fontRoles().forEach(({ role }, i) => engine.setFont(role, new Uint8Array(fs.readFileSync(fonts[i]))));
const first = engine.scene(scene);
const moved = structuredClone(scene);
moved.layout.items[0].at[0] += 5;
const second = engine.scene(moved);
let error = null;
try { engine.setFont("speech", new Uint8Array(9)); } catch (thrown) { error = thrown.message; }
console.log(JSON.stringify({
  first,
  same: first.items.map((item, i) => item === second.items[i]),
  sameGroups: first.groups.map((group, i) => group === second.groups[i]),
  fields: engine.schema().fields.length,
  text: engine.applyChanges(text, []),
  error,
}));
"""


def nearly_same(ours: object, theirs: object) -> bool:
    """Whether two answers agree. The two builds have their own sin() and pow(), so a last digit can round differently,
    and so can the choice of which points of an outline to leave out."""
    match ours, theirs:
        case dict(), dict():
            return ours.keys() == theirs.keys() and all(nearly_same(ours[name], theirs[name]) for name in ours)
        case list() | tuple(), list() | tuple():
            return len(ours) == len(theirs) and all(map(nearly_same, ours, theirs))
        case int() | float(), int() | float():
            return abs(ours - theirs) <= CLOSE
        case str(), str() if ours != theirs and re.fullmatch(r"M[Mlz\d. -]+", ours) and re.fullmatch(r"M[Mlz\d. -]+", theirs):
            pairs = tuple(zip(polygons(ours), polygons(theirs), strict=True))
            return all(max(furthest(a, b), furthest(b, a)) <= 0.2 for a, b in pairs)
    return ours == theirs


def test_the_browser_module_gives_the_same_scene(setting: Setting, pages: Sequence[Page], tmp_path: pathlib.Path) -> None:
    if shutil.which("node") is None:
        pytest.skip("node isn't installed")
    program()  # skips if there is no cargo
    built = subprocess.run(("cargo", "build", "--quiet", "--locked", "--release", "--target", "wasm32-unknown-unknown"), cwd=ENGINE, capture_output=True, text=True, check=False)
    if "can't find crate for `core`" in built.stderr or "may not be installed" in built.stderr:
        pytest.skip("The WebAssembly target isn't installed")
    assert built.returncode == 0, built.stderr
    wasm = pathlib.Path(os.environ.get("CARGO_TARGET_DIR", ENGINE / "target")) / "wasm32-unknown-unknown/release/unsong_lettering.wasm"
    page = max(pages, key=lambda page: len(page.raw["items"]))
    request = {"fonts": list(map(str, setting.fonts)), "scene": {"layout": page.raw, "script": page.script, "height": HEIGHT}, "text": '{ "items": [ ] }'}
    (tmp_path / "input.json").write_text(json.dumps(request), encoding="utf-8")
    module = (REPOSITORY / "review/app/js/engine.js").as_uri()
    done = subprocess.run(("node", "--input-type=module", "-e", BROWSER_CHECK, module, str(wasm), str(tmp_path / "input.json")), capture_output=True, text=True, check=False)
    assert done.returncode == 0, done.stderr
    result = json.loads(done.stdout)
    for part in ("items", "groups", "problems", "advisories"):
        assert nearly_same(result["first"][part], page.scene[part]), part
    assert result["same"] == [False] + [True] * (len(page.raw["items"]) - 1)
    assert result["sameGroups"].count(False) == 1
    assert result["text"] == request["text"]
    assert result["error"]


ODD: Final = (None, True, -1, 0, 1e308, 0.001, "", "*", "{", "x" * 500, "\u05d0{*_♪²", [], [0, 0], [1e9, -1e9], [[0, 0]] * 4, [[1, 2], [3, 4], [5, 6], [7, 8]], [1, "dialogue", 0], {"a": []})


@pytest.mark.parametrize("voice", ["speech", "caption", "voiceover", "telepathy", "uriel", "verse", "scripture", "sfx", "ring"])
def test_nothing_in_a_layout_stops_the_engine(voice: str) -> None:
    names = tuple(field["name"] for field in ask([(SCHEMA, None)])[0]["ok"]["fields"] if field["scope"] == "item" and field["name"] != "voice")
    base = {"voice": voice, "at": [500, 500], "lines": ["Some words…", "ÉI *more* _x"], "tail": [600, 900]}
    items = tuple({**base, name: value} for name, value in itertools.product(names, ODD))
    pairs = tuple({**base, flag: True, name: value} for flag in ("radio", "burst", "thought", "sms", "frame") for name, value in itertools.product(("bubble", "tail", "tail_from", "tail_width", "at", "size", "tracking"), ODD))
    calls = [(SCENE, {"layout": {"items": [item, base]}, "script": [], "height": HEIGHT, "all": True}) for item in (*items, *pairs)]
    calls += [(SCENE, odd) for odd in ODD] + [(SCENE, {"layout": odd}) for odd in ODD] + [(SCENE, {"layout": {"items": odd, "panels": odd}, "script": odd}) for odd in ODD]
    for (_, request), answer in zip(calls, ask(calls, tuple(bundled(role) for role in roles())), strict=True):
        assert ("ok" in answer) != ("error" in answer), request
        numbers = re.findall(r"-?\d+(?:\.\d+)?", json.dumps(answer.get("ok", {}).get("fresh", {})))
        assert all(math.isfinite(float(number)) and abs(float(number)) < 1e7 for number in numbers), request
