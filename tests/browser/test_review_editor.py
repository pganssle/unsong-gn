"""Use the caption editor of the review tool as a person would, in a real browser.

    uv run --with pytest --with playwright --with pillow python -m pytest tests/browser/test_review_editor.py

The page here has only the viewer's stage, the real engine and the editor. The tests are skipped without playwright,
chromium or cargo.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator, Mapping, Sequence
import functools
import io
import http.server
import json
import math
import pathlib
import shutil
import threading
from typing import Any, Final

import pytest

pytest.importorskip("PIL")
sync_api = pytest.importorskip("playwright.sync_api")

from PIL import Image  # noqa: E402
import review_app  # noqa: E402

REPO: Final = pathlib.Path(__file__).resolve().parents[2]
LAYOUTS: Final = REPO / "visual-bible/typography/lettering/layouts"
CHROMIUM: Final = shutil.which("chromium") or shutil.which("chromium-browser") or shutil.which("google-chrome")

pytestmark = [
    pytest.mark.skipif(CHROMIUM is None, reason="needs chromium"),
    pytest.mark.skipif(shutil.which("cargo") is None, reason="needs cargo to compile the engine"),
]

type Point = tuple[float, float]
type Json = dict[str, Any]

HARNESS: Final = """<!DOCTYPE html>
<html lang="en"><meta charset="utf-8"><title>Editor</title>
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self' 'wasm-unsafe-eval'; style-src 'self'; img-src 'self' data:; connect-src 'self'">
<link rel="icon" href="data:,">
<link rel="stylesheet" href="app/css/app.css"><link rel="stylesheet" href="harness.css">
<script type="module" src="harness.js"></script>
"""
HARNESS_CSS: Final = """
body { margin: 0; height: 100vh; display: grid; grid-template-columns: 1fr 330px; }
#stage { position: relative; min-width: 0; min-height: 0; display: grid; }
#panel { overflow-y: auto; }
"""
# The test puts what to edit in window.given before the page loads.
HARNESS_JS: Final = """
import {loadEngine} from "./app/js/engine.js";
import {mountEditor} from "./app/js/editor/index.js";
import {Stage} from "./app/js/stage.js";

