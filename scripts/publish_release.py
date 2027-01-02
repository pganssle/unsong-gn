#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "pillow",
# ]
# ///
"""Publish changed chapters, and the books containing them, as one GitHub release.

  plan      Show what has changed since the last release.
  prepare   Build the files and record the release in ``releases.json``.
  publish   Upload the prepared release and refresh the index site.

Commit and push ``releases.json`` and ``site/covers`` between ``prepare`` and ``publish``.

Pages are read from git, not the working folder. A chapter that isn't part of
the release goes into the books as it was last released, so work in progress on
one chapter can't leak out with an update to another.
"""

from __future__ import annotations

import argparse
from collections.abc import Collection, Mapping, Sequence
import dataclasses
import datetime
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
from typing import Final

from PIL import Image, ImageOps

import build_release
import release_manifest

RENDER_VERSION: Final = 1
"""Increase this to re-release everything after changing how files are rendered."""
MANIFEST_NAME: Final = "releases.json"
COVERS_DIR: Final = pathlib.PurePosixPath("site/covers")
COVER_WIDTH: Final = 1400
PAGES_WORKFLOW: Final = "pages.yml"
COVER: Final = build_release.DEFAULT_COVER.relative_to(build_release.REPO_ROOT)
PLAN_PATHS: Final = tuple(path.relative_to(build_release.REPO_ROOT) for _, path in build_release.BOOK_PLANS)


class ReleaseError(Exception):
    """User-facing error raised when a release step cannot proceed."""


@dataclasses.dataclass(frozen=True)
class ChapterState:
    """A chapter as it would appear in a release."""

    chapter_id: str
    pages: tuple[release_manifest.Page, ...]
    approved: bool


@dataclasses.dataclass(frozen=True)
class Planned:
    """An artifact that needs a new version."""

    id: str
    kind: release_manifest.Kind
    version: int
    fingerprint: str
    draft: bool
    pages: tuple[release_manifest.Page, ...] = ()
    contents: tuple[tuple[str, int], ...] = ()


@dataclasses.dataclass(frozen=True)
class Plan:
    artifacts: tuple[Planned, ...]
    chapters: Mapping[str, ChapterState]
    """Every chapter that goes into the books, at the version being released."""
    skipped: tuple[str, ...]
    """Changed chapters left out because they aren't approved."""


def run(root: pathlib.Path, *command: str) -> bytes:
    result = subprocess.run(command, cwd=root, capture_output=True, check=False)
    if result.returncode:
        raise ReleaseError(f"`{' '.join(command[:3])}` failed: {result.stderr.decode().strip()}")
    return result.stdout


def committed_files(root: pathlib.Path, folder: str, revision: str = "HEAD") -> Mapping[pathlib.PurePosixPath, str]:
    """Map each file committed under a folder to its blob ID."""
    listing = run(root, "git", "ls-tree", "-r", "-z", revision, "--", folder).decode()
    entries = (entry.split("\t", 1) for entry in listing.split("\0") if entry)
    return {pathlib.PurePosixPath(name): details.split()[2] for details, name in entries}


def committed_chapters(root: pathlib.Path, revision: str = "HEAD") -> Mapping[str, ChapterState]:
    """Find every chapter with finished pages in a commit."""
    files = committed_files(root, "chapters", revision)
    pages: dict[str, list[release_manifest.Page]] = {}
    for path, blob in sorted(files.items()):
        match path.parts:
            case ("chapters", chapter_id, "finished-pages", name) if build_release.PAGE_NUM_RE.match(name):
                pages.setdefault(chapter_id, []).append(release_manifest.Page(name, blob))
    return {
        chapter_id: ChapterState(
            chapter_id,
            tuple(found),
            approved=pathlib.PurePosixPath("chapters", chapter_id, "APPROVED") in files,
        )
        for chapter_id, found in pages.items()
    }


