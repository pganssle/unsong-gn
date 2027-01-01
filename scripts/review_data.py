#!/usr/bin/env python3
"""Compare the comic in two commits, page by page, for the review tool.

Writes ``review.json``, a file with the lettering of each changed page, and the
images they need. ``review/DESIGN.md`` describes the format. Either side can be a
commit, and the newer one can also be ``WORKTREE``, the files in the working folder.

Everything is read from git by blob, so a page that is the same in two commits is
only read once, and a partial clone only downloads the pages it needs.
"""

from __future__ import annotations

import argparse
from collections.abc import Callable, Collection, Iterable, Iterator, Mapping, Sequence
import dataclasses
import enum
import functools
import json
import pathlib
import re
import subprocess
import sys
import tempfile
from typing import Any, Final

import build_release
import publish_release
import release_manifest
import web_reader

REPO_ROOT: Final = pathlib.Path(__file__).resolve().parents[1]
FORMAT: Final = "unsong-review-data/1"
WORKTREE: Final = "WORKTREE"
LAYOUTS: Final = "visual-bible/typography/lettering/layouts"
FOLDERS: Final = ("chapters", LAYOUTS)
REPOSITORY: Final = release_manifest.REPOSITORY_URL.removeprefix("https://github.com/")
PAGE_PATH_RE: Final = re.compile(r"chapters/([\w-]+)/finished-pages/(page-(\d+)\.png)")

type Size = tuple[int, int]
type SizeOf = Callable[[str, web_reader.ImageKind], Size]
"""Finds the size of the web copy of a blob."""


@dataclasses.dataclass(frozen=True)
class PageFile:
    """A finished page on one side of the comparison."""

    chapter: str
    name: str
    place: int
    """Its position in the issue, which readers know as the page number."""
    blob: str

    @property
    def path(self) -> str:
        return f"chapters/{self.chapter}/finished-pages/{self.name}"

    @property
    def id(self) -> str:
        return f"{self.chapter}/{pathlib.PurePath(self.name).stem}"

    @property
    def number(self) -> int:
        """The number in its filename, which its art and layout share."""
        return int(self.name.removeprefix("page-").removesuffix(".png"))

    @property
    def art(self) -> str:
        return f"chapters/{self.chapter}/clean-art/{self.name}"

    @property
    def layout(self) -> str:
        return f"{LAYOUTS}/{self.chapter}-p{self.number:03d}.json"


@dataclasses.dataclass(frozen=True)
class Snapshot:
    """The comic's files at a commit, or in the working folder, where ``commit`` is empty."""

    commit: str
    label: str
    files: Mapping[str, str]
    """The blob of each file in the folders that matter here."""
    on_disk: Mapping[str, pathlib.Path] = dataclasses.field(default_factory=dict)
    """Where to find the blobs that git doesn't have yet."""

    @functools.cached_property
    def pages(self) -> Mapping[str, Mapping[str, PageFile]]:
        """The finished pages of each issue, by filename."""
        found: dict[str, dict[str, PageFile]] = {}
        for path in sorted(self.files):
            if match := PAGE_PATH_RE.fullmatch(path):
                chapter, name = match[1], match[2]
                issue = found.setdefault(chapter, {})
                issue[name] = PageFile(chapter, name, len(issue) + 1, self.files[path])
        return found


def listed_files(root: pathlib.Path, folders: Sequence[str], *command: str) -> Iterator[str]:
    listing = publish_release.run(root, "git", *command, "-z", "--", *folders)
    return (entry for entry in listing.decode("utf-8", "surrogateescape").split("\0") if entry)


def snapshot(root: pathlib.Path, commit: str, label: str = "", folders: Sequence[str] = FOLDERS) -> Snapshot:
    """List the files at a commit."""
    entries = (entry.split("\t", 1) for entry in listed_files(root, folders, "ls-tree", "-r", "--full-tree", commit))
    return Snapshot(commit, label or commit[:10], {path: details.split()[2] for details, path in entries})


def working_snapshot(root: pathlib.Path, folders: Sequence[str] = FOLDERS) -> Snapshot:
    """List the files in the working folder, without adding anything to git."""
    files: dict[str, str] = {}
    for entry in listed_files(root, folders, "ls-files", "--stage"):
        details, path = entry.split("\t", 1)
        files[path] = details.split()[1]
    changed = {
        *listed_files(root, folders, "diff-files", "--name-only"),
        *listed_files(root, folders, "ls-files", "--others", "--exclude-standard"),
    }
    # A link could lead out of the repository, and none of these files should be one.
    present = sorted(path for path in changed if (root / path).is_file() and not (root / path).is_symlink())
    for path in changed:
        files.pop(path, None)
    paths = "".join(f"{path}\n" for path in present if "\n" not in path)
    result = subprocess.run(
        ("git", "hash-object", "--stdin-paths"), cwd=root, input=paths, capture_output=True, text=True, check=True
    )
    blobs = dict(zip(paths.splitlines(), result.stdout.split(), strict=True))
    return Snapshot("", "Working folder", files | blobs, {blob: root / path for path, blob in blobs.items()})