const {layout, script, draft, readOnly, extraFields, blob} = window.given;
const stage = new Stage(), holder = document.createElement("div"), panel = document.createElement("div");
holder.id = "stage";
panel.id = "panel";
holder.append(stage.element);
document.body.append(holder, panel);
stage.setPage({before: null, after: {url: "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='2048' height='3072'/%3E", full: "", height: 3072}});
const engine = await loadEngine("app/");
if (extraFields) engine.schema().fields.push(...extraFields);
window.engine = engine;
window.edits = [];
window.editor = mountEditor({
  pane: stage.panes[1], panel, engine, readOnly, draft,
  page: {id: "ch001/page-001", layout: {path: "layout.json", before: true, after: true}, before: null, after: {blob}},
  details: {layoutBefore: null, layoutAfter: layout, artBefore: null, artAfter: {}, script},
  onChange: edit => { window.edits.push(edit); },
});
addEventListener("keydown", event => { window.editor.handleKey(event); });
document.body.dataset.ready = "";
"""

SPEECH: Final[Json] = {"voice": "speech", "at": [600, 500], "lines": ["HELLO THERE,", "MY FRIEND."], "tail": [700, 800]}
OTHER: Final[Json] = {"voice": "speech", "at": [600, 650], "lines": ["AND GOODBYE."]}
SOUND: Final[Json] = {"voice": "sfx", "at": [1400, 1500], "lines": ["KRAKK"], "size": 120, "angle": 0}
PLAQUE: Final[Json] = {"voice": "uriel", "at": [1400, 600], "lines": ["I Am Busy."]}
CAPTION: Final[Json] = {"voice": "caption", "at": [300, 1800], "lines": ["It was a dark", "and stormy night."]}
SCRIPTURE: Final[Json] = {"voice": "scripture", "at": [900, 2200], "lines": ["In the beginning", "was the word."]}


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    extensions_map = http.server.SimpleHTTPRequestHandler.extensions_map | {".js": "text/javascript", ".wasm": "application/wasm"}

    def log_message(self, *args: object) -> None:
        pass


@pytest.fixture(scope="session")
def site(tmp_path_factory: pytest.TempPathFactory) -> Iterator[str]:
    folder = tmp_path_factory.mktemp("editor")
    # The compiled engine is kept where the tool itself keeps it, because compiling takes a while.
    built = review_app.build(review_app.Sources.at(REPO, ""), REPO / "output/review-build", folder)
    assert not built.engine_error, built.engine_error
    (folder / built.key).rename(folder / "app")
    for name, text in {"index.html": HARNESS, "harness.css": HARNESS_CSS, "harness.js": HARNESS_JS}.items():
        (folder / name).write_text(text, encoding="utf-8")
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(QuietHandler, directory=folder))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_port}/"
    server.shutdown()
    server.server_close()
    thread.join()


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    with sync_api.sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=CHROMIUM)
        yield browser
        browser.close()


class Editor:
    """The page, with the things that the tests do to it."""

    def __init__(self, page: Any, items: Sequence[Json]) -> None:
        self.page = page
        self.items = items
        self.keys = page.keyboard

    @property
    def edit(self) -> Json | None:
        """The last thing that the editor told the viewer."""
        return self.page.evaluate("window.edits.at(-1) ?? null")

    @property
    def changes(self) -> Sequence[Json]:
        edit = self.edit
        return edit["changes"] if edit else []

    def middle(self, selector: str) -> Point:
        box = self.page.locator(selector).first.bounding_box()
        assert box, f"{selector} can't be seen"
        return box["x"] + box["width"] / 2, box["y"] + box["height"] / 2

    def on_page(self, point: Point) -> Point:
        """Where a point of the comic page is on the screen."""
        x, y = self.page.evaluate("([x, y]) => { const m = document.querySelector('.ed-root').getScreenCTM(); return [m.a * x + m.e, m.d * y + m.f]; }", list(point))
        return x, y

    def body(self, index: int) -> Point:
        """A place on the screen that is on an item, and not on its tail. An item is centred on "at" or starts there."""
        x, y = self.items[index]["at"]
        return self.on_page((x + 12, y + 12))

    def click(self, index: int, *keys: str) -> None:
        """Click an item on the page."""
        x, y = self.body(index)
        for key in keys:
            self.keys.down(key)
        self.page.mouse.click(x, y)
        for key in keys:
            self.keys.up(key)

    def drag(self, start: Point, end: Point, *keys: str) -> None:
        mouse = self.page.mouse
        mouse.move(*start)
        mouse.down()
        for key in keys:
            self.keys.down(key)
        mouse.move(*end, steps=8)
        # The editor works once for each frame.
        self.page.evaluate("() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))")
        mouse.up()
        for key in keys:
            self.keys.up(key)

    def drag_handle(self, name: str, by: Point, *keys: str) -> None:
        x, y = self.middle(f'[data-handle="{name}"] .ed-reach')
        self.drag((x, y), (x + by[0], y + by[1]), *keys)

    def button(self, name: str) -> None:
        self.page.get_by_role("button", name=name, exact=True).first.click()


type Open = Callable[..., Editor]


@pytest.fixture
def open_editor(browser: Any, site: str) -> Iterator[Open]:
    contexts = []
    complaints: list[str] = []

    def start(items: Sequence[Json] | str, *, page_fields: Mapping[str, Any] | None = None, script: Any = None, draft: Any = None, read_only: bool = False, extra: Sequence[Json] = (), context: Any = None) -> Editor:
        text = items if isinstance(items, str) else json.dumps({"art": "art.png", **(page_fields or {}), "items": items}, indent=2)
        if context is None:
            context = browser.new_context(viewport={"width": 1500, "height": 1300})
            contexts.append(context)
        page = context.new_page()
        page.set_default_timeout(5000)
        page.on("pageerror", lambda error: complaints.append(str(error)))
        page.on("console", lambda message: complaints.append(message.text) if message.type == "error" else None)
        given = {"layout": text, "script": script, "draft": draft, "readOnly": read_only, "extraFields": list(extra), "blob": "0" * 40}
        page.add_init_script(f"window.given = {json.dumps(given)}")
        page.goto(site)
        page.wait_for_selector("body[data-ready]")
        page.wait_for_timeout(50)
        return Editor(page, json.loads(text)["items"])

    yield start
    for context in contexts:
        context.close()
    assert not complaints


def test_every_field_has_a_control(open_editor: Open) -> None:
    editor = open_editor([SPEECH])
    schema = editor.page.evaluate("window.engine.schema()")
    voices = [voice["name"] for voice in schema["voices"]]
    editor = open_editor([{"voice": voice, "at": [900, 300 + 250 * i], "lines": ["Some words"]} for i, voice in enumerate(voices)])
    controls = "[...document.querySelectorAll('#panel [data-field]')].map(node => node.dataset.field)"
    assert {field["name"] for field in schema["fields"] if field["scope"] == "layout"} <= set(editor.page.evaluate(controls))
    for i, voice in enumerate(voices):
        editor.page.locator(".ed-item[data-item]").nth(i).click()
        wanted = {field["name"] for field in schema["fields"] if field["scope"] == "item" and (field["voices"] is None or voice in field["voices"])}
        assert wanted - set(editor.page.evaluate(controls)) == set(), voice
        editor.button("‹ All items")


def test_a_field_from_the_future_gets_a_working_control(open_editor: Open) -> None:
    glow = {"name": "glow", "label": "Glow", "help": "", "type": "number", "voices": ["speech"], "default": 0, "min": 0, "max": 9, "scope": "item"}
    editor = open_editor([SPEECH], extra=[glow, {**glow, "name": "aura", "label": "Aura", "type": "constellation"}])
    editor.click(0)
    editor.page.locator('[data-section="other"] > summary').click()
    editor.page.get_by_label("Glow", exact=True).fill("4")
    editor.page.get_by_label("Aura", exact=True).fill('{"stars": 3}')
    assert editor.changes == [{"index": 0, "fields": {"glow": 4, "aura": {"stars": 3}}}]


def test_moving_and_undoing(open_editor: Open) -> None:
    editor = open_editor([SPEECH, SOUND])
    editor.click(0)
    editor.keys.press("Shift+ArrowRight")
    editor.keys.press("ArrowUp")
    assert editor.changes == [{"index": 0, "fields": {"at": [610, 499]}}]
    editor.keys.press("Control+z")
    assert editor.edit is None
    editor.keys.press("Control+Shift+Z")
    assert editor.changes == [{"index": 0, "fields": {"at": [610, 499]}}]


def test_a_drag_moves_the_balloon_but_not_the_tip(open_editor: Open) -> None:
    editor = open_editor([SPEECH | {"tail_from": [650, 600]}])
    start = editor.body(0)
    scale = editor.page.evaluate("document.querySelector('.ed-root').getScreenCTM().a")
    editor.drag(start, (start[0] + 100 * scale, start[1] + 60 * scale), "Control")
    (change,) = editor.changes
    assert change["fields"].keys() == {"at", "tail_from"}
    assert change["fields"]["at"] == pytest.approx([700, 560], abs=3)
    assert change["fields"]["tail_from"] == pytest.approx([750, 660], abs=3)


def test_escape_stops_a_drag(open_editor: Open) -> None:
    editor = open_editor([SPEECH])
    x, y = editor.body(0)
    editor.page.mouse.move(x, y)
    editor.page.mouse.down()
    editor.page.mouse.move(x + 80, y + 80, steps=4)
    editor.keys.press("Escape")
    editor.page.mouse.up()
    assert editor.edit is None


def test_rotating(open_editor: Open) -> None:
    editor = open_editor([SOUND])
    editor.click(0)
    x, y = editor.middle('[data-handle="turn"] .ed-reach')
    middle_x, middle_y = editor.on_page((1400, 1500))
    arm = middle_y - y
    turned = math.radians(-33)  # against the clock, as the layout counts
    goal = middle_x + arm * math.sin(turned), middle_y - arm * math.cos(turned)
    editor.drag((x, y), goal)
    assert editor.changes[0]["fields"]["angle"] == pytest.approx(33, abs=1.5)
    editor.keys.press("Control+z")
    editor.drag(editor.middle('[data-handle="turn"] .ed-reach'), goal, "Shift")
    assert editor.changes == [{"index": 0, "fields": {"angle": 30}}]


def test_joining_and_parting(open_editor: Open) -> None:
    editor = open_editor([SPEECH, OTHER, SOUND])
    editor.click(0)
    editor.click(1, "Shift")
    editor.button("Join")
    joined = [{"index": i, "fields": {"join": "join1"}} for i in (0, 1)]
    assert editor.changes == joined
    assert editor.page.locator(".ed-items > g").count() == 2, "joined balloons are painted as one"
    editor.click(0)
    editor.page.locator(".ed-link").click()
    assert editor.edit is None
    assert editor.page.locator(".ed-items > g").count() == 3


def test_joining_by_touch(open_editor: Open, browser: Any) -> None:
    context = browser.new_context(viewport={"width": 1500, "height": 1300}, has_touch=True)
    editor = open_editor([SPEECH, OTHER, SOUND], context=context)
    tap = editor.page.touchscreen.tap
    tap(*editor.body(0))
    several = editor.page.get_by_role("button", name="Select several", exact=True)
    several.tap()
    assert editor.page.locator("[data-handle]").count() == 0, "handles would cover the other balloon"
    tap(*editor.on_page((1000, 2800)))
    tap(*editor.body(1))
    assert editor.page.locator('.ed-item[aria-pressed="true"]').count() == 2, "a tap next to the balloons keeps the selection"
    tap(*editor.body(2))
    assert editor.page.get_by_role("button", name="Join", exact=True).is_disabled()
    editor.page.locator(".ed-item", has_text="KRAKK").tap()
    editor.page.get_by_role("button", name="Join", exact=True).tap()
    assert editor.changes == [{"index": i, "fields": {"join": "join1"}} for i in (0, 1)]
    assert several.get_attribute("aria-pressed") == "false"
    context.close()


def test_a_balloon_cant_be_joined_to_a_sound(open_editor: Open) -> None:
    editor = open_editor([SPEECH, SOUND])
    editor.keys.press("Control+a")
    assert editor.page.get_by_role("button", name="Join", exact=True).is_disabled()


def test_drawing_a_mask(open_editor: Open) -> None:
    editor = open_editor([PLAQUE])
    editor.click(0)
    editor.page.locator('[data-field="cover"]').get_by_role("button", name="Draw").click()
    editor.drag(editor.on_page((1200, 500)), editor.on_page((1600, 720)))
    (change,) = editor.changes
    assert change["fields"]["cover"] == pytest.approx([1200, 500, 1600, 720], abs=3)
    editor.keys.press("Delete")
    assert editor.edit is None


BACK: Final = {"voice": "caption", "at": [600, 600], "lines": ["A caption that is behind", "something in the picture"], "size": 60}
TRIANGLE: Final = [[500, 500], [1000, 500], [500, 900]]


def colour_at(editor: Editor, point: Point) -> tuple[int, ...]:
    """The colour that can be seen at a point of the page. The art is empty, so it is that of the lettering or of the stage."""
    x, y = editor.on_page(point)
    shot = editor.page.screenshot(clip={"x": x, "y": y, "width": 1, "height": 1})
    return Image.open(io.BytesIO(shot)).convert("RGB").getpixel((0, 0))


def tracing(editor: Editor) -> None:
    editor.button("Put behind something in the art")


def test_tracing_what_is_in_front_by_dragging(open_editor: Open) -> None:
    editor = open_editor([BACK])
    empty, inside = colour_at(editor, (300, 300)), (612, 612)
    assert colour_at(editor, inside) != empty
    editor.click(0)
    tracing(editor)
    assert editor.page.locator(".ed-faded").count() == 1
    mouse = editor.page.mouse
    mouse.move(*editor.on_page(TRIANGLE[0]))
    mouse.down()
    for corner in (*TRIANGLE[1:], TRIANGLE[0]):
        mouse.move(*editor.on_page(corner), steps=10)
    mouse.up()
    (change,) = editor.changes
    (shape,) = change["fields"]["behind"]
    assert 3 <= len(shape) <= 8
    for corner in TRIANGLE:
        assert min(math.dist(corner, point) for point in shape) < 8
    assert editor.page.locator(".ed-faded").count() == 0
    editor.keys.press("Escape")
    assert colour_at(editor, inside) == empty
    assert colour_at(editor, (1100, 690)) != empty
    editor.keys.press("Control+z")
    assert editor.edit is None
    assert colour_at(editor, inside) != empty


@pytest.mark.parametrize("finish", ["Enter", "first point", "double click", "button"])
def test_tracing_what_is_in_front_by_clicking(open_editor: Open, finish: str) -> None:
    editor = open_editor([BACK])
    editor.click(0)
    tracing(editor)
    mouse = editor.page.mouse
    for corner in (*TRIANGLE[:2], [1500, 1500]):
        mouse.click(*editor.on_page(corner))
        editor.page.wait_for_timeout(20)
    editor.keys.press("Backspace")  # takes back the last point, and not the caption
    assert editor.page.get_by_role("button", name="Finish").is_disabled()
    if finish == "double click":
        mouse.dblclick(*editor.on_page(TRIANGLE[2]))
    else:
        mouse.click(*editor.on_page(TRIANGLE[2]))
    if finish == "Enter":
        editor.keys.press("Enter")
    elif finish == "first point":
        mouse.click(*editor.on_page(TRIANGLE[0]))
    elif finish == "button":
        editor.button("Finish")
    (change,) = editor.changes
    (shape,) = change["fields"]["behind"]
    assert [value for point in shape for value in point] == pytest.approx([value for point in TRIANGLE for value in point], abs=3)


def test_escape_stops_tracing(open_editor: Open) -> None:
    editor = open_editor([BACK])
    editor.click(0)
    tracing(editor)
    editor.page.mouse.click(*editor.on_page((500, 500)))
    editor.keys.press("Escape")
    assert editor.edit is None
    assert editor.page.locator(".ed-trace-start").count() == 0
    assert editor.page.get_by_role("button", name="Put behind something in the art").is_visible()


def test_changing_a_traced_shape(open_editor: Open) -> None:
    square = [[500, 500], [1000, 500], [1000, 900], [500, 900]]
    editor = open_editor([{**BACK, "behind": [square]}])
    editor.click(0)
    editor.button("Edit points")
    editor.drag(editor.middle('[data-handle="point-1"] .ed-reach'), editor.on_page((1200, 450)))
    assert editor.changes[0]["fields"]["behind"][0][1] == pytest.approx([1200, 450], abs=3)
    editor.drag(editor.middle('[data-handle="between-2"] .ed-reach'), editor.on_page((750, 1000)))
    assert editor.changes[0]["fields"]["behind"][0][3] == pytest.approx([750, 1000], abs=3)
    editor.page.mouse.click(*editor.middle('[data-handle="point-3"] .ed-reach'))
    editor.keys.press("Delete")
    assert len(editor.changes[0]["fields"]["behind"][0]) == 4
    # The caption doesn't move while its shape is being changed.
    x, y = editor.on_page((1100, 690))
    editor.drag((x, y), (x + 40, y + 40))
    assert "at" not in editor.changes[0]["fields"]
    editor.keys.press("Escape")
    assert editor.page.locator('[data-handle^="point-"]').count() == 0
    editor.button("Remove area 1")
    assert editor.changes[0]["fields"] == {"behind": None}


def test_what_is_in_front_stays_where_it_is(open_editor: Open) -> None:
    editor = open_editor([{**BACK, "behind": [TRIANGLE]}])
    x, y = editor.on_page((1100, 690))
    editor.drag((x, y), (x + 60, y + 30))
    assert editor.changes[0]["fields"].keys() == {"at"}
    editor.keys.press("Control+c")
    editor.keys.press("Control+v")
    assert "behind" not in editor.changes[-1]["insert"]


def test_ink_still_mixes_with_the_art_behind_something(open_editor: Open) -> None:
    editor = open_editor([{"voice": "scripture", "at": [600, 600], "lines": ["In the beginning"], "behind": [TRIANGLE]}])
    masked = editor.page.evaluate("[...document.querySelectorAll('.ed-items [mask]')].map(node => node.parentElement.classList.contains('ed-items'))")
    assert masked and not any(masked)


def test_controls_keep_their_place_when_something_changes(open_editor: Open) -> None:
    # A larger size makes the box reach the area that has to stay clear, which is an error.
    editor = open_editor([{**BACK, "at": [120, 600], "size": None}], page_fields={"keep_clear": [[600, 600, 1900, 800]]})
    editor.click(0)
    size = editor.page.locator('[data-field="size"] input')
    before, notes = size.bounding_box(), set()
    size.focus()
    for _ in range(30):
        editor.keys.press("ArrowUp")
        notes.add(editor.page.locator(".ed-notes").inner_text())
        assert size.bounding_box() == before
    assert len(notes) > 1
    assert editor.changes[0]["fields"]["size"] > 50


def test_areas_of_the_page(open_editor: Open) -> None:
    editor = open_editor([SPEECH], page_fields={"keep_clear": [[1000, 1000, 1300, 1300]], "panels": [[100, 100, 1900, 2900]]})
    assert editor.page.locator(".ed-region").count() == 0
    editor.button("Areas")
    assert editor.page.locator(".ed-region").count() == 2
    editor.page.mouse.click(*editor.on_page((1200, 1200)))
    editor.drag(editor.middle('[data-handle="bottomRight"] .ed-reach'), editor.on_page((1400, 1500)))
    (change,) = editor.changes
    assert change["layout"]["keep_clear"][0] == pytest.approx([1000, 1000, 1400, 1500], abs=3)
    editor.keys.press("Delete")
    assert editor.changes == [{"layout": {"keep_clear": []}}]


def test_editing_words(open_editor: Open) -> None:
    editor = open_editor([SPEECH, CAPTION])
    editor.click(0)
    editor.keys.press("Enter")
    editor.keys.press("Control+End")
    editor.keys.type(" ALAS")
    assert editor.changes == [{"index": 0, "fields": {"lines": ["HELLO THERE,", "MY FRIEND. ALAS"]}}]
    editor.keys.press("Control+z")
    assert editor.edit is None
    words = editor.page.locator(".ed-words-box")
    assert words.input_value() == "HELLO THERE,\nMY FRIEND."
    words.evaluate("node => node.setSelectionRange(0, 5)")
    editor.keys.press("Control+b")
    assert editor.changes == [{"index": 0, "fields": {"lines": ["*HELLO* THERE,", "MY FRIEND."]}}]


SCRIPT: Final = [{"panel": 1, "dialogue": [{"type": "speech", "text": "Hello there, my old friend."}], "captions": [], "sfx": []}]
SCRIPTED: Final[Json] = {"voice": "speech", "at": [600, 500], "from": [1, "dialogue", 0], "breaks": [2, 3]}


def test_words_from_the_script_stay_linked_to_it(open_editor: Open) -> None:
    editor = open_editor([SCRIPTED], page_fields={"script": ["ch001", 1]}, script=SCRIPT)
    editor.click(0)
    words = editor.page.locator(".ed-words-box")
    words.fill("HELLO THERE, MY\nOLD FRIEND.")
    assert editor.changes == [{"index": 0, "fields": {"breaks": [3, 2]}}]
    editor.page.locator('[data-section="script"] > summary').click()
    editor.page.get_by_role("button", name="OLD", exact=True).click()
    assert editor.changes == [{"index": 0, "fields": {"breaks": [3, 2], "stress": [3]}}]
    words.fill("HELLO THERE, MY\nNEW FRIEND.")
    assert editor.changes == [{"index": 0, "fields": {"from": None, "breaks": None, "lines": ["HELLO THERE, MY", "NEW FRIEND."], "stands_for": "HELLO THERE, MY OLD FRIEND."}}]


def test_tails(open_editor: Open) -> None:
    editor = open_editor([SPEECH])
    editor.click(0)
    editor.keys.press("t")
    assert editor.page.locator('[data-look="tip"]').count() == 2
    (change,) = editor.changes
    assert change["fields"]["tail"] is None
    assert change["fields"]["tails"][0] == [700, 800]
    editor.keys.press("Control+z")
    editor.drag(editor.middle('[data-handle="tip-0"] .ed-reach'), editor.on_page((400, 900)))
    editor.keys.press("s")
    fields = editor.changes[0]["fields"]
    assert fields["tail"] == pytest.approx([400, 900], abs=3)
    assert fields["bend"] == 0


@pytest.mark.parametrize(
    "item",
    [
        {"voice": "speech", "thought": True, "at": [600, 500], "lines": ["HELLO THERE,", "MY FRIEND."], "tail": [700, 1000]},
        {"voice": "telepathy", "frame": "cream", "at": [600, 500], "lines": ["Hello there"], "tail": [700, 1000]},
    ],
    ids=["thought", "frame"],
)
def test_dots_have_the_handles_of_a_tail(open_editor: Open, item: Json) -> None:
    editor = open_editor([item])
    editor.click(0)
    handle = '[data-handle="{}"] .ed-reach'.format
    x, y = editor.middle(handle("bend-0"))
    editor.drag((x, y), (x + 60, y))
    bent = editor.changes[0]["fields"]
    assert bent.keys() == {"bend"}
    assert bent["bend"] < -0.1
    editor.keys.press("s")
    assert editor.changes[0]["fields"] == {"bend": 0}

    x, y = editor.middle(handle("width"))
    editor.drag((x, y), (x - 10, y))
    assert 22 < editor.changes[0]["fields"]["tail_width"] <= 80

    editor.drag(editor.middle(handle("base")), editor.on_page((1000, 500)))
    base = editor.changes[0]["fields"]["tail_from"]
    assert base[0] > 700
    assert base[1] == pytest.approx(500, abs=5)


def slide(editor: Any, field: str, value: float) -> None:
    editor.page.locator(f'[data-field="{field}"] input[type="range"]').evaluate(
        """(slider, value) => { slider.value = value; for (const kind of ["input", "change"]) slider.dispatchEvent(new Event(kind, {bubbles: true})); }""", value)


@pytest.mark.parametrize("item", [SPEECH, CAPTION], ids=["speech", "caption"])
def test_margin_resizes_the_balloon_or_else_the_text(open_editor: Open, item: Json) -> None:
    editor = open_editor([item])
    editor.click(0)
    slide(editor, "margin", 50)
    assert editor.changes[0]["fields"] == {"margin": 0.5}
    slide(editor, "margin", 100)
    assert not editor.changes

    editor.button("Lock size")
    locked = editor.changes[0]["fields"]
    assert locked.keys() == {"bubble"}
    sizes = []
    for margin in (100, 40, 150):
        slide(editor, "margin", margin)
        fields = editor.changes[0]["fields"]
        assert fields["bubble"] == locked["bubble"]
        sizes.append(fields["size"])
        assert editor.page.locator("input:invalid").count() == 0
        assert editor.page.locator(".ed-verdict.bad").count() == 0
    assert sizes[2] < sizes[0] < sizes[1]
    assert sizes[0] == pytest.approx(item.get("size") or {"speech": 29, "caption": 31}[item["voice"]], abs=1)


def test_resizing_stops_where_the_words_would_not_fit(open_editor: Open) -> None:
    editor = open_editor([SPEECH])
    editor.click(0)
    editor.drag_handle("bottomRight", (-300, -200))
    assert "bubble" in editor.changes[0]["fields"]
    assert editor.page.locator(".ed-verdict.bad").count() == 0


def test_words_on_a_surface(open_editor: Open) -> None:
    editor = open_editor([SCRIPTURE])
    editor.click(0)
    editor.button("Add perspective")
    editor.drag_handle("quad-1", (40, 25))
    (change,) = editor.changes
    corners = change["fields"]["quad"]
    assert corners[1][1] > corners[0][1]
    editor.button("Remove perspective")
    assert "quad" not in (editor.changes[0]["fields"] if editor.changes else {})


def test_every_drawing_step_is_painted(open_editor: Open) -> None:
    """The engine's more unusual steps are easy to miss, because leaving one out isn't an error."""
    editor = open_editor([{**CAPTION, "style": "parchment"}, {**SOUND, "colour": "gold"}, SCRIPTURE])
    steps = editor.page.evaluate("""() => [...document.querySelectorAll(".ed-items [data-op]")].map(node => {
        const shape = node.matches("g") ? node.querySelector("path") : node;
        const style = getComputedStyle(node);
        return {op: node.dataset.op, drawn: node.matches("image") || Boolean(shape?.getAttribute("d")),
                blur: style.filter, blend: style.mixBlendMode};
    })""")
    assert all(step["drawn"] for step in steps), steps
    assert any(step["op"] == "shadow" and step["blur"].startswith("blur(") for step in steps)
    assert any(step["op"] == "gradient" for step in steps)
    assert any(step["blend"] == "multiply" for step in steps)


def test_painting_order_and_copies(open_editor: Open) -> None:
    editor = open_editor([SPEECH, SOUND, CAPTION])
    editor.click(0)
    editor.keys.press("]")
    assert editor.changes == [{"index": 0, "remove": True}, {"insert": SPEECH, "at": 2}] or editor.changes == [{"index": 1, "remove": True}, {"insert": SOUND, "at": 0}]
    editor.keys.press("[")
    assert editor.edit is None
    editor.keys.press("d")
    (change,) = editor.changes
    assert change["at"] == 3
    assert change["insert"]["lines"] == SPEECH["lines"]


def test_changing_the_kind_of_an_item(open_editor: Open) -> None:
    editor = open_editor([SPEECH | {"lines": ["*HELLO* THERE"]}])
    editor.click(0)
    editor.page.get_by_label("Kind").select_option("caption")
    fields = editor.changes[0]["fields"]
    assert fields["voice"] == "caption"
    assert fields["lines"] == ["_HELLO_ THERE"]


def test_lining_up_several_items(open_editor: Open) -> None:
    editor = open_editor([CAPTION, CAPTION | {"at": [420, 2300]}])
    editor.keys.press("Control+a")
    editor.page.get_by_title("Align left").click()
    assert editor.changes == [{"index": 1, "fields": {"at": [300, 2300]}}]


def test_the_radius_of_a_ring(open_editor: Open) -> None:
    editor = open_editor([{"voice": "ring", "at": [1000, 1200], "lines": ["AROUND AND AROUND"], "radius": 240}])
    editor.page.locator(".ed-item[data-item]").first.click()
    editor.drag_handle("radius", (40, 0))
    assert editor.changes[0]["fields"].keys() == {"radius"}
    assert editor.changes[0]["fields"]["radius"] > 240


def test_going_back_to_the_original_checkpoint(open_editor: Open) -> None:
    editor = open_editor([SPEECH])
    editor.click(0)
    editor.keys.press("ArrowRight")
    editor.keys.press("Escape")
    editor.page.locator('[data-section="checkpoints"] > summary').click()
    editor.page.locator(".ed-checkpoints .ed-item").first.click()
    assert editor.edit is None
    editor.keys.press("Control+z")
    assert editor.changes == [{"index": 0, "fields": {"at": [601, 500]}}]


def test_discarding_changes(open_editor: Open) -> None:
    editor = open_editor([SPEECH, CAPTION, OTHER])
    discard = editor.page.get_by_role("button", name="Discard changes to this")
    editor.click(0)
    assert discard.is_disabled()
    editor.keys.press("ArrowRight")
    editor.click(1)
    editor.keys.press("ArrowRight")
    discard.click()
    assert [change["index"] for change in editor.changes] == [0]
    editor.keys.press("Delete")
    assert {"index": 1, "remove": True} in editor.changes
    assert editor.page.locator(".ed-edited").count() == 1
    editor.button("Restore")
    assert [change["index"] for change in editor.changes] == [0]
    assert [item["voice"] for item in items_of(editor)] == ["speech", "caption", "speech"]
    editor.page.evaluate("window.editor.discard()")
    assert editor.edit is None
    editor.page.evaluate("window.editor.undo()")
    assert [change["index"] for change in editor.changes] == [0]


def test_an_old_draft_can_give_way_to_the_newer_lettering(open_editor: Open) -> None:
    draft = {"path": "layout.json", "base": "0" * 40, "names": {}, "changes": [{"index": 0, "fields": {"at": [700, 700]}}]}
    editor = open_editor([SPEECH], draft=draft)
    editor.page.get_by_text("changed since these edits were made").wait_for()
    editor.button("Discard my edits")
    assert editor.page.evaluate("window.edits") == [None]


def test_text_from_a_layout_is_never_html(open_editor: Open) -> None:
    editor = open_editor([CAPTION | {"lines": ["<img src=x onerror=alert(1)>"]}])
    editor.click(0)
    assert editor.page.locator("#panel img").count() == 0


def test_nothing_changes_in_a_read_only_editor(open_editor: Open) -> None:
    editor = open_editor([SPEECH], read_only=True)
    editor.click(0)
    editor.keys.press("ArrowRight")
    editor.keys.press("Delete")
    assert editor.page.locator(".ed-handle").count() == 0
    assert editor.page.locator(".ed-words-box").is_disabled()
    assert editor.edit is None


def test_a_draft_is_found_again_in_a_newer_layout(open_editor: Open) -> None:
    editor = open_editor([SPEECH, SOUND])
    editor.click(1)
    editor.keys.press("ArrowRight")
    draft = editor.edit
    assert draft and draft["changes"] == [{"index": 1, "fields": {"at": [1401, 1500]}}]
    same = open_editor([SPEECH, SOUND], draft=draft)
    assert same.page.locator(".ed-notice").filter(visible=True).count() == 0
    same.keys.press("Control+z")
    assert same.edit is None
    moved = open_editor([SOUND, SPEECH, CAPTION], draft=draft)
    assert "The lettering in the file changed" in moved.page.locator(".ed-notices").inner_text()
    moved.click(1)
    moved.keys.press("ArrowDown")
    assert moved.changes == [{"index": 0, "fields": {"at": [1401, 1500]}}, {"index": 1, "fields": {"at": [600, 501]}}]
    gone = open_editor([SPEECH, CAPTION], draft=draft)
    assert "left out" in gone.page.locator(".ed-notices").inner_text()


def test_font_files_replace_the_stand_ins_and_are_kept(open_editor: Open, browser: Any, site: str) -> None:
    context = browser.new_context(viewport={"width": 1500, "height": 1300})
    try:
        editor = open_editor([CAPTION], context=context)
        assert editor.page.locator(".ed-stand-ins").is_visible()
        fonts = REPO / "review/app/fonts"
        editor.page.locator('input[type="file"]').set_input_files([fonts / "Jost-Regular.ttf", fonts / "Jost-Italic.ttf"])
        editor.page.locator(".ed-stand-ins").wait_for(state="hidden")
        again = open_editor([CAPTION], context=context)
        again.page.locator(".ed-stand-ins").wait_for(state="hidden")
    finally:
        context.close()


def test_the_engine_writes_what_the_editor_shows(open_editor: Open) -> None:
    """Make many random edits, and compare the file that the engine makes from the changes with the editor's layout."""
    editor = open_editor([SPEECH])
    paths = sorted(LAYOUTS.glob("*.json"))[::12]
    wrong = editor.page.evaluate(
        """async texts => {
          const {snapshotOf, layoutOf, changesBetween, applyChanges} = await import("./app/js/editor/model.js");
          const {same} = await import("./app/js/editor/geometry.js");
          let seed = 7;
          const random = n => (seed = seed * 48271 % 2147483647) % n;
          const wrong = [];
          for (const text of texts) for (let turn = 0; turn < 12; turn++) {
            const original = snapshotOf(JSON.parse(text)), entries = [...original.entries];
            for (let i = 0; i < 4 && entries.length > 1; i++) {
              const at = random(entries.length), [entry] = entries.splice(at, 1);
              if (random(4) === 0) continue;
              const raw = {...entry.raw, at: [100 + random(900), 100 + random(900)]};
              entries.splice(random(entries.length + 1), 0, random(3) ? {...entry, raw} : entry);
              if (random(3) === 0) entries.splice(random(entries.length + 1), 0, {id: `new ${i}`, raw: {voice: "sfx", at: [50, 60 + i], lines: [`BANG ${i}`]}});
            }
            const snapshot = {...original, entries}, changes = changesBetween(original, snapshot);
            const written = JSON.parse(window.engine.applyChanges(text, changes));
            if (!same(written, layoutOf(snapshot))) wrong.push(["engine", changes]);
            if (!same(layoutOf(applyChanges(original, changes).snapshot), layoutOf(snapshot))) wrong.push(["editor", changes]);
          }
          return wrong;
        }""",
        [path.read_text(encoding="utf-8") for path in paths],
    )
    assert paths
    assert wrong == []


