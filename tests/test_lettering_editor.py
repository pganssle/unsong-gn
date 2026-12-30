from __future__ import annotations

import contextlib
import dataclasses
import http.client
import json
import math
import pathlib
import re
import shutil
import subprocess
import sys
import threading
from collections.abc import Iterator, Mapping, Sequence
from typing import Final

import pytest

for package in ("PIL", "numpy", "fontTools"):
    pytest.importorskip(package)

LETTERING = pathlib.Path(__file__).resolve().parents[1] / "visual-bible/typography/lettering"
sys.path.insert(0, str(LETTERING))

import editor  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
import letter_page  # noqa: E402

LAYOUTS = tuple(sorted((LETTERING / "layouts").glob("*.json")))
JAVASCRIPT = """
const G = new Function(process.argv[1] + "; return Geometry;")();
const items = JSON.parse(require("fs").readFileSync(0, "utf8"));
console.log(JSON.stringify(items.map(item => item.radii
  ? {outline: G.balloonOutline(item), tail: G.balloonTail(item)}
  : {tail: item.frame ? G.thoughtDots(item).map(dot => dot[0]) : G.plaqueTail(item, item.box)})));
"""


def as_text(value: object, *, indent: int | None = 1) -> str:
    return json.dumps(value, indent=indent, ensure_ascii=False)


LAYOUT = {
    "art": "art.png",
    "items": [
        {"voice": "caption", "at": [1, 2], "lines": ["Ana’s"]},
        {"voice": "speech", "at": [300, 400], "lines": ["HI"], "mystery": {"a": [1.50, None]}, "tail": [320, 500]},
        {"voice": "speech", "at": [600, 400], "tail": [620, 500], "tail_from": [610, 450], "bend": 0.2},
    ],
}


# --- The shapes ---


def loaded(path: pathlib.Path) -> tuple[letter_page.Item, ...]:
    """The items of a layout, or none while its words are being rewritten and its line breaks don't fit them."""
    try:
        return letter_page.load_layout(path).items
    except SystemExit:
        return ()


def variations(item: letter_page.Item) -> Iterator[letter_page.Item]:
    x, y = item.at
    yield item
    for bend in (-1.0, -0.3, 0.0, 0.18, 0.75):
        for base in (None, (x + 90, y - 35), (x - 10, y + 80), (x - 200, y)):
            for width in (None, 8, 90, 400):
                yield dataclasses.replace(item, bend=bend, tail_from=base, tail_width=width)


def described(item: letter_page.Item) -> Mapping[str, object]:
    speech = item.voice == "speech"
    return {
        "at": item.at,
        "tail": item.tail,
        "tail_from": item.tail_from,
        "tail_width": item.tail_width,
        "bend": item.bend,
        "radio": item.radio,
        "frame": item.frame,
        "radii": tuple(map(float, letter_page.balloon_radii(item))) if speech else None,
        "box": tuple(map(float, letter_page.outer_box(item))),
    }


def in_javascript(items: Sequence[letter_page.Item]) -> Sequence[Mapping[str, Sequence[letter_page.Point]]]:
    page = (LETTERING / "editor.html").read_text(encoding="utf-8")
    geometry = re.search(r'<script id="geometry">(.*?)</script>', page, re.DOTALL)[1]
    answer = subprocess.run(["node", "-e", JAVASCRIPT, geometry], input=json.dumps(tuple(map(described, items))), capture_output=True, text=True, check=True)
    return json.loads(answer.stdout)


def furthest(ours: Sequence[letter_page.Point], theirs: Sequence[letter_page.Point]) -> float:
    return max(math.dist(p, q) for p, q in zip(ours, theirs, strict=True))


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
def test_shapes_match_letter_page() -> None:
    tailed = tuple(item for path in LAYOUTS for item in loaded(path) if item.tail)
    # All of them would be more than Node.js can print. The step shares no factor with the number of variations.
    speech = tuple(v for item in tailed if item.voice == "speech" for v in variations(item))[::17]
    plaques = tuple(
        variation
        for item in tailed
        if item.voice == "uriel"
        for dx, dy in ((0, 400), (30, -400), (900, 0), (-900, 5), (900, 900))
        for variation in variations(dataclasses.replace(item, tail=(item.at[0] + dx, item.at[1] + dy)))
    )
    shapes = in_javascript((*speech, *plaques))
    difference = max(
        *(furthest(js["outline"], letter_page.balloon_outline(item)) for item, js in zip(speech, shapes)),
        *(furthest(js["tail"], letter_page.balloon_tail(item)) for item, js in zip(speech, shapes)),
        *(furthest(js["tail"], letter_page.plaque_tail(item, letter_page.outer_box(item))) for item, js in zip(plaques, shapes[len(speech) :], strict=True)),
    )
    print(f"{len(speech)} balloons and {len(plaques)} plaques, largest difference {difference:.3g} px")
    assert difference < 1e-6


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
def test_dots_of_frames_match_letter_page() -> None:
    frame = letter_page.Item("telepathy", (600, 400), ("Some words",), tail=(700, 900), frame="cream")
    items = tuple(variations(frame))
    for item, js in zip(items, in_javascript(items), strict=True):
        assert furthest(js["tail"], tuple(centre for centre, _ in letter_page.thought_dots(item))) < 1e-6


THOUGHT: Final = letter_page.Item("speech", (600, 400), ("SOME WORDS", "TO SAY"), tail=(700, 900), thought=True)