class Status(enum.StrEnum):
    CHANGED = "changed"
    ADDED = "added"
    REMOVED = "removed"
    MOVED = "moved"
    """The same image has another number."""
    LETTERING = "lettering"
    """The layout or the art changed, but the finished page didn't."""


@dataclasses.dataclass(frozen=True)
class PageChange:
    status: Status
    before: PageFile | None
    after: PageFile | None
    has_layout: tuple[bool, bool]
    """Whether there is a layout before, and after."""
    id: str

    @property
    def page(self) -> PageFile:
        page = self.after or self.before
        assert page is not None
        return page


@dataclasses.dataclass(frozen=True)
class Comparison:
    before: Snapshot
    after: Snapshot
    pages: tuple[PageChange, ...]

    @property
    def summary(self) -> str:
        """Count the changes, such as ``2 pages changed, 1 page new``."""
        names = {
            Status.CHANGED: "changed",
            Status.ADDED: "new",
            Status.REMOVED: "removed",
            Status.MOVED: "moved",
            Status.LETTERING: "with changes only to the layout or art",
        }
        counts = ((sum(page.status is status for page in self.pages), name) for status, name in names.items())
        parts = [f"{count} page{'s' if count != 1 else ''} {name}" for count, name in counts if count]
        return ", ".join(parts) or "No finished pages changed"


def issue_changes(before: Snapshot, after: Snapshot, chapter: str) -> Iterator[PageChange]:
    old, new = before.pages.get(chapter, {}), after.pages.get(chapter, {})
    # Where each image was first, so that inserting a page doesn't make all the later ones look new.
    old_places = {page.blob: page for page in reversed(old.values())}
    new_blobs = {page.blob for page in new.values()}

    def change(status: Status, was: PageFile | None, now: PageFile | None, suffix: str = "") -> PageChange:
        page = now or was
        assert page is not None
        has_layout = (was is not None and was.layout in before.files, now is not None and now.layout in after.files)
        return PageChange(status, was, now, has_layout, page.id + suffix)

    for name in sorted(old.keys() | new.keys()):
        was, now = old.get(name), new.get(name)
        if now is not None:
            if was is not None and was.blob == now.blob:
                if any(before.files.get(path) != after.files.get(path) for path in (now.layout, now.art)):
                    yield change(Status.LETTERING, was, now)
            elif now.blob in old_places:
                yield change(Status.MOVED, old_places[now.blob], now)
            elif was is not None and was.blob not in new_blobs:
                yield change(Status.CHANGED, was, now)
            else:
                yield change(Status.ADDED, None, now)
        if was is not None and was.blob not in new_blobs:
            if now is None:
                yield change(Status.REMOVED, was, None)
            elif now.blob in old_places:
                # Another page has its number now, so its ID is taken.
                yield change(Status.REMOVED, was, None, "-removed")


def compare(before: Snapshot, after: Snapshot) -> Comparison:
    """Find every page that is different, in reading order."""
    chapters = sorted(before.pages.keys() | after.pages.keys(), key=web_reader.reading_order)
    pages = (change for chapter in chapters for change in issue_changes(before, after, chapter))
    return Comparison(before, after, tuple(pages))


def read_blobs(root: pathlib.Path, names: Collection[str]) -> Mapping[str, bytes]:
    """Read small files with one git process. Leaves out the ones that don't exist."""
    names = tuple(dict.fromkeys(names))
    if not names:
        return {}
    result = subprocess.run(
        ("git", "cat-file", "--batch"),
        cwd=root,
        input="".join(f"{name}\n" for name in names).encode(),
        capture_output=True,
        check=True,
    )
    found: dict[str, bytes] = {}
    position = 0
    for name in names:
        end = result.stdout.index(b"\n", position)
        header = result.stdout[position:end].split()
        position = end + 1
        if header[-1].isdigit():
            size = int(header[-1])
            found[name] = result.stdout[position : position + size]
            position += size + 1
    return found