def test_real_layouts_open_unchanged(open_editor: Open) -> None:
    """Selecting every item of a real page changes nothing and breaks nothing."""
    for path in sorted(LAYOUTS.glob("*.json"))[::40]:
        layout = json.loads(path.read_text(encoding="utf-8"))
        script = None
        if "script" in layout:
            chapter, number = layout["script"]
            board = json.loads((REPO / f"chapters/{chapter}/storyboard.json").read_text(encoding="utf-8"))
            script = next(page["panels"] for page in board["pages"] if page["page"] == number)
        editor = open_editor(path.read_text(encoding="utf-8"), script=script)
        for _ in layout["items"]:
            editor.page.locator(".pane").nth(1).focus()
            editor.keys.press("Tab")
            assert editor.page.locator(".ed-chosen").count() == 1
        assert editor.edit is None
        assert editor.page.locator(".ed-items > g").count() > 0


@pytest.mark.parametrize("voice", ["caption", "speech"])
def test_places_a_new_item_with_a_click(open_editor: Open, voice: str) -> None:
    editor = open_editor([SPEECH])
    kind = editor.page.locator(f'.ed-kind[data-voice="{voice}"]')
    kind.click()
    assert kind.get_attribute("aria-pressed") == "true"
    editor.page.mouse.move(*editor.on_page((1200, 1200)))
    assert editor.page.locator(".ed-carried").is_visible()
    editor.page.mouse.click(*editor.on_page((1200, 1200)))
    editor.keys.type("OVER HERE")
    assert kind.get_attribute("aria-pressed") == "false"
    (change,) = editor.changes
    item = change["insert"]
    assert item["voice"] == voice and item["lines"] == ["OVER HERE"]
    assert item["at"] == pytest.approx([1200, 1200], abs=5)


