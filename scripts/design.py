"""Design B, Commentary: each issue is one long page, with notes in the margins like a page of Talmud."""

from __future__ import annotations

from collections.abc import Mapping
import html

import release_manifest
import site_model
import web_reader


def render(site: site_model.Site) -> Mapping[str, str]:
    """Return every HTML page of the site by its path."""
    issues = {f"read/{issue.artifact.id}/index.html": render_issue(site, issue) for issue in site.issues}
    return {
        "index.html": render_home(site),
        "archive.html": render_archive(site),
        **issues,
        **render_old_addresses(site),
    }


def render_old_addresses(site: site_model.Site) -> Mapping[str, str]:
    """Each page used to have its own address. Send those to the same page in its issue."""
    return {
        f"read/{page.source.id}/{page.number or 'cover'}.html": (
            f'<!DOCTYPE html>\n<html lang="en">\n<meta charset="utf-8">\n<title>{html.escape(page.source.title)}</title>\n'
            f'<meta http-equiv="refresh" content="0; url=../../{page.path}">\n'
            f'<a href="../../{page.path}">{html.escape(page.source.title)}, {page.label}</a>\n</html>\n'
        )
        for page in site.pages
    }


def render_contents(site: site_model.Site, root: str, issue: site_model.Entry | None = None) -> str:
    """Render the left margin: where you are and where else you could go."""
    book = (site.book_of(issue.artifact) if issue else None) or (site.books[-1] if site.books else None)
    pages = ""
    if issue:
        numbers = site_model.page_numbers(site.pages_of(issue)[1:], None, "")
        path = web_reader.ComicPage(issue.artifact, 0).path
        pages = f'<h2>Pages</h2><ul class="pages" data-pages>{numbers.replace(f"{path}#", "#")}</ul>'
    items = ""
    if book:
        items = "".join(
            f'<li><a href="{root}{web_reader.ComicPage(entry.artifact, 0).path}"'
            f'{" aria-current=true" if issue and entry.artifact.id == issue.artifact.id else ""}>'
            f"<b>{html.escape(entry.number.removeprefix('Issue '))}</b> <span>{html.escape(entry.subtitle)}</span></a></li>"
            for entry in book.issues
        )
        items = f'<h2>{html.escape(book.entry.artifact.title)}</h2><ol class="issues">{items}</ol>'
    return (
        f'<nav class="gloss contents" id="contents" aria-label="Contents">{pages}{items}'
        f'<p><a href="{root}archive.html">Full index</a></p></nav>'
    )


def render_files(site: site_model.Site, root: str, issue: site_model.Entry | None = None) -> str:
    """Render the right margin: files to keep."""
    book = (site.book_of(issue.artifact) if issue else None) or (site.books[-1] if site.books else None)
    parts = []
    if issue:
        parts.append(
            f"<h2>Download {html.escape(issue.number.lower())}</h2>{site_model.render_downloads(issue)}"
            f'<p class="version">{site_model.render_version(issue)}</p>'
        )
    if book:
        parts.append(
            f"<h2>Download the book so far</h2>{site_model.render_downloads(book.entry)}"
            f'<p class="version">{html.escape(book.entry.contents)}. {site_model.render_version(book.entry)}</p>'
        )
    parts.append(f"<h2>Follow</h2><p>RSS for {site_model.render_feeds(site, root)}</p>")
    return f'<aside class="gloss files-gloss" id="downloads">{"".join(parts)}</aside>'


def render_running_head(root: str, middle: str) -> str:
    return (
        f'<header class="running"><a href="{root}index.html">Unsong</a><span>{middle}</span>'
        f'<span class="skips"><a href="#contents">Contents</a> <a href="#downloads">Downloads</a></span></header>'
    )


def render_home(site: site_model.Site) -> str:
    """Open the comic itself: a title, then the first page."""
    comic = "<p>Nothing has been released yet.</p>"
    entrances = ""
    if site.issues and site.latest:
        first = site.issues[0]
        opening, *rest = site.pages_of(first)[1:]
        path = web_reader.ComicPage(first.artifact, 0).path
        latest = web_reader.ComicPage(site.latest.artifact, 0).path
        entrances = (
            '<p class="entrances"><a data-continue hidden href="index.html">Continue from <b data-place-name></b></a>'
            f'<a href="{latest}">Go to the latest, <b>{html.escape(site.latest.number.lower())}</b></a></p>'
        )
        onward = rest[0].path if rest else path
        comic = (
            f'<h2 class="begins">{html.escape(first.number)} <span>{html.escape(first.subtitle)}</span></h2>'
            f'<a class="art" href="{onward}">{site.image(opening, "")}</a>'
            f'<a class="onward" rel="next" href="{onward}">Keep reading</a>'
        )
    body = (
        f"{render_running_head('', 'A graphic novel of Scott Alexander’s book')}"
        f'<main><section class="incipit"><h1>Unsong</h1><p>{site_model.PREMISE}</p>{entrances}</section>{comic}</main>'
        f"{render_contents(site, '')}{render_files(site, '')}{render_colophon()}"
    )
    return site_model.render_document(
        site, "index.html", "Unsong graphic novel", body, kind="spread", image=site.pages[0] if site.pages else None
    )


