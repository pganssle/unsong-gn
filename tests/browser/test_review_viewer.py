"""The review tool's viewer in a real browser, with small made-up pages."""

from __future__ import annotations

from collections.abc import Iterator, Mapping, Sequence
import functools
import http.server
import io
import json
import pathlib
import re
import shutil
import threading
from typing import Any, Final

from PIL import Image, ImageDraw
import pytest

sync_api = pytest.importorskip("playwright.sync_api")

APP: Final = pathlib.Path(__file__).resolve().parents[2] / "review/app"
CHROMIUM: Final = shutil.which("chromium") or shutil.which("google-chrome")
REPOSITORY: Final = "someone/comic"
KEY: Final = f"unsong-review:{REPOSITORY}:7"

pytestmark = pytest.mark.skipif(CHROMIUM is None, reason="needs Chromium")


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript", ".webp": "image/webp"}

    def log_message(self, *args: object) -> None:
        pass


def draw_page(root: pathlib.Path, name: str, spots: Sequence[tuple[int, int, int, int]] = ()) -> dict[str, Any]:
    image = Image.new("RGB", (700, 1050), "#f4ecd8")
    draw = ImageDraw.Draw(image)
    draw.rectangle((40, 40, 660, 500), fill="#4a6a8a")
    for spot in spots:
        draw.rectangle(spot, fill="#a02020")
    # The viewer only looks for a larger picture if this one has the usual width of a preview.
    image.resize((1400, 2100)).save(root / f"{name}.webp", quality=90)
    return {"blob": (name.encode().hex() + "0" * 40)[:40], "path": f"chapters/{name}.png", "image": f"{name}.webp", "width": 1400, "height": 2100}


def make_page(number: int, status: str, before: Mapping[str, Any] | None, after: Mapping[str, Any] | None) -> dict[str, Any]:
    return {
        "id": f"ch001/page-{number:03d}", "issue": "ch001", "label": f"Issue 1, page {number}", "title": "Issue 1: Beginnings",
        "status": status, "before": before, "after": after, "layout": None, "details": None, "reader": None,
    }  # fmt: skip


@pytest.fixture(scope="module")
def data() -> dict[str, Any]:
    return {
        "format": "unsong-review-data/1", "repository": REPOSITORY,
        "pull": {"number": 7, "title": "New <b>pages</b>", "url": f"https://github.com/{REPOSITORY}/pull/7"},
        "base": {"commit": "a" * 40, "label": "main"}, "head": {"commit": "b" * 40, "label": "pages"},
        "imageBase": "./", "site": None, "local": None, "pages": [],
    }  # fmt: skip


@pytest.fixture(scope="module")
def site(tmp_path_factory: pytest.TempPathFactory, data: dict[str, Any]) -> Iterator[str]:
    root = tmp_path_factory.mktemp("site")
    shutil.copytree(APP, root / "app")
    changed = [(100, 700, 200, 760), (450, 900, 560, 980)]
    data["pages"] = [
        make_page(1, "changed", draw_page(root, "a1"), draw_page(root, "b1", changed)),
        make_page(2, "added", None, draw_page(root, "b2")),
        make_page(3, "removed", draw_page(root, "a3"), None),
        make_page(4, "changed", draw_page(root, "a4"), draw_page(root, "b4", changed[:1])),
    ]
    (root / "review.json").write_text(json.dumps(data))
    page = (APP / "index.html").read_text()
    for name, value in {"title": "Changes", "app": "app/", "data": "review.json"}.items():
        page = page.replace("{{" + name + "}}", value)
    (root / "changes.html").write_text(page)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(QuietHandler, directory=root))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}/changes.html"
    server.shutdown()
    server.server_close()


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    with sync_api.sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=CHROMIUM)
        yield browser
        browser.close()


def make_review(data: Mapping[str, Any]) -> dict[str, Any]:
    page = data["pages"][0]
    comment = {
        "id": "22222222-2222-4222-8222-222222222222", "side": "after", "text": "<img src=x onerror=alert(1)> too red",
        "created": "2026-12-30T10:00:00Z", "marks": [{"type": "box", "box": [300, 2000, 700, 2300], "colour": "yellow"}],
    }  # fmt: skip
    return {
        "format": "unsong-review/1", "id": "11111111-1111-4111-8111-111111111111",
        "created": "2026-12-30T10:00:00Z", "updated": "2026-12-30T10:00:00Z", "repository": REPOSITORY, "pull": 7,
        "base": "a" * 40, "head": "b" * 40, "summary": "Nearly there.",
        "pages": {page["id"]: {
            "verdict": "changes", "blobs": {side: page[side]["blob"] for side in ("before", "after")}, "comments": [comment], "layout": None,
        }},
    }  # fmt: skip


