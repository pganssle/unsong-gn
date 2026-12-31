"""Work out the pages of the comic and make web-sized images of them.

The images are made from the exact pages in the
latest release, which ``releases.json`` identifies by git blob. Work that has
been committed but not released can't appear here.
"""

from __future__ import annotations

from collections.abc import Collection, Mapping
import concurrent.futures
import dataclasses
import io
import itertools
import os
import pathlib
import re
import subprocess
import threading
from typing import Final

from PIL import Image

import release_manifest

IMAGE_WIDTH: Final = 1400
WORKERS: Final = 4
DOWNLOADS: Final = 32
"""How many pages to download from GitHub at once. They're about 7 MB each."""
IMAGE_NAME_RE: Final = re.compile(r"read/images/([0-9a-f]+(?:-art|-thumb)?\.webp)")


@dataclasses.dataclass(frozen=True)
class ImageKind:
    suffix: str
    quality: int
    width: int = IMAGE_WIDTH


FINISHED: Final = ImageKind("", 80)
ART: Final = ImageKind("-art", 60)
"""Clean art, which is only the background while somebody edits the lettering, so it can be smaller."""
THUMB: Final = ImageKind("-thumb", 60, 160)
"""For the review tool's list of pages."""


def image_path(blob: str, kind: ImageKind = FINISHED) -> str:
    return f"read/images/{blob[:20]}{kind.suffix}.webp"


def web_size(width: int, height: int, kind: ImageKind = FINISHED) -> tuple[int, int]:
    """Return the size of the web copy of a picture."""
    if width <= kind.width:
        return width, height
    return kind.width, round(height * kind.width / width)


@dataclasses.dataclass(frozen=True)
class ComicPage:
    """A page of an issue, or a book's cover, which is page 0."""

    source: release_manifest.Artifact
    number: int
    blob: str = ""

    @property
    def is_cover(self) -> bool:
        return self.number == 0

    @property
    def label(self) -> str:
        return f"page {self.number}" if self.number else "cover"

    @property
    def path(self) -> str:
        """Where the page is, relative to the top of the site."""
        return f"read/{self.source.id}/{self.number or 'cover'}.html"

    @property
    def image(self) -> str:
        """Where its image is. The name follows the content, so caches never show an old page."""
        if self.is_cover:
            return f"covers/{self.source.id}.jpg?v={self.source.version}"
        return image_path(self.blob)


def issue_path(issue: release_manifest.Artifact) -> str:
    """Where an issue starts, relative to the top of the site."""
    return ComicPage(issue, 1).path


@dataclasses.dataclass(frozen=True)
class Preview:
    """A pull request that a draft of the site is built for."""

    number: int
    title: str
    image_base: str = ""
    """The path from the draft to the folder whose ``read/images`` it shares."""

    @property
    def url(self) -> str:
        return f"{release_manifest.REPOSITORY_URL}/pull/{self.number}"


def reading_order(issue_id: str) -> tuple[bool, str]:
    """Sort issues for reading. Later books use IDs like b3-ch01, which follow ch001."""
    return (not issue_id.startswith("ch"), issue_id)


def issue_order(artifact: release_manifest.Artifact) -> tuple[bool, str]:
    return reading_order(artifact.id)


def released_pages(manifest: release_manifest.Manifest, covers: Collection[str] = ()) -> tuple[ComicPage, ...]:
    """Return every current page in reading order, with each book's cover before its first issue.

    ``covers`` has the filenames of the covers that exist, such as ``book-1.jpg``.
    """
    artifacts = tuple(artifact for _, artifact in manifest.latest().values())
    issues = sorted(
        (artifact for artifact in artifacts if artifact.kind is release_manifest.Kind.CHAPTER),
        key=issue_order,
    )
    books = {
        artifact.contents[0][0]: artifact
        for artifact in artifacts
        if artifact.kind is release_manifest.Kind.BOOK and f"{artifact.id}.jpg" in covers
    }
    pages: list[ComicPage] = []
    for issue in issues:
        if issue.id in books:
            pages.append(ComicPage(books[issue.id], 0))
        pages.extend(ComicPage(issue, number, page.blob) for number, page in enumerate(issue.pages, start=1))
    return tuple(pages)


