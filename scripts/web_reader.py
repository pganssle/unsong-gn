"""Build the pages that let people read the comic in a browser.

Every comic page gets its own HTML page, so any page can be linked to and
nothing depends on JavaScript. The images are made from the exact pages in the
latest release, which ``releases.json`` identifies by git blob. Work that has
been committed but not released can't appear here.
"""

from __future__ import annotations

from collections.abc import Collection, Mapping, Sequence
import concurrent.futures
import dataclasses
import html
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
STYLE: Final = """
:root { color-scheme: dark; --night: #0c1a2c; --gold: #e3bf72; --pale: #dfe6ee; --soft: #9dabba; }
* { box-sizing: border-box; }
body { margin: 0; background: #08111d; color: var(--pale); font: 16px/1.4 system-ui, sans-serif; }
a { color: inherit; }
a:focus-visible, summary:focus-visible { outline: 2px solid var(--gold); outline-offset: 2px; }
header, nav, main { max-width: 1000px; margin: 0 auto; }
header { display: flex; flex-wrap: wrap; gap: 0 1rem; align-items: baseline; padding: .6rem .75rem 0; }
header a { font: 600 1.4rem/1.2 "Iowan Old Style", "Palatino Linotype", Palatino, "Book Antiqua", serif;
  color: var(--gold); text-decoration: none; }
h1 { margin: 0; font-size: .95rem; font-weight: 400; }
nav { display: grid; grid-template-columns: 1fr auto 1fr; align-items: start; padding: .25rem 0; }
nav > a, nav > span, summary { padding: .6rem .5rem; white-space: nowrap; }
nav > a { color: var(--gold); font-weight: 600; text-decoration: none; }
nav > a:hover, summary:hover { text-decoration: underline; }
nav > span { color: var(--soft); opacity: .5; }
nav > :last-child { grid-column: 3; text-align: right; }
summary { cursor: pointer; text-align: center; font-variant-numeric: tabular-nums; }
details[open] { grid-column: 1 / -1; grid-row: 2; background: var(--night); padding: 0 .75rem .75rem; }
details ul { display: flex; flex-wrap: wrap; list-style: none; margin: 0; padding: .25rem 0; }
details li a { display: block; min-width: 2.75rem; padding: .5rem; text-align: center; }
details .issues { display: block; }
details .issues a { text-align: left; }
[aria-current] { color: var(--gold); font-weight: 600; text-decoration: none; }
/* The same design as the title pages build_release.py draws, in the same proportions. */
.title { display: block; container-type: inline-size; aspect-ratio: 2 / 3; background: #f6eede; color: #5c4424;
  text-align: center; text-decoration: none; font-family: "Liberation Serif", "Times New Roman", Times, serif; }
.title > span { display: block; height: 100%; padding: 60cqw 8.75cqw 0; background:
  linear-gradient(#f6eede, #f6eede) center / calc(100% - 12.9cqw) calc(100% - 12.9cqw) no-repeat,
  linear-gradient(#a8823a, #a8823a) center / calc(100% - 12.5cqw) calc(100% - 12.5cqw) no-repeat,
  linear-gradient(#f6eede, #f6eede) center / calc(100% - 10.7cqw) calc(100% - 10.7cqw) no-repeat,
  linear-gradient(#a8823a, #a8823a) center / calc(100% - 10cqw) calc(100% - 10cqw) no-repeat; }
.title b { display: block; margin-bottom: 3.5cqw; color: #261c12; font-size: 5.75cqw; line-height: 1.15; }
.title i { display: block; font-style: normal; font-size: max(3.25cqw, 1rem); line-height: 1.46; text-wrap: balance; }
.preview { color: var(--gold); }
main img { display: block; width: 100%; height: auto; background: var(--night); }
"""
# The arrow keys are the only thing that needs a script.
SCRIPT: Final = """
addEventListener("keydown", event => {
  if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
  const rel = {ArrowLeft: "prev", ArrowRight: "next"}[event.key];
  const link = rel && document.querySelector(`nav a[rel=${rel}]`);
  if (link) { event.preventDefault(); location.href = link.href; }
});
"""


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
        """Where the page is, relative to the top of the site."""
        return f"read/{self.source.id}/{self.number or 'cover'}.html"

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