def render_colophon() -> str:
    return (
        f'<footer>An unofficial, non-commercial adaptation of <a href="{site_model.BOOK_URL}">Scott Alexander’s novel</a>. '
        f'<a href="{release_manifest.REPOSITORY_URL}">Source and older versions on GitHub</a>.</footer>'
    )


def render_issue(site: site_model.Site, issue: site_model.Entry) -> str:
    root = "../../"
    issues = site.issues
    index = issues.index(issue)
    previous = issues[index - 1] if index else None
    following = issues[index + 1] if index + 1 < len(issues) else None
    pages = site.pages_of(issue)[1:]
    art = "".join(
        f'<figure id="p{page.number}" data-page="{html.escape(issue.number)}, {page.label}">'
        f"{site.image(page, root, attributes='fetchpriority=high' if page.number == 1 else 'loading=lazy')}"
        f'<figcaption><a href="#p{page.number}" aria-label="Link to page {page.number}">{page.number}</a></figcaption></figure>'
        for page in pages
    )
    before = ""
    if previous:
        path = web_reader.ComicPage(previous.artifact, 0).path
        before = f'<a class="before" rel="prev" href="{root}{path}">Previous: {html.escape(previous.number.lower())}</a>'
    if following:
        path = web_reader.ComicPage(following.artifact, 0).path
        after = (
            f'<a class="onward" rel="next" href="{root}{path}">Next: {html.escape(following.number.lower())} '
            f"<span>{html.escape(following.subtitle)}</span></a>"
        )
    else:
        after = (
            '<section class="end"><h2>You’re caught up</h2><p>This is the last issue so far. '
            f'New ones are announced by RSS: {site_model.render_feeds(site, root)}.</p>'
            f'<p><a href="{root}index.html">Back to the beginning</a></p></section>'
        )
    body = (
        f"{render_running_head(root, html.escape(site_title(site, issue)))}"
        f'<main><section class="incipit">{before}<h1>{html.escape(issue.number)}</h1>'
        f"<p>{html.escape(issue.subtitle)}</p></section>{art}{after}</main>"
        f"{render_contents(site, root, issue)}{render_files(site, root, issue)}{render_colophon()}"
    )
    title = web_reader.ComicPage(issue.artifact, 0)
    return site_model.render_document(
        site, title.path, f"{issue.artifact.title} – Unsong", body,
        kind="spread", place=issue.number, image=pages[0] if pages else None,
    )


def site_title(site: site_model.Site, issue: site_model.Entry) -> str:
    book = site.book_of(issue.artifact)
    return book.entry.artifact.title if book else ""


def render_archive(site: site_model.Site) -> str:
    sections = []
    volumes = [(site.omnibus, ())] if site.omnibus else []
    volumes += [(book.entry, book.issues) for book in site.books]
    for volume, issues in volumes:
        rows = "".join(
            f'<li id="{entry.artifact.id}"><a class="entry" href="{web_reader.ComicPage(entry.artifact, 0).path}">'
            f"<b>{html.escape(entry.number)}</b> <span>{html.escape(entry.subtitle)}</span></a>"
            f'<p class="version">{len(entry.artifact.pages)} pages. {site_model.render_version(entry)}</p>'
            f'<p class="files">{site_model.render_file_links(entry)}</p></li>'
            for entry in issues
        )
        cover = site.cover_of(volume)
        art = f'<div class="cover">{site.image(cover, "")}</div>' if cover else ""
        sections.append(
            f'<section class="volume" id="{volume.artifact.id}"><header>{art}<h2>{html.escape(volume.artifact.title)}</h2>'
            f'<p class="version">{html.escape(volume.contents)}. {site_model.render_version(volume)}</p>'
            f'<p class="files">{site_model.render_file_links(volume)}</p></header>'
            f"{f'<ol>{rows}</ol>' if rows else ''}</section>"
        )
    jumps = ""
    if len(site.books) > 1:
        links = " ".join(
            f'<a href="#{book.entry.artifact.id}">{html.escape(book.entry.artifact.title)}</a>' for book in site.books
        )
        jumps = f'<nav class="jumps" aria-label="Books">{links}</nav>'
    body = (
        '<header class="running"><a href="index.html">Unsong</a><span>Every issue and book</span><span></span></header>'
        f'<main class="archive"><h1>Full index</h1>{jumps}{"".join(sections)}</main>{render_colophon()}'
    )
    return site_model.render_document(site, "archive.html", "Full index – Unsong", body, kind="index")