def issue_titles(root: pathlib.Path, revision: str) -> Callable[[str], tuple[str, str]]:
    """Return a function that gives an issue's name and full title, such as ``Issue 3`` and ``Issue 3: On a Cloud``.

    An empty revision means the working folder.
    """
    with tempfile.TemporaryDirectory() as temporary:
        staging = pathlib.Path(temporary)
        paths = {f"{revision}:{path.as_posix()}": path for path in publish_release.PLAN_PATHS}
        for name, data in (read_blobs(root, paths) if revision else {}).items():
            target = staging / paths[name]
            target.parent.mkdir(exist_ok=True)
            target.write_bytes(data)
        try:
            _, index = build_release.load_book_plans(staging if revision else root)
        except (ValueError, AttributeError):  # Someone is in the middle of editing it.
            index = {}

    def titles(chapter: str) -> tuple[str, str]:
        heading, subtitle = build_release.chapter_heading(chapter, index.get(chapter))
        return heading, f"{heading}: {subtitle}"

    return titles


def as_object(text: str | None) -> Mapping[str, Any]:
    """Parse a layout or storyboard. A broken one counts as empty, because the viewer can still show the pages."""
    try:
        value = json.loads(text) if text else {}
    except (ValueError, RecursionError):
        return {}
    return value if isinstance(value, dict) else {}


@dataclasses.dataclass(frozen=True)
class Lettering:
    """What the caption editor needs for one side of a page."""

    layout: str | None = None
    script: Sequence[Any] | None = None
    art_path: str = ""
    art_blob: str = ""


def script_source(layout: Mapping[str, Any]) -> tuple[str, object] | None:
    """Return the storyboard that a layout takes its words from, and the page in it."""
    match layout.get("script"):
        case [str(chapter), int(page)]:
            return f"chapters/{chapter}/storyboard.json", page
    return None


def page_panels(storyboard: Mapping[str, Any], page: object) -> Sequence[Any] | None:
    entries = storyboard.get("pages")
    for entry in entries if isinstance(entries, list) else ():
        if isinstance(entry, dict) and entry.get("page") == page and isinstance(entry.get("panels"), list):
            return entry["panels"]
    return None


def read_files(root: pathlib.Path, side: Snapshot, paths: Iterable[str]) -> Mapping[str, bytes]:
    """Read files of one side by path. Leaves out the ones it doesn't have."""
    blobs = {path: side.files[path] for path in paths if path in side.files}
    committed = {blob for blob in blobs.values() if blob not in side.on_disk}
    web_reader.prefetch(root, committed)
    data = dict(read_blobs(root, committed))
    for blob in blobs.values():
        if blob in side.on_disk:
            data[blob] = side.on_disk[blob].read_bytes()
    return {path: data[blob] for path, blob in blobs.items() if blob in data}


def read_text(root: pathlib.Path, side: Snapshot, paths: Iterable[str]) -> Mapping[str, str]:
    return {path: data.decode("utf-8", "replace") for path, data in read_files(root, side, paths).items()}


def side_lettering(root: pathlib.Path, side: Snapshot, pages: Collection[PageFile]) -> Mapping[str, Lettering]:
    """Read the lettering of these pages, by the path of the page."""
    layouts = read_text(root, side, {page.layout for page in pages})
    parsed = {path: as_object(text) for path, text in layouts.items()}
    sources = {path: source for path, layout in parsed.items() if (source := script_source(layout))}
    boards = {
        path: as_object(text) for path, text in read_text(root, side, {board for board, _ in sources.values()}).items()
    }

    def lettering(page: PageFile) -> Lettering:
        art = parsed.get(page.layout, {}).get("art")
        art_path = art if isinstance(art, str) and art in side.files else page.art
        board, number = sources.get(page.layout, ("", None))
        return Lettering(
            layouts.get(page.layout),
            page_panels(boards.get(board, {}), number),
            art_path,
            side.files.get(art_path, ""),
        )

    return {page.path: lettering(page) for page in pages}


type LetteringPair = tuple[Lettering, Lettering]


def read_lettering(
    root: pathlib.Path, comparison: Comparison, pages: Collection[PageChange]
) -> Mapping[str, LetteringPair]:
    """Read the lettering on both sides of the pages that have any, by the ID of the change."""
    wanted = [change for change in pages if has_details(change)]
    before = side_lettering(root, comparison.before, [change.before for change in wanted if change.before])
    after = side_lettering(root, comparison.after, [change.after for change in wanted if change.after])
    nothing = Lettering()
    return {
        change.id: (
            before[change.before.path] if change.before else nothing,
            after[change.after.path] if change.after else nothing,
        )
        for change in wanted
    }