def test_escape_cancels_placing(open_editor: Open) -> None:
    editor = open_editor([SPEECH])
    editor.page.locator('.ed-kind[data-voice="caption"]').click()
    editor.keys.press("Escape")
    editor.page.mouse.click(*editor.on_page((1200, 1200)))
    assert editor.changes == []



STYLED: Final[Json] = {"voice": "caption", "at": [300, 1000], "lines": ["The factories had kept running.", "Lawns had been mowed. _But_ no", "_one had_ any memories."], "size": 40, "style": "parchment", "bubble": [760, 220]}


def items_of(editor: Editor) -> Sequence[Json]:
    return editor.page.evaluate("JSON.parse(window.engine.applyChanges(window.given.layout, window.edits.at(-1).changes)).items")


def test_splitting_at_the_cursor(open_editor: Open) -> None:
    editor = open_editor([STYLED, CAPTION])
    editor.click(0)
    words = editor.page.locator(".ed-words-box")
    words.evaluate("node => { node.focus(); const place = node.value.indexOf('_But_') + 2; node.setSelectionRange(place, place); }")
    editor.keys.press("Control+Enter")
    first, second, other = items_of(editor)
    assert other == CAPTION
    assert " ".join(first["lines"]) == "The factories had kept running. Lawns had been mowed."
    assert " ".join(second["lines"]).replace("_", "") == "But no one had any memories."
    for name in ("voice", "size", "style"):
        assert first[name] == second[name] == STYLED[name]
    assert first["at"] == STYLED["at"]
    assert first["bubble"][0] == second["bubble"][0] == 760
    assert second["at"] == [300, 1000 + first["bubble"][1] + 14]
    assert not editor.page.locator(".ed-error:visible").count()
    editor.keys.press("Control+z")
    assert editor.edit is None