@pytest.fixture
def context(browser: Any, data: Mapping[str, Any], site: str) -> Iterator[Any]:
    context = browser.new_context(viewport={"width": 1440, "height": 900}, permissions=["clipboard-read", "clipboard-write"])
    context.set_default_timeout(8000)
    buffer = io.BytesIO()
    Image.new("RGB", (2048, 3072), "#406080").save(buffer, "PNG")
    full = buffer.getvalue()
    posted = {
        "id": 77, "body": f"A review\n\n```json unsong-review\n{json.dumps(make_review(data))}\n```\n",
        "created_at": "2026-12-30T10:00:00Z", "updated_at": "2026-12-30T10:00:00Z",
        "html_url": f"https://github.com/{REPOSITORY}/pull/7#issuecomment-77", "user": {"login": "reader-two"},
    }  # fmt: skip
    context.route("https://api.github.com/**", lambda route: route.fulfill(json=posted if route.request.url.endswith("/77") else [posted]))
    context.route("https://raw.githubusercontent.com/**", lambda route: route.fulfill(body=full, content_type="image/png"))
    yield context
    context.close()


@pytest.fixture
def page(context: Any, site: str) -> Iterator[Any]:
    page = context.new_page()
    problems: list[str] = []
    page.on("pageerror", lambda error: problems.append(str(error)))
    page.on("console", lambda message: problems.append(message.text) if message.type in ("error", "warning") else None)
    page.goto(site)
    ready(page)
    yield page
    assert problems == []


def ready(page: Any) -> None:
    """Wait until every visible page has its picture. The page's CSP rules out wait_for_function()."""
    page.locator(".pane:visible .picture img").first.wait_for(state="attached")
    page.locator(".pane:visible .picture.loading").first.wait_for(state="detached")


def saved(page: Any) -> Any:
    page.locator(".saved").get_by_text("Saved", exact=True).wait_for()
    return json.loads(page.evaluate("key => localStorage.getItem(key)", KEY))


def drag(page: Any, start: tuple[float, float], end: tuple[float, float], pane: int = 1) -> None:
    """Drag between two places in a pane, given as shares of its size."""
    box = page.locator(".pane").nth(pane).bounding_box()
    points = [(box["x"] + x * box["width"], box["y"] + y * box["height"]) for x, y in (start, end)]
    page.mouse.move(*points[0])
    page.mouse.down()
    page.mouse.move(*points[1], steps=4)
    page.mouse.up()


def comments(review: Mapping[str, Any], number: int = 1) -> Sequence[Mapping[str, Any]]:
    return review["pages"][f"ch001/page-{number:03d}"]["comments"]


def test_shows_untrusted_text_as_text(page: Any) -> None:
    assert page.locator(".title").inner_text().endswith("New <b>pages</b>")


def test_one_page_for_added_and_removed(page: Any) -> None:
    panes = page.locator(".pane:visible")
    assert panes.count() == 2
    page.keyboard.press("j")
    assert panes.count() == 1
    assert page.locator(".strip").get_by_text("New page").is_visible()
    page.keyboard.press("j")
    assert panes.count() == 1
    assert page.locator(".strip").get_by_text("Removed page").is_visible()
    page.keyboard.press("k")
    page.keyboard.press("k")
    assert panes.count() == 2
    assert page.url.endswith("#ch001/page-001")


@pytest.mark.parametrize("key, mode", [("3", "swipe"), ("4", "overlay"), ("5", "difference")])
def test_modes_with_one_pane(page: Any, key: str, mode: str) -> None:
    page.keyboard.press(key)
    assert page.locator(".panes").get_attribute("data-mode") == mode
    assert page.locator(".pane:visible").count() == 1
    assert page.locator(".divider").is_visible() == (mode == "swipe")
    if mode == "difference":
        page.locator("canvas.difference").nth(1).wait_for()


def test_flip_stays_after_a_press_and_not_after_holding(page: Any) -> None:
    page.get_by_label("Single page").click()
    before = page.get_by_role("button", name="Before", exact=True)
    assert before.get_attribute("aria-pressed") == "false"
    page.keyboard.press("1")
    assert before.get_attribute("aria-pressed") == "true"
    page.keyboard.down("1")
    assert before.get_attribute("aria-pressed") == "false"
    page.wait_for_timeout(400)
    page.keyboard.up("1")
    assert before.get_attribute("aria-pressed") == "true"


def test_finds_the_changes(page: Any) -> None:
    page.get_by_text("2 changes").wait_for()
    page.keyboard.press("n")
    page.locator(".region-tools").get_by_text("1 of 2").wait_for()
    x, y, width, height = page.locator(".layer-regions rect.current").last.evaluate("e => ['x', 'y', 'width', 'height'].map(n => Number(e.getAttribute(n)))")
    # The first spot, in pixels of a page 2048 px wide.
    assert x <= 100 * 2048 / 700 and y <= 700 * 2048 / 700
    assert x + width >= 200 * 2048 / 700 and y + height >= 760 * 2048 / 700
    assert width < 600 and height < 500


