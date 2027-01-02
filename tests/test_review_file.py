"""review_file.py as a command, and how it edits layouts. test_review_format.py covers the format itself."""

from __future__ import annotations

import json
import pathlib
import re
import shutil
import subprocess
from collections.abc import Callable, Mapping, Sequence

import pytest

import review_file

REPOSITORY = pathlib.Path(__file__).resolve().parents[1]
CASES = json.loads((REPOSITORY / "review/format/layout-edit-cases.json").read_text(encoding="utf-8"))
REAL_LAYOUTS = tuple(sorted((REPOSITORY / review_file.LAYOUTS).glob("*.json")))
PATH = f"{review_file.LAYOUTS}/ch001-p001.json"
PAGE = "ch001/page-001"
TIME = "2026-01-31T12:00:00Z"
ID = "01c0f1de-5a3b-4c1d-8e2f-000000000001"
LAYOUT = """{
  "art": "a.png",
  "items": [
    {"voice": "caption", "at": [1, 2], "lines": ["One"]},
    {"voice": "speech", "at": [3, 4], "lines": ["Two"], "tail": [5, 6]}
  ]
}
"""
ITEMS = tuple(line.strip(" ,") for line in LAYOUT.splitlines()[3:5])
MOVE = {"index": 1, "fields": {"at": [30, 40]}}


# --- Editing the text of a layout ---


@pytest.mark.parametrize("case", CASES, ids=[case["name"] for case in CASES])
def test_shared_cases(case: Mapping[str, object]) -> None:
    changes = tuple(review_file.parse_change(change, "change") for change in case["changes"])
    if case.get("error"):
        with pytest.raises(review_file.ReviewError):
            review_file.apply_changes(case["text"], changes)
    else:
        assert review_file.apply_changes(case["text"], changes) == case["expected"]


@pytest.mark.parametrize("path", REAL_LAYOUTS, ids=[path.stem for path in REAL_LAYOUTS])
def test_real_layouts(path: pathlib.Path) -> None:
    text = path.read_bytes().decode("utf-8")
    items = json.loads(text)["items"]
    same = tuple(review_file.FieldChange(i, item) for i, item in enumerate(items))
    assert review_file.apply_changes(text, same) == text
    if items:
        there = review_file.apply_changes(text, (review_file.FieldChange(0, {"at": [-1, -2]}),))
        assert review_file.apply_changes(there, (review_file.FieldChange(0, {"at": items[0]["at"]}),)) == text


@pytest.mark.parametrize("text", ["", "[]", "{}", '{"items": 3}', '{"items": {}}', "nonsense", '{"items": [1]}'])
def test_files_that_are_not_layouts(text: str) -> None:
    with pytest.raises(review_file.ReviewError):
        review_file.apply_changes(text, (review_file.FieldChange(0, {"at": [1, 2]}),))


# --- The commands, in a small repository ---


@pytest.fixture(params=["sha1", "sha256"])
def root(request: pytest.FixtureRequest, tmp_path: pathlib.Path) -> pathlib.Path:
    if not shutil.which("git"):
        pytest.skip("git is not installed")
    root = tmp_path / "repository"
    file = root / PATH
    file.parent.mkdir(parents=True)
    file.write_text(LAYOUT, encoding="utf-8")
    subprocess.run(("git", "init", "-q", f"--object-format={request.param}", root), check=True)
    git(root, "add", ".")  # this alone puts the blob in the repository
    return root


def git(root: pathlib.Path, *arguments: str) -> str:
    return subprocess.run(("git", "-C", root, *arguments), check=True, capture_output=True, text=True).stdout.strip()


def edit(root: pathlib.Path, *changes: object, **others: object) -> Mapping[str, object]:
    return {"path": PATH, "base": git(root, "rev-parse", f":{PATH}"), "changes": changes or [MOVE]} | others


def review(pages: Mapping[str, object], **others: object) -> Mapping[str, object]:
    return {
        "format": "unsong-review/1", "id": ID, "author": "Robin", "created": TIME, "updated": TIME, "repository": "example/comic",
        "pull": 7, "base": "", "head": "", "summary": "", "pages": pages,
    } | others  # fmt: skip


def page(layout: object = None, *comments: object) -> Mapping[str, object]:
    return {"verdict": "changes", "blobs": {"before": None, "after": None}, "comments": comments, "layout": layout}


def no_network(path: str) -> object:
    pytest.fail(f"This asked GitHub for {path}")


@pytest.fixture
def run(root: pathlib.Path, tmp_path: pathlib.Path) -> Callable[..., int]:
    def run(command: str, value: object, *options: str, api: review_file.Fetch = no_network) -> int:
        source = str(value)
        if not isinstance(value, str):
            source = str(tmp_path / "review.json")
            pathlib.Path(source).write_text(json.dumps(value), encoding="utf-8")
        return review_file.main(("--root", str(root), command, source, *options), api)

    return run


def layout(root: pathlib.Path) -> str:
    return (root / PATH).read_text(encoding="utf-8")