def test_splitting_words_from_the_script(open_editor: Open) -> None:
    editor = open_editor([SCRIPTED | {"tail": [700, 900]}], page_fields={"script": ["ch001", 1]}, script=SCRIPT)
    editor.click(0)
    editor.keys.press("x")
    first, second = items_of(editor)
    assert first["stands_for"] == "HELLO THERE, MY OLD FRIEND." and second["stands_for"] == ""
    assert " ".join([*first["lines"], *second["lines"]]) == "HELLO THERE, MY OLD FRIEND."
    assert "from" not in first and "from" not in second
    assert first["tail"] == [700, 900] and "tail" not in second
    assert "script but not on the page" not in editor.page.locator(".ed-notes").inner_text()


def test_one_word_isnt_split(open_editor: Open) -> None:
    editor = open_editor([SOUND])
    editor.click(0)
    assert editor.page.get_by_role("button", name="Split").is_disabled()
    editor.keys.press("x")
    assert editor.edit is None


def test_copy_cut_and_paste(open_editor: Open) -> None:
    editor = open_editor([CAPTION, SOUND])
    editor.click(0)
    editor.keys.press("Control+c")
    editor.keys.press("Control+v")
    editor.keys.press("Control+v")
    assert [item["at"] for item in items_of(editor)] == [[300, 1800], [1400, 1500], [340, 1840], [380, 1880]]
    editor.keys.press("Control+x")
    assert len(items_of(editor)) == 3
    editor.keys.press("Control+v")
    assert items_of(editor)[-1]["at"] == [380, 1880]