def test_both_panes_zoom_together_and_load_the_full_size(page: Any) -> None:
    box = page.locator(".pane").nth(1).bounding_box()
    at = (box["x"] + 150, box["y"] + 350)
    page.mouse.move(*at)
    under = "([x, y]) => { const b = document.querySelectorAll('.world')[1].getBoundingClientRect(); return [(x - b.x) / b.width, (y - b.y) / b.height]; }"
    before = page.evaluate(under, at)
    for _ in range(8):
        page.mouse.wheel(0, -120)
    page.locator(".picture .full").nth(1).wait_for(state="attached")
    x, y = page.evaluate(under, at)
    assert x == pytest.approx(before[0], abs=0.002)
    # The empty space above the page closes on the way.
    assert y == pytest.approx(before[1], abs=0.03)
    first, second = page.locator(".world").evaluate_all("all => all.map(e => e.style.transform)")
    assert first == second
    page.keyboard.press("j")
    page.wait_for_timeout(50)
    assert page.locator(".picture .full").count() == 0


def test_comment_with_a_mark(page: Any) -> None:
    page.keyboard.press("b")
    drag(page, (0.3, 0.4), (0.6, 0.5))
    page.keyboard.type("jk: too dark")
    page.keyboard.press("Escape")
    (comment,) = comments(saved(page))
    assert comment["text"] == "jk: too dark" and comment["side"] == "after"
    (mark,) = comment["marks"]
    assert mark["type"] == "box" and mark["colour"] == "red"
    # Moving, making it bigger, undo and redo.
    page.keyboard.press("ArrowRight")
    page.keyboard.press("Alt+ArrowDown")
    page.wait_for_timeout(700)
    x0, y0, x1, y1 = mark["box"]
    assert comments(saved(page))[0]["marks"][0]["box"] == [x0 + 4, y0, x1 + 4, y1 + 4]
    page.keyboard.press("Control+z")
    page.wait_for_timeout(700)
    assert comments(saved(page))[0]["marks"][0]["box"] == [x0, y0, x1, y1]
    page.keyboard.press("Control+Shift+z")
    page.keyboard.press("Delete")
    page.wait_for_timeout(700)
    assert comments(saved(page))[0]["marks"] == []


@pytest.mark.parametrize("key, kind", [("c", "pin"), ("o", "ellipse"), ("a", "arrow"), ("l", "line"), ("d", "pen")])
def test_kinds_of_marks_on_the_old_version(page: Any, key: str, kind: str) -> None:
    page.keyboard.press(key)
    drag(page, (0.3, 0.4), (0.6, 0.5), pane=0)
    page.wait_for_timeout(100)
    (comment,) = comments(saved(page))
    assert comment["side"] == "before"
    assert [mark["type"] for mark in comment["marks"]] == [kind]


def test_text_on_the_page(page: Any) -> None:
    page.keyboard.press("t")
    drag(page, (0.4, 0.4), (0.4, 0.4))
    page.locator(".page-text").fill("crop here")
    page.keyboard.press("Enter")
    assert comments(saved(page))[0]["marks"][0]["text"] == "crop here"
    assert page.locator(".mark .words").inner_html() != ""


@pytest.fixture
def with_panels(page: Any, data: Mapping[str, Any]) -> Any:
    """The first page, with a layout that has two panels."""
    layout = json.dumps({"panels": [[100, 100, 900, 1500], [950, 100, 1950, 1500]]})
    details = {"layoutBefore": None, "layoutAfter": layout, "artBefore": None, "artAfter": None, "script": None}
    changed = {**data, "pages": [{**data["pages"][0], "details": "details.json"}, *data["pages"][1:]]}
    page.route("**/review.json", lambda route: route.fulfill(json=changed))
    page.route("**/details.json", lambda route: route.fulfill(json=details))
    page.reload()
    ready(page)
    return page


def write(page: Any, text: str, at: tuple[float, float]) -> Mapping[str, Any]:
    page.keyboard.press("t")
    drag(page, at, at)
    page.locator(".page-text").fill(text)
    page.wait_for_timeout(150)
    page.keyboard.press("Enter")
    return comments(saved(page))[-1]["marks"][0]


LONG: Final = "They should be standing at the desk here, and the lamp has to be on the other side of the room. " * 3


@pytest.mark.parametrize(("x", "text"), [(0.2, LONG), (0.42, "the wrong hand"), (0.42, LONG)], ids=["long", "near the edge", "long and near the edge"])
def test_text_fits_into_its_panel(with_panels: Any, x: float, text: str) -> None:
    mark = write(with_panels, text, (x, 0.35))
    (left, top), (width, height) = mark["at"], mark["size"]
    panel = (100, 100, 900, 1500) if left < 925 else (950, 100, 1950, 1500)
    assert panel[0] <= left < left + width <= panel[2]
    assert panel[1] <= top < top + height <= panel[3]
    plate, words = (with_panels.locator(f".mark.text .{name}").bounding_box() for name in ("plate", "words"))
    assert plate["x"] <= words["x"]
    assert words["x"] + words["width"] <= plate["x"] + plate["width"] + 1
    assert words["y"] + words["height"] <= plate["y"] + plate["height"] + 2


