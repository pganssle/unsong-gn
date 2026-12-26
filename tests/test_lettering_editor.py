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

import pytest

for package in ("PIL", "numpy", "fontTools"):
    pytest.importorskip(package)

LETTERING = pathlib.Path(__file__).resolve().parents[1] / "visual-bible/typography/lettering"
sys.path.insert(0, str(LETTERING))

import editor  # noqa: E402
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
    speech = tuple(v for item in tailed if item.voice == "speech" for v in variations(item))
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
        {"item": 0, "field": "voice", "value": "sfx"},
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
    _, answer = client.ask("POST", "/preview/page", {"version": client.version(), "changes": [{"item": 0, "field": "tail", "value": [1900, 2900]}]})
    assert answer["picture"].startswith("data:image/png;base64,")
    assert any(m["kind"] == "error" and "its tail is" in m["text"] for m in answer["messages"])