def test_pasting_only_the_style(open_editor: Open) -> None:
    editor = open_editor([STYLED, CAPTION, SPEECH])
    editor.click(0)
    editor.page.get_by_role("button", name="Copy", exact=True).click()
    editor.click(1)
    editor.page.get_by_role("button", name="Paste style").click()
    _, target, speech = items_of(editor)
    assert (target["size"], target["style"], target["bubble"][0]) == (40, "parchment", 760)
    assert (target["at"], target["lines"]) == (CAPTION["at"], CAPTION["lines"])
    editor.click(2)
    editor.keys.press("Control+Shift+v")
    assert "size" not in items_of(editor)[2] and "bubble" not in items_of(editor)[2]


# --- Edits in the whole viewer ---

VIEWER_KEY: Final = "unsong-review:example/comic:7"


def answer(**response: Any) -> Callable[[Any], None]:
    return lambda route: route.fulfill(**response)


@pytest.fixture
def viewer(browser: Any, site: str, tmp_path_factory: pytest.TempPathFactory) -> Iterator[Any]:
    """The viewer on a page whose lettering has saved edits."""
    from PIL import Image

    template = (REPO / "review/app/index.html").read_text(encoding="utf-8")
    for name, value in {"title": "Changes", "app": "app/", "data": "review.json"}.items():
        template = template.replace("{{" + name + "}}", value)
    layout = json.dumps({"art": "art.png", "items": [CAPTION]})
    picture = {name: {"blob": digit * 40, "path": f"{name}.png", "image": f"{name}.png", "width": 700, "height": 1050} for name, digit in (("old", "1"), ("new", "2"), ("art", "3"))}
    page = {
        "id": "ch001/page-001", "issue": "ch001", "label": "Issue 1, page 1", "title": "Issue 1", "status": "changed", "before": picture["old"], "after": picture["new"],
        "layout": {"path": "layouts/a.json", "before": True, "after": True}, "details": "details.json", "reader": None,
    }  # fmt: skip
    data = {
        "format": "unsong-review-data/1", "repository": "example/comic", "pull": {"number": 7, "title": "Pages", "url": "https://github.com/example/comic/pull/7"},
        "base": {"commit": "a" * 40, "label": "main"}, "head": {"commit": "b" * 40, "label": "pages"}, "imageBase": "./", "site": None, "local": None, "pages": [page],
    }  # fmt: skip
    details = {"layoutBefore": layout, "layoutAfter": layout, "artBefore": None, "artAfter": picture["art"], "script": None}
    context = browser.new_context(viewport={"width": 1440, "height": 900})
    context.set_default_timeout(8000)
    context.route("https://api.github.com/**", lambda route: route.fulfill(json=[]))
    texts = {"changes.html": (template, "text/html"), "review.json": (json.dumps(data), "application/json"), "details.json": (json.dumps(details), "application/json")}
    for name, (text, kind) in texts.items():
        context.route(f"{site}{name}", answer(body=text, content_type=kind))
    folder = tmp_path_factory.mktemp("pictures")
    for name, colour in {"old": "#804040", "new": "#408040", "art": "#404080"}.items():
        Image.new("RGB", (700, 1050), colour).save(folder / f"{name}.png")
        context.route(f"{site}{name}.png", answer(path=folder / f"{name}.png"))
    entry = {
        "verdict": None, "blobs": {"before": "1" * 40, "after": "2" * 40}, "comments": [],
        "layout": {"path": "layouts/a.json", "base": "c" * 40, "names": {"0": "caption"}, "changes": [{"index": 0, "fields": {"at": [500, 2000]}}]},
    }  # fmt: skip
    review = {
        "format": "unsong-review/1", "id": "11111111-1111-4111-8111-111111111111", "created": "2026-12-30T10:00:00Z", "updated": "2026-12-30T10:00:00Z",
        "repository": "example/comic", "pull": 7, "base": "a" * 40, "head": "b" * 40, "summary": "", "pages": {page["id"]: entry},
    }  # fmt: skip
    tab = context.new_page()
    complaints: list[str] = []
    tab.on("pageerror", lambda error: complaints.append(str(error)))
    tab.on("console", lambda message: complaints.append(message.text) if message.type in ("error", "warning") else None)
    tab.goto(f"{site}changes.html")
    tab.saved_review = review
    yield tab
    context.close()
    assert not complaints