def test_apply(root: pathlib.Path, run: Callable[..., int], capsys: pytest.CaptureFixture[str]) -> None:
    given = review({PAGE: page(edit(root))})
    assert run("apply", given, "--dry-run") == 0
    assert "+    {" in capsys.readouterr().out
    assert layout(root) == LAYOUT
    assert run("apply", given) == 0
    assert layout(root) == LAYOUT.replace("[3, 4]", "[30, 40]")
    assert [path.name for path in (root / PATH).parent.iterdir()] == ["ch001-p001.json"]
    capsys.readouterr()
    assert run("apply", given) == 0
    assert "already has these edits" in capsys.readouterr().out


def test_changed_layouts_need_rebase(root: pathlib.Path, run: Callable[..., int], capsys: pytest.CaptureFixture[str]) -> None:
    given = review({PAGE: page(edit(root))})
    newer = LAYOUT.replace('    {"voice": "caption"', '    {"voice": "sfx", "at": [9, 9], "lines": ["BOOM"]},\n    {"voice": "caption"')
    (root / PATH).write_text(newer, encoding="utf-8")
    assert run("apply", given) == 1
    assert "--rebase" in capsys.readouterr().err
    assert layout(root) == newer
    assert run("apply", given, "--rebase") == 0
    assert layout(root) == newer.replace("[3, 4]", "[30, 40]")


@pytest.mark.parametrize(
    "newer",
    [
        pytest.param(LAYOUT.replace("Two", "Three"), id="the item changed"),
        pytest.param(LAYOUT.replace(ITEMS[0], f"{ITEMS[1]},\n    {ITEMS[0]},\n    {ITEMS[0]}"), id="it is not clear which item it is"),
        pytest.param("not a layout", id="broken"),
    ],
)
def test_rebase_refuses(root: pathlib.Path, run: Callable[..., int], newer: str) -> None:
    given = review({PAGE: page(edit(root))})
    (root / PATH).write_text(newer, encoding="utf-8")
    assert run("apply", given, "--rebase") == 1
    assert layout(root) == newer


@pytest.mark.parametrize(
    ("change", "newer", "expected"),
    [
        pytest.param({"insert": {"voice": "x", "at": [0, 0], "lines": ["N"]}, "at": 2}, ["A", "B", "C"], "ABCN", id="at the end"),
        pytest.param({"insert": {"voice": "x", "at": [0, 0], "lines": ["N"]}, "at": 1}, ["C", "A", "B"], "CANB", id="in front of the same item"),
        pytest.param({"insert": {"voice": "x", "at": [0, 0], "lines": ["N"]}, "at": 1}, ["C", "A"], "CAN", id="after the same item"),
        pytest.param({"insert": {"voice": "x", "at": [0, 0], "lines": ["N"]}, "at": 1}, ["C"], None, id="both are gone"),
        pytest.param({"index": 0, "remove": True}, ["C", "A", "B"], "CB", id="removal"),
    ],
)
def test_rebased_changes(change: object, newer: Sequence[str], expected: str | None) -> None:
    def text(names: Sequence[str]) -> str:
        return json.dumps({"items": [{"voice": "x", "at": [0, 0], "lines": [name]} for name in names]})

    parsed = (review_file.parse_change(change, "change"),)
    if expected is None:
        with pytest.raises(review_file.ReviewError):
            review_file.rebased(text(["A", "B"]), text(newer), parsed)
    else:
        result = review_file.apply_changes(text(newer), review_file.rebased(text(["A", "B"]), text(newer), parsed))
        assert "".join(item["lines"][0] for item in json.loads(result)["items"]) == expected


def test_rebase_of_panels() -> None:
    old, new = '{"panels": [[0, 0, 1, 1]], "items": []}', '{"panels": [[0, 0, 2, 2]], "items": []}'
    change = (review_file.LayoutChange({"panels": [[0, 0, 3, 3]]}),)
    assert review_file.rebased(old, old, change) == change
    with pytest.raises(review_file.ReviewError, match="panels"):
        review_file.rebased(old, new, change)


def test_all_or_nothing_and_only(root: pathlib.Path, run: Callable[..., int]) -> None:
    lost = edit(root, path=PATH.replace("p001", "p002"))
    given = review({PAGE: page(edit(root)), "ch001/page-002": page(lost)})
    assert run("apply", given) == 1
    assert layout(root) == LAYOUT
    assert run("apply", given, "--only", "ch001/page-009") == 1
    assert run("apply", given, "--only", PAGE) == 0
    assert layout(root) != LAYOUT


