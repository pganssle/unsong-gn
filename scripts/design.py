"""Design A, Night: one page at a time on the cover's midnight blue, with a sidebar on the left."""

from __future__ import annotations

from collections.abc import Mapping
import html

import release_manifest
import site_model
import web_reader


def render(site: site_model.Site) -> Mapping[str, str]:
    """Return every HTML page of the site by its path."""
    return {
        "index.html": render_home(site),
        "archive.html": render_archive(site),
        **{page.path: render_page(site, page) for page in site.pages},
    }


def render_sidebar(site: site_model.Site, root: str, page: web_reader.ComicPage | None = None) -> str:
    issue = site.entry_of(page) if page and not page.is_cover else None
    book = site.book_of(issue.artifact) if issue else None
    if book is None:
        book = next((book for book in site.books if page and book.entry.artifact.id == page.source.id), None)
    book = book or (site.books[-1] if site.books else None)

    parts = [f'<a class="wordmark" href="{root}index.html">Unsong</a>']
    if issue:
        parts.append(
            f"<section><h2>{html.escape(issue.number)}</h2><p>{html.escape(issue.subtitle)}</p>"
            f'<p class="version">{site_model.render_version(issue)}</p>'
            f"<h3>Download this issue</h3>{site_model.render_downloads(issue)}</section>"
        )
    if book:
        title = html.escape(book.entry.artifact.title)
        # An issue's own downloads come first, so its book gets just one line.
        links = f'<p class="files">{site_model.render_file_links(book.entry)}</p>'
        files = links if issue else site_model.render_downloads(book.entry)
        parts.append(f"<section><h2>{title}</h2><h3>Download the book so far</h3>{files}</section>")
        current = issue.artifact.id if issue else ""
        items = "".join(
            f'<li><a href="{root}{web_reader.ComicPage(entry.artifact, 0).path}"'
            f'{" aria-current=true" if entry.artifact.id == current else ""}>'
            f"<b>{html.escape(entry.number.removeprefix('Issue '))}</b> <span>{html.escape(entry.subtitle)}</span></a></li>"
            for entry in book.issues
        )
        parts.append(f'<nav aria-label="Issues"><h3>Issues</h3><ol class="issues">{items}</ol></nav>')
    parts.append(
        f'<p class="more"><a href="{root}archive.html">Full index</a></p>'
        f'<p class="more">Follow by RSS: {site_model.render_feeds(site, root)}</p>'
        f'<p class="credit">An unofficial adaptation of <a href="{site_model.BOOK_URL}">Scott Alexander’s novel</a>.</p>'
    )
    return f'<aside id="downloads">{"".join(parts)}</aside>'


def render_home(site: site_model.Site) -> str:
    actions = ""
    cover = ""
    if site.pages and site.latest:
        first = site.pages[0]
        latest = web_reader.ComicPage(site.latest.artifact, 0)
        actions = (
            '<a class="entrance" data-continue hidden href="index.html">Continue: <b data-place-name></b></a>'
            f'<a class="button" href="{first.path}">Start reading</a>'
            f'<a class="entrance" href="{latest.path}">Latest: <b>{html.escape(site.latest.number)}</b> '
            f"{html.escape(site.latest.subtitle)}</a>"
        )
        if first.is_cover:
            cover = f'<a class="cover" href="{first.path}">{site.image(first, "")}</a>'
    else:
        actions = "<p>Nothing has been released yet.</p>"
    body = (
        f'<main class="home">{cover}<div><h1>Unsong</h1>'
        f'<p class="byline">A graphic novel of Scott Alexander’s book</p>'
        f"<p>{site_model.PREMISE}</p>{actions}</div></main>{render_sidebar(site, '')}"
    )
    return site_model.render_document(
        site, "index.html", "Unsong graphic novel", body, kind="front", image=site.pages[0] if site.pages else None
    )