def test_dots_follow_a_bend() -> None:
    straight, bent = (letter_page.thought_dots(dataclasses.replace(THOUGHT, bend=bend)) for bend in (None, 0.3))
    moved = tuple(math.dist(a, b) for (a, _), (b, _) in zip(straight, bent, strict=True))
    assert moved[1] == max(moved)
    assert min(moved) > 10


@pytest.mark.parametrize("width", [14, 22, 60])
def test_dots_grow_together(width: float) -> None:
    dots = letter_page.thought_dots(dataclasses.replace(THOUGHT, tail_width=width))
    assert [2 * radius for _, radius in dots] == pytest.approx([width, width * 8 / 11, width * 5 / 11])


@pytest.mark.parametrize("width", [None, 60])
@pytest.mark.parametrize("item", [THOUGHT, letter_page.Item("telepathy", (600, 400), ("Some words",), tail=(700, 900), frame="cream")], ids=["thought", "frame"])
def test_a_moved_base_puts_the_first_dot_beside_the_bubble(item: letter_page.Item, width: float | None) -> None:
    (place, radius), *_ = letter_page.thought_dots(dataclasses.replace(item, tail_from=(1200, 400), tail_width=width))
    edge = max(x for x, _ in letter_page.thought_outline(item)) if item.thought else letter_page.outer_box(item)[2]
    assert place[1] == pytest.approx(400)
    assert 0 < place[0] - radius - edge < 12


@pytest.mark.parametrize(("tail", "join"), [(None, None), ((600, 400), None), ((620, 470), None), ((700, 900), "pair")])
def test_thoughts_without_dots(tail: letter_page.Point | None, join: str | None) -> None:
    thought = dataclasses.replace(THOUGHT, tail=tail, join=join)
    assert letter_page.thought_dots(thought) == ()
    letter_page.draw_item(Image.new("RGB", (1200, 1000)), thought)


@pytest.fixture
def balloon() -> letter_page.Item:
    return letter_page.Item("speech", (600, 400), ("SOME WORDS", "TO SAY"), tail=(700, 640))


def distance_from_line(point: letter_page.Point, start: letter_page.Point, end: letter_page.Point) -> float:
    (px, py), (ax, ay), (bx, by) = point, start, end
    return abs((bx - ax) * (py - ay) - (by - ay) * (px - ax)) / math.dist(start, end)