def store_review(tab: Any, review: Json) -> None:
    tab.evaluate("([key, text]) => localStorage.setItem(key, text)", [VIEWER_KEY, json.dumps(review)])


def test_edits_show_while_commenting_after_a_reload(viewer: Any) -> None:
    store_review(viewer, viewer.saved_review)
    viewer.reload()
    viewer.get_by_text("Showing your 1 lettering edit").wait_for()
    after = viewer.locator(".pane").nth(1)
    assert viewer.locator(".page-row .row-edits").is_visible()
    drawn, art = after.locator("svg.drawing .ed-items [data-op]").first, after.locator('img[src$="art.png"]')
    assert drawn.is_visible() and art.count() == 1

    # They don't get in the way of drawing.
    box = after.bounding_box()
    viewer.keyboard.press("b")
    viewer.mouse.move(box["x"] + box["width"] * 0.3, box["y"] + box["height"] * 0.6)
    viewer.mouse.down()
    viewer.mouse.move(box["x"] + box["width"] * 0.5, box["y"] + box["height"] * 0.7, steps=4)
    viewer.mouse.up()
    viewer.locator(".card").first.wait_for()

    viewer.get_by_role("button", name="Hide edits").click()
    after.locator('img[src$="new.png"]').wait_for()
    assert not drawn.is_visible()
    viewer.get_by_role("button", name="Show edits").click()
    art.wait_for()

    viewer.get_by_role("button", name="Edit lettering").first.click()
    viewer.locator(".ed-hit").first.wait_for(state="attached")
    assert not viewer.locator(".edits-note").is_visible()
    viewer.get_by_role("button", name="Comment", exact=True).first.click()
    viewer.get_by_text("Showing your 1 lettering edit").wait_for()