def render_archive(site: site_model.Site) -> str:
    sections = []
    if site.omnibus:
        sections.append(
            f'<section id="omnibus"><h2>{html.escape(site.omnibus.artifact.title)}</h2>'
            f'<p class="version">{html.escape(site.omnibus.contents)}. {site_model.render_version(site.omnibus)}</p>'
            f'<p class="files">{site_model.render_file_links(site.omnibus)}</p></section>'
        )
    for book in site.books:
        rows = "".join(
            f'<li id="{entry.artifact.id}"><b>{html.escape(entry.number.removeprefix("Issue "))}</b>'
            f'<div><a href="{web_reader.ComicPage(entry.artifact, 0).path}">{html.escape(entry.subtitle)}</a>'
            f'<p class="version">{len(entry.artifact.pages)} pages. {site_model.render_version(entry)}</p></div>'
            f'<p class="files">{site_model.render_file_links(entry)}</p></li>'
            for entry in book.issues
        )
        cover = site.cover_of(book.entry)
        art = f'<a class="cover" href="{cover.path}">{site.image(cover, "")}</a>' if cover else ""
        sections.append(
            f'<section id="{book.entry.artifact.id}"><header>{art}<div><h2>{html.escape(book.entry.artifact.title)}</h2>'
            f'<p class="version">{html.escape(book.entry.contents)}. {site_model.render_version(book.entry)}</p>'
            f'<p class="files">{site_model.render_file_links(book.entry)}</p></div></header>'
            f'<ol class="rows">{rows}</ol></section>'
        )
    jumps = ""
    if len(site.books) > 1:
        links = " ".join(
            f'<a href="#{book.entry.artifact.id}">{html.escape(book.entry.artifact.title)}</a>' for book in site.books
        )
        jumps = f'<nav class="jumps" aria-label="Books">{links}</nav>'
    body = (
        f'<main class="archive"><h1>Full index</h1>{jumps}{"".join(sections)}<p class="version">'
        f'Older versions are on <a href="{release_manifest.REPOSITORY_URL}/releases">GitHub</a>.</p>'
        f"</main>{render_sidebar(site, '')}"
    )
    return site_model.render_document(site, "archive.html", "Full index – Unsong", body, kind="front")


def turn_label(page: web_reader.ComicPage, target: web_reader.ComicPage) -> str:
    """Name the page a link goes to, when it isn't simply the next one."""
    if target.is_cover:
        return html.escape(target.source.title)
    if target.source.id != page.source.id:
        return html.escape(target.source.title.partition(": ")[0])
    return ""


def render_turns(site: site_model.Site, page: web_reader.ComicPage, root: str, where: str) -> str:
    previous, following = site_model.neighbors(site, page)
    back = f'<a href="{root}index.html">Home</a>'
    if previous:
        back = f'<a rel="prev" href="{root}{previous.path}">← {turn_label(page, previous) or "Previous"}</a>'
    forward = f'<a href="{root}archive.html">Full index</a>'
    if following:
        forward = f'<a rel="next" href="{root}{following.path}">{turn_label(page, following) or "Next"} →</a>'
    middle = f"<span>{page.label.capitalize()}</span>"
    if not page.is_cover:
        pages = site.pages_of(site.entry_of(page))
        label = f"Page {page.number} of {len(pages) - 1}" if page.number else "Title page"
        middle = f"<details><summary>{label}</summary><ul>{site_model.page_numbers(pages, page, root)}</ul></details>"
    return f'<nav class="turns" aria-label="Pages, {where}">{back}{middle}{forward}</nav>'


def render_page(site: site_model.Site, page: web_reader.ComicPage) -> str:
    root = "../../"
    _, following = site_model.neighbors(site, page)
    after = f"{root}{following.path}" if following else f"{root}archive.html"
    number, _, title = page.source.title.partition(": ")
    if page.is_title:
        art = f'<a class="title" href="{after}"><span><b>{html.escape(number)}</b> <i>{html.escape(title)}</i></span></a>'
    else:
        art = f'<a class="art" href="{after}">{site.image(page, root, attributes="fetchpriority=high")}</a>'
    end = ""
    if following is None:
        end = (
            '<section class="end"><h2>You’re caught up</h2>'
            f"<p>This is the last page so far. Follow by RSS to hear about new ones: {site_model.render_feeds(site, root)}.</p>"
            f'<p><a href="{root}{site.pages[0].path}">Start again from the beginning</a></p></section>'
        )
    body = (
        f'<main><header class="slim"><a class="wordmark" href="{root}index.html">Unsong</a>'
        f'<a href="#downloads">Downloads</a></header>'
        f'<h1 class="unseen">{html.escape(page.source.title)}, {page.label}</h1>'
        f"{render_turns(site, page, root, 'top')}{art}{render_turns(site, page, root, 'bottom')}{end}</main>"
        f"{render_sidebar(site, root, page)}"
    )
    preload = ""
    if following and following.image:
        shared = site.preview.image_base if site.preview and following.blob else ""
        preload = f'<link rel="prefetch" as="image" href="{root}{shared}{following.image}">'
    return site_model.render_document(
        site,
        page.path,
        f"{page.source.title}, {page.label} – Unsong",
        body,
        kind="reader",
        place=page.source.title if page.is_cover else f"{number}, {page.label}",
        image=page,
        head=preload,
    )