def test_resized_text_reflows_and_scales(page: Any) -> None:
    mark = write(page, "one two three four five six", (0.3, 0.3))
    lines = page.locator(".mark .words tspan")
    size = lambda: float(page.locator(".mark .words").evaluate("text => parseFloat(text.style.fontSize)"))  # noqa: E731
    first = size()
    assert lines.count() == 1
    drag_handle(page, "3", (-100, 0))
    assert comments(saved(page))[0]["marks"][0]["size"][0] < mark["size"][0]
    assert size() < first
    drag_handle(page, "5", (0, 150))
    page.wait_for_timeout(100)
    assert lines.count() > 1
    assert size() > first / 2
    wide = comments(saved(page))[0]["marks"][0]["size"][0]
    page.keyboard.press("Enter")
    page.locator(".page-text").fill("one two three four five six seven eight nine ten")
    page.keyboard.press("Enter")
    assert comments(saved(page))[0]["marks"][0]["size"][0] == wide


def test_older_text_without_a_box_can_be_resized(page: Any) -> None:
    write(page, "crop here", (0.4, 0.4))
    review = saved(page)
    del comments(review)[0]["marks"][0]["size"]
    page.evaluate("([key, value]) => localStorage.setItem(key, value)", [KEY, json.dumps(review)])
    page.reload()
    ready(page)
    page.wait_for_timeout(300)
    box = page.locator(".mark.text .plate").bounding_box()
    page.keyboard.press("v")
    page.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
    drag_handle(page, "4", (80, 40))
    assert min(comments(saved(page))[0]["marks"][0]["size"]) > 30


def verdicts(page: Any) -> Mapping[int, str]:
    return {int(name[-3:]): entry["verdict"] for name, entry in saved(page)["pages"].items()}


def test_approves_an_issue_but_not_pages_that_need_changes(page: Any) -> None:
    group = page.locator(".group-head .link")
    assert group.inner_text() == "Approve all 4"
    page.keyboard.press("Shift+X")
    assert group.inner_text() == "Approve remaining 3"
    group.click()
    assert verdicts(page) == {1: "changes", 2: "approved", 3: "approved", 4: "approved"}
    assert not group.is_visible()
    page.locator(".toast").get_by_role("button", name="Undo").click()
    page.wait_for_timeout(500)
    assert verdicts(page) == {1: "changes"}


def test_approves_selected_pages(page: Any) -> None:
    rows = page.locator(".page-row")
    page.locator(".page-list-tools").get_by_role("button", name="Select").click()
    approve = page.locator(".bulk").get_by_role("button", name="Approve")
    assert approve.is_disabled()
    rows.nth(1).click()
    rows.nth(3).click()
    assert rows.nth(0).get_attribute("aria-current") == "page"
    assert page.locator(".bulk").get_by_text("2 selected").is_visible()
    approve.click()
    assert verdicts(page) == {2: "approved", 4: "approved"}
    assert not page.locator(".bulk").is_visible()


def test_selects_with_modifier_keys(page: Any) -> None:
    rows = page.locator(".page-row")
    rows.nth(1).click(modifiers=["Control"])
    rows.nth(3).click(modifiers=["Shift"])
    assert page.locator('.page-row[aria-pressed="true"]').count() == 3
    page.keyboard.press("Escape")
    assert page.locator('.page-row[aria-pressed="true"]').count() == 0
    rows.nth(2).click(modifiers=["Shift"])
    page.locator(".group-head .link").click()
    page.keyboard.press("g")
    assert verdicts(page) == dict.fromkeys(range(1, 5), "approved")


def drag_handle(page: Any, name: str, by: tuple[float, float]) -> None:
    box = page.locator(f'[data-handle="{name}"] .reach').first.bounding_box()
    x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    page.mouse.move(x, y)
    page.mouse.down()
    page.mouse.move(x + by[0], y + by[1], steps=4)
    page.mouse.up()


@pytest.mark.parametrize("again", [False, True], ids=["straight away", "after clicking inside it"])
def test_resizes_a_circle(page: Any, again: bool) -> None:
    page.get_by_role("button", name="Ellipse").click()
    drag(page, (0.3, 0.3), (0.6, 0.5))
    assert page.locator('.tools [aria-pressed="true"]').get_attribute("aria-label") == "Select"
    x0, y0, x1, y1 = comments(saved(page))[0]["marks"][0]["box"]
    if again:
        page.keyboard.press("Escape")
        page.keyboard.press("Escape")
        page.locator("[data-handle]").first.wait_for(state="detached")
        drag(page, (0.45, 0.4), (0.45, 0.4))
    page.locator("[data-handle]").first.wait_for()
    assert page.locator("[data-handle]").count() == 8
    drag_handle(page, "4", (40, 40))
    page.wait_for_timeout(700)
    (comment,) = comments(saved(page))
    after = comment["marks"][0]["box"]
    assert after[:2] == [x0, y0] and after[2] > x1 + 50 and after[3] > y1 + 50