@pytest.mark.parametrize("width", [None, 8, 90])
@pytest.mark.parametrize("tail_from", [None, (400, 420)])
def test_a_tail_without_a_bend_is_a_triangle(balloon: letter_page.Item, width: float | None, tail_from: letter_page.Point | None) -> None:
    tail = letter_page.balloon_tail(dataclasses.replace(balloon, bend=0, tail_width=width, tail_from=tail_from))
    left, right = tail[1 : len(tail) // 2], tail[len(tail) // 2 : -1]  # without the corners hidden in the balloon
    assert max(distance_from_line(p, edge[0], edge[-1]) for edge in (left, right) for p in edge) < 1e-6


@pytest.mark.parametrize("width", [10, 38, 120])
@pytest.mark.parametrize("bend", [0, 0.18, -0.6])
def test_the_opening_is_as_wide_as_asked_all_the_way_round(balloon: letter_page.Item, width: float, bend: float) -> None:
    balloon = dataclasses.replace(balloon, lines=("SOME WORDS", "TO SAY") * 3)
    a, b = letter_page.balloon_radii(balloon)
    for degrees in range(0, 360, 7):
        angle = math.radians(degrees)
        base = balloon.at[0] + 300 * math.cos(angle), balloon.at[1] + 300 * math.sin(angle)
        tail = letter_page.balloon_tail(dataclasses.replace(balloon, bend=bend, tail_width=width, tail_from=base))
        ends = tail[1], tail[-2]
        assert math.dist(*ends) == pytest.approx(width, abs=1e-3)
        for x, y in ends:
            rim = abs((x - balloon.at[0]) / a) ** letter_page.ROUND + abs((y - balloon.at[1]) / b) ** letter_page.ROUND
            assert rim == pytest.approx(1, abs=0.01)


@pytest.fixture
def plaque() -> letter_page.Item:
    return letter_page.Item("uriel", (600, 400), ("I Am Busy.",), tail=(700, 640))


def test_a_plaque_tail_is_a_triangle_until_it_is_bent(plaque: letter_page.Item) -> None:
    box = letter_page.outer_box(plaque)
    assert len(letter_page.plaque_tail(plaque, box)) == 3
    assert letter_page.plaque_tail(dataclasses.replace(plaque, bend=0), box) == letter_page.plaque_tail(plaque, box)
    assert len(letter_page.plaque_tail(dataclasses.replace(plaque, bend=0.3), box)) > 3


@pytest.mark.parametrize(("toward", "axis", "edge"), [((-900, 0), 0, 0), ((900, 0), 0, 2), ((0, -900), 1, 1), ((0, 900), 1, 3), ((900, 890), 1, 3)])
@pytest.mark.parametrize("width", [None, 10, 60, 400])
def test_a_plaque_tail_starts_on_the_chosen_edge(plaque: letter_page.Item, toward: letter_page.Point, axis: int, edge: int, width: float | None) -> None:
    box = letter_page.outer_box(plaque)
    item = dataclasses.replace(plaque, tail_from=(plaque.at[0] + toward[0], plaque.at[1] + toward[1]), tail_width=width)
    left, _, right = letter_page.plaque_tail(item, box)
    assert abs(left[axis] - box[edge]) == abs(right[axis] - box[edge]) == pytest.approx(3)
    assert all(box[0] <= x <= box[2] and box[1] <= y <= box[3] for x, y in (left, right))
    if width in (10, 60):
        assert math.dist(left, right) == pytest.approx(width)


def test_a_tail_that_bulges_is_not_cut_off(balloon: letter_page.Item) -> None:
    item = dataclasses.replace(balloon, tail=(600, 900), bend=1.0)
    page = Image.new("RGB", (1200, 1000), "red")
    letter_page.draw_item(page, item)
    x, y = max(letter_page.balloon_tail(item), key=lambda p: abs(p[0] - 600))
    assert abs(x - 600) > letter_page.balloon_radii(item)[0] + 12
    assert page.getpixel((round(x), round(y))) != (255, 0, 0)


# --- Words, type and the size of bubbles ---


def run_javascript(script_id: str, code: str, data: object) -> object:
    """Run some code with one of the editor's own scripts. It has the data in "input" and leaves its answer in "output"."""
    page = (LETTERING / "editor.html").read_text(encoding="utf-8")
    script = re.search(rf'<script id="{script_id}">(.*?)</script>', page, re.DOTALL)[1]
    program = f'const input = JSON.parse(require("fs").readFileSync(0, "utf8")); let output; {code}; console.log(JSON.stringify(output));'
    answer = subprocess.run(["node", "-e", script.replace('"use strict";', "", 1) + program], input=json.dumps(data), capture_output=True, text=True, check=True)
    return json.loads(answer.stdout)


needs_node = pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
SAMPLES = (
    letter_page.Item("speech", (600, 400), ("SOME WORDS", "TO *SAY*")),
    letter_page.Item("caption", (600, 400), ("Some words",)),
    letter_page.Item("voiceover", (600, 400), ("SOME WORDS", "TO SAY", "HERE")),
    letter_page.Item("uriel", (600, 400), ("I Am Busy.",)),
    letter_page.Item("telepathy", (600, 400), ("Oh _no_.",), frame="blue"),
)


@needs_node
def test_resized_bubbles_match_letter_page() -> None:
    sizes = ((90, 60), (150, 100), (201, 97), (420, 140), (700, 650))
    cases = tuple((item, size) for item in SAMPLES for size in sizes)
    data = [{"info": editor.describe_item(editor.Loaded(item)), "at": item.at, "bubble": size} for item, size in cases]
    code = "output = input.map(({info, at, bubble}) => ({...G.resized(info, at, bubble), fits: G.wordsFit(info, bubble)}))"
    fitting = set()
    for (item, size), theirs in zip(cases, run_javascript("geometry", "const G = Geometry;" + code, data), strict=True):
        if item.frame:  # a frame keeps its shape, so only its width counts
            size = (size[0], size[0] * letter_page.framed(item.frame).height / letter_page.framed(item.frame).width)
        ours = dataclasses.replace(item, bubble=size)
        assert theirs["box"] == pytest.approx(letter_page.outer_box(ours))
        for mine, word in zip(editor.words(ours), theirs["words"], strict=True):
            assert (word["x"], word["y"]) == pytest.approx((mine["x"], mine["y"]))
        if item.voice == "speech":
            assert theirs["radii"] == pytest.approx(letter_page.balloon_radii(ours))
        if not item.frame:
            assert theirs["fits"] == letter_page.words_fit(ours)
        fitting.add(theirs["fits"])
    assert fitting == {True, False}


@pytest.mark.parametrize("item", SAMPLES, ids=lambda item: item.voice)
def test_words_that_do_not_fit_are_reported(item: letter_page.Item) -> None:
    def found(bubble: tuple[float, float] | None) -> bool:
        layout = letter_page.Layout(pathlib.Path("art.png"), None, (dataclasses.replace(item, bubble=bubble),))
        return any("don't fit in its bubble" in problem for problem in letter_page.problems(layout, 3072))

    assert not found(None)
    assert not found((900, 700))
    assert found((60, 40))


CUT: Final = ((400.0, 400.0), (700.0, 400.0), (700.0, 620.0), (400.0, 620.0))


@pytest.mark.parametrize(
    "items",
    [
        (letter_page.Item("caption", (500, 500), ("A caption", "behind something"), behind=(CUT,)),),
        (letter_page.Item("speech", (650, 600), ("HELLO THERE",), tail=(500, 800), behind=(CUT,)),),
        (letter_page.Item("sfx", (650, 560), ("BOOM",), behind=(CUT,)),),
        # The shape of one joined balloon is for the whole group.
        (letter_page.Item("speech", (650, 600), ("HELLO",), join="a"), letter_page.Item("speech", (700, 680), ("THERE",), join="a", behind=(CUT,))),
    ],
)
def test_the_art_shows_in_front_of_an_item(items: tuple[letter_page.Item, ...]) -> None:
    page = Image.effect_noise((2048, 1200), 60).convert("RGB")
    plain = np.asarray(letter_page.draw_items(page, [dataclasses.replace(item, behind=()) for item in items]), int)
    cut = np.asarray(letter_page.draw_items(page, items), int)
    art = np.asarray(page, int)
    inside, outside = (slice(405, 615), slice(405, 695)), (slice(630, None), slice(None))
    assert (plain[inside] != art[inside]).any()
    assert (cut[inside] == art[inside]).all()
    assert (cut[outside] == plain[outside]).all()


def test_an_item_shows_through_what_is_in_front_of_another() -> None:
    page = Image.new("RGB", (2048, 1200), (60, 90, 120))
    below = letter_page.Item("caption", (450, 450), ("The lower caption",))
    above = letter_page.Item("caption", (470, 470), ("The upper caption",), behind=(CUT,))
    alone = np.asarray(letter_page.draw_items(page, [below]), int)
    both = np.asarray(letter_page.draw_items(page, [below, above]), int)
    inside = (slice(405, 615), slice(405, 695))
    assert np.abs(both[inside] - alone[inside]).max() <= 3  # the paper grain depends a little on what is around it


@pytest.mark.parametrize("shape", [((-50, -50), (100, -50), (20, 100)), ((5000, 5000), (5100, 5000), (5000, 5100))])
def test_a_shape_may_leave_the_page(shape: tuple[tuple[float, float], ...]) -> None:
    page = Image.new("RGB", (2048, 1200), (60, 90, 120))
    letter_page.draw_items(page, [letter_page.Item("caption", (20, 20), ("Near the edge",), behind=(shape,))])


def test_an_item_may_be_behind_what_must_stay_clear() -> None:
    item = letter_page.Item("caption", (500, 500), ("A caption",))
    layout = letter_page.Layout(art=pathlib.Path("art.png"), script=None, items=(item,), keep_clear=((450, 450, 650, 600),))
    assert any("must stay clear" in problem for problem in letter_page.problems(layout, 3072))
    assert not letter_page.problems(dataclasses.replace(layout, items=(dataclasses.replace(item, behind=(CUT,)),)), 3072)


def test_a_shape_needs_three_points() -> None:
    with pytest.raises(SystemExit, match="three points"):
        letter_page.load_item({"voice": "caption", "at": [0, 0], "lines": ["A"], "behind": [[[0, 0], [1, 1]]]}, None)


@pytest.mark.parametrize("item", SAMPLES, ids=lambda item: item.voice)
def test_margin_changes_the_room_around_the_words(item: letter_page.Item) -> None:
    def area(margin: float) -> float:
        x0, y0, x1, y1 = letter_page.outer_box(dataclasses.replace(item, margin=margin))
        return (x1 - x0) * (y1 - y0)

    assert letter_page.outer_box(dataclasses.replace(item, margin=1)) == letter_page.outer_box(item)
    small, usual, large = map(area, (0.3, 1, 2))
    # A frame has a smallest size, and these few words don't need more.
    assert small <= usual <= large if item.frame else small < usual < large
    least = letter_page.least_bubble(dataclasses.replace(item, margin=0.3))
    assert all(a <= b for a, b in zip(least, letter_page.least_bubble(item), strict=True))


@pytest.mark.parametrize("item", SAMPLES, ids=lambda item: item.voice)
def test_letter_spacing(item: letter_page.Item) -> None:
    usual = letter_page.tracking_of(item)
    size = letter_page.type_size(item)[0]
    letters = sum(c not in "*_" for c in item.lines[0])
    plain, spaced = (letter_page.line_width(item.lines[0], dataclasses.replace(item, tracking=usual + extra)) for extra in (0.0001, 0.1001))
    gaps = letters - 1 - (item.lines[0].count(" ") * 2 if item.voice == "uriel" else 0)
    assert spaced - plain == pytest.approx(0.1 * size * gaps, abs=0.5)
    # Almost no extra space looks like the usual spacing, so the letters are still kerned.
    assert plain == pytest.approx(letter_page.line_width(item.lines[0], item), abs=0.5)


def test_spaced_letters_keep_the_right_i() -> None:
    item = letter_page.Item("speech", (0, 0), ("I THINK I’M IN",), tracking=0.1)
    assert "".join(piece.text for piece in letter_page.pieces(item.lines[0], item)) == "I THiNK I’M iN"


SCRIPT = ["I am so, so sorry.", "Something else"]
FROM = {"voice": "caption", "at": [1, 2], "from": [1, "captions", 0], "breaks": [3, 2]}
INFO = {"scriptWords": ["I", "am", "so,", "so", "sorry."]}
LINES = {"voice": "speech", "at": [1, 2], "lines": ["OLD WORDS"]}


@needs_node
@pytest.mark.parametrize(
    ("raw", "text", "expected"),
    [
        (FROM, "I am\nso, so sorry.", {"from": [1, "captions", 0], "breaks": [2, 3]}),
        (FROM, "  I am so,\n\nso   sorry. ", {"from": [1, "captions", 0], "breaks": [3, 2]}),
        (FROM, "I am so,\n_so_ _sorry._", {"from": [1, "captions", 0], "breaks": [3, 2], "stress": [3, 4]}),
        (FROM, "I am so,\n_so sorry._", {"from": [1, "captions", 0], "breaks": [3, 2], "stress": [3, 4]}),
        (FROM, "_I am so,_\n_so sorry._", {"from": [1, "captions", 0], "breaks": [3, 2], "shout": True}),
        (FROM, "I am so, so _sor_ry.", {"lines": ["I am so, so _sor_ry."]}),
        (FROM, "I am very sorry.", {"lines": ["I am very sorry."], "stands_for": "I am so, so sorry."}),
        ({**FROM, "voice": "speech"}, "i am so, so sorry.", {"lines": ["i am so, so sorry."]}),
        ({**FROM, "split": True}, "I am so, so sorry.", {"lines": ["I am so, so sorry."]}),
        (LINES, "SOMETHING\n*ELSE*", {"lines": ["SOMETHING", "*ELSE*"]}),
        (LINES, "OTHER WORDS", {"lines": ["OTHER WORDS"], "stands_for": "OLD WORDS"}),
        ({**LINES, "stands_for": "First"}, "OTHER WORDS", {"lines": ["OTHER WORDS"], "stands_for": "First"}),
        ({**LINES, "stands_for": "First"}, "FIRST", {"lines": ["FIRST"]}),
        ({**LINES, "stands_for": ""}, "MORE", {"lines": ["MORE"], "stands_for": ""}),
        (LINES, "\n ", "at least one word"),
        (LINES, "*OLD\nWORDS*", "no partner"),
        (LINES, "OLD\n**", "no words"),
        ({**LINES, "voice": "uriel"}, "A * B", {"lines": ["A * B"], "stands_for": "OLD WORDS"}),
    ],
)
def test_typing_words(raw: Mapping[str, object], text: str, expected: Mapping[str, object] | str) -> None:
    info = {"scriptWords": [w.upper() for w in INFO["scriptWords"]]} if raw["voice"] == "speech" and "from" in raw else INFO if "from" in raw else {"scriptWords": []}
    if raw["voice"] == "speech" and "from" in raw and "split" not in raw:
        expected = {"from": raw["from"], "breaks": [5]}
    answer = run_javascript("wording-rules", "output = Wording.fields(input.raw, input.info, input.text, input.script)", {"raw": raw, "info": info, "text": text, "script": SCRIPT})
    if isinstance(expected, str):
        assert expected in answer["mistake"]
    else:
        assert answer == {"fields": expected}


@needs_node
@pytest.mark.parametrize(
    ("text", "start", "end", "expected", "selected"),
    [
        ("ONE TWO THREE", 5, 5, "ONE *TWO* THREE", "*TWO"),
        ("ONE *TWO* THREE", 6, 6, "ONE TWO THREE", "TWO"),
        ("ONE TWO THREE", 0, 7, "*ONE TWO* THREE", "*ONE TWO"),
        ("ONE *TWO* THREE", 0, 9, "*ONE TWO* THREE", "*ONE TWO"),
        ("*ONE TWO* THREE", 5, 5, "*ONE* TWO THREE", "TWO"),
        ("ONE\nTWO THREE", 0, 7, "*ONE*\n*TWO* THREE", "*ONE*\n*TWO"),
        ("ONE  TWO", 4, 4, "ONE  TWO", ""),
    ],
)
def test_emphasis(text: str, start: int, end: int, expected: str, selected: str) -> None:
    answer = run_javascript("wording-rules", "output = Wording.emphasise(...input)", [text, start, end, "speech"])
    assert answer["text"] == expected
    assert expected[answer["start"] : answer["end"]].strip("*") == selected.strip("*")


@needs_node
def test_plain_text_matches_letter_page() -> None:
    lines = [line for path in LAYOUTS for item in loaded(path) for line in (" ".join(item.lines),)]
    lines += ["“Wait” – no… / yes -- *now*.", "AR-ASH-\nKON-", "It’s  _fine_ ."]
    theirs = run_javascript("wording-rules", "output = input.map(Wording.plain)", lines)
    assert theirs == [letter_page.plain(letter_page.joined([line])) for line in lines]


def test_changed_and_added_words_are_allowed(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(letter_page, "script_lines", lambda chapter, page: ("Old words", "Kept"))
    kept, changed, added = (letter_page.Item("caption", (100, y), (words,)) for y, words in ((100, "Kept"), (300, "New words"), (500, "Extra")))

    def found(*items: letter_page.Item) -> tuple[str, ...]:
        return letter_page.problems(letter_page.Layout(pathlib.Path("art.png"), ("ch001", 1), items), 3072)

    assert found(kept, dataclasses.replace(changed, stands_for="Old words"), dataclasses.replace(added, stands_for="")) == ()
    assert len(found(kept, changed)) == 2
    assert len(found(kept, dataclasses.replace(changed, stands_for="Older words"))) == 2


# --- Changing the text of a layout ---


@pytest.mark.parametrize("path", LAYOUTS, ids=lambda p: p.stem)
def test_unchanged_values_leave_real_layouts_alone(path: pathlib.Path) -> None:
    text = path.read_bytes().decode("utf-8")
    items = json.loads(text)["items"]
    changes = tuple(
        editor.parse_change({"item": i, "field": field, "value": item.get(field)})
        for i, item in enumerate(items)
        for field in editor.EDITABLE
    )
    assert editor.apply_changes(text, changes) == text


@pytest.mark.parametrize("path", LAYOUTS, ids=lambda p: p.stem)
def test_one_change_touches_only_its_own_lines(path: pathlib.Path) -> None:
    text = path.read_bytes().decode("utf-8")
    for i, item in enumerate(json.loads(text)["items"]):
        if "tail" in item:
            moved = editor.apply_changes(text, (editor.Change(i, "tail", (item["tail"][0] + 1, item["tail"][1])),))
            old, new = text.splitlines(), moved.splitlines()
            assert len(old) == len(new)
            assert sum(a != b for a, b in zip(old, new)) == 1


NEW = {"voice": "caption", "at": [5, 6], "lines": ["“New” – one", "two"], "size": 40}


@pytest.mark.parametrize("indent", [None, 1, 4])
@pytest.mark.parametrize("before", [0, 1, 3])
@pytest.mark.parametrize("place", [0, 1, 2, 3])
def test_items_can_be_added_and_removed(indent: int | None, before: int, place: int) -> None:
    layout = {**LAYOUT, "items": LAYOUT["items"][:before], "panels": [[1, 2, 3, 4]]}
    if place > before:
        with pytest.raises(ValueError, match="has no item"):
            editor.apply_changes(as_text(layout, indent=indent), (editor.parse_change({"insert": place, "value": NEW}),))
        return
    text = as_text(layout, indent=indent)
    added = editor.apply_changes(text, (editor.parse_change({"insert": place, "value": NEW}),))
    assert json.loads(added)["items"] == [*layout["items"][:place], NEW, *layout["items"][place:]]
    if before:  # an empty list has no style to copy
        assert added == as_text(json.loads(added), indent=indent)
    assert editor.apply_changes(added, (editor.Removal(place),)) == text


@pytest.mark.parametrize("path", LAYOUTS, ids=lambda p: p.stem)
def test_adding_to_real_layouts_touches_nothing_else(path: pathlib.Path) -> None:
    text = path.read_bytes().decode("utf-8")
    for place in (0, len(json.loads(text)["items"])):
        added = editor.apply_changes(text, (editor.parse_change({"insert": place, "value": NEW}),))
        assert editor.apply_changes(added, (editor.Removal(place),)) == text


def test_changes_are_made_in_order() -> None:
    changes = ({"item": 2, "field": "bend", "value": 0.5}, {"remove": 0}, {"insert": 2, "value": NEW}, {"item": 0, "field": "lines", "value": ["BYE", "NOW", "ALL"]})
    items = json.loads(editor.apply_changes(as_text(LAYOUT), tuple(map(editor.parse_change, changes))))["items"]
    assert [item.get("bend") for item in items] == [None, 0.5, None]
    assert items[0]["lines"] == ["BYE", "NOW", "ALL"]
    assert items[2] == NEW


def test_an_item_keeps_some_words() -> None:
    with pytest.raises(ValueError, match="no words"):
        editor.apply_changes(as_text(LAYOUT), (editor.Change(0, "lines", None),))


@pytest.mark.parametrize("indent", [None, 1, 4])
@pytest.mark.parametrize("ending", ["", "\n"])
@pytest.mark.parametrize(
    ("change", "fields"),
    [
        (editor.Change(1, "tail", (321, 500)), '"voice at lines mystery tail"'),
        (editor.Change(1, "tail_from", (310, 450)), '"voice at lines mystery tail_from tail"'),
        (editor.Change(1, "at", (310, 410)), '"voice at lines mystery tail"'),
        (editor.Change(1, "tail_width", 60), '"voice at lines mystery tail_width tail"'),
        (editor.Change(1, "bend", -0.25), '"voice at lines mystery bend tail"'),
        (editor.Change(2, "tail_from", None), '"voice at tail bend"'),
        (editor.Change(2, "bend", None), '"voice at tail tail_from"'),
        (editor.Change(1, "bend", None), '"voice at lines mystery tail"'),
        (editor.Change(0, "lines", ("“ONE”", "TWO", "THREE")), '"voice at lines"'),
        (editor.Change(1, "breaks", (3, 4, 5)), '"voice at lines mystery breaks tail"'),
        (editor.Change(1, "shout", True), '"voice at lines mystery shout tail"'),
    ],
)
def test_changes_keep_the_formatting(indent: int | None, ending: str, change: editor.Change, fields: str) -> None:
    result = editor.apply_changes(as_text(LAYOUT, indent=indent) + ending, (change,))
    item = json.loads(result)["items"][change.item]
    assert " ".join(item) == json.loads(fields)
    assert item.get(change.field) == (list(change.value) if isinstance(change.value, tuple) else change.value)
    # Writing the result out again in the same style gives the same text, so the new parts were in that style too.
    assert result == as_text(json.loads(result), indent=indent) + ending


def test_adding_and_removing_a_field_restores_the_file() -> None:
    text = as_text(LAYOUT)
    added = editor.apply_changes(text, (editor.Change(1, "tail_from", (310, 450)), editor.Change(1, "bend", 0.5)))
    assert added != text
    assert editor.apply_changes(added, (editor.Change(1, "tail_from", None), editor.Change(1, "bend", None))) == text


@pytest.mark.parametrize(
    "raw",
    [
        {"item": 0, "field": "mystery", "value": 1},
        {"item": 0, "field": "voice", "value": "shouting"},
        {"item": 0, "field": "voice", "value": None},
        {"item": 0, "field": "lines", "value": []},
        {"item": 0, "field": "lines", "value": ["A", " "]},
        {"item": 0, "field": "lines", "value": ["A\nB"]},
        {"item": 0, "field": "from", "value": [1, "stage directions", 0]},
        {"item": 0, "field": "breaks", "value": [1.5]},
        {"item": 0, "field": "shout", "value": 1},
        {"item": 0, "field": "size", "value": 0},
        {"item": 0, "field": "bubble", "value": [100]},
        {"item": 0, "field": "bubble", "value": [100, -5]},
        {"remove": -1},
        {"insert": 0, "value": {"voice": "speech", "at": [1, 2]}},
        {"insert": 0, "value": {"voice": "speech", "lines": ["A"]}},
        {"insert": 0, "value": {"voice": "speech", "at": [1, 2], "lines": ["A"], "mystery": 1}},
        {"item": -1, "field": "tail", "value": [1, 2]},
        {"item": 0, "field": "tail", "value": [1]},
        {"item": 0, "field": "tail", "value": [1, "2"]},
        {"item": 0, "field": "tail", "value": [1, math.nan]},
        {"item": 0, "field": "bend", "value": True},
        {"item": 0, "field": "bend", "value": 1e99},
        {"item": 0, "field": "bend"},
        {"item": 0, "field": "at", "value": None},
        {"item": 0, "field": "tail_width", "value": 0},
        {"item": 0, "field": "tail_width", "value": 4000},
        {"item": 0, "field": "tail_width", "value": "40"},
        None,
    ],
)
def test_bad_changes_are_refused(raw: object) -> None:
    with pytest.raises(ValueError):
        editor.parse_change(raw)


# --- The server ---


@dataclasses.dataclass(frozen=True)
class Client:
    port: int
    folder: pathlib.Path

    def ask(self, method: str, path: str, body: object = None, **headers: str | None) -> tuple[int, object]:
        """Send a request as the editor's own page would. A header of None is left out."""
        usual = {"Host": f"127.0.0.1:{self.port}", "Origin": f"http://127.0.0.1:{self.port}", "Content_Type": "application/json"}
        sent = {name.replace("_", "-"): value for name, value in (usual | headers).items() if value is not None}
        with contextlib.closing(http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)) as connection:
            connection.putrequest(method, path, skip_host=True)
            data = b"" if body is None else json.dumps(body).encode()
            for name, value in {**sent, "Content-Length": str(len(data))}.items():
                connection.putheader(name, value)
            connection.endheaders(data)
            response = connection.getresponse()
            content = response.read()
            return response.status, json.loads(content) if response.headers.get_content_type() == "application/json" else content

    def version(self) -> str:
        return self.ask("GET", "/version/page")[1]

    def save(self, *changes: Mapping[str, object], version: str | None = None, **headers: str | None) -> tuple[int, object]:
        return self.ask("POST", "/save/page", {"version": version or self.version(), "changes": changes}, **headers)


@pytest.fixture
def client(tmp_path: pathlib.Path) -> Iterator[Client]:
    folder = tmp_path / "layouts"
    folder.mkdir()
    (folder / "page.json").write_text(as_text(LAYOUT), encoding="utf-8")
    (tmp_path / "secret.json").write_text("{}")
    (folder / "link.json").symlink_to(tmp_path / "secret.json")
    server = editor.Server(0, editor.Editor(folder))
    thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.02})
    thread.start()
    yield Client(server.server_port, folder)
    server.shutdown()
    thread.join()
    server.server_close()