def render_menu(page: ComicPage, pages: Sequence[ComicPage]) -> str:
    in_issue = [other for other in pages if other.source.id == page.source.id and not other.is_cover]
    numbers = "".join(
        f'<li><a href="../../{other.path}"{" aria-current=page" if other is page else ""}>{other.number or "Title"}</a></li>'
        for other in in_issue
    )
    issues = "".join(
        f'<li><a href="../../{other.path}"{" aria-current=true" if other.source.id == page.source.id else ""}>'
        f"{html.escape(other.source.title)}</a></li>"
        for other in pages
        if other.number == 0
    )
    summary = f"Page {page.number} of {len(in_issue) - 1}" if page.number else page.label.capitalize()
    return (
        f"<details><summary>{summary}</summary>"
        f'<ul>{numbers}</ul><ul class="issues">{issues}</ul></details>'
    )


def image_link(page: ComicPage, preview: Preview | None) -> str:
    """Return the path to a page's image from any page of the reader."""
    shared = preview.image_base if preview and page.blob else ""
    return f"../../{shared}{page.image}"


def render_art(page: ComicPage, size: tuple[int, int] | None, preview: Preview | None) -> str:
    if size is None:
        heading, _, subtitle = page.source.title.partition(": ")
        return f"<span><b>{html.escape(heading)}</b> <i>{html.escape(subtitle)}</i></span>"
    return (
        f'<img src="{image_link(page, preview)}" width="{size[0]}" height="{size[1]}" '
        f'alt="{html.escape(page.source.title)}, {page.label}">'
    )


def render_page(
    page: ComicPage,
    previous: ComicPage | None,
    following: ComicPage | None,
    pages: Sequence[ComicPage],
    size: tuple[int, int] | None,
    preview: Preview | None = None,
) -> str:
    def link(target: ComicPage | None, rel: str, text: str, issue_text: str, cover_text: str) -> str:
        if target is None:
            return f"<span>{text}</span>"
        if target.is_cover:
            label = cover_text
        else:
            same_part = target.source.id == page.source.id or (page.is_cover and rel == "next")
            label = text if same_part else issue_text
        return f'<a rel="{rel}" href="../../{target.path}">{label}</a>'

    title = html.escape(page.source.title)
    draft = " (draft)" if page.source.draft else ""
    nav = (
        f"{link(previous, 'prev', '← Previous', '← Previous issue', '← Cover')}"
        f"{render_menu(page, pages)}"
        f"{link(following, 'next', 'Next →', 'Next issue →', 'Next book →')}"
    )
    after = f"../../{following.path}" if following else "../../index.html"
    preload = f'<link rel="prefetch" as="image" href="{image_link(following, preview)}">' if following and following.image else ""
    head_tag = ""
    if preview:
        head_tag = '<meta name="robots" content="noindex">'
    elif page.image:
        head_tag = f'<meta property="og:image" content="{html.escape(release_manifest.SITE_URL + page.image)}">'
    notice = f'<span class="preview">Preview of #{preview.number}</span>' if preview else ""
    title_class = ' class="title"' if page.is_title else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}, {page.label} – Unsong</title>
<meta property="og:title" content="Unsong – {title}, {page.label}">
{head_tag}
{preload}
<style>{STYLE}</style>
</head>
<body>
<header><a href="../../index.html">Unsong</a><h1>{title}{draft}</h1>{notice}</header>
<nav aria-label="Pages, top">{nav}</nav>
<main><a{title_class} href="{after}">{render_art(page, size, preview)}</a></main>
<nav aria-label="Pages, bottom">{nav}</nav>
<script>{SCRIPT}</script>
</body>
</html>
"""


def build_reader(
    manifest: release_manifest.Manifest,
    repository: pathlib.Path,
    output_dir: pathlib.Path,
    covers: Collection[str] = (),
    preview: Preview | None = None,
) -> None:
    """Write the reader into ``read/``. Images from an earlier build are reused.

    The covers have to be in ``covers/`` already.
    """
    pages = released_pages(manifest, covers)
    image_root = output_dir / preview.image_base if preview else output_dir
    sizes = dict(write_images(repository, {page.blob for page in pages if page.blob}, image_root))
    for page in pages:
        if page.is_cover:
            with Image.open(output_dir / "covers" / f"{page.source.id}.jpg") as cover:
                sizes[page.image] = cover.size
    neighbors = zip((None, *pages), pages, (*pages[1:], None), strict=False)
    for previous, page, following in neighbors:
        target = output_dir / page.path
        target.parent.mkdir(parents=True, exist_ok=True)
        content = render_page(page, previous, following, pages, sizes.get(page.image), preview)
        target.write_text(content, encoding="utf-8")