@pytest.mark.parametrize("editing", [False, True])
def test_edits_can_be_discarded(viewer: Any, editing: bool) -> None:
    def kept() -> Any:
        viewer.wait_for_timeout(800)
        text = viewer.evaluate("key => localStorage.getItem(key)", VIEWER_KEY)
        return json.loads(text)["pages"] if text else {}

    store_review(viewer, viewer.saved_review)
    viewer.reload()
    viewer.get_by_text("made on an older version").wait_for()
    if editing:
        viewer.get_by_role("button", name="Edit lettering").first.click()
        viewer.locator(".ed-hit").first.wait_for(state="attached")
    viewer.get_by_role("button", name="Discard edits").click()
    assert kept() == {}
    assert not viewer.locator(".edits-note").is_visible()
    viewer.locator(".toast").get_by_role("button", name="Undo").click()
    assert kept()["ch001/page-001"]["layout"]["changes"] == viewer.saved_review["pages"]["ch001/page-001"]["layout"]["changes"]


def test_undo_and_redo_on_a_phone(viewer: Any) -> None:
    viewer.set_viewport_size({"width": 390, "height": 844})
    viewer.reload()
    viewer.get_by_label("More").click()
    viewer.locator("#more-menu").get_by_role("button", name="Edit lettering").click()
    viewer.locator(".ed-item").first.click()
    viewer.get_by_role("button", name="Duplicate").click()
    undo, redo = (viewer.locator(".tools").get_by_role("button", name=name, exact=True) for name in ("Undo", "Redo"))
    items = viewer.locator(".ed-hit")
    several = items.count()
    assert "Undo" in undo.inner_text() and not viewer.locator(".tool-group").is_visible()
    undo.click()
    assert items.count() < several
    redo.click()
    assert items.count() == several
    viewer.get_by_role("button", name="Done", exact=True).click()
    assert viewer.locator(".tool-group .button").first.is_visible()


def test_edits_from_another_tab_survive_a_comment(viewer: Any) -> None:
    viewer.locator(".pane:visible .picture img").first.wait_for(state="attached")
    other = viewer.context.new_page()
    other.goto(viewer.url)
    viewer.keyboard.press("m")
    viewer.keyboard.type("Lovely")
    store_review(other, viewer.saved_review)
    viewer.wait_for_timeout(1200)
    kept = json.loads(viewer.evaluate("key => localStorage.getItem(key)", VIEWER_KEY))["pages"]["ch001/page-001"]
    assert [comment["text"] for comment in kept["comments"]] == ["Lovely"]
    assert kept["layout"] == viewer.saved_review["pages"]["ch001/page-001"]["layout"]
