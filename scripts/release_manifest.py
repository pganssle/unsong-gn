"""The record of everything that has been released, stored in ``releases.json``.

Each release is one update: the chapters that changed, plus every book volume
that contains them. Files are versioned separately, so one release can hold
version 2 of chapter 1 alongside version 7 of Book I.

This module only uses the standard library, so the index site can be built
without installing anything.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
import dataclasses
import datetime
import enum
import itertools
import json
import pathlib
import re
from typing import Any, Final

REPOSITORY_URL: Final = "https://github.com/pganssle/unsong-gn"
SITE_URL: Final = "https://pganssle.github.io/unsong-gn/"


class Kind(enum.StrEnum):
    CHAPTER = "chapter"
    BOOK = "book"
    OMNIBUS = "omnibus"


@dataclasses.dataclass(frozen=True)
class Page:
    """A finished page, identified by the git blob holding its image."""

    name: str
    blob: str


@dataclasses.dataclass(frozen=True)
class ReleaseFile:
    name: str
    size: int
    sha256: str

    @property
    def format(self) -> str:
        return pathlib.PurePath(self.name).suffix.removeprefix(".")


@dataclasses.dataclass(frozen=True)
class Artifact:
    """One version of a chapter, a book, or the omnibus."""

    id: str
    kind: Kind
    version: int
    title: str
    fingerprint: str
    draft: bool
    files: tuple[ReleaseFile, ...]
    pages: tuple[Page, ...] = ()
    """The pages in a chapter. Empty for books."""
    contents: tuple[tuple[str, int], ...] = ()
    """The ``(chapter id, version)`` pairs in a book. Empty for chapters."""

    @property
    def label(self) -> str:
        return f"{self.id}-v{self.version}"


@dataclasses.dataclass(frozen=True)
class Release:
    tag: str
    date: datetime.datetime
    title: str
    notes: str
    artifacts: tuple[Artifact, ...]

    @property
    def url(self) -> str:
        return f"{REPOSITORY_URL}/releases/tag/{self.tag}"

    def file_url(self, file: ReleaseFile) -> str:
        return f"{REPOSITORY_URL}/releases/download/{self.tag}/{file.name}"


@dataclasses.dataclass(frozen=True)
class Manifest:
    """All releases, oldest first."""

    releases: tuple[Release, ...] = ()

    def latest(self) -> Mapping[str, tuple[Release, Artifact]]:
        """Return the newest version of each artifact and the release holding it."""
        return {artifact.id: (release, artifact) for release in self.releases for artifact in release.artifacts}

    def with_release(self, release: Release) -> Manifest:
        return Manifest((*self.releases, release))


def describe_issues(chapter_ids: Sequence[str]) -> str:
    """Name a set of issues, such as ``Issues 1–6, 8``."""
    matches = [re.fullmatch(r"ch(\d+)", chapter_id) for chapter_id in chapter_ids]
    numbers = sorted(int(match[1]) for match in matches if match)
    if len(numbers) != len(chapter_ids):
        # Numbering restarts in some books, so numbers alone would be ambiguous.
        return f"{len(chapter_ids)} issue{'s' if len(chapter_ids) != 1 else ''}"
    # Consecutive numbers all differ from their position by the same amount.
    runs = [
        [number for _, number in run]
        for _, run in itertools.groupby(enumerate(numbers), key=lambda pair: pair[1] - pair[0])
    ]
    ranges = ", ".join(f"{run[0]}–{run[-1]}" if len(run) > 1 else str(run[0]) for run in runs)
    return f"Issue{'s' if len(numbers) > 1 else ''} {ranges}"


def _artifact_from_json(raw: Mapping[str, Any]) -> Artifact:
    return Artifact(
        id=raw["id"],
        kind=Kind(raw["kind"]),
        version=raw["version"],
        title=raw["title"],
        fingerprint=raw["fingerprint"],
        draft=raw["draft"],
        files=tuple(ReleaseFile(**file) for file in raw["files"]),
        pages=tuple(Page(name, blob) for name, blob in raw.get("pages", {}).items()),
        contents=tuple(raw.get("contents", {}).items()),
    )


def _artifact_to_json(artifact: Artifact) -> Mapping[str, Any]:
    raw: dict[str, Any] = {
        "id": artifact.id,
        "kind": artifact.kind.value,
        "version": artifact.version,
        "title": artifact.title,
        "fingerprint": artifact.fingerprint,
        "draft": artifact.draft,
        "files": [dataclasses.asdict(file) for file in artifact.files],
    }
    if artifact.pages:
        raw["pages"] = {page.name: page.blob for page in artifact.pages}
    if artifact.contents:
        raw["contents"] = dict(artifact.contents)
    return raw


def load(path: pathlib.Path) -> Manifest:
    """Read a manifest. A missing file means nothing has been released."""
    if not path.exists():
        return Manifest()
    raw = json.loads(path.read_text(encoding="utf-8"))
    return Manifest(
        tuple(
            Release(
                tag=entry["tag"],
                date=datetime.datetime.fromisoformat(entry["date"]),
                title=entry["title"],
                notes=entry["notes"],
                artifacts=tuple(_artifact_from_json(artifact) for artifact in entry["artifacts"]),
            )
            for entry in raw["releases"]
        )
    )


def save(manifest: Manifest, path: pathlib.Path) -> None:
    releases: Sequence[Mapping[str, Any]] = [
        {
            "tag": release.tag,
            "date": release.date.isoformat(),
            "title": release.title,
            "notes": release.notes,
            "artifacts": [_artifact_to_json(artifact) for artifact in release.artifacts],
        }
        for release in manifest.releases
    ]
    path.write_text(json.dumps({"releases": releases}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