def write_blob(root: pathlib.Path, blob: str, target: pathlib.Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(run(root, "git", "cat-file", "blob", blob))


def write_shared_files(root: pathlib.Path, staging: pathlib.Path) -> None:
    """Copy the committed cover and book plans into the staging folder."""
    for folder in ("comic-plan.json", "plans", str(COVER)):
        for path, blob in committed_files(root, folder).items():
            if pathlib.Path(path) in {COVER, *PLAN_PATHS}:
                write_blob(root, blob, staging / path)


def fingerprint(*parts: object) -> str:
    return hashlib.sha256(json.dumps([RENDER_VERSION, *parts]).encode()).hexdigest()


def volumes(plans: Sequence[build_release.BookPlan]) -> tuple[build_release.BookPlan, ...]:
    """Return each book, followed by the omnibus of all of them."""
    everything = tuple(chapter for plan in plans for chapter in plan.chapters)
    return (*plans, build_release.BookPlan("omnibus", "Omnibus", everything))


def make_plan(
    root: pathlib.Path,
    staging: pathlib.Path,
    manifest: release_manifest.Manifest,
    only: Collection[str] = (),
    include_drafts: bool = False,
) -> Plan:
    """Work out which chapters changed and which volumes have to follow."""
    latest = manifest.latest()
    plans, chapter_index = build_release.load_book_plans(staging)
    current = committed_chapters(root)

    def chapter_parts(state: ChapterState) -> tuple[object, ...]:
        heading = build_release.chapter_heading(state.chapter_id, chapter_index.get(state.chapter_id))
        return (heading, tuple((page.name, page.blob) for page in state.pages))

    def next_version(artifact_id: str, draft: bool) -> int:
        if artifact_id in latest:
            return latest[artifact_id][1].version + 1
        return 0 if draft else 1

    def changed(artifact_id: str, new_fingerprint: str, draft: bool) -> bool:
        if artifact_id not in latest:
            return True
        previous = latest[artifact_id][1]
        newly_approved = previous.draft and not draft
        return newly_approved or previous.fingerprint != new_fingerprint

    changes = {
        chapter_id: state
        for chapter_id, state in current.items()
        if changed(chapter_id, fingerprint(chapter_parts(state)), draft=not state.approved)
    }
    if unchanged := sorted(set(only) - changes.keys()):
        raise ReleaseError(f"No committed changes to release for: {', '.join(unchanged)}")
    unapproved = sorted(chapter_id for chapter_id, state in changes.items() if not state.approved)
    if blocked := [chapter_id for chapter_id in unapproved if chapter_id in only and not include_drafts]:
        raise ReleaseError(f"Not approved: {', '.join(blocked)}. Use --include-drafts to release them as drafts.")

    selected = {
        chapter_id: state
        for chapter_id, state in changes.items()
        if (not only or chapter_id in only) and (state.approved or include_drafts)
    }
    planned = [
        Planned(
            id=chapter_id,
            kind=release_manifest.Kind.CHAPTER,
            version=next_version(chapter_id, draft=not state.approved),
            fingerprint=fingerprint(chapter_parts(state)),
            draft=not state.approved,
            pages=state.pages,
        )
        for chapter_id, state in selected.items()
    ]

    released = {
        artifact.id: artifact
        for _, artifact in latest.values()
        if artifact.kind is release_manifest.Kind.CHAPTER
    }
    states = {
        artifact.id: ChapterState(artifact.id, artifact.pages, approved=not artifact.draft)
        for artifact in released.values()
    } | selected
    versions = {artifact.id: artifact.version for artifact in (*released.values(), *planned)}
    cover = [str(blob) for blob in committed_files(root, str(COVER)).values()]

    books_available = sum(any(meta.chapter_id in states for meta in plan.chapters) for plan in plans)
    for volume in volumes(plans):
        is_omnibus = volume.slug == "omnibus"
        if is_omnibus and books_available < 2:
            continue  # It would have the same pages as the only book.
        included = [states[meta.chapter_id] for meta in volume.chapters if meta.chapter_id in states]
        if not included:
            continue
        volume_fingerprint = fingerprint(volume.title, cover, [chapter_parts(state) for state in included])
        draft = not all(state.approved for state in included)
        if changed(volume.slug, volume_fingerprint, draft):
            planned.append(
                Planned(
                    id=volume.slug,
                    kind=release_manifest.Kind.OMNIBUS if is_omnibus else release_manifest.Kind.BOOK,
                    version=next_version(volume.slug, draft),
                    fingerprint=volume_fingerprint,
                    draft=draft,
                    contents=tuple((state.chapter_id, versions[state.chapter_id]) for state in included),
                )
            )
    skipped = () if include_drafts else tuple(unapproved)
    return Plan(tuple(planned), states, skipped)


def describe(planned: Planned) -> str:
    draft = " (draft)" if planned.draft else ""
    contents = ", ".join(f"{chapter_id}-v{version}" for chapter_id, version in planned.contents)
    return f"{planned.id}-v{planned.version}{draft}" + (f": {contents}" if contents else "")


def artifact_title(planned: Planned, staging: pathlib.Path) -> str:
    plans, chapter_index = build_release.load_book_plans(staging)
    if planned.kind is release_manifest.Kind.CHAPTER:
        heading, subtitle = build_release.chapter_heading(planned.id, chapter_index.get(planned.id))
        return f"{heading}: {subtitle}"
    return next(volume.title for volume in volumes(plans) if volume.slug == planned.id)


def build_artifact(
    planned: Planned,
    staging: pathlib.Path,
    release_dir: pathlib.Path,
    built_at: datetime.datetime,
    fonts: build_release.FontConfig,
) -> release_manifest.Artifact:
    """Build one artifact in every format and give the files versioned names."""
    plans, chapter_index = build_release.load_book_plans(staging)
    formats = tuple(build_release.OutputFormat)
    stamp = build_release.BuildStamp(built_at, planned.version, describe(planned))
    if planned.kind is release_manifest.Kind.CHAPTER:
        built = build_release.build_chapter_release(
            staging, planned.id, chapter_index, staging / "built", formats, fonts, stamp
        )
    else:
        volume = next(volume for volume in volumes(plans) if volume.slug == planned.id)
        built = build_release.build_book_release(
            staging,
            volume,
            staging / "built",
            formats,
            fonts,
            cover_path=staging / COVER,
            include_galleries=False,
            stamp=stamp,
        )

    files: list[release_manifest.ReleaseFile] = []
    for path in built:
        target = release_dir / f"{path.stem}-v{planned.version}{path.suffix}"
        shutil.move(path, target)
        files.append(release_manifest.ReleaseFile(target.name, target.stat().st_size, file_hash(target)))
    return release_manifest.Artifact(
        id=planned.id,
        kind=planned.kind,
        version=planned.version,
        title=artifact_title(planned, staging),
        fingerprint=planned.fingerprint,
        draft=planned.draft,
        files=tuple(files),
        pages=planned.pages,
        contents=planned.contents,
    )


def write_cover(staging: pathlib.Path, target: pathlib.Path) -> None:
    """Save a copy of a volume's cover for the site, cropped to the shape of a page."""
    source = staging / COVER
    if not source.is_file():
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(source) as image:
        width = min(COVER_WIDTH, image.width)
        cover = ImageOps.fit(image.convert("RGB"), (width, width * 3 // 2), Image.Resampling.LANCZOS)
    cover.save(target, "JPEG", quality=82, optimize=True)


def file_hash(path: pathlib.Path) -> str:
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def next_tag(manifest: release_manifest.Manifest, now: datetime.datetime) -> str:
    """Name a release after its date, numbering any after the first that day."""
    day = now.strftime("%Y.%m.%d")
    used = {release.tag for release in manifest.releases}
    count = sum(tag == day or tag.startswith(f"{day}.") for tag in used)
    return day if not count else f"{day}.{count + 1}"


def release_title(plan: Plan, tag: str) -> str:
    issues = [artifact.id for artifact in plan.artifacts if artifact.kind is release_manifest.Kind.CHAPTER]
    if issues:
        return f"{tag}: {release_manifest.describe_issues(issues)}"
    return f"{tag}: {', '.join(artifact.id for artifact in plan.artifacts)}"


def release_body(release: release_manifest.Release) -> str:
    """Write the text shown on the GitHub release and in its notification."""
    lines = [release.notes, "", "| | Version | Contains |", "|---|---|---|"]
    for artifact in release.artifacts:
        contents = ", ".join(f"{chapter_id} v{version}" for chapter_id, version in artifact.contents)
        draft = " (draft)" if artifact.draft else ""
        lines.append(f"| {artifact.title} | v{artifact.version}{draft} | {contents} |")
    lines += ["", f"The latest version of everything is at {release_manifest.SITE_URL}"]
    return "\n".join(lines) + "\n"


def prepare(
    root: pathlib.Path,
    notes: str,
    only: Collection[str],
    include_drafts: bool,
    now: datetime.datetime,
) -> release_manifest.Release | None:
    """Build the next release and add it to the manifest. Return None if nothing changed."""
    if run(root, "git", "status", "--porcelain", "--", MANIFEST_NAME, str(COVERS_DIR)):
        raise ReleaseError(
            f"{MANIFEST_NAME} or {COVERS_DIR} has uncommitted changes, so a release is already prepared. "
            "Commit them, or restore them to start again."
        )
    manifest_path = root / MANIFEST_NAME
    manifest = release_manifest.load(manifest_path)
    with tempfile.TemporaryDirectory() as temporary:
        staging = pathlib.Path(temporary)
        write_shared_files(root, staging)
        plan = make_plan(root, staging, manifest, only, include_drafts)
        report_skipped(plan)
        if not plan.artifacts:
            return None
        for state in plan.chapters.values():
            for page in state.pages:
                write_blob(root, page.blob, staging / "chapters" / state.chapter_id / "finished-pages" / page.name)

        tag = next_tag(manifest, now)
        release_dir = root / "output/releases" / tag
        if release_dir.exists():
            shutil.rmtree(release_dir)
        release_dir.mkdir(parents=True)
        fonts = build_release.resolve_fonts()
        release = release_manifest.Release(
            tag=tag,
            date=now,
            title=release_title(plan, tag),
            notes=notes,
            artifacts=tuple(build_artifact(item, staging, release_dir, now, fonts) for item in plan.artifacts),
        )
        for item in plan.artifacts:
            if item.kind is not release_manifest.Kind.CHAPTER:
                write_cover(staging, root / COVERS_DIR / f"{item.id}.jpg")
    release_manifest.save(manifest.with_release(release), manifest_path)
    return release


def publish(root: pathlib.Path) -> release_manifest.Release:
    """Upload the newest release in the manifest, then refresh the index site."""
    if run(root, "git", "status", "--porcelain", "--", MANIFEST_NAME, str(COVERS_DIR)):
        raise ReleaseError(f"Commit and push {MANIFEST_NAME} and {COVERS_DIR} first.")
    manifest = release_manifest.load(root / MANIFEST_NAME)
    if not manifest.releases:
        raise ReleaseError("Nothing has been prepared.")
    head = run(root, "git", "rev-parse", "HEAD").decode().strip()
    remote = run(root, "git", "ls-remote", "origin", "refs/heads/main").decode().split()
    if not remote or remote[0] != head:
        raise ReleaseError("HEAD does not match origin/main. Merge and push before publishing.")

    remote_tags = {
        line.split("refs/tags/", 1)[1]
        for line in run(root, "git", "ls-remote", "--tags", "origin").decode().splitlines()
    }
    *earlier, release = manifest.releases
    if release.tag in remote_tags:
        raise ReleaseError(f"{release.tag} is already published.")
    if missing := [old.tag for old in earlier if old.tag not in remote_tags]:
        raise ReleaseError(f"Earlier releases were never published: {', '.join(missing)}")

    release_dir = root / "output/releases" / release.tag
    files = [(release_dir / file.name, file) for artifact in release.artifacts for file in artifact.files]
    for path, file in files:
        if not path.is_file() or file_hash(path) != file.sha256:
            raise ReleaseError(f"{path.relative_to(root)} is missing or does not match the prepared checksum.")

    # gh uploads to a hidden draft and publishes it at the end, so this sends one notification.
    run(
        root,
        "gh",
        "release",
        "create",
        release.tag,
        *(str(path) for path, _ in files),
        "--target",
        head,
        "--title",
        release.title,
        "--notes",
        release_body(release),
        *(("--prerelease",) if all(artifact.draft for artifact in release.artifacts) else ()),
    )
    try:
        run(root, "gh", "workflow", "run", PAGES_WORKFLOW, "--ref", "main")
    except ReleaseError as error:
        raise ReleaseError(
            f"{release.tag} was published, but the index site was not refreshed. {error}\n"
            f"Retry with: gh workflow run {PAGES_WORKFLOW} --ref main"
        ) from error
    return release


def report_skipped(plan: Plan) -> None:
    if plan.skipped:
        print(f"Skipping unapproved chapters: {', '.join(plan.skipped)} (--include-drafts to include them)")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--root", type=pathlib.Path, default=build_release.REPO_ROOT, help=argparse.SUPPRESS)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, summary in (("plan", "show what would be released"), ("prepare", "build and record a release")):
        command = commands.add_parser(name, help=summary)
        command.add_argument("chapters", nargs="*", metavar="CHAPTER_ID", help="limit the release to these chapters")
        command.add_argument("--include-drafts", action="store_true", help="include chapters without an APPROVED file")
        if name == "prepare":
            command.add_argument("--notes", required=True, help="what changed, for readers")
    commands.add_parser("publish", help="upload the prepared release")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    root: pathlib.Path = args.root.resolve()
    try:
        match args.command:
            case "plan":
                with tempfile.TemporaryDirectory() as temporary:
                    staging = pathlib.Path(temporary)
                    write_shared_files(root, staging)
                    manifest = release_manifest.load(root / MANIFEST_NAME)
                    plan = make_plan(root, staging, manifest, args.chapters, args.include_drafts)
                report_skipped(plan)
                print("\n".join(describe(item) for item in plan.artifacts) or "Nothing to release.")
            case "prepare":
                now = datetime.datetime.now(datetime.UTC).replace(microsecond=0)
                release = prepare(root, args.notes, args.chapters, args.include_drafts, now)
                if release is None:
                    print("Nothing to release.")
                else:
                    print(f"Prepared {release.tag} in output/releases/{release.tag}/")
                    print(f"Commit and push {MANIFEST_NAME} and {COVERS_DIR}, then run: make publish")
            case "publish":
                print(f"Published {publish(root).url}")
    except ReleaseError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