def test_undo_and_redo_buttons(page: Any) -> None:
    undo, redo = (page.locator(".history").get_by_role("button", name=name) for name in ("Undo", "Redo"))
    assert undo.is_disabled() and redo.is_disabled()
    page.keyboard.press("o")
    drag(page, (0.3, 0.3), (0.6, 0.5))
    undo.click()
    assert page.locator(".card").count() == 0
    redo.click()
    assert page.locator(".card").count() == 1
    page.get_by_role("button", name="Delete comment").click()
    page.locator(".toast").get_by_role("button", name="Undo").click()
    assert page.locator(".card").count() == 1


def test_two_clicks_make_a_box(page: Any) -> None:
    page.keyboard.press("b")
    drag(page, (0.3, 0.4), (0.3, 0.4))
    assert page.locator(".card").count() == 0
    drag(page, (0.6, 0.6), (0.6, 0.6))
    x0, y0, x1, y1 = comments(saved(page))[0]["marks"][0]["box"]
    assert x1 - x0 > 300 and y1 - y0 > 300


def test_swipe_marks_the_side_under_the_pointer(page: Any) -> None:
    page.keyboard.press("3")
    page.keyboard.press("c")
    drag(page, (0.4, 0.5), (0.4, 0.5))
    page.keyboard.press("Escape")
    page.keyboard.press("c")
    drag(page, (0.6, 0.5), (0.6, 0.5))
    assert [comment["side"] for comment in comments(saved(page))] == ["before", "after"]


def test_marks_without_a_pointer(page: Any) -> None:
    page.locator(".pane").nth(1).focus()
    page.keyboard.press("a")
    page.keyboard.press("Enter")
    page.wait_for_timeout(100)
    page.keyboard.type("here")
    page.keyboard.press("Control+Enter")
    (comment,) = comments(saved(page))
    assert comment["text"] == "here" and comment["marks"][0]["type"] == "arrow"


def test_verdicts_go_on_to_the_next_page(page: Any) -> None:
    page.keyboard.press("g")
    assert page.url.endswith("page-002")
    page.keyboard.press("x")
    assert page.url.endswith("page-003")
    assert "2 of 4 reviewed" in page.locator(".progress").inner_text()
    review = saved(page)
    assert [review["pages"][f"ch001/page-00{number}"]["verdict"] for number in (1, 2)] == ["approved", "changes"]
    page.get_by_label("Filter pages").select_option("unreviewed")
    assert page.locator(".page-row:visible").count() == 2


def test_survives_a_reload_and_can_be_discarded(page: Any) -> None:
    page.keyboard.press("m")
    page.keyboard.type("Lovely page")
    page.reload()  # sooner than the usual delay before saving
    ready(page)
    assert page.locator(".card textarea").input_value() == "Lovely page"
    page.get_by_label("More").click()
    page.get_by_role("button", name="Discard review…").click()
    page.get_by_role("button", name="Discard", exact=True).click()
    sync_api.expect(page.locator(".card")).to_have_count(0)
    assert page.evaluate("key => localStorage.getItem(key)", KEY) is None
    page.reload()
    ready(page)
    page.get_by_label("More").click()
    page.get_by_role("button", name="Restore discarded review").click()
    assert page.locator(".card textarea").input_value() == "Lovely page"


def test_two_tabs_keep_each_others_comments(context: Any, page: Any, site: str) -> None:
    other = context.new_page()
    other.goto(site)
    ready(other)
    page.keyboard.press("m")
    page.keyboard.type("from the first")
    other.keyboard.press("m")
    other.keyboard.type("from the second")
    page.wait_for_timeout(900)
    other.wait_for_timeout(900)
    texts = {comment["text"] for comment in comments(saved(other))}
    assert texts == {"from the first", "from the second"}


def test_says_when_the_store_is_full(context: Any, site: str) -> None:
    page = context.new_page()
    page.add_init_script(
        "const set = Storage.prototype.setItem; Storage.prototype.setItem = function (key, value) {"
        " if (key.startsWith('unsong-review:someone')) throw new DOMException('full', 'QuotaExceededError'); return set.call(this, key, value); };"
    )
    page.goto(site)
    ready(page)
    page.keyboard.press("m")
    page.keyboard.type("lost?")
    page.locator(".saved").get_by_text("Not saved").wait_for()
    with page.expect_download() as download:
        page.locator(".saved").get_by_role("button").click()
    assert "lost?" in pathlib.Path(download.value.path()).read_text()


