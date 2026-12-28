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
import pathlib
import re
import subprocess
from typing import Final

from PIL import Image

import release_manifest

IMAGE_WIDTH: Final = 1400
IMAGE_QUALITY: Final = 80
WORKERS: Final = 4
IMAGE_NAME_RE: Final = re.compile(r"read/images/([0-9a-f]+\.webp)")

def image_path(blob: str) -> str:
    return f"read/images/{blob[:20]}.webp"


@dataclasses.dataclass(frozen=True)
class ComicPage:
    """A page of an issue. Page 0 is an issue's title page or a book's cover."""

    source: release_manifest.Artifact
    number: int
    blob: str = ""

    @property
    def is_cover(self) -> bool:
        return self.number == 0 and self.source.kind is release_manifest.Kind.BOOK

    @property
    def is_title(self) -> bool:
        return self.number == 0 and not self.is_cover

    @property
    def label(self) -> str:
        if self.number:
            return f"page {self.number}"
        return "cover" if self.is_cover else "title page"

    @property
    def path(self) -> str:
        """Where the page is, relative to the top of the site. An issue's pages are all on one HTML page."""
        if self.is_cover:
            return "index.html"
        return f"read/{self.source.id}/index.html{f'#p{self.number}' if self.number else ''}"

    @property
    def image(self) -> str:
        """Where its image is. The name follows the content, so caches never show an old page.

        Title pages are text, so theirs is empty.
        """
        if self.is_title:
            return ""
        if self.is_cover:
            return f"covers/{self.source.id}.jpg?v={self.source.version}"
        return image_path(self.blob)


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


def issue_order(artifact: release_manifest.Artifact) -> tuple[bool, str]:
    """Sort issues for reading. Later books use IDs like b3-ch01, which follow ch001."""
    return (not artifact.id.startswith("ch"), artifact.id)


def released_pages(manifest: release_manifest.Manifest, covers: Collection[str] = ()) -> tuple[ComicPage, ...]:
    """Return every current page in reading order, with each book's cover before its first issue.

    ``covers`` has the filenames of the covers that exist, such as ``book-1.jpg``.
    """
    artifacts = tuple(artifact for _, artifact in manifest.latest().values())
    issues = sorted(
        (artifact for artifact in artifacts if artifact.kind is release_manifest.Kind.CHAPTER), key=issue_order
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
        pages.append(ComicPage(issue, 0))
        pages.extend(ComicPage(issue, number, page.blob) for number, page in enumerate(issue.pages, start=1))
    return tuple(pages)


def write_image(repository: pathlib.Path, blob: str, target: pathlib.Path) -> tuple[int, int]:
    """Save a web-sized copy of a page, unless there is one already, and return its size."""
    if not target.exists():
        # In CI's partial clone, git downloads the blob from GitHub at this point.
        result = subprocess.run(("git", "cat-file", "blob", blob), cwd=repository, capture_output=True, check=False)
        if result.returncode:
            raise RuntimeError(f"Couldn't read released page {blob}: {result.stderr.decode().strip()}")
        with Image.open(io.BytesIO(result.stdout)) as source:
            page = source.convert("RGB")
        if page.width > IMAGE_WIDTH:
            height = round(page.height * IMAGE_WIDTH / page.width)
            page = page.resize((IMAGE_WIDTH, height), Image.Resampling.LANCZOS)
        # Rename at the end, so an interrupted build can't leave a broken image to be reused.
        partial = target.with_suffix(".partial")
        page.save(partial, "WEBP", quality=IMAGE_QUALITY)
        partial.replace(target)
    with Image.open(target) as image:
        return image.size


def write_images(
    repository: pathlib.Path, blobs: Collection[str], output_dir: pathlib.Path
) -> Mapping[str, tuple[int, int]]:
    """Make the images of these pages and return the size of each."""
    images = {image_path(blob): blob for blob in blobs}
    folder = output_dir / "read/images"
    folder.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(WORKERS) as pool:
        sizes = pool.map(lambda item: write_image(repository, item[1], output_dir / item[0]), images.items())
        return dict(zip(images, sizes, strict=True))


def remove_unused_images(output_dir: pathlib.Path) -> None:
    """Delete images from earlier builds that no HTML page in the site mentions."""
    used = {name for path in output_dir.rglob("*.html") for name in IMAGE_NAME_RE.findall(path.read_text("utf-8"))}
    for path in (output_dir / "read/images").glob("*.webp"):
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
