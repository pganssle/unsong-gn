from __future__ import annotations

from collections.abc import Iterator, Mapping
import dataclasses
import http.client
import json
import os
import pathlib
import subprocess
import threading
from typing import Any

from PIL import Image
import pytest

import review_data
import review_server

LAYOUT = f"{review_data.LAYOUTS}/ch001-p001.json"
PAGE = "chapters/ch001/finished-pages/page-001.png"
LETTER_PAGE = "visual-bible/typography/lettering/letter_page.py"
# Stands in for the real one, which needs real art. It draws the page in the colour that the layout names.
FAKE_LETTER_PAGE = """
import json, pathlib, sys
from PIL import Image
layout = json.loads(pathlib.Path(sys.argv[1]).read_text())
print("Note: a note")
if layout["items"] == ["bad"]:
    raise SystemExit("Not saved:\\n- the words don't fit")
Image.new("RGB", (20, 30), layout["items"][0]).save(sys.argv[2])
"""


def git(root: pathlib.Path, *args: str) -> str:
    return subprocess.run(("git", *args), cwd=root, check=True, capture_output=True, text=True).stdout.strip()


def commit(root: pathlib.Path) -> str:
    git(root, "add", "-A")
    git(root, "commit", "-qm", "<change>")
    return git(root, "rev-parse", "HEAD")


def write(root: pathlib.Path, path: str, text: str) -> None:
    (root / path).parent.mkdir(parents=True, exist_ok=True)
    (root / path).write_text(text, encoding="utf-8")


def draw(root: pathlib.Path, color: str, path: str = PAGE) -> None:
    (root / path).parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (20, 30), color).save(root / path)


def layout_text(*items: str, **fields: object) -> str:
    return json.dumps({"art": "chapters/ch001/clean-art/page-001.png", "items": items, **fields})