def has_details(change: PageChange) -> bool:
    return any(change.has_layout) or change.status is Status.LETTERING


def details_path(change: PageChange) -> str:
    return f"review/{change.id.replace('/', '-')}.json"


@dataclasses.dataclass(frozen=True)
class PullRequest:
    number: int
    title: str

    @property
    def url(self) -> str:
        return f"{release_manifest.REPOSITORY_URL}/pull/{self.number}"

    @property
    def preview(self) -> str:
        """Where the public site has this comparison. Reviews made on the local server link to it."""
        return f"{release_manifest.SITE_URL}preview/pr-{self.number}/changes.html"


@dataclasses.dataclass(frozen=True)
class Context:
    """What the viewer needs to know besides the pages."""

    pull: PullRequest | None = None
    image_base: str = ""
    site: str | None = None
    local: Mapping[str, str | None] | None = None
    engine_error: str = ""
    query: str = ""
    """Added to the addresses of the details files."""


class Describer:
    """Writes a comparison as JSON values."""

    def __init__(
        self,
        comparison: Comparison,
        context: Context,
        titles: Callable[[str], tuple[str, str]],
        size_of: SizeOf,
        public: tuple[Sequence[Snapshot], Sequence[Snapshot]] = ((), ()),
        older: Collection[str] = (),
    ) -> None:
        """``public`` has the commits on GitHub that each side was merged from, with the main one first.

        A draft compares commits that only exist while it's built, so links have to lead to these.
        ``older`` has the pages in earlier versions of the pull request that were given a web copy.
        """
        self.comparison = comparison
        self.context = context
        self.titles = titles
        self.size_of = size_of
        self.before = public[0] or (comparison.before,)
        self.after = public[1] or (comparison.after,)
        self.older = older

    def picture(
        self, side: Sequence[Snapshot], path: str, blob: str, kind: web_reader.ImageKind = web_reader.FINISHED
    ) -> Mapping[str, object]:
        width, height = self.size_of(blob, kind)
        picture = {
            "blob": blob,
            "path": path,
            "image": web_reader.image_path(blob, kind),
            "width": width,
            "height": height,
        }
        sources = [source.commit for source in side if source.files.get(path) == blob]
        if sources and side[0].commit not in sources:
            picture["commit"] = sources[0]
        return picture

    def listed(self, picture: Mapping[str, object]) -> Mapping[str, object]:
        """Add the thumbnail for the list of pages, which shows the newer side."""
        return {**picture, "thumb": web_reader.image_path(str(picture["blob"]), web_reader.THUMB)}

    def page(self, change: PageChange) -> Mapping[str, object]:
        page = change.page
        heading, title = self.titles(page.chapter)
        before = self.picture(self.before, change.before.path, change.before.blob) if change.before else None
        after = self.picture(self.after, change.after.path, change.after.blob) if change.after else None
        described: dict[str, object] = {
            "id": change.id,
            "issue": page.chapter,
            "label": f"{heading}, page {page.place}",
            "title": title,
            "status": change.status.value,
            "before": before if after or before is None else self.listed(before),
            "after": self.listed(after) if after else None,
            "layout": None,
            "details": f"{details_path(change)}{self.context.query}" if has_details(change) else None,
            "reader": f"read/{page.chapter}/{page.place}.html" if self.context.site and change.after else None,
        }
        if change.status is Status.MOVED and change.before:
            described["movedFrom"] = f"{heading}, page {change.before.place}"
        if any(change.has_layout):
            described["layout"] = {
                "path": page.layout, "before": change.has_layout[0], "after": change.has_layout[1]
            }
        return described

    def details(self, pair: LetteringPair) -> Mapping[str, object]:
        def art(side: Sequence[Snapshot], lettering: Lettering) -> Mapping[str, object] | None:
            if not lettering.art_blob:
                return None
            return self.picture(side, lettering.art_path, lettering.art_blob, web_reader.ART)

        before, after = pair
        return {
            "layoutBefore": before.layout,
            "layoutAfter": after.layout,
            "artBefore": art(self.before, before),
            "artAfter": art(self.after, after),
            "script": after.script,
            "scriptBefore": before.script,
        }

    def review(self) -> Mapping[str, object]:
        pull = self.context.pull
        described: dict[str, object] = {
            "format": FORMAT,
            "repository": REPOSITORY,
            "pull": {"number": pull.number, "title": pull.title, "url": pull.url, "preview": pull.preview} if pull else None,
            "base": {"commit": self.before[0].commit, "label": self.comparison.before.label},
            "head": {"commit": self.after[0].commit, "label": self.comparison.after.label},
            "imageBase": self.context.image_base,
            "site": self.context.site,
            "local": self.context.local,
        }
        if self.context.engine_error:
            described["engineError"] = self.context.engine_error
        if self.older:
            described["older"] = sorted(map(web_reader.image_path, self.older))
        return {**described, "pages": [self.page(change) for change in self.comparison.pages]}


