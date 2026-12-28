"""What the site's pages are made from, and the pieces of HTML that don't depend on its design."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
import dataclasses
import html
from typing import Final

import release_manifest
import web_reader

FORMATS: Final = {
    "epub": "for e-readers and phones",
    "pdf": "for computers and printing",
    "cbz": "for comic reader apps",
}
"""Every format in the order to offer it, with a hint for people who don't know it."""
FEED_LINKS: Final = (("pages.xml", "pages"), ("chapters.xml", "issues"), ("books.xml", "books"))
BOOK_URL: Final = "https://unsongbook.com/"
DESCRIPTION: Final = "An unofficial, non-commercial graphic novel of Scott Alexander's Unsong. Read it free online or download it."

PREMISE: Final = (
    "In 1968, Apollo 8 crashed into the crystal sphere surrounding the world, and the laws of physics began giving "
    "way to the laws of kabbalah. In 2017, Aaron Smith-Teller works in a sweatshop, reading out nonsense words in the "
    "hope that one of them is a Name of God."
)


@dataclasses.dataclass(frozen=True)
class Entry:
    """The current version of an artifact and the release it came from."""

    release: release_manifest.Release
    artifact: release_manifest.Artifact

    @property
    def files(self) -> tuple[release_manifest.ReleaseFile, ...]:
        return tuple(sorted(self.artifact.files, key=lambda file: tuple(FORMATS).index(file.format)))

    @property
    def number(self) -> str:
        """The first half of an issue's title, such as ``Issue 6``."""
        return self.artifact.title.partition(": ")[0]

    @property
    def subtitle(self) -> str:
        return self.artifact.title.partition(": ")[2]

    @property
    def contents(self) -> str:
        if not self.artifact.contents:
            return ""
        return release_manifest.describe_issues([chapter_id for chapter_id, _ in self.artifact.contents])


@dataclasses.dataclass(frozen=True)
class Book:
    """A book and its released issues, in reading order."""

    entry: Entry
    issues: tuple[Entry, ...]


@dataclasses.dataclass(frozen=True)
class Site:
    manifest: release_manifest.Manifest
    pages: tuple[web_reader.ComicPage, ...]
    sizes: Mapping[str, tuple[int, int]]
    """The size of each image, by its path."""
    preview: web_reader.Preview | None = None
    changes: str = ""
    """What a previewed pull request changes. Empty for the public site."""

    def entries(self, kind: release_manifest.Kind) -> tuple[Entry, ...]:
        found = (Entry(*pair) for pair in self.manifest.latest().values() if pair[1].kind is kind)
        return tuple(sorted(found, key=lambda entry: web_reader.issue_order(entry.artifact)))

    @property
    def issues(self) -> tuple[Entry, ...]:
        return self.entries(release_manifest.Kind.CHAPTER)

    @property
    def omnibus(self) -> Entry | None:
        return next(iter(self.entries(release_manifest.Kind.OMNIBUS)), None)

    @property
    def books(self) -> tuple[Book, ...]:
        issues = {entry.artifact.id: entry for entry in self.issues}
        return tuple(
            Book(book, tuple(issues[issue_id] for issue_id, _ in book.artifact.contents if issue_id in issues))
            for book in self.entries(release_manifest.Kind.BOOK)
        )

    @property
    def latest(self) -> Entry | None:
        """The furthest issue in the story. The one released last may be a correction to an old one."""
        return self.issues[-1] if self.issues else None

    def book_of(self, issue: release_manifest.Artifact) -> Book | None:
        return next((book for book in self.books if any(entry.artifact.id == issue.id for entry in book.issues)), None)

    def entry_of(self, page: web_reader.ComicPage) -> Entry:
        return Entry(*self.manifest.latest()[page.source.id])

    def pages_of(self, entry: Entry) -> tuple[web_reader.ComicPage, ...]:
        """An issue's title page and pages, or a book's cover."""
        return tuple(page for page in self.pages if page.source.id == entry.artifact.id)

    def cover_of(self, entry: Entry) -> web_reader.ComicPage | None:
        return next((page for page in self.pages if page.is_cover and page.source.id == entry.artifact.id), None)

    def image(self, page: web_reader.ComicPage, root: str, *, alt: str | None = None, attributes: str = "") -> str:
        """Render a page's image. ``root`` is the path from the HTML page to the top of the site."""
        width, height = self.sizes[page.image]
        shared = self.preview.image_base if self.preview and page.blob else ""
        text = f"{page.source.title}, {page.label}" if alt is None else alt
        return (
            f'<img src="{root}{shared}{page.image}" width="{width}" height="{height}" '
            f'alt="{html.escape(text)}"{" " + attributes if attributes else ""}>'
        )