@pytest.mark.parametrize("path", ["other/ch001-p001.json", "ch001-p001.json", f"{review_file.LAYOUTS}/deeper/a.json", f"{review_file.LAYOUTS}/.hidden.json", f"{review_file.LAYOUTS}/link.json", f"{review_file.LAYOUTS}/../layouts/ch001-p001.json"])
def test_only_layouts_are_changed(root: pathlib.Path, run: Callable[..., int], path: str) -> None:
    for name in ("other/ch001-p001.json", "ch001-p001.json", f"{review_file.LAYOUTS}/deeper/a.json", f"{review_file.LAYOUTS}/.hidden.json"):
        (root / name).parent.mkdir(exist_ok=True)
        (root / name).write_text(LAYOUT, encoding="utf-8")
    (root / review_file.LAYOUTS / "link.json").symlink_to(root / "ch001-p001.json")
    assert run("apply", review({PAGE: page(edit(root, path=path))})) == 1
    assert all(file.read_text(encoding="utf-8") == LAYOUT for file in root.rglob("*.json"))


def test_incomplete_reviews_are_not_applied(root: pathlib.Path, run: Callable[..., int], capsys: pytest.CaptureFixture[str]) -> None:
    given = review({PAGE: page(edit(root))}, part={"number": 1, "of": 2})
    assert run("apply", given) == 1
    assert "part 2" in capsys.readouterr().err
    assert run("show", given) == 0
    assert "WARNING" in capsys.readouterr().out
    assert layout(root) == LAYOUT


def test_show(root: pathlib.Path, run: Callable[..., int], capsys: pytest.CaptureFixture[str]) -> None:
    comment = {"id": "c1", "side": "after", "text": "Six fingers\x1b[31m\nhere", "created": TIME, "marks": [{"type": "pin", "colour": "red", "at": [100, 200]}]}
    changed = edit(root, MOVE, {"index": 0, "remove": True}, {"insert": {"voice": "sfx", "at": [1, 1], "lines": ["\x1b[2J\u202e"]}, "at": 0}, {"layout": {"panels": None}})
    assert run("show", review({PAGE: page(changed, comment)})) == 0
    text = capsys.readouterr().out
    assert "== ch001/page-001: changes requested ==" in text
    assert "1. On the new version: red pin at (100, 200)\n   | Six fingers[31m\n   | here" in text
    assert re.search(r"^\d+ lettering edits? to ", text, re.M)
    assert "[30, 40]" not in text
    assert "\x1b" not in text and "\u202e" not in text


def test_show_json_from_standard_input(root: pathlib.Path, run: Callable[..., int], capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch) -> None:
    import io
    import types

    given = json.loads(json.dumps(review({PAGE: page(edit(root))})))
    text = f"Hello\r\n\r\n```json unsong-review\r\n{json.dumps(given)}\r\n```\r\n"
    monkeypatch.setattr("sys.stdin", types.SimpleNamespace(buffer=io.BytesIO(text.encode())))
    assert run("show", "-", "--json") == 0
    assert json.loads(capsys.readouterr().out) == given


@pytest.mark.parametrize("source", ["https://github.com/example/comic/pull/7", "https://example.org/x#?load=AAAA", "missing.json"])
def test_sources_without_a_review(run: Callable[..., int], source: str, capsys: pytest.CaptureFixture[str]) -> None:
    assert run("show", source) == 1
    assert capsys.readouterr().err


# --- GitHub ---


def github(*posts: tuple[str, object]) -> review_file.Fetch:
    """An imitation of the two parts of GitHub's API that are used."""
    raw = [
        {"id": i, "html_url": f"https://github.com/example/comic/pull/7#issuecomment-{i}", "user": {"login": user}, "body": f"```json unsong-review\n{json.dumps(value)}\n```"}
        for i, (user, value) in enumerate(posts, 1)
    ]

    def api(path: str) -> object:
        if path.startswith("repos/example/comic/issues/comments/"):
            return raw[int(path.rpartition("/")[2]) - 1]
        assert path == "repos/example/comic/issues/7/comments?per_page=100&page=1"
        return raw

    return api


def test_parts_come_from_the_same_person(root: pathlib.Path, run: Callable[..., int], capsys: pytest.CaptureFixture[str]) -> None:
    first = review({PAGE: page()}, summary="mine", part={"number": 1, "of": 2})
    second = review({"ch001/page-002": page()}, part={"number": 2, "of": 2})
    api = github(("robin", first), ("mallory", review({}, summary="forged", updated="2026-02-01T00:00:00Z")), ("robin", second))
    assert run("show", "https://github.com/example/comic/pull/7#issuecomment-3", api=api) == 0
    text = capsys.readouterr().out
    assert "| mine" in text and "== ch001/page-002" in text and "WARNING" not in text
    assert "Posted by robin on GitHub" in text

    assert review_file.main(("--root", str(root), "list", "--pr", "7", "--repository", "example/comic"), api) == 0
    text = capsys.readouterr().out
    assert "robin  2 pages" in text and "mallory  0 pages" in text


def test_list_finds_the_repository(root: pathlib.Path, capsys: pytest.CaptureFixture[str]) -> None:
    command = ("--root", str(root), "list", "--pr", "7")
    assert review_file.main(command, no_network) == 1
    assert "--repository" in capsys.readouterr().err
    git(root, "remote", "add", "origin", "git@github.com:example/comic.git")
    assert review_file.main(command, github()) == 0
    assert "No review tool comments found" in capsys.readouterr().out