def test_warns_about_pictures_that_changed_since(context: Any, page: Any, site: str, data: Mapping[str, Any]) -> None:
    review = make_review(data)
    review["pages"]["ch001/page-001"]["blobs"]["after"] = "c" * 40
    page.evaluate("([key, text]) => localStorage.setItem(key, text)", [KEY, json.dumps(review)])
    # A page that is open saves its own review when it closes, so this needs a new one.
    other = context.new_page()
    other.goto(site)
    ready(other)
    assert other.get_by_text("This page has changed since you reviewed it").is_visible()
    assert other.locator(".card").get_by_text("This page has changed since this comment was written").is_visible()
    assert "0 of 4 reviewed" in other.locator(".progress").inner_text()
    other.keyboard.press("Shift+G")
    # The verdict is about the new picture, but the comment is still about the old one.
    assert "1 of 4 reviewed" in other.locator(".progress").inner_text()
    assert other.locator(".card").get_by_text("This page has changed since this comment was written").is_visible()
    assert comments(saved(other))[0]["blob"] == "c" * 40


OLD: Final = "d" * 40
"""A version that was reviewed before the branch was pushed again."""


@pytest.fixture
def reviewed_before(context: Any, site: str, data: Mapping[str, Any]) -> dict[str, Any]:
    """A posted review of an older version. Since then page 1 was redrawn and page 2 added; page 4 is the same."""
    first, fourth = data["pages"][0], data["pages"][3]
    review = make_review(data) | {"head": OLD}
    entry = review["pages"][first["id"]]
    entry["blobs"] = entry["blobs"] | {"after": "e" * 40}
    review["pages"][fourth["id"]] = entry | {"blobs": {side: fourth[side]["blob"] for side in ("before", "after")}, "comments": [entry["comments"][0] | {"id": "c4", "text": "Ignored?"}]}
    posted = {
        "id": 79, "body": f"```json unsong-review\n{json.dumps(review)}\n```", "created_at": "2026-12-30T10:00:00Z", "updated_at": "2026-12-30T10:00:00Z",
        "html_url": "https://github.com/", "user": {"login": "reader-two"},
    }  # fmt: skip
    # The same review was posted again after the next push. That only replaces it, so both versions were reviewed.
    again = posted | {"id": 80, "body": posted["body"].replace(OLD, "b" * 40), "created_at": "2026-12-31T10:00:00Z", "updated_at": "2026-12-31T10:00:00Z"}
    files = {first["after"]["path"]: "e" * 40, fourth["after"]["path"]: fourth["after"]["blob"]}
    tree = [{"path": path, "type": "blob", "sha": blob} for path, blob in files.items()]
    commits = [{"sha": sha, "commit": {"message": f"{title}\n\nMore"}} for sha, title in ((OLD, "First try"), ("b" * 40, "Second try"))]

    def respond(route: Any) -> None:
        url = route.request.url
        route.fulfill(json={"tree": [each | {"path": each["path"].removeprefix("chapters/")} for each in tree], "truncated": False} if "/git/trees/" in url else commits if "/commits" in url else [posted, again])

    context.route("https://api.github.com/**", respond)
    return review


def test_compares_with_the_version_that_was_reviewed(context: Any, site: str, reviewed_before: Mapping[str, Any]) -> None:
    page = context.new_page()
    page.goto(f"{site}#ch001/page-004")
    ready(page)
    page.get_by_role("button", name="Compare…").click()
    page.get_by_role("link", name="reader-two").click()
    page.wait_for_url(lambda url: f"?from={OLD}" in url)
    ready(page)
    # Page 3 is the same in both versions. So is page 4, but it has a comment.
    rows = page.locator(".page-row")
    assert rows.count() == 3
    assert page.locator(".page-note").first.inner_text() == "Not changed since that version"
    assert "Ignored?" in page.locator(".guest-comments").inner_text()

    rows.first.click()
    assert "ddddddd, reviewed" in page.locator(".strip").inner_text()
    page.locator(".pane").first.locator(f'.picture img[src*="{OLD}"]').first.wait_for()
    # The review was about what is now the old version, so its marks are there.
    page.locator(".pane").nth(0).locator(".mark.guest .ink").wait_for()
    assert page.locator(".pane").nth(1).locator(".mark.guest").count() == 0
    assert "older version" not in page.locator(".guest-comments .card").inner_text()

    # A review that is written here belongs to the whole pull request.
    page.keyboard.press("Shift+G")
    assert saved(page)["base"] == "a" * 40
    page.keyboard.press("s")
    page.get_by_role("button", name="Copy for GitHub").click()
    text = page.evaluate("navigator.clipboard.readText()")
    assert "Approved: Page 1" in text and "?from" not in text
    page.get_by_label("Close").click()

    page.get_by_role("button", name="Comparing versions…").click()
    page.get_by_role("link", name="Whole pull request").click()
    page.wait_for_url(lambda url: "from=" not in url)
    ready(page)
    assert rows.count() == 4
    # It is still approved, because the page itself is the same.
    assert "1 of 4 reviewed" in page.locator(".progress").inner_text()