def prefetch(repository: pathlib.Path, blobs: Collection[str]) -> None:
    """Download the blobs that a partial clone, like CI's, doesn't have yet.

    Git would otherwise download each one when it's read, with a connection for each.
    """
    config = ("git", "config", "--name-only", "--get-regexp", r"^remote\..*\.promisor$")
    found = subprocess.run(config, cwd=repository, capture_output=True, text=True, check=False).stdout.split()
    if not found or not blobs:
        return
    listing = subprocess.run(
        ("git", "cat-file", "--batch-check"),
        cwd=repository,
        input="".join(f"{blob}\n" for blob in blobs),
        env={**os.environ, "GIT_NO_LAZY_FETCH": "1"},
        capture_output=True,
        text=True,
        check=False,
    )
    missing = [line.split()[0] for line in listing.stdout.splitlines() if line.endswith(" missing")]
    remote = found[0].removeprefix("remote.").removesuffix(".promisor")
    options = ("--no-tags", "--no-write-fetch-head", "--recurse-submodules=no", "--filter=blob:none", "--stdin")
    for batch in itertools.batched(missing, DOWNLOADS):
        # This is how git itself asks for them. If it fails, git tries again when the blob is read.
        subprocess.run(
            ("git", "-c", "fetch.negotiationAlgorithm=noop", "fetch", "--quiet", remote, *options),
            cwd=repository,
            input="".join(f"{blob}\n" for blob in batch),
            capture_output=True,
            text=True,
            check=False,
        )


def read_blob(repository: pathlib.Path, blob: str) -> bytes:
    result = subprocess.run(("git", "cat-file", "blob", blob), cwd=repository, capture_output=True, check=False)
    if result.returncode:
        raise RuntimeError(f"Couldn't read released page {blob}: {result.stderr.decode().strip()}")
    return result.stdout


def save_image(picture: bytes, target: pathlib.Path, kind: ImageKind = FINISHED) -> None:
    """Save a web-sized copy of a picture."""
    with Image.open(io.BytesIO(picture)) as source:
        page = source.convert("RGB")
    if (size := web_size(*page.size, kind)) != page.size:
        page = page.resize(size, Image.Resampling.LANCZOS)
    # Rename at the end, so an interrupted build can't leave a broken image to be reused.
    # Drafts built at the same time can both need an image, so each writes its own file.
    partial = target.with_suffix(f".{os.getpid()}-{threading.get_ident()}.partial")
    page.save(partial, "WEBP", quality=kind.quality)
    partial.replace(target)


def write_image(
    repository: pathlib.Path, blob: str, target: pathlib.Path, kind: ImageKind = FINISHED
) -> tuple[int, int]:
    """Save a web-sized copy of a page, unless there is one already, and return its size."""
    if not target.exists():
        save_image(read_blob(repository, blob), target, kind)
    with Image.open(target) as image:
        return image.size


def write_images(
    repository: pathlib.Path, blobs: Collection[str], output_dir: pathlib.Path, kind: ImageKind = FINISHED
) -> Mapping[str, tuple[int, int]]:
    """Make the images of these pages and return the size of each."""
    images = {image_path(blob, kind): blob for blob in blobs}
    (output_dir / "read/images").mkdir(parents=True, exist_ok=True)
    sizes: dict[str, tuple[int, int]] = {}
    with concurrent.futures.ThreadPoolExecutor(WORKERS) as pool:
        # In batches, so that making the first images doesn't wait for every download.
        for batch in itertools.batched(images.items(), DOWNLOADS):
            prefetch(repository, [blob for path, blob in batch if not (output_dir / path).exists()])
            results = pool.map(lambda item: write_image(repository, item[1], output_dir / item[0], kind), batch)
            sizes |= zip((path for path, _ in batch), results, strict=True)
    return sizes


def write_thumb(folder: pathlib.Path, blob: str) -> pathlib.Path:
    """Make a page's thumbnail from its web-sized image, which has to be there already."""
    target = folder / image_path(blob, THUMB)
    if not target.exists():
        save_image((folder / image_path(blob)).read_bytes(), target, THUMB)
    return target


def remove_unused_images(output_dir: pathlib.Path) -> None:
    """Delete images from earlier builds that nothing in the site mentions.

    Reviews list their images in JSON files.
    """
    used = {
        name
        for pattern in ("*.html", "*.json")
        for path in output_dir.rglob(pattern)
        for name in IMAGE_NAME_RE.findall(path.read_text("utf-8"))
    }
    for path in (output_dir / "read/images").iterdir():
        if path.name not in used:
            path.unlink()


def make_images(
    manifest: release_manifest.Manifest,
    repository: pathlib.Path,
    output_dir: pathlib.Path,
    covers: Collection[str] = (),
    preview: Preview | None = None,
) -> tuple[tuple[ComicPage, ...], Mapping[str, tuple[int, int]]]:
    """Make the image of every page, and return the pages and the images' sizes.

    Images from an earlier build are reused. The covers have to be in ``covers/`` already.
    """
    pages = released_pages(manifest, covers)
    image_root = output_dir / preview.image_base if preview else output_dir
    sizes = dict(write_images(repository, {page.blob for page in pages if page.blob}, image_root))
    for page in pages:
        if page.is_cover:
            with Image.open(output_dir / "covers" / f"{page.source.id}.jpg") as cover:
                sizes[page.image] = cover.size
    return pages, sizes