def as_json(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def write_files(
    root: pathlib.Path,
    comparison: Comparison,
    context: Context,
    titles: Callable[[str], tuple[str, str]],
    output_dir: pathlib.Path,
    public: tuple[Sequence[Snapshot], Sequence[Snapshot]] = ((), ()),
    reviewed: Sequence[Snapshot] = (),
) -> None:
    """Write everything the viewer loads for a comparison of two commits, except the viewer.

    ``reviewed`` has earlier versions that the viewer can also compare with. It finds out from
    GitHub what is in them, but the full-size pages there are large, so they get web copies here.
    """
    lettering = read_lettering(root, comparison, comparison.pages)
    images = {
        web_reader.FINISHED: {
            page.blob for change in comparison.pages for page in (change.before, change.after) if page
        },
        web_reader.ART: {side.art_blob for pair in lettering.values() for side in pair if side.art_blob},
    }
    paths = {page.path for change in comparison.pages for page in (change.before, change.after) if page}
    older = {version.files[path] for version in reviewed for path in paths & version.files.keys()}
    older -= images[web_reader.FINISHED]
    sizes: dict[str, Size] = {}
    image_root = output_dir / context.image_base
    on_disk = comparison.after.on_disk
    for kind, blobs in images.items():
        (image_root / "read/images").mkdir(parents=True, exist_ok=True)
        for blob in blobs & on_disk.keys():
            target = image_root / web_reader.image_path(blob, kind)
            if not target.exists():
                web_reader.save_image(on_disk[blob].read_bytes(), target, kind)
        sizes |= web_reader.write_images(root, blobs, image_root, kind)
    web_reader.write_images(root, older, image_root)
    for change in comparison.pages:
        web_reader.write_thumb(image_root, change.page.blob)
    describer = Describer(
        comparison, context, titles, lambda blob, kind: sizes[web_reader.image_path(blob, kind)], public, older
    )
    (output_dir / "review").mkdir(parents=True, exist_ok=True)
    for change in comparison.pages:
        if change.id in lettering:
            text = as_json(describer.details(lettering[change.id]))
            (output_dir / details_path(change)).write_text(text, encoding="utf-8")
    (output_dir / "review.json").write_text(as_json(describer.review()), encoding="utf-8")


def resolve(root: pathlib.Path, revision: str) -> str:
    """Return the commit that a branch, tag or commit names. Refuse anything that git would take for an option."""
    if not revision or revision.startswith("-") or not revision.isprintable():
        raise publish_release.ReleaseError(f"{revision!r} isn't the name of a commit.")
    result = subprocess.run(
        ("git", "rev-parse", "--verify", "--quiet", "--end-of-options", f"{revision}^{{commit}}"),
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        raise publish_release.ReleaseError(f"There is no branch, tag or commit called {revision}.")
    return result.stdout.strip()


def merge_base(root: pathlib.Path, base: str, head: str) -> str:
    """Return the newest commit that both have, where a pull request's changes start."""
    result = subprocess.run(
        ("git", "merge-base", base, head), cwd=root, capture_output=True, text=True, check=False
    )
    if result.returncode:
        raise publish_release.ReleaseError("These two have no commit in common. Compare them directly instead.")
    return result.stdout.strip()


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("base", help="branch, tag or commit to compare with")
    parser.add_argument("head", help=f"branch, tag or commit with the changes, or {WORKTREE}")
    parser.add_argument("--direct", action="store_true", help="compare with base itself, not where the two split")
    parser.add_argument("--repository", type=pathlib.Path, default=REPO_ROOT)
    parser.add_argument("--output-dir", type=pathlib.Path, required=True)
    args = parser.parse_args(argv)
    root: pathlib.Path = args.repository.resolve()
    try:
        head = "" if args.head == WORKTREE else resolve(root, args.head)
        base = resolve(root, args.base)
        if not args.direct:
            base = merge_base(root, base, head or "HEAD")
        after = snapshot(root, head, args.head) if head else working_snapshot(root)
        comparison = compare(snapshot(root, base, args.base), after)
        write_files(root, comparison, Context(), issue_titles(root, head), args.output_dir)
    except publish_release.ReleaseError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    print(comparison.summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