def test_compares_two_chosen_commits(context: Any, site: str, reviewed_before: Mapping[str, Any]) -> None:
    page = context.new_page()
    page.goto(site)
    ready(page)
    page.get_by_role("button", name="Compare…").click()
    page.get_by_role("dialog").get_by_label("After").select_option(OLD)
    page.get_by_role("button", name="Compare", exact=True).click()
    page.wait_for_url(lambda url: f"?to={OLD}" in url)
    ready(page)
    page.locator(".pane").nth(1).locator(f'.picture img[src*="{OLD}"]').first.wait_for()


@pytest.mark.parametrize("version, message", [("nonsense", "Invalid commit"), (OLD, "no longer available on GitHub")])
def test_says_when_a_version_cant_be_had(context: Any, site: str, version: str, message: str) -> None:
    context.route("https://api.github.com/**", lambda route: route.fulfill(status=404, json={}) if "/git/trees/" in route.request.url else route.fulfill(json=[]))
    page = context.new_page()
    page.goto(f"{site}?from={version}")
    page.locator("#loading").get_by_text(message).wait_for()
    page.get_by_role("link", name="Whole pull request").click()
    ready(page)


@pytest.mark.parametrize("address", ["#?comment=77", "#ch001/page-001?review=11111111-1111-4111-8111-111111111111"])
def test_loads_someones_review_from_a_link(context: Any, site: str, address: str) -> None:
    page = context.new_page()
    page.goto(site + address)
    guest = page.locator(".guest-comments")
    guest.wait_for()
    assert "reader-two" in guest.inner_text() and "<img src=x onerror=alert(1)> too red" in guest.inner_text()
    assert page.locator(".mark.guest .ink").count() == 1
    assert page.evaluate("key => localStorage.getItem(key)", KEY) is None
    guest.get_by_label("Copy to my review").click()
    (comment,) = comments(saved(page))
    assert comment["marks"][0]["box"] == [300, 2000, 700, 2300]
    assert comment["id"] != "22222222-2222-4222-8222-222222222222"


def test_finds_a_review_posted_after_the_last_answer(context: Any, site: str, data: Mapping[str, Any]) -> None:
    review = make_review(data)
    first, fourth = data["pages"][0]["id"], data["pages"][3]["id"]
    entry = review["pages"][first]
    review["pages"] = {first: entry | {"comments": []}, fourth: entry}
    posted: list[dict[str, Any]] = []
    context.route("https://api.github.com/**", lambda route: route.fulfill(json=posted))
    page = context.new_page()
    page.goto(site)
    ready(page)
    page.get_by_label("Reviews", exact=True).click()
    page.get_by_text("No reviews posted yet.").wait_for()
    posted.append({
        "id": 78, "body": f"```json unsong-review\n{json.dumps(review)}\n```", "created_at": "2026-12-30T10:00:00Z", "updated_at": "2026-12-30T10:00:00Z",
        "html_url": "https://github.com/", "user": {"login": "reader-two"},
    })  # fmt: skip
    other = context.new_page()
    other.goto(f"{site}#?review={review['id']}")
    other.locator(".guest-comments").wait_for()
    # Page 1 only has a verdict, so the link opens the page with the comment.
    assert "page-004" in other.url


def test_lists_reviews_and_reads_pasted_ones(page: Any, data: Mapping[str, Any]) -> None:
    page.get_by_label("Reviews", exact=True).click()
    row = page.locator(".review-row")
    row.wait_for()
    assert "reader-two" in row.inner_text()
    row.get_by_role("checkbox").check()
    page.locator(".mark.guest").first.wait_for(state="attached")
    pasted = make_review(data) | {"id": "33333333-3333-4333-8333-333333333333", "author": "Third"}
    page.get_by_label("Review to load").fill(json.dumps(pasted))
    page.get_by_role("button", name="Load", exact=True).click()
    row.nth(1).wait_for()
    assert "Third" in row.nth(1).inner_text()
    page.get_by_label("Review to load").fill("nothing here")
    page.get_by_role("button", name="Load", exact=True).click()
    page.get_by_text("No review found in that text.").wait_for()


def test_copies_for_github_and_as_a_link(context: Any, page: Any) -> None:
    page.keyboard.press("m")
    page.keyboard.type("Good, but slow")
    page.keyboard.press("Escape")
    page.keyboard.press("s")
    page.get_by_role("button", name="Copy for GitHub").click()
    page.get_by_role("button", name="Copied").wait_for()
    text = page.evaluate("navigator.clipboard.readText()")
    assert "- Page 1: Good, but slow" in text and "```json unsong-review" in text
    page.get_by_role("button", name="Copy link").click()
    page.get_by_role("button", name="Link copied").wait_for()
    link = page.evaluate("navigator.clipboard.readText()")
    other = context.new_page()
    other.goto(link)
    other.locator(".guest-comments").get_by_text("Good, but slow").wait_for()


