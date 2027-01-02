from __future__ import annotations

from collections.abc import Callable, Mapping
import datetime
import email.utils
import json
import os
import pathlib
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
import zipfile

from PIL import Image
import pytest

import build_site
import deploy_site
import publish_release
import release_manifest
import web_reader

NOW = datetime.datetime(2026, 12, 26, 12, tzinfo=datetime.UTC)


def git(root: pathlib.Path, *args: str) -> str:
    return subprocess.run(("git", *args), cwd=root, check=True, capture_output=True, text=True).stdout


def draw(root: pathlib.Path, chapter: str, color: str, page: int = 1) -> None:
    path = root / f"chapters/{chapter}/finished-pages/page-{page:03d}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (20, 30), color).save(path)


def commit(root: pathlib.Path) -> None:
    git(root, "add", "-A")
    git(root, "commit", "-qm", "change")


def approve(root: pathlib.Path, chapter: str) -> None:
    (root / f"chapters/{chapter}/APPROVED").touch()


@pytest.fixture
def repo(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> pathlib.Path:
    for role in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{role}_NAME", "Test")
        monkeypatch.setenv(f"GIT_{role}_EMAIL", "test@example.com")
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-qb", "main")
    (root / ".gitignore").write_text("output/\n")
    (root / "plans").mkdir()
    for path, book, chapters in (
        ("comic-plan.json", "Book I", ("ch001", "ch002")),
        ("plans/book2-comic-plan.json", "Book II", ("ch003",)),
    ):
        plan = {"book": book, "chapters": [{"id": c, "title": f"<{c}> & more"} for c in chapters]}
        (root / path).write_text(json.dumps(plan))
    for chapter in ("ch001", "ch002", "ch003"):
        draw(root, chapter, "red")
        approve(root, chapter)
    commit(root)
    return root


Prepare = Callable[..., release_manifest.Release | None]


@pytest.fixture
def prepare(repo: pathlib.Path) -> Prepare:
    def inner(*only: str, include_drafts: bool = False, save: bool = True) -> release_manifest.Release | None:
        release = publish_release.prepare(repo, "Notes <1>", only, include_drafts, NOW)
        if release is not None and save:
            commit(repo)
        return release

    return inner


def versions(release: release_manifest.Release | None) -> Mapping[str, int]:
    assert release is not None
    return {artifact.id: artifact.version for artifact in release.artifacts}


def test_first_release_has_everything(prepare: Prepare) -> None:
    assert versions(prepare()) == dict.fromkeys(("ch001", "ch002", "ch003", "book-1", "book-2", "omnibus"), 1)


def test_update_cascades_only_to_volumes_containing_it(repo: pathlib.Path, prepare: Prepare) -> None:
    prepare()
    draw(repo, "ch001", "blue")
    commit(repo)
    release = prepare()
    assert versions(release) == {"ch001": 2, "book-1": 2, "omnibus": 2}
    assert release is not None and release.tag == "2026.12.26.2"
    names = {path.name for path in (repo / "output/releases" / release.tag).iterdir()}
    assert names == {
        f"unsong-{name}-v2.{suffix}" for name in ("ch001", "book-1", "omnibus") for suffix in ("pdf", "cbz", "epub")
    }


def test_omnibus_starts_with_the_second_book(repo: pathlib.Path, prepare: Prepare) -> None:
    assert versions(prepare("ch001")) == {"ch001": 1, "book-1": 1}
    assert versions(prepare("ch002")) == {"ch002": 1, "book-1": 2}
    release = prepare("ch003")
    assert versions(release) == {"ch003": 1, "book-2": 1, "omnibus": 1}
    assert release is not None
    assert dict(release.artifacts[-1].contents) == {"ch001": 1, "ch002": 1, "ch003": 1}


def test_nothing_changed(repo: pathlib.Path, prepare: Prepare) -> None:
    prepare()
    before = (repo / "releases.json").read_bytes()
    assert prepare() is None
    assert (repo / "releases.json").read_bytes() == before


def test_uncommitted_pages_are_ignored(repo: pathlib.Path, prepare: Prepare) -> None:
    prepare()
    draw(repo, "ch001", "blue")
    assert prepare() is None


def book_pages(repo: pathlib.Path, release: release_manifest.Release | None) -> tuple[bytes, ...]:
    assert release is not None
    with zipfile.ZipFile(next((repo / "output/releases" / release.tag).glob("unsong-book-1-*.cbz"))) as cbz:
        return tuple(cbz.read(name) for name in sorted(cbz.namelist()) if name.endswith(".jpg"))


@pytest.mark.parametrize("approved", [True, False])
def test_unselected_chapter_keeps_its_released_pages(
    repo: pathlib.Path, prepare: Prepare, approved: bool
) -> None:
    before = book_pages(repo, prepare())
    draw(repo, "ch001", "blue")
    draw(repo, "ch002", "green")
    if not approved:
        (repo / "chapters/ch002/APPROVED").unlink()
    commit(repo)
    release = prepare("ch001")
    after = book_pages(repo, release)
    assert [old == new for old, new in zip(before, after, strict=True)] == [True, False, True, True]
    assert release is not None
    book = next(artifact for artifact in release.artifacts if artifact.id == "book-1")
    assert dict(book.contents) == {"ch001": 2, "ch002": 1}


def test_unapproved_chapters_need_a_flag(
    repo: pathlib.Path, prepare: Prepare, capsys: pytest.CaptureFixture[str]
) -> None:
    (repo / "chapters/ch003/APPROVED").unlink()
    commit(repo)
    with pytest.raises(publish_release.ReleaseError, match="Not approved: ch003"):
        prepare("ch003")
    assert versions(prepare()) == {"ch001": 1, "ch002": 1, "book-1": 1}
    assert "Skipping unapproved chapters: ch003" in capsys.readouterr().out
    release = prepare(include_drafts=True)
    assert versions(release) == {"ch003": 0, "book-2": 0, "omnibus": 0}
    assert release is not None and all(artifact.draft for artifact in release.artifacts)


def test_approving_a_draft_releases_version_one(repo: pathlib.Path, prepare: Prepare) -> None:
    (repo / "chapters/ch003/APPROVED").unlink()
    commit(repo)
    prepare(include_drafts=True)
    assert prepare(include_drafts=True) is None
    approve(repo, "ch003")
    commit(repo)
    assert versions(prepare()) == {"ch003": 1, "book-2": 1, "omnibus": 1}


@pytest.mark.parametrize("approved", [True, False])
def test_only_all_draft_releases_are_prereleases(
    repo: pathlib.Path, prepare: Prepare, github: pathlib.Path, approved: bool
) -> None:
    if not approved:
        for chapter in ("ch001", "ch002", "ch003"):
            (repo / f"chapters/{chapter}/APPROVED").unlink()
        commit(repo)
    prepare(include_drafts=True)
    git(repo, "push", "-q", "origin", "main")
    publish_release.publish(repo)
    assert ("--prerelease" in github.read_text()) is not approved


def test_selecting_an_unchanged_chapter_is_an_error(prepare: Prepare) -> None:
    prepare()
    with pytest.raises(publish_release.ReleaseError, match="No committed changes"):
        prepare("ch001")


def test_preparing_twice_is_an_error(prepare: Prepare) -> None:
    prepare(save=False)
    with pytest.raises(publish_release.ReleaseError, match="already prepared"):
        prepare()


def test_builds_are_repeatable(repo: pathlib.Path, prepare: Prepare) -> None:
    first = prepare(save=False)
    (repo / "releases.json").unlink()
    assert prepare() == first


def test_manifest_round_trip(repo: pathlib.Path, prepare: Prepare) -> None:
    release = prepare()
    assert release_manifest.load(repo / "releases.json").releases == (release,)


@pytest.fixture
def github(repo: pathlib.Path, tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> pathlib.Path:
    """Give the repository a local ``origin`` and record calls to a stand-in ``gh``."""
    origin = tmp_path / "origin.git"
    git(tmp_path, "init", "-q", "--bare", str(origin))
    git(repo, "remote", "add", "origin", str(origin))
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    log = tmp_path / "gh.log"
    log.touch()
    script = bin_dir / "gh"
    script.write_text(
        f'#!/bin/sh\necho "$@" >> "{log}"\n'
        '[ "$1" = workflow ] && [ -n "$GH_WORKFLOW_FAILS" ] && exit 1\n'
        '[ "$1" = release ] && git tag "$3" && git push -q origin "$3"\n'
        "exit 0\n"
    )
    script.chmod(0o755)
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ['PATH']}")
    return log


def test_publish(repo: pathlib.Path, prepare: Prepare, github: pathlib.Path) -> None:
    release = prepare()
    assert release is not None
    git(repo, "push", "-q", "origin", "main")
    assert publish_release.publish(repo) == release
    calls = github.read_text()
    assert calls.count("release create") == 1
    assert all(file.name in calls for artifact in release.artifacts for file in artifact.files)
    assert calls.splitlines()[-1] == "workflow run pages.yml --ref main"
    with pytest.raises(publish_release.ReleaseError, match="already published"):
        publish_release.publish(repo)


def test_publish_says_when_only_the_site_failed(
    repo: pathlib.Path, prepare: Prepare, github: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("GH_WORKFLOW_FAILS", "1")
    prepare()
    git(repo, "push", "-q", "origin", "main")
    with pytest.raises(publish_release.ReleaseError, match="was published, but the index site"):
        publish_release.publish(repo)


@pytest.mark.parametrize(
    ("problem", "message"),
    [
        ("empty", "Nothing has been prepared"),
        ("uncommitted", "Commit and push"),
        ("unpushed", "HEAD does not match origin/main"),
        ("damaged", "does not match the prepared checksum"),
        ("skipped", "never published"),
    ],
)
def test_publish_refuses(
    repo: pathlib.Path, prepare: Prepare, github: pathlib.Path, problem: str, message: str
) -> None:
    if problem != "empty":
        release = prepare(save=problem != "uncommitted")
        assert release is not None
        if problem == "damaged":
            next((repo / "output/releases" / release.tag).iterdir()).write_bytes(b"")
        if problem == "skipped":
            draw(repo, "ch001", "blue")
            commit(repo)
            prepare()
    if problem not in {"uncommitted", "unpushed"}:
        git(repo, "push", "-q", "origin", "main")
    with pytest.raises(publish_release.ReleaseError, match=message):
        publish_release.publish(repo)
    assert github.read_text() == ""


def test_command_line(repo: pathlib.Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = ("--root", str(repo))
    assert publish_release.main((*root, "plan")) == 0
    assert "book-1-v1: ch001-v1, ch002-v1" in capsys.readouterr().out
    assert not (repo / "releases.json").exists()
    assert publish_release.main((*root, "prepare", "--notes", "First")) == 0
    assert publish_release.main((*root, "publish")) == 1
    assert "Commit and push" in capsys.readouterr().err
    commit(repo)
    assert publish_release.main((*root, "prepare", "--notes", "Again")) == 0
    assert "Nothing to release" in capsys.readouterr().out


def test_site_lists_only_current_versions(repo: pathlib.Path, prepare: Prepare, tmp_path: pathlib.Path) -> None:
    cover = repo / publish_release.COVER
    cover.parent.mkdir(parents=True)
    Image.new("RGB", (20, 30), "navy").save(cover)
    commit(repo)
    prepare()
    draw(repo, "ch001", "blue")
    commit(repo)
    prepare()
    site = tmp_path / "site"
    assert build_site.main(("--manifest", str(repo / "releases.json"), "--covers", str(repo / "site/covers"), "--repository", str(repo), "--output-dir", str(site))) == 0

    for page in ("index.html", "archive.html", "read/ch001/1.html"):
        assert f'href="{release_manifest.REPOSITORY_URL}"' in (site / page).read_text()

    index = (site / "archive.html").read_text()
    assert "2026.12.26.2/unsong-ch001-v2.epub" in index
    assert "2026.12.26/unsong-ch002-v1.epub" in index
    assert "unsong-ch001-v1" not in index
    assert "&lt;ch001&gt; &amp; more" in index

    assert index.count("Issues 1–2. ") == 1
    assert "Issue 3. " in index
    assert index.count("<img") == 2, "each book should have its cover"

    guids = {}
    for name in ("chapters", "books"):
        items = ET.parse(site / f"{name}.xml").findall("./channel/item")
        guids[name] = {item.findtext("guid", "").split("#")[1] for item in items}
        for item in items:
            enclosure = item.find("enclosure")
            assert enclosure is not None
            assert enclosure.get("type") == "application/epub+zip"
            assert int(enclosure.get("length", "0")) > 0
            assert email.utils.parsedate_to_datetime(item.findtext("pubDate", "")) == NOW
    assert guids == {"chapters": {"ch001-v2", "ch002-v1", "ch003-v1"}, "books": {"book-1-v2", "book-2-v1", "omnibus-v2"}}


@pytest.mark.parametrize(
    ("ids", "expected"),
    [
        (("ch001",), "Issue 1"),
        (("ch003", "ch001", "ch002"), "Issues 1–3"),
        (("ch001", "ch003", "ch004"), "Issues 1, 3–4"),
        (("b3-ch01",), "1 issue"),
        (("ch001", "b3-ch01"), "2 issues"),
    ],
)
def test_describe_issues(ids: tuple[str, ...], expected: str) -> None:
    assert release_manifest.describe_issues(ids) == expected


def test_web_reader_opens_each_book_with_its_cover(
    repo: pathlib.Path, prepare: Prepare, tmp_path: pathlib.Path
) -> None:
    cover = repo / publish_release.COVER
    cover.parent.mkdir(parents=True)
    Image.new("RGB", (832, 1248), "navy").save(cover)
    commit(repo)
    prepare()
    manifest = release_manifest.load(repo / "releases.json")
    build_site.build_site(manifest, tmp_path, repo / "site/covers", repo)

    assert 'class="button" href="read/book-1/cover.html">Start at the beginning' in (tmp_path / "index.html").read_text()
    names = ("book-1/cover", "ch001/1", "ch002/1", "book-2/cover")
    first, page, before, second = ((tmp_path / f"read/{name}.html").read_text() for name in names)
    assert 'src="../../covers/book-1.jpg?v=1" width="832" height="1248"' in first
    assert "<span>Cover</span>" in first
    assert 'rel="next" href="../../read/ch001/1.html">Issue 1 →' in first
    assert 'rel="prev" href="../../read/book-1/cover.html">← Book I' in page
    assert 'rel="next" href="../../read/book-2/cover.html">Book II →' in before
    assert 'rel="prev" href="../../read/ch002/1.html">← Issue 2' in second


def test_web_reader(repo: pathlib.Path, prepare: Prepare, tmp_path: pathlib.Path) -> None:
    Image.new("RGB", (2048, 3072), "green").save(repo / "chapters/ch001/finished-pages/page-002.png")
    commit(repo)
    release = prepare()
    assert release is not None
    draw(repo, "ch001", "blue")
    commit(repo)

    def build() -> None:
        build_site.build_site(release_manifest.load(repo / "releases.json"), tmp_path / "site", repository=repo)

    build()
    read = tmp_path / "site/read"
    first, second, last = ((read / name).read_text() for name in ("ch001/1.html", "ch001/2.html", "ch003/1.html"))
    assert 'rel="prev"' not in first
    assert "url=1.html" in (read / "ch001/cover.html").read_text()
    assert 'rel="next" href="../../read/ch001/2.html">Next →' in first
    assert "Issue 1<br>Page 2 of 2" in second
    assert 'rel="next" href="../../read/ch002/1.html">Issue 2 →' in second
    assert 'rel="next"' not in last
    assert "End of file" in last and "End of file" not in second
    assert "&lt;ch001&gt; &amp; more" in first

    pages = {page.path: page for page in web_reader.released_pages(release_manifest.load(repo / "releases.json"))}
    with Image.open(tmp_path / "site" / pages["read/ch001/1.html"].image) as image:
        red, _, blue = image.convert("RGB").getpixel((5, 5))
        assert red > 200 and blue < 50, "an unreleased change is showing"
    with Image.open(tmp_path / "site" / pages["read/ch001/2.html"].image) as image:
        assert image.size == (1400, 2100)
    for path in (tmp_path / "site").rglob("*.html"):
        for link in re.findall(r'(?:href|src)="(?!https:)([^"?#]+)', path.read_text()):
            assert (path.parent / link).exists(), f"{path.name} links to {link}"

    # A rebuild keeps images that are still used and removes the rest.
    before = {path.name: path.stat().st_mtime_ns for path in (read / "images").iterdir()}
    prepare()
    build()
    after = {path.name: path.stat().st_mtime_ns for path in (read / "images").iterdir()}
    shared = before.keys() & after.keys()
    assert len(shared) == 2
    assert len(after) == 3
    assert all(before[name] == after[name] for name in shared)


def test_web_reader_reports_missing_pages(repo: pathlib.Path, tmp_path: pathlib.Path) -> None:
    with pytest.raises(RuntimeError, match="Couldn't read released page"):
        web_reader.write_image(repo, "0" * 40, tmp_path / "page.webp")


def test_pages_feed(repo: pathlib.Path, prepare: Prepare, tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    draw(repo, "ch001", "green", page=2)
    commit(repo)
    prepare()
    later = NOW + datetime.timedelta(days=1)
    monkeypatch.setitem(globals(), "NOW", later)
    # Page 1 is redrawn, page 2 becomes page 3, and a new page goes between them.
    draw(repo, "ch001", "blue", page=1)
    draw(repo, "ch001", "green", page=3)
    draw(repo, "ch001", "yellow", page=2)
    draw(repo, "ch002", "gray", page=2)
    commit(repo)
    prepare()
    build_site.build_site(release_manifest.load(repo / "releases.json"), tmp_path, repository=repo)

    items = ET.parse(tmp_path / "pages.xml").findall("./channel/item")
    assert [item.findtext("title") for item in items] == [
        "Issue 2, page 2",
        "Issue 1, page 2 (redrawn)",
        "Issue 1, page 1 (redrawn)",
        "Issue 3, page 1",
        "Issue 2, page 1",
        "Issue 1, page 3",
    ]
    dates = [email.utils.parsedate_to_datetime(item.findtext("pubDate", "")) for item in items]
    assert dates == sorted(dates, reverse=True)
    assert [date.date() == later.date() for date in dates] == [True] * 3 + [False] * 3
    assert len({item.findtext("guid") for item in items}) == 6
    for item in items:
        image = re.search(r'src="([^"]+)"', item.findtext("description", ""))
        assert image is not None
        for url in (item.findtext("link", ""), image[1]):
            assert (tmp_path / url.removeprefix(release_manifest.SITE_URL)).is_file()


@pytest.fixture
def base(repo: pathlib.Path, tmp_path: pathlib.Path, prepare: Prepare) -> str:
    """Release three pages of ch001, publish them, and return the commit."""
    for page, color in ((2, "green"), (3, "yellow")):
        draw(repo, "ch001", color, page)
    commit(repo)
    release = prepare()
    assert release is not None
    shutil.copytree(build_site.REPO_ROOT / "scripts", repo / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(build_site.ASSETS_DIR, repo / "site/assets")
    # The real page isn't needed here. Without an engine it also shows that the previews don't depend on one.
    (repo / "review/app").mkdir(parents=True)
    (repo / "review/app/index.html").write_text(
        '<title>{{title}}</title><script src="{{app}}main.js"></script><body data-review="{{data}}">'
    )
    (repo / "review/app/main.js").touch()
    commit(repo)
    git(tmp_path, "init", "-q", "--bare", "origin.git")
    git(repo, "tag", release.tag)
    git(repo, "remote", "add", "origin", str(tmp_path / "origin.git"))
    git(repo, "push", "-q", "--tags", "origin", "main")
    return git(repo, "rev-parse", "HEAD").strip()


def remove(root: pathlib.Path, chapter: str, page: int) -> None:
    (root / f"chapters/{chapter}/finished-pages/page-{page:03d}.png").unlink()


def test_preview_finds_changed_pages(repo: pathlib.Path, base: str, tmp_path: pathlib.Path) -> None:
    def changes() -> tuple[str, list[tuple[str, str]]]:
        commit(repo)
        result = build_site.build_preview(
            web_reader.Preview(7, "<Title>"), base, (), tmp_path / "site", repo, build_cache=tmp_path / "cache"
        )
        return result.summary, [(change.id, change.status.value) for change in result.pages]

    # Redraw page 1 of another issue, and insert a page that moves the later ones.
    draw(repo, "ch002", "blue")
    for page, color in ((2, "pink"), (3, "green"), (4, "yellow")):
        draw(repo, "ch001", color, page)
    assert changes() == (
        "1 page changed, 1 page new, 2 pages moved",
        [
            ("ch001/page-002", "added"),
            ("ch001/page-003", "moved"),
            ("ch001/page-004", "moved"),
            ("ch002/page-001", "changed"),
        ],
    )
    # Take out the original page 2 instead.
    draw(repo, "ch002", "red")
    draw(repo, "ch001", "yellow", 2)
    remove(repo, "ch001", 3)
    remove(repo, "ch001", 4)
    assert changes() == (
        "1 page removed, 1 page moved", [("ch001/page-002", "moved"), ("ch001/page-002-removed", "removed")]
    )
    # Remove a whole issue.
    remove(repo, "ch002", 1)
    assert changes()[1][-1] == ("ch002/page-001", "removed")


def broken_links(site: pathlib.Path, folder: pathlib.Path) -> list[str]:
    return [
        f"{path.relative_to(site)}: {link}"
        for path in folder.rglob("*.html")
        for link in re.findall(r'(?:href|src)="([^":?#]+)["?#]', path.read_text())
        if not (path.parent / link).is_file()
    ]


def test_deploy_builds_a_preview_of_each_pull_request(
    repo: pathlib.Path, base: str, tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str]
) -> None:
    def pull(
        number: int, change: Callable[[], object], fork: bool = False, target: str = base, comments: Sequence[object] = ()
    ) -> Mapping[str, object]:
        git(repo, "checkout", "-q", "-b", f"pr-{number}", target)
        change()
        commit(repo)
        git(repo, "push", "-q", "origin", f"pr-{number}")
        head = git(repo, "rev-parse", "HEAD").strip()
        git(repo, "checkout", "-q", "main")
        return {
            "number": number,
            "title": f"<PR {number}>",
            "headRefOid": head,
            "baseRefOid": git(repo, "rev-parse", target).strip(),
            "headRefName": f"pr-{number}",
            "baseRefName": "main" if target == base else target,
            "isCrossRepository": fork,
            "comments": comments,
        }

    def new_draft() -> None:
        draw(repo, "ch002", "blue")
        draw(repo, "ch002", "pink", 2)
        (repo / "chapters/ch002/APPROVED").unlink()

    def review_of(head: str, association: str = "OWNER") -> Mapping[str, str]:
        return {"authorAssociation": association, "body": f'Hm\n```json unsong-review\n{{"head":"{head}"}}\n```'}

    # Versions of #1 that were reviewed before the branch was pushed again without them.
    reviewed = {}
    for color in ("purple", "orange"):
        git(repo, "checkout", "-q", "-b", color, base)
        draw(repo, "ch002", color)
        commit(repo)
        git(repo, "push", "-q", "origin", color)
        reviewed[color] = git(repo, "rev-parse", "HEAD").strip()
        git(repo, "checkout", "-q", "main")
    reviews = [review_of(reviewed["purple"]), review_of("f" * len(base)), review_of(reviewed["orange"], "NONE")]

    pulls = [
        pull(1, new_draft, comments=reviews),
        pull(2, lambda: (repo / "comic-plan.json").write_text("not the same")),
        pull(3, lambda: (repo / "scripts/build_site.py").write_text("raise SystemExit('<broken> script')")),
        pull(4, lambda: draw(repo, "ch001", "gray"), fork=True),
        pull(5, lambda: (repo / "notes.txt").touch()),
        pull(6, lambda: draw(repo, "ch001", "gray"), target="pr-1"),
    ]
    # Main has moved on since: it conflicts with #2, and has a release that isn't uploaded yet.
    (repo / "comic-plan.json").write_text((repo / "comic-plan.json").read_text().replace("Book I", "Book One"))
    draw(repo, "ch003", "white")
    commit(repo)
    publish_release.prepare(repo, "Not uploaded", (), False, NOW)
    commit(repo)

    site, comments = tmp_path / "site", tmp_path / "comments"
    unused = site / "read/images/0123.webp"
    unused.parent.mkdir(parents=True)
    unused.touch()
    (tmp_path / "pulls.json").write_text(json.dumps(pulls))
    cache = tmp_path / "cache"
    (cache / "engine").mkdir(parents=True)
    old_engine = cache / "engine/0123.wasm"
    old_engine.touch()
    os.utime(old_engine, (0, 0))
    arguments = {
        "root": repo,
        "pull-requests": tmp_path / "pulls.json",
        "output-dir": site,
        "comments-dir": comments,
        "build-cache": cache,
    }
    assert deploy_site.main([f"--{name}={value}" for name, value in arguments.items()]) == 0
    capsys.readouterr()

    public = (site / "archive.html").read_text()
    assert "unsong-ch003-v1.epub" in public and "unsong-ch003-v2" not in public and "Preview" not in public
    assert not unused.exists() and not old_engine.exists()
    assert not (site / "preview/pr-4").exists()
    assert broken_links(site, site) == []
    assert git(repo, "worktree", "list").count("\n") == 1

    draft = site / "preview/pr-1"
    index = (draft / "index.html").read_text()
    assert "&lt;PR 1&gt;" in index and "noindex" in index and "application/rss+xml" not in index
    assert '<a href="changes.html">1 page changed, 1 page new</a>' in index
    index = (draft / "archive.html").read_text()
    assert "Version 2, draft, not released yet" in index
    assert "unsong-ch001-v1.epub" in index and "unsong-ch002" not in index and "unsong-ch003" not in index
    page = (draft / "read/ch002/1.html").read_text()
    assert 'class="preview"' in page and 'src="../../../../read/images/' in page
    assert not (draft / "read/images").exists()

    changes = (draft / "changes.html").read_text()
    apps = list((site / "review-app").iterdir())
    assert len(apps) == 1, "the previews should share one build of the review tool"
    assert "<title>Changes in #1 – Unsong</title>" in changes
    assert f'src="../../review-app/{apps[0].name}/main.js"' in changes
    review = json.loads((draft / "review.json").read_text())
    assert [(page["id"], page["status"]) for page in review["pages"]] == [
        ("ch002/page-001", "changed"), ("ch002/page-002", "added")
    ]
    assert "source files are missing" in review["engineError"]
    assert review["pull"]["title"] == "<PR 1>"
    # The merged commits only exist during the build, so it names the ones that were pushed.
    assert review["head"] == {"commit": pulls[0]["headRefOid"], "label": "pr-1"}
    assert review["base"] == {"commit": base, "label": "main"}
    # The version that can't be fetched any more and the one from a stranger are left out.
    purple = git(repo, "rev-parse", f"{reviewed['purple']}:chapters/ch002/finished-pages/page-001.png").strip()
    assert review["older"] == [web_reader.image_path(purple)]
    assert (site / review["older"][0]).is_file()
    for page in review["pages"]:
        assert (draft / page["reader"]).is_file()
        for picture in filter(None, (page["before"], page["after"])):
            assert (draft / review["imageBase"] / picture["image"]).is_file()
            assert "commit" not in picture

    checks = {path.stem: json.loads(path.read_text()) for path in comments.glob("*.json")}
    heads = {str(pull["headRefOid"]): pull["number"] for pull in pulls if not pull["isCrossRepository"]}
    assert {heads[head]: check["state"] for head, check in checks.items()} == {
        1: "success", 2: "failure", 3: "failure", 5: "success", 6: "success"
    }
    for head, check in checks.items():
        assert check["target_url"] == f"{release_manifest.SITE_URL}preview/pr-{heads[head]}/"

    messages = {path.stem: path.read_text() for path in comments.glob("*.md")}
    assert messages.keys() == {"1", "2", "3", "5", "6"}
    assert all(message.startswith(deploy_site.COMMENT_MARKER) for message in messages.values())
    assert "/preview/pr-1/changes.html)" in messages["1"]
    assert "conflicts" in messages["2"]
    assert "&lt;broken&gt; script" in (site / "preview/pr-3/index.html").read_text()
    assert "No finished pages changed" in messages["5"]
    # A stacked pull request shows the pages of the one below it, but lists only its own changes.
    assert messages["6"].count("changes.html): 1 page changed\n") == 1
    stacked = json.loads((site / "preview/pr-6/review.json").read_text())
    assert stacked["base"] == {"commit": pulls[5]["baseRefOid"], "label": "pr-1"}
    assert [page["id"] for page in stacked["pages"]] == ["ch001/page-001"]
    assert (site / "preview/pr-6/read/ch002/2.html").is_file()


def test_empty_site(tmp_path: pathlib.Path) -> None:
    build_site.build_site(release_manifest.Manifest(), tmp_path)
    assert "Nothing has been released yet" in (tmp_path / "index.html").read_text()
    for feed in ("books", "chapters", "pages"):
        assert ET.parse(tmp_path / f"{feed}.xml").findall("./channel/item") == []