@pytest.fixture
def repo(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> pathlib.Path:
    """A comic where ``main`` has a red page, ``work`` a blue one, and the working folder a green one."""
    for role in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{role}_NAME", "Test")
        monkeypatch.setenv(f"GIT_{role}_EMAIL", "test@example.com")
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-qb", "main")
    write(root, ".gitignore", "output/\narchive/\n")
    write(root, "review/app/index.html", "<title>{{title}}</title><link href='{{app}}x.css'><body data-review='{{data}}'>")
    write(root, "review/app/js/main.js", "one")
    write(root, LETTER_PAGE, FAKE_LETTER_PAGE)
    write(root, LAYOUT, layout_text("red"))
    draw(root, "red")
    draw(root, "white", "chapters/ch001/clean-art/page-001.png")
    commit(root)
    git(root, "checkout", "-qb", "work")
    draw(root, "blue")
    commit(root)
    draw(root, "green")
    return root


@dataclasses.dataclass(frozen=True)
class Answer:
    status: int
    body: bytes
    headers: Mapping[str, str]

    @property
    def json(self) -> Any:
        return json.loads(self.body)


@dataclasses.dataclass(frozen=True)
class Client:
    server: review_server.Server

    def request(
        self, method: str, path: str, body: str | None = None, headers: Mapping[str, str] | None = None
    ) -> Answer:
        connection = http.client.HTTPConnection(review_server.HOST, self.server.server_port, timeout=20)
        try:
            connection.request(method, path, body and body.encode(), dict(headers or {}))
            response = connection.getresponse()
            return Answer(response.status, response.read(), {k.lower(): v for k, v in response.getheaders()})
        finally:
            connection.close()

    def get(self, path: str, **headers: str) -> Answer:
        return self.request("GET", path, headers={name.replace("_", "-"): value for name, value in headers.items()})

    def save(self, headers: Mapping[str, str] | None = None, **fields: object) -> Answer:
        own = {
            "Origin": f"http://{review_server.HOST}:{self.server.server_port}", "Content-Type": "application/json"
        }
        return self.request("POST", "/save", json.dumps(fields), own | dict(headers or {}))

    def app(self) -> str:
        """The address of the folder that the page loads its scripts from."""
        return "/" + self.get("/changes.html").body.decode().split("<link href='")[1].split("x.css")[0]


@pytest.fixture
def client(repo: pathlib.Path) -> Iterator[Client]:
    reviewer = review_server.Reviewer(repo, repo / "output/review-cache")
    server = review_server.Server(0, reviewer, review_server.Choice(base="main"))
    thread = threading.Thread(target=server.serve_forever, args=(0.01,))
    thread.start()
    try:
        yield Client(server)
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
        reviewer.background.shutdown()
        reviewer.compiler.shutdown()


def test_shows_the_working_folder_first(repo: pathlib.Path, client: Client) -> None:
    page = client.get("/changes.html").body.decode()
    assert "data-review='review.json?base=main&amp;head=WORKTREE'" in page
    app = client.app()
    script = client.get(f"{app}js/main.js")
    assert script.body == b"one" and script.headers["content-type"] == "text/javascript"
    engine = client.get(f"{app}engine.wasm")
    assert engine.status == 503 and "source code is missing" in engine.json["error"]

    review = client.get("/review.json?base=main&head=WORKTREE").json
    assert review["local"] == {"refs": "refs?base=main&head=WORKTREE", "save": "save", "fonts": "fonts"}
    assert "source code is missing" in review["engineError"]
    (changed,) = review["pages"]
    assert client.get(f"/{changed['after']['thumb']}").headers["content-type"] == "image/webp"
    for side, color in (("before", (255, 0, 0)), ("after", (0, 128, 0))):
        image = client.get(f"/{changed[side]['image']}")
        assert image.headers["content-type"] == "image/webp"
        full = client.get(f"/full/{changed[side]['blob']}.png")
        (repo / "output/full.png").write_bytes(full.body)
        with Image.open(repo / "output/full.png") as picture:
            assert picture.getpixel((1, 1)) == color
            assert picture.size == (changed[side]["width"], changed[side]["height"])
    details = client.get(f"/{changed['details']}").json
    assert details["layoutAfter"] == layout_text("red")


def test_can_switch_to_other_commits(repo: pathlib.Path, client: Client) -> None:
    def after(query: str) -> tuple[str, str | None]:
        review = client.get(f"/review.json?{query}").json
        return review["pages"][0]["after"]["blob"], review["local"]["save"]

    working, saving = after("base=main&head=WORKTREE")
    committed, not_saving = after("base=main&head=work")
    assert working != committed == git(repo, "rev-parse", f"work:{PAGE}")
    assert (saving, not_saving) == ("save", None)
    assert client.get("/review.json?base=work&head=work").json["pages"] == []

    # Links in a comparison still lead to the same commits when the branch moves.
    details = client.get("/review.json?base=main&head=work").json["pages"][0]["details"]
    write(repo, LAYOUT, layout_text("green"))
    commit(repo)
    assert client.get(f"/{details}").json["layoutAfter"] == layout_text("red")


def test_direct_comparison(repo: pathlib.Path, client: Client) -> None:
    git(repo, "checkout", "-qf", "main")
    draw(repo, "gray", "chapters/ch002/finished-pages/page-001.png")
    commit(repo)
    assert len(client.get("/review.json?base=main&head=work").json["pages"]) == 1
    assert len(client.get("/review.json?base=main&head=work&direct=1").json["pages"]) == 2


@pytest.fixture
def github(tmp_path: pathlib.Path, repo: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> pathlib.Path:
    """Put a stand-in ``gh`` in the path that knows pull request 7, from ``work`` to ``main``."""
    pull = {
        "number": 7,
        "title": "<Title>",
        "headRefName": "work",
        "headRefOid": git(repo, "rev-parse", "work"),
        "baseRefName": "main",
        "baseRefOid": git(repo, "rev-parse", "main"),
    }
    write(tmp_path, "answers/view", json.dumps(pull))
    write(tmp_path, "answers/list", json.dumps([pull]))
    script = tmp_path / "bin/gh"
    script.parent.mkdir()
    script.write_text(f'#!/bin/sh\n[ "$3" = 8 ] && {{ echo "no such pull" >&2; exit 1; }}\ncat "{tmp_path}/answers/$2"\n')
    script.chmod(0o755)
    monkeypatch.setenv("PATH", f"{script.parent}{os.pathsep}{os.environ['PATH']}")
    return script


def test_pull_request(client: Client, github: pathlib.Path) -> None:
    review = client.get("/review.json?pull=7").json
    assert review["pull"]["number"] == 7 and review["pull"]["title"] == "<Title>"
    assert (review["base"]["label"], review["head"]["label"]) == ("main", "work")
    assert len(review["pages"]) == 1
    missing = client.get("/review.json?pull=8")
    assert missing.status == 422 and "no such pull" in missing.json["error"]
    assert client.get("/review.json?pull=x").status == 400


@pytest.mark.parametrize("has_github", [True, False])
def test_refs(client: Client, github: pathlib.Path, has_github: bool) -> None:
    if not has_github:
        github.write_text("#!/bin/sh\nexit 1\n")
    refs = client.get("/refs?base=main&head=work").json
    assert refs["current"] == {"base": "main", "head": "work", "direct": False, "pull": None}
    groups = {group["label"]: group["options"] for group in refs["groups"]}
    assert {option["ref"] for option in groups["Branches"]} == {"main", "work"}
    assert groups["This computer"][0]["ref"] == "WORKTREE"
    assert "<change>" in groups["Recent commits"][0]["label"]
    assert ("Pull requests" in groups) is has_github
    if has_github:
        assert groups["Pull requests"][0]["pull"] == 7


def test_rebuilds_the_page_when_its_source_changes(repo: pathlib.Path, client: Client) -> None:
    before = client.app()
    assert client.app() == before
    write(repo, "review/app/js/main.js", "two")
    assert client.get(f"{client.app()}js/main.js").body == b"two"


@pytest.mark.parametrize(
    ("path", "status"),
    [
        ("/nothing", 404),
        ("/review/ch009-page-001.json", 404),
        (f"/full/{'0' * 40}.png", 404),
        (f"/read/images/{'0' * 20}.webp", 404),
        ("/full/../../comic-plan.json", 404),
        ("/fonts/speech", 503),  # The stand-in for letter_page.py has no fonts at all.
        ("/review.json?base=--output=x&head=work", 422),
        ("/review.json?base=main&head=nowhere", 422),
    ],
)
def test_bad_addresses(client: Client, path: str, status: int) -> None:
    answer = client.get(path)
    assert answer.status == status
    assert answer.json["error"]


@pytest.mark.parametrize(
    "escape", ["../../../../review/app/index.html", "%2e%2e/%2e%2e/%2e%2e/%2e%2e/.gitignore", "/etc/passwd"]
)
def test_the_app_folder_cannot_be_left(client: Client, escape: str) -> None:
    assert client.get(f"{client.app()}{escape}").status == 404


def test_offers_installed_fonts_by_name(
    client: Client, tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "fonts").mkdir()
    (tmp_path / "fonts/Serif.otf").write_bytes(b"a font")
    tool = tmp_path / "fonts/fc-list"
    tool.write_text(f"#!/bin/sh\nprintf 'Serif-Italic\\t{tmp_path}/fonts/Serif.otf\\nMany\\t{tmp_path}/fonts/Many.ttc\\n'\n")
    tool.chmod(0o755)
    monkeypatch.setenv("PATH", str(tool.parent), prepend=os.pathsep)
    fonts = client.get("/fonts/installed?name=Serif-Italic&name=Many&name=Missing").json["fonts"]
    assert fonts == [{"name": "Serif-Italic", "url": "fonts/installed/Serif-Italic"}]
    assert client.get("/fonts/installed/Serif-Italic").body == b"a font"
    assert client.get("/fonts/installed/Many").status == 404


def test_only_pictures_are_served_by_blob(repo: pathlib.Path, client: Client) -> None:
    assert client.get(f"/full/{git(repo, 'rev-parse', 'HEAD:.gitignore')}.png").status == 404


def test_other_sites_are_refused(client: Client) -> None:
    assert client.get("/review.json", Host="evil.example").status == 403
    assert client.get("/review.json", Sec_Fetch_Site="cross-site", Sec_Fetch_Mode="no-cors").status == 403
    assert client.get("/", Sec_Fetch_Site="cross-site", Sec_Fetch_Mode="navigate").status == 302


# --- Saving ---


def blob(root: pathlib.Path, path: str = LAYOUT) -> str:
    return git(root, "hash-object", path)


def test_saves_a_layout(repo: pathlib.Path, client: Client) -> None:
    text = layout_text("blue") + "\n"
    answer = client.save(path=LAYOUT, base=blob(repo), text=text)
    assert answer.status == 200
    assert answer.json == {"blob": blob(repo), "rendered": False, "messages": []}
    assert (repo / LAYOUT).read_text() == text
    assert not (repo / "chapters/ch001/archive").exists()
    again = client.save(path=LAYOUT, base=answer.json["blob"], text=layout_text("red"))
    assert again.status == 200


def test_drawing_archives_the_old_page(repo: pathlib.Path, client: Client) -> None:
    before = (repo / PAGE).read_bytes()
    answer = client.save(path=LAYOUT, base=blob(repo), text=layout_text("blue"), render=True).json
    assert answer["rendered"] is True and answer["messages"] == ["a note"]
    with Image.open(repo / PAGE) as page:
        assert page.getpixel((1, 1)) == (0, 0, 255)
    (archived,) = (repo / "chapters/ch001/archive").iterdir()
    assert archived.read_bytes() == before
    # Drawing the same page again has nothing to archive.
    client.save(path=LAYOUT, base=blob(repo), text=layout_text("blue"), render=True)
    assert len(list((repo / "chapters/ch001/archive").iterdir())) == 1
    # Two in the same second don't replace each other in the archive.
    for color in ("red", "blue", "red"):
        assert client.save(path=LAYOUT, base=blob(repo), text=layout_text(color), render=True).json["rendered"]
    assert len(list((repo / "chapters/ch001/archive").iterdir())) == 4


def test_a_refused_page_is_left_alone(repo: pathlib.Path, client: Client) -> None:
    before = (repo / PAGE).read_bytes()
    answer = client.save(path=LAYOUT, base=blob(repo), text=layout_text("bad"), render=True).json
    assert answer["rendered"] is False
    assert "the words don't fit" in answer["messages"]
    assert (repo / PAGE).read_bytes() == before
    assert (repo / LAYOUT).read_text() == layout_text("bad"), "the edit itself should be kept"
    assert [path.name for path in (repo / PAGE).parent.iterdir()] == ["page-001.png"]


def test_saving_over_another_change_is_refused(repo: pathlib.Path, client: Client) -> None:
    base = blob(repo)
    write(repo, LAYOUT, layout_text("gray"))
    answer = client.save(path=LAYOUT, base=base, text=layout_text("blue"))
    assert answer.status == 409
    assert (repo / LAYOUT).read_text() == layout_text("gray")


@pytest.mark.parametrize(
    ("fields", "status"),
    [
        ({"path": "comic-plan.json"}, 403),
        ({"path": f"{review_data.LAYOUTS}/ch009-p001.json"}, 403),
        ({"path": f"{review_data.LAYOUTS}/../layouts/ch001-p001.json"}, 403),
        ({"path": f"/{LAYOUT}"}, 403),
        ({"text": "{"}, 422),
        ({"text": "[]"}, 422),
        ({"text": json.dumps({"art": "/etc/passwd", "items": ["blue"]})}, 422),
        ({"text": layout_text("blue", script=["ch002", 1])}, 422),
        ({"text": None}, 400),
    ],
)
def test_bad_changes_are_refused(
    repo: pathlib.Path, client: Client, fields: Mapping[str, object], status: int
) -> None:
    before = (repo / LAYOUT).read_text()
    good = {"path": LAYOUT, "base": blob(repo), "text": layout_text("blue")}
    answer = client.save(**{**good, **fields})
    assert answer.status == status and answer.json["error"]
    assert (repo / LAYOUT).read_text() == before


@pytest.mark.parametrize(
    ("headers", "status"),
    [
        ({"Origin": "https://evil.example"}, 403),
        ({"Origin": "null"}, 403),
        ({"Sec-Fetch-Site": "same-site"}, 403),
        ({"Host": "evil.example"}, 403),
        ({"Content-Type": "text/plain"}, 415),
        ({"Content-Length": "99999999"}, 413),
    ],
)
def test_changes_only_come_from_the_page(
    repo: pathlib.Path, client: Client, headers: Mapping[str, str], status: int
) -> None:
    before = (repo / LAYOUT).read_text()
    answer = client.save(headers, path=LAYOUT, base=blob(repo), text=layout_text("blue"))
    assert answer.status == status
    assert (repo / LAYOUT).read_text() == before


def test_a_linked_layout_is_not_written_through(repo: pathlib.Path, client: Client) -> None:
    outside = repo.parent / "outside.json"
    outside.write_text(layout_text("red"))
    (repo / LAYOUT).unlink()
    (repo / LAYOUT).symlink_to(outside)
    answer = client.save(path=LAYOUT, base=blob(repo), text=layout_text("blue"))
    assert answer.status == 403
    assert outside.read_text() == layout_text("red")


@pytest.mark.parametrize("arguments", [("nowhere",), ("main", "nowhere"), ("--pull", "8")])
def test_command_line_says_what_is_wrong(
    repo: pathlib.Path, github: pathlib.Path, arguments: tuple[str, ...], capsys: pytest.CaptureFixture[str]
) -> None:
    assert review_server.main((*arguments, "--repository", str(repo))) == 1
    assert capsys.readouterr().err.startswith("error: ")