MOVE = {"item": 1, "field": "tail", "value": [333, 555]}


def test_save(client: Client) -> None:
    path = client.folder / "page.json"
    before = path.read_text(encoding="utf-8")
    path.chmod(0o640)
    status, answer = client.save(MOVE)
    assert (status, answer) == (200, {"version": client.version()})
    assert path.read_text(encoding="utf-8") == before.replace(as_text([320, 500], indent=None)[1:4], "333", 1).replace("500", "555", 1)
    assert path.stat().st_mode & 0o777 == 0o640
    assert {p.name for p in client.folder.iterdir()} == {"page.json", "link.json"}


def test_saving_nothing_does_not_write(client: Client) -> None:
    before = (client.folder / "page.json").stat()
    assert client.save()[0] == 200
    assert client.save({"item": 1, "field": "tail", "value": [320, 500]})[0] == 200
    after = (client.folder / "page.json").stat()
    assert (after.st_mtime_ns, after.st_ino) == (before.st_mtime_ns, before.st_ino)


def test_a_file_changed_by_another_program_is_not_overwritten(client: Client) -> None:
    path, version = client.folder / "page.json", client.version()
    path.write_text(path.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    changed = path.read_bytes()
    status, answer = client.save(MOVE, version=version)
    assert status == 409
    assert "Another program changed page.json" in answer["error"]
    assert path.read_bytes() == changed


def test_a_file_moved_by_another_program_is_not_put_back(client: Client) -> None:
    path, version = client.folder / "page.json", client.version()
    path.unlink()
    for status, answer in (client.save(MOVE, version=version), client.ask("GET", "/layout/page"), client.ask("GET", "/art/page")):
        assert status == 404
        assert "moved or deleted" in answer["error"]
    assert not path.exists()
    assert client.ask("GET", "/pages") == (200, [])


@pytest.mark.parametrize("area", ["layout", "art", "version", "font"])
@pytest.mark.parametrize("name", ["../secret", "..%2Fsecret", "%2e%2e/secret", "../layouts/page", "/etc/passwd", "page.json", "page%00", "link", ".", ""])
def test_only_listed_names_are_served(client: Client, area: str, name: str) -> None:
    assert client.ask("GET", f"/{area}/{name}")[0] == 404
    assert client.ask("POST", f"/save/{name}", {"version": "", "changes": []})[0] == 404


@pytest.mark.parametrize("art", ["../../../../../../../etc/passwd", "/etc/passwd", "../outside.png", "Makefile", ".git/config"])
def test_art_outside_the_repository_is_not_served(client: Client, art: str) -> None:
    (client.folder / "page.json").write_text(as_text({**LAYOUT, "art": art}), encoding="utf-8")
    for area in ("art", "layout"):
        assert client.ask("GET", f"/{area}/page")[0] == 403


@pytest.mark.parametrize(
    ("headers", "status"),
    [
        ({"Origin": "http://evil.example"}, 403),
        ({"Origin": "null"}, 403),
        ({"Origin": None}, 403),
        ({"Origin": "http://127.0.0.1:1"}, 403),
        ({"Sec_Fetch_Site": "cross-site"}, 403),
        ({"Sec_Fetch_Site": "same-site"}, 403),
        ({"Host": "evil.example", "Origin": "http://evil.example"}, 403),
        ({"Host": None}, 403),
        ({"Content_Type": "text/plain"}, 415),
    ],
)
def test_other_sites_cannot_save(client: Client, headers: Mapping[str, str | None], status: int) -> None:
    before = (client.folder / "page.json").read_bytes()
    assert client.save(MOVE, version=client.version(), **headers)[0] == status
    assert (client.folder / "page.json").read_bytes() == before


def test_unknown_hosts_cannot_read(client: Client) -> None:
    assert client.ask("GET", "/pages", Host="evil.example")[0] == 403
    assert client.ask("GET", "/pages", Host=f"localhost:{client.port}")[0] == 200


def test_preview_is_what_letter_page_draws(client: Client, tmp_path: pathlib.Path) -> None:
    art = next(p for p in LAYOUTS if p.stem == "ch006-p010")
    shutil.copy(art, client.folder / "page.json")
    status, answer = client.ask("POST", "/preview/page", {"version": client.version(), "changes": [{"item": 0, "field": "bend", "value": -0.3}]})
    assert status == 200
    (tmp_path / "changed.json").write_text(editor.apply_changes(art.read_text(encoding="utf-8"), (editor.Change(0, "bend", -0.3),)), encoding="utf-8")
    assert answer["picture"] == editor.data_url(letter_page.letter(letter_page.load_layout(tmp_path / "changed.json")))
    assert not any(m["kind"] == "error" for m in answer["messages"])


def test_preview_shows_a_page_that_letter_page_refuses(client: Client) -> None:
    shutil.copy(next(p for p in LAYOUTS if p.stem == "ch006-p010"), client.folder / "page.json")
    _, answer = client.ask("POST", "/preview/page", {"version": client.version(), "changes": [{"item": 0, "field": "at", "value": [5, 5]}]})
    assert answer["picture"].startswith("data:image/png;base64,")
    assert any(m["kind"] == "error" and "runs off the page" in m["text"] for m in answer["messages"])


# --- Pages that letter_page.py can't draw ---


def test_every_font_has_a_name() -> None:
    """Hebrew in a caption takes its letters from another font."""
    layout = {**LAYOUT, "items": [{"voice": voice, "at": [300, 300], "lines": ["Aleph א"]} for voice in ("caption", "speech", "telepathy")]}
    for item in layout["items"]:
        fonts = {word["font"] for word in editor.describe_item(editor.load_anyway(item, None))["words"]}
        assert fonts <= editor.fonts().keys()
        assert len(fonts) == 2 or "\u05d0" in map(chr, letter_page.characters(letter_page.VOICES[item["voice"]].regular))


@pytest.fixture
def storyboard(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    folder = tmp_path / "chapters/ch099"
    folder.mkdir(parents=True)
    panels = [{"panel": 1, "dialogue": [{"type": "speech", "text": "One two three four."}]}]
    (folder / "storyboard.json").write_text(json.dumps({"pages": [{"page": 1, "panels": panels}]}))
    Image.new("RGB", (2048, 3072)).save(tmp_path / "art.png")
    monkeypatch.setattr(letter_page, "PROJECT", tmp_path)


def test_pages_with_an_outdated_script_still_open(client: Client, storyboard: None) -> None:
    items = [
        {"voice": "speech", "at": [500, 500], "from": [1, "dialogue", 0], "breaks": [2, 2]},
        {"voice": "speech", "at": [500, 900], "from": [1, "dialogue", 0], "breaks": [9]},
        {"voice": "speech", "at": [500, 1300], "from": [1, "dialogue", 5], "breaks": [1]},
        {"voice": "caption", "at": [500, 1700], "from": [7, "captions", 0], "breaks": [1]},
    ]
    (client.folder / "page.json").write_text(json.dumps({"art": "art.png", "script": ["ch099", 1], "items": items}))
    status, page = client.ask("GET", "/layout/page")
    assert status == 200
    assert page["script"] == ["One two three four."]
    good, mismatch, *missing = page["items"]
    assert (good["problem"], good["lines"], good["scriptWords"]) == (None, ["ONE TWO", "THREE FOUR."], ["ONE", "TWO", "THREE", "FOUR."])
    assert "has 4 words, but the breaks add up to 9" in mismatch["problem"]
    assert sum(mismatch["breaks"]) == 4
    assert all("The script has no panel" in item["problem"] and item["lines"] == ["MISSING LINE"] for item in missing)
    status, answer = client.ask("POST", "/preview/page", {"version": client.version(), "changes": []})
    assert status == 422
    assert "breaks add up to 9" in answer["error"]


def test_measuring_changed_items(client: Client) -> None:
    item = {"voice": "speech", "at": [300, 400], "lines": ["HI"], "mystery": 1}
    status, (small, large) = client.ask("POST", "/measure/page", {"items": [item, {**item, "size": 60}]})
    assert status == 200
    assert large["words"][0]["size"] == 60 > small["words"][0]["size"]
    assert large["box"][0] < small["box"][0]
    _, (sound,) = client.ask("POST", "/measure/page", {"items": [{"voice": "sfx", "at": [300, 400], "lines": ["BANG"], "size": 77}]})
    assert (sound["size"], sound["lead"], sound["tracking"]) == (77, 100, 0.075)
    assert client.ask("POST", "/measure/page", {"items": [{"voice": "speech"}]})[0] == 422


def test_joined_balloons_are_previewed_as_letter_page_draws_them() -> None:
    path = next(p for p in LAYOUTS if any("join" in item for item in json.loads(p.read_text(encoding="utf-8"))["items"]))
    layout = letter_page.load_layout(path)
    assert editor.draw_anyway(layout).tobytes() == letter_page.letter(layout).tobytes()