def share(page: Any, text: str) -> None:
    page.keyboard.press("m")
    page.keyboard.type(text)
    page.keyboard.press("Escape")
    page.keyboard.press("s")


def test_starts_a_new_review_after_copying(page: Any) -> None:
    share(page, "From the first round")
    start = page.get_by_role("button", name="Start new review")
    copy = page.get_by_role("button", name="Copy for GitHub")
    copy.wait_for()
    sync_api.expect(start).to_be_hidden()
    copy.click()
    first = saved(page)
    start.click()
    sync_api.expect(page.locator("dialog")).to_have_count(0)
    sync_api.expect(page.locator(".card")).to_have_count(0)

    page.locator(".toast").get_by_role("button", name="Undo").click()
    assert page.locator(".card textarea").input_value() == "From the first round"
    page.keyboard.press("s")
    copy.click()
    start.click()

    share(page, "From the second round")
    copy.click()
    page.get_by_role("button", name="Copied").wait_for()
    text = page.evaluate("navigator.clipboard.readText()")
    assert "From the second round" in text and "From the first round" not in text
    assert first["id"] not in text


def test_long_reviews_need_every_part_copied_first(page: Any) -> None:
    for _ in range(6):
        page.keyboard.press("m")
        page.locator(".card textarea").last.fill("word " * 1_550)
        page.keyboard.press("Escape")
    page.keyboard.press("s")
    parts = page.get_by_role("button", name="Copy part")
    parts.first.wait_for()
    start = page.get_by_role("button", name="Start new review")
    assert parts.count() > 1
    while parts.count():
        sync_api.expect(start).to_be_hidden()
        left = parts.count()
        parts.first.click()
        sync_api.expect(parts).to_have_count(left - 1)
    sync_api.expect(start).to_be_visible()


def test_offline_github_is_explained(context: Any, site: str) -> None:
    context.route("https://api.github.com/**", lambda route: route.fulfill(status=403, json={}, headers={"x-ratelimit-reset": "1798761600"}))
    page = context.new_page()
    page.goto(site)
    ready(page)
    page.get_by_label("Reviews", exact=True).click()
    page.get_by_text(re.compile("rate limit was reached")).wait_for()


def test_shortcuts_can_be_turned_off(page: Any) -> None:
    page.keyboard.press("?")
    page.get_by_role("dialog", name="Keyboard shortcuts").wait_for()
    page.keyboard.press("Escape")
    page.get_by_label("More").click()
    page.get_by_label("Single-key shortcuts").select_option("off")
    page.keyboard.press("Escape")
    page.locator(".pane").nth(1).focus()
    page.keyboard.press("j")
    assert page.url.endswith("page-001")


def test_pinch_and_drawers_on_a_phone(browser: Any, site: str) -> None:
    context = browser.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
    context.route("https://**", lambda route: route.fulfill(json=[]))
    page = context.new_page()
    page.goto(site)
    ready(page)
    assert page.locator(".pane:visible").count() == 1
    assert not page.locator(".panel").first.is_visible()
    session = context.new_cdp_session(page)
    width = page.locator(".world").nth(1).bounding_box()["width"]
    for kind, gap in (("touchStart", 40), ("touchMove", 60), ("touchMove", 120), ("touchEnd", None)):
        points = [] if gap is None else [{"x": 195 - gap, "y": 400, "id": 1}, {"x": 195 + gap, "y": 400, "id": 2}]
        session.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": points})
    assert page.locator(".world").nth(1).bounding_box()["width"] == pytest.approx(3 * width, rel=0.05)
    page.locator(".page-bar").get_by_label("Approve").click()
    page.get_by_label("Comments", exact=True).first.click()
    assert page.locator(".panel").first.is_visible()
    assert page.evaluate("document.documentElement.scrollWidth") == 390
    context.close()


def test_approves_selected_pages_on_a_phone(browser: Any, site: str) -> None:
    context = browser.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
    context.route("https://**", lambda route: route.fulfill(json=[]))
    page = context.new_page()
    page.goto(site)
    ready(page)
    page.get_by_label("Page list").first.tap()
    page.locator(".page-list-tools button").tap()
    for index in (1, 3):
        page.locator(".page-row").nth(index).tap()
    page.locator(".bulk").get_by_role("button", name="Approve").tap()
    page.locator('.saved[data-state="saved"]').wait_for(state="attached")
    page.wait_for_timeout(800)
    review = json.loads(page.evaluate("key => localStorage.getItem(key)", KEY))
    assert [name[-3:] for name, entry in review["pages"].items() if entry["verdict"] == "approved"] == ["002", "004"]
    context.close()