def readable_size(size: int) -> str:
    return f"{max(size / 1_000_000, 0.1):.1f} MB"


def render_downloads(entry: Entry) -> str:
    """Render a list of an entry's files that says what each is for."""
    if not entry.files:
        return '<p class="no-files">The files are made when this is released.</p>'
    items = "".join(
        f'<li><a href="{html.escape(entry.release.file_url(file))}"><b>{file.format.upper()}</b> '
        f"<span>{FORMATS[file.format]}</span> <small>{readable_size(file.size)}</small></a></li>"
        for file in entry.files
    )
    return f'<ul class="downloads">{items}</ul>'


def render_file_links(entry: Entry) -> str:
    """Render an entry's files on one line, for the full index."""
    return " ".join(
        f'<a href="{html.escape(entry.release.file_url(file))}">{file.format.upper()}'
        f" <small>{readable_size(file.size)}</small></a>"
        for file in entry.files
    )


def render_version(entry: Entry) -> str:
    draft = ", draft" if entry.artifact.draft else ""
    if not entry.release.tag:
        return f"Version {entry.artifact.version}{draft}, not released yet"
    date = f"{entry.release.date.day} {entry.release.date:%b %Y}"
    return (
        f'Version {entry.artifact.version}{draft}, <a href="{html.escape(entry.release.url)}">'
        f'<time datetime="{entry.release.date:%Y-%m-%d}">{date}</time></a>'
    )


def render_feeds(site: Site, root: str) -> str:
    """Link to the feeds. A pull request's draft has none of its own, so it links to the public ones."""
    base = release_manifest.SITE_URL if site.preview else root
    return ", ".join(f'<a href="{base}{path}">{name}</a>' for path, name in FEED_LINKS)


def render_banner(site: Site, root: str) -> str:
    """Render the notice at the top of a pull request's draft."""
    if not site.preview:
        return ""
    summary = html.escape(site.changes)
    if site.changes[:1].isdigit():
        summary = f'<a href="{root}changes.html">{summary}</a>'
    return (
        f'<p class="preview">Preview of <a href="{site.preview.url}">#{site.preview.number}</a>: '
        f"{html.escape(site.preview.title)} · {summary}</p>"
    )


def render_document(
    site: Site,
    path: str,
    title: str,
    body: str,
    *,
    kind: str,
    place: str = "",
    image: web_reader.ComicPage | None = None,
    head: str = "",
) -> str:
    """Wrap a page's content. ``place`` is what "Continue reading" calls it, for pages of the comic."""
    root = "../" * path.count("/")
    tags = [f'<meta name="description" content="{html.escape(DESCRIPTION)}">']
    if site.preview:
        tags.append('<meta name="robots" content="noindex">')
    else:
        url = release_manifest.SITE_URL + path.removesuffix("index.html")
        tags += [
            f'<link rel="canonical" href="{url}">',
            f'<meta property="og:title" content="{html.escape(title)}">',
            f'<meta property="og:url" content="{url}">',
            f'<meta property="og:type" content="{"article" if place else "website"}">',
        ]
        if image and image.image:
            tags.append(f'<meta property="og:image" content="{html.escape(release_manifest.SITE_URL + image.image)}">')
        tags += [
            f'<link rel="alternate" type="application/rss+xml" title="Unsong graphic novel: {name}" href="{root}{feed}">'
            for feed, name in FEED_LINKS
        ]
    tag_lines = "\n".join(tags)
    place_attribute = f' data-place="{html.escape(place)}"' if place else ""
    return f"""<!DOCTYPE html>
<html lang="en" data-root="{root or './'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
{tag_lines}
{head}
<link rel="stylesheet" href="{root}assets/style.css">
<script defer src="{root}assets/site.js"></script>
</head>
<body class="{kind}"{place_attribute}>
{render_banner(site, root)}
{body}
</body>
</html>
"""


def neighbors(
    site: Site, page: web_reader.ComicPage
) -> tuple[web_reader.ComicPage | None, web_reader.ComicPage | None]:
    index = site.pages.index(page)
    return (
        site.pages[index - 1] if index else None,
        site.pages[index + 1] if index + 1 < len(site.pages) else None,
    )


def page_numbers(pages: Sequence[web_reader.ComicPage], current: web_reader.ComicPage | None, root: str) -> str:
    """Render links to an issue's pages."""
    return "".join(
        f'<li><a href="{root}{page.path}"{" aria-current=page" if page == current else ""}>{page.number or "Title"}</a></li>'
        for page in pages
    )
