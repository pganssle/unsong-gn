from __future__ import annotations

from collections.abc import Callable, Mapping
import io
import json
import pathlib
import shutil
import subprocess

from PIL import Image
import pytest

import publish_release
import review_app
import review_data

ROOT = pathlib.Path(__file__).resolve().parents[1]
LAYOUT = f"{review_data.LAYOUTS}/ch001-p001.json"


def git(root: pathlib.Path, *args: str) -> str:
    return subprocess.run(("git", *args), cwd=root, check=True, capture_output=True, text=True).stdout.strip()


def commit(root: pathlib.Path) -> str:
    git(root, "add", "-A")
    git(root, "commit", "-qm", "change", "--allow-empty")
    return git(root, "rev-parse", "HEAD")


def write(root: pathlib.Path, path: str, text: str) -> None:
    (root / path).parent.mkdir(parents=True, exist_ok=True)
    (root / path).write_text(text, encoding="utf-8")


def draw(root: pathlib.Path, color: str, page: int = 1, chapter: str = "ch001", kind: str = "finished-pages") -> None:
    path = root / f"chapters/{chapter}/{kind}/page-{page:03d}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (20, 30), color).save(path)


def write_layout(root: pathlib.Path, page: int = 1, script_page: int = 1, **fields: object) -> None:
    layout = {
        "art": f"chapters/ch001/clean-art/page-{page:03d}.png", "script": ["ch001", script_page], "items": [], **fields
    }
    write(root, f"{review_data.LAYOUTS}/ch001-p{page:03d}.json", json.dumps(layout))


def write_script(root: pathlib.Path, *words: str) -> None:
    pages = [{"page": number, "panels": [{"panel": 1, "captions": [text]}]} for number, text in enumerate(words, 1)]
    write(root, "chapters/ch001/storyboard.json", json.dumps({"pages": pages}))


@pytest.fixture
def repo(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> pathlib.Path:
    """A comic with three pages. The first has a layout, which takes its words from page 2 of the script."""
    for role in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{role}_NAME", "Test")
        monkeypatch.setenv(f"GIT_{role}_EMAIL", "test@example.com")
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-qb", "main")
    write(root, "comic-plan.json", json.dumps({"book": "Book I", "chapters": [{"id": "ch001", "title": "<One>"}]}))
    for page, color in enumerate(("red", "green", "yellow"), start=1):
        draw(root, color, page)
    draw(root, "white", kind="clean-art")
    write_layout(root, script_page=2)
    write_script(root, "Title page", "Hello")
    commit(root)
    return root


Compare = Callable[..., Mapping[str, object]]


@pytest.fixture
def compare(repo: pathlib.Path, tmp_path: pathlib.Path) -> Compare:
    """Return a function that writes a comparison with HEAD and returns the viewer's data."""

    def inner(head: str = review_data.WORKTREE, base: str = "main", *options: str) -> Mapping[str, object]:
        arguments = (base, head, *options, "--repository", str(repo), "--output-dir", str(tmp_path / "out"))
        assert review_data.main(arguments) == 0
        return json.loads((tmp_path / "out/review.json").read_text(encoding="utf-8"))

    return inner


def statuses(review: Mapping[str, object]) -> Mapping[str, str]:
    return {page["id"]: page["status"] for page in review["pages"]}


def redraw(root: pathlib.Path) -> None:
    draw(root, "blue")


def insert(root: pathlib.Path) -> None:
    for page, color in ((2, "pink"), (3, "green"), (4, "yellow")):
        draw(root, color, page)


def take_out(root: pathlib.Path) -> None:
    draw(root, "yellow", 2)
    (root / "chapters/ch001/finished-pages/page-003.png").unlink()


def swap(root: pathlib.Path) -> None:
    draw(root, "yellow", 2)
    draw(root, "green", 3)


def remove_last(root: pathlib.Path) -> None:
    (root / "chapters/ch001/finished-pages/page-003.png").unlink()


def new_issue(root: pathlib.Path) -> None:
    draw(root, "gray", chapter="b2-ch01")
    draw(root, "gray", chapter="ch002")


@pytest.mark.parametrize("committed", [True, False])
@pytest.mark.parametrize(
    ("change", "expected"),
    [
        (lambda root: None, {}),
        (redraw, {"ch001/page-001": "changed"}),
        (insert, {"ch001/page-002": "added", "ch001/page-003": "moved", "ch001/page-004": "moved"}),
        (take_out, {"ch001/page-002": "moved", "ch001/page-002-removed": "removed"}),
        (swap, {"ch001/page-002": "moved", "ch001/page-003": "moved"}),
        (remove_last, {"ch001/page-003": "removed"}),
        (new_issue, {"ch002/page-001": "added", "b2-ch01/page-001": "added"}),
        (lambda root: write_layout(root, keep_clear=[[1, 2, 3, 4]]), {"ch001/page-001": "lettering"}),
        (lambda root: draw(root, "black", kind="clean-art"), {"ch001/page-001": "lettering"}),
        (lambda root: write(root, "chapters/ch001/finished-pages/notes.txt", "Hi"), {}),
    ],
    ids=["nothing", "redraw", "insert", "take out", "swap", "remove", "new issue", "layout", "art", "other file"],
)
def test_finds_every_kind_of_change(
    repo: pathlib.Path,
    compare: Compare,
    tmp_path: pathlib.Path,
    change: Callable[[pathlib.Path], None],
    expected: Mapping[str, str],
    committed: bool,
) -> None:
    git(repo, "checkout", "-qb", "work")
    change(repo)
    if committed:
        commit(repo)
    before = git(repo, "status", "--porcelain")
    review = compare("work" if committed else review_data.WORKTREE)
    assert statuses(review) == expected
    assert list(statuses(review)) == list(expected), "the pages should be in reading order"
    assert git(repo, "status", "--porcelain") == before
    for page in review["pages"]:
        for picture in filter(None, (page["before"], page["after"])):
            with Image.open(tmp_path / "out" / picture["image"]) as image:
                assert image.size == (picture["width"], picture["height"]) == (20, 30)
            assert picture["path"].startswith("chapters/")
        listed = page["after"] or page["before"]
        assert (tmp_path / "out" / listed["thumb"]).is_file()


def test_describes_pages(repo: pathlib.Path, compare: Compare) -> None:
    insert(repo)
    review = compare()
    added, moved, _ = review["pages"]
    assert review["format"] == "unsong-review-data/1"
    assert review["head"] == {"commit": "", "label": "Working folder"}
    assert review["base"] == {"commit": git(repo, "rev-parse", "main"), "label": "main"}
    assert added["label"] == "Issue 1, page 2" and added["title"] == "Issue 1: <One>"
    assert added["before"] is None and added["details"] is None
    assert moved["movedFrom"] == "Issue 1, page 2"
    assert moved["before"]["blob"] == moved["after"]["blob"]
    assert moved["before"]["path"] != moved["after"]["path"]


def test_details_have_the_lettering_of_both_sides(
    repo: pathlib.Path, compare: Compare, tmp_path: pathlib.Path
) -> None:
    old_layout = (repo / LAYOUT).read_text()
    draw(repo, "blue")
    draw(repo, "black", kind="clean-art")
    write_layout(repo, script_page=1, keep_clear=[[1, 2, 3, 4]])
    write_script(repo, "New title", "New words")
    (page,) = compare()["pages"]
    assert page["layout"] == {"path": LAYOUT, "before": True, "after": True}
    details = json.loads((tmp_path / "out" / page["details"]).read_text())
    assert details["layoutBefore"] == old_layout
    assert details["layoutAfter"] == (repo / LAYOUT).read_text()
    # Each layout names the page of the script it uses, in its own commit.
    assert details["scriptBefore"][0]["captions"] == ["Hello"]
    assert details["script"][0]["captions"] == ["New title"]
    assert details["artBefore"]["blob"] != details["artAfter"]["blob"]
    for art in (details["artBefore"], details["artAfter"]):
        assert (tmp_path / "out" / art["image"]).is_file()


@pytest.mark.parametrize("layout", ["not JSON", "[]", '{"art": "/etc/passwd", "script": ["../..", 1]}', '{"art": 3}'])
def test_a_broken_layout_does_not_hide_the_page(
    repo: pathlib.Path, compare: Compare, tmp_path: pathlib.Path, layout: str
) -> None:
    write(repo, LAYOUT, layout)
    (page,) = compare()["pages"]
    details = json.loads((tmp_path / "out" / page["details"]).read_text())
    assert details["layoutAfter"] == layout
    assert details["script"] is None
    assert details["artAfter"]["path"] == "chapters/ch001/clean-art/page-001.png"


def test_compares_from_where_the_branches_split(repo: pathlib.Path, compare: Compare) -> None:
    git(repo, "checkout", "-qb", "work")
    redraw(repo)
    commit(repo)
    git(repo, "checkout", "-q", "main")
    draw(repo, "gray", 2)
    commit(repo)
    assert statuses(compare("work")) == {"ch001/page-001": "changed"}
    assert statuses(compare("work", "main", "--direct")) == {"ch001/page-001": "changed", "ch001/page-002": "changed"}


@pytest.mark.parametrize("name", ["nowhere", "--output=file", "", "main:comic-plan.json", "a\nb"])
def test_refuses_what_is_not_a_commit(
    repo: pathlib.Path, tmp_path: pathlib.Path, name: str, capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(publish_release.ReleaseError):
        review_data.resolve(repo, name)
    assert list(tmp_path.iterdir()) == [repo]


def test_unrelated_history(repo: pathlib.Path) -> None:
    git(repo, "checkout", "-q", "--orphan", "other")
    redraw(repo)
    commit(repo)
    with pytest.raises(publish_release.ReleaseError, match="No common ancestor"):
        review_data.merge_base(repo, "main", "other")


def test_a_link_in_the_working_folder_is_not_followed(repo: pathlib.Path, compare: Compare) -> None:
    page = repo / "chapters/ch001/finished-pages/page-001.png"
    page.unlink()
    outside = repo.parent / "outside.png"
    Image.new("RGB", (9, 9)).save(outside)
    page.symlink_to(outside)
    assert statuses(compare()) == {"ch001/page-001": "removed"}


# --- Putting the app together ---


@pytest.fixture
def sources(repo: pathlib.Path) -> pathlib.Path:
    """Add a small stand-in for the review tool to the repository."""
    write(repo, "review/app/index.html", "<title>{{title}}</title><link href='{{app}}x.css'><body data-review='{{data}}'>")
    write(repo, "review/app/js/main.js", "// The page")
    write(repo, "review/engine/Cargo.toml", '[package]\nname = "the-engine"\n')
    write(repo, "review/engine/src/lib.rs", "one")
    write(repo, f"{review_app.FONTS}Custom.ttf", "font")
    for path in review_app.FRAMES.values():
        (repo / path).parent.mkdir(parents=True, exist_ok=True)
        Image.new("RGB", (8, 8), (0, 255, 0)).save(repo / path)
    return repo


@pytest.fixture
def cargo(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> pathlib.Path:
    """Put a stand-in ``cargo`` first in the path. It copies the source to the module, and logs each call."""
    log = tmp_path / "cargo.log"
    log.touch()
    script = tmp_path / "bin/cargo"
    script.parent.mkdir()
    script.write_text(
        f'#!/bin/sh\necho "$@" >> "{log}"\n'
        'grep -q broken src/lib.rs && { echo "error[E1]: <no>" >&2; exit 1; }\n'
        f'out="$CARGO_TARGET_DIR/{review_app.TARGET}/release"\n'
        'mkdir -p "$out" && cp src/lib.rs "$out/the_engine.wasm"\n'
    )
    script.chmod(0o755)
    # Leave out everything else, such as wasm-opt, which wouldn't understand the stand-in.
    for name in ("git", "sh", "grep", "mkdir", "cp"):
        found = shutil.which(name)
        assert found is not None
        (script.parent / name).symlink_to(found)
    monkeypatch.setenv("PATH", str(script.parent))
    return log


def build(root: pathlib.Path, commit_id: str = "", *, retry: bool = False) -> review_app.App:
    out = root.parent
    return review_app.build(review_app.Sources.at(root, commit_id), out / "cache", out / "apps", retry=retry)


def test_app_has_everything_and_is_built_once(sources: pathlib.Path, cargo: pathlib.Path) -> None:
    app = build(sources)
    folder = sources.parent / "apps" / app.key
    names = {path.relative_to(folder).as_posix() for path in folder.rglob("*") if path.is_file()}
    assert names == {"js/main.js", "engine.wasm", "fonts/Custom.ttf", "frames/cream.webp", "frames/blue.webp"}
    assert (folder / "engine.wasm").read_text() == "one"
    assert app.engine_error == ""
    # The same files have the same key in a commit.
    assert build(sources, commit(sources)) == app
    assert cargo.read_text().count("build") == 1
    assert f"--release --lib --target {review_app.TARGET}" in cargo.read_text()


@pytest.mark.parametrize(
    ("path", "new_app", "compiles"),
    [
        ("review/app/js/main.js", True, 1),
        ("review/app/index.html", True, 1),
        ("review/engine/src/lib.rs", True, 2),
        ("review/engine/tests/test.rs", False, 1),
        ("review/DESIGN.md", False, 1),
    ],
)
def test_only_builds_what_changed(
    sources: pathlib.Path, cargo: pathlib.Path, path: str, new_app: bool, compiles: int
) -> None:
    before = build(sources)
    write(sources, path, "two")
    assert (build(sources).key != before.key) is new_app
    assert cargo.read_text().count("build") == compiles


def test_app_works_without_an_engine(sources: pathlib.Path, cargo: pathlib.Path) -> None:
    write(sources, "review/engine/src/lib.rs", "broken")
    app = build(sources)
    assert app.engine_error == "Failed to compile the review engine: error[E1]: <no>"
    folder = sources.parent / "apps" / app.key
    assert (folder / "js/main.js").is_file() and not (folder / "engine.wasm").exists()
    assert build(sources) == app
    assert cargo.read_text().count("build") == 1, "a broken engine shouldn't be compiled for every preview"
    build(sources, retry=True)
    assert cargo.read_text().count("build") == 2


def test_app_works_without_cargo(sources: pathlib.Path, cargo: pathlib.Path) -> None:
    (cargo.parent / "bin/cargo").unlink()
    app = build(sources)
    assert "Cargo isn't installed" in app.engine_error
    assert (sources.parent / "apps" / app.key / "js/main.js").is_file()


def test_page_is_escaped(sources: pathlib.Path) -> None:
    page = review_app.render_page(review_app.Sources.at(sources, ""), "<b>{{app}}</b>", "app/", "data.json?a=1&b='")
    assert "<title>&lt;b&gt;{{app}}&lt;/b&gt;</title><link href='app/x.css'>" in page
    assert "data-review='data.json?a=1&amp;b=&#x27;'" in page


@pytest.mark.parametrize("source", review_app.FRAMES.values())
def test_frames_are_as_transparent_as_in_the_finished_pages(source: str, monkeypatch: pytest.MonkeyPatch) -> None:
    numpy = pytest.importorskip("numpy")
    pytest.importorskip("fontTools")
    if not (ROOT / source).is_file():
        pytest.skip("this checkout doesn't have the frames")
    monkeypatch.syspath_prepend(str(ROOT / "visual-bible/typography/lettering"))
    import letter_page

    expected = letter_page.framed("cream" if "cream" in source else "blue")
    with Image.open(io.BytesIO(review_app.transparent_frame((ROOT / source).read_bytes()))) as image:
        frame = image.convert("RGBA")
    assert frame.size == expected.size
    difference = numpy.abs(numpy.asarray(frame, int) - numpy.asarray(expected, int))
    assert difference[..., 3].max() <= 1, "the transparency should be kept exactly"
    assert difference[..., :3][numpy.asarray(expected)[..., 3] > 200].mean() < 3
