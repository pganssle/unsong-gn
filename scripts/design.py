"""Design C, Bureau: the site as UNSONG's paperwork, in a folder with tabs and a form for requesting copies.

UNSONG is the story's own bureaucracy. This doesn't use the look or emblem of any real organization.
"""

from __future__ import annotations

from collections.abc import Mapping
import html
from typing import Final

import release_manifest
import site_model
import web_reader


def render(site: site_model.Site) -> Mapping[str, str]:
    """Return every HTML page of the site by its path."""
    return {
        "index.html": render_home(site),
        "archive.html": render_archive(site),
        **{page.path: render_page(site, page) for page in site.pages},
        **render_old_addresses(site),
    }


def render_old_addresses(site: site_model.Site) -> Mapping[str, str]:
    """Issues used to open with a title page, which feeds and links may still point to. Send those to page 1."""
    return {
        f"read/{issue.artifact.id}/cover.html": (
            f'<!DOCTYPE html>\n<html lang="en">\n<meta charset="utf-8">\n<title>{html.escape(issue.artifact.title)}</title>\n'
            '<meta http-equiv="refresh" content="0; url=1.html">\n'
            f'<a href="1.html">{html.escape(issue.artifact.title)}</a>\n</html>\n'
        )
        for issue in site.issues
    }


GITHUB_LOGO: Final = (
    '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="'
    "M6.766 11.328c-2.063-.25-3.516-1.734-3.516-3.656 0-.781.281-1.625.75-2.188-.203-.515-.172-1.609.063-2.062.625-.078 1.468.25 1.968.703.594-.187 1.219-.281 1.985-.281.765 0 1.39.094 1.953.265.484-.437 1.344-.765 1.969-.687.218.422.25 1.515.046 2.047.5.593.766 1.39.766 2.203 0 1.922-1.453 3.375-3.547 3.64.531.344.89 1.094.89 1.954v1.625c0 .468.391.734.86.547C13.781 14.359 16 11.53 16 8.03 16 3.61 12.406 0 7.984 0 3.563 0 0 3.61 0 8.031a7.88 7.88 0 0 0 5.172 7.422c.422.156.828-.125.828-.547v-1.25c-.219.094-.5.156-.75.156-1.031 0-1.64-.562-2.078-1.609-.172-.422-.36-.672-.719-.719-.187-.015-.25-.093-.25-.187 0-.188.313-.328.625-.328.453 0 .844.281 1.25.86.313.452.64.655 1.031.655s.641-.14 1-.5c.266-.265.47-.5.657-.656"
    '"/></svg>'
)
"""The ``mark-github-16`` icon from https://github.com/primer/octicons."""


def render_tabs(site: site_model.Site, root: str, current: str) -> str:
    """Render the folder's tabs. ``current`` is the path of the one that is open."""
    tabs = [("index.html", "Unsong")]
    if site.pages:
        tabs.append((site.pages[0].path, "Read"))
    tabs.append(("archive.html", "Full index"))
    links = "".join(
        f'<a href="{root}{path}"{" aria-current=page" if path == current else ""}'
        # The script points this one at the page the reader was on.
        f'{" data-resume" if label == "Read" else ""}>{label}</a>'
        for path, label in tabs
    )
    return (
        f'<nav class="tabs" aria-label="Site">{links}<a class="skip" href="#downloads">Downloads</a>'
        f'<a class="github" href="{release_manifest.REPOSITORY_URL}" aria-label="GitHub" title="GitHub">{GITHUB_LOGO}</a></nav>'
    )


def render_field(label: str, value: str) -> str:
    """Render a box of the form with a typed answer. ``value`` is HTML."""
    return f'<div class="field"><dt>{label}</dt><dd>{value}</dd></div>'


def render_form(site: site_model.Site, root: str, page: web_reader.ComicPage | None = None) -> str:
    issue = site.entry_of(page) if page and not page.is_cover else None
    book = (site.book_of(issue.artifact) if issue else None) or (site.books[-1] if site.books else None)
    parts = []
    if issue:
        parts.append(
            "<section><h2>Get this issue</h2><dl>"
            f"{render_field('Issue', html.escape(issue.number.removeprefix('Issue ')))}"
            f"{render_field('Title', html.escape(issue.subtitle))}"
            f"{render_field('Revision', site_model.render_version(issue))}</dl>"
            f"{site_model.render_downloads(issue)}</section>"
        )
    if book:
        parts.append(
            "<section><h2>Get the book so far</h2><dl>"
            f"{render_field('Book', html.escape(book.entry.artifact.title))}"
            f"{render_field('Contents', html.escape(book.entry.contents))}"
            f"{render_field('Revision', site_model.render_version(book.entry))}</dl>"
            f"{site_model.render_downloads(book.entry)}</section>"
        )
    parts.append(
        f"<section><h2>Be notified</h2><p>RSS for {site_model.render_feeds(site, root)}</p></section>"
        f'<p class="credit">An unofficial, non-commercial adaptation of '
        f'<a href="{site_model.BOOK_URL}">Scott Alexander’s novel</a>. '
        f'<a href="{release_manifest.REPOSITORY_URL}">Help out with the project on GitHub</a>.</p>'
    )
    return f'<aside class="form" id="downloads">{"".join(parts)}</aside>'


def render_home(site: site_model.Site) -> str:
    if not (site.pages and site.latest):
        main = f"<h1>Unsong</h1><p>{site_model.PREMISE}</p><p>Nothing has been released yet.</p>"
    else:
        opening = site.pages_of(site.latest)[0]
        recent = sorted(site.issues, key=lambda entry: entry.release.date, reverse=True)[:5]
        rows = "".join(
            f'<li><a href="{web_reader.issue_path(entry.artifact)}"><b>{html.escape(entry.number)}</b> '
            f"{html.escape(entry.subtitle)}</a> <span>{site_model.render_version(entry)}</span></li>"
            for entry in recent
        )
        main = (
            '<section class="lead"><div><p class="stamp">Latest</p>'
            f"<h1>{html.escape(site.latest.number)}</h1><p class=\"subject\">{html.escape(site.latest.subtitle)}</p>"
            f'<a class="button" href="{opening.path}">Read {html.escape(site.latest.number.lower())}</a></div>'
            f'<a class="photo" href="{opening.path}">{site.image(opening, "")}</a></section>'
            '<section class="intake"><h2>New here?</h2>'
            f"<p>{site_model.PREMISE}</p>"
            f'<p><a class="button" href="{site.pages[0].path}">Start at the beginning</a> '
            '<a data-continue hidden href="index.html">Continue from <b data-place-name></b></a></p></section>'
            f'<section class="log"><h2>Recently filed or revised</h2><ol>{rows}</ol></section>'
        )
    body = f'{render_tabs(site, "", "index.html")}<div class="folder"><main class="home">{main}</main>{render_form(site, "")}</div>'
    return site_model.render_document(
        site, "index.html", "Unsong graphic novel", body, kind="front", image=site.pages[0] if site.pages else None
    )


def render_archive(site: site_model.Site) -> str:
    sections = []
    volumes: list[tuple[site_model.Entry, tuple[site_model.Entry, ...]]] = []
    if site.omnibus:
        volumes.append((site.omnibus, ()))
    volumes += ((book.entry, book.issues) for book in site.books)
    for volume, issues in volumes:
        rows = "".join(
            f'<tr id="{entry.artifact.id}"><td>{html.escape(entry.number.removeprefix("Issue "))}</td>'
            f'<th scope="row"><a href="{web_reader.issue_path(entry.artifact)}">{html.escape(entry.subtitle)}</a></th>'
            f"<td>{len(entry.artifact.pages)} pages</td><td>{site_model.render_version(entry)}</td>"
            f'<td class="files">{site_model.render_file_links(entry)}</td></tr>'
            for entry in issues
        )
        table = ""
        if rows:
            table = (
                '<table><thead><tr><th scope="col">No.</th><th scope="col">Title</th><th scope="col">Length</th>'
                f'<th scope="col">Revision</th><th scope="col">Files</th></tr></thead><tbody>{rows}</tbody></table>'
            )
        cover = site.cover_of(volume)
        art = f'<a class="photo" href="{cover.path}">{site.image(cover, "")}</a>' if cover else ""
        sections.append(
            f'<section class="volume" id="{volume.artifact.id}"><header>{art}<div><h2>{html.escape(volume.artifact.title)}</h2>'
            f"<p>{html.escape(volume.contents)}. {site_model.render_version(volume)}</p>"
            f'<p class="files">{site_model.render_file_links(volume)}</p></div></header>{table}</section>'
        )
    jumps = ""
    if len(site.books) > 1:
        links = " ".join(
            f'<a href="#{book.entry.artifact.id}">{html.escape(book.entry.artifact.title)}</a>' for book in site.books
        )
        jumps = f'<nav class="jumps" aria-label="Books">{links}</nav>'
    body = (
        f'{render_tabs(site, "", "archive.html")}<div class="folder"><main class="archive" id="downloads"><h1>Full index</h1>'
        f'{jumps}{"".join(sections)}<p>Older revisions are on <a href="{release_manifest.REPOSITORY_URL}/releases">GitHub</a>.</p>'
        "</main></div>"
    )
    return site_model.render_document(site, "archive.html", "Full index – Unsong", body, kind="front")


def turn_label(page: web_reader.ComicPage, target: web_reader.ComicPage) -> str:
    """Name the page a link goes to, when it isn't simply the next one."""
    if target.is_cover or target.source.id != page.source.id:
        return html.escape(target.source.title.partition(": ")[0])
    return ""


def render_turns(site: site_model.Site, page: web_reader.ComicPage, root: str, where: str) -> str:
    previous, following = site_model.neighbors(site, page)
    back = f'<a class="turn" href="{root}index.html">Home</a>'
    if previous:
        back = f'<a class="turn" rel="prev" href="{root}{previous.path}">← {turn_label(page, previous) or "Previous"}</a>'
    forward = f'<a class="turn" href="{root}archive.html">Full index</a>'
    if following:
        forward = f'<a class="turn" rel="next" href="{root}{following.path}">{turn_label(page, following) or "Next"} →</a>'
    boxes = f"<span>{page.label.capitalize()}</span>"
    if not page.is_cover:
        pages = site.pages_of(site.entry_of(page))
        # Phones have no room for the numbers, and the form with the issue's title is below the page there.
        where_now = f"{html.escape(page.source.title.partition(': ')[0])}<br>Page {page.number} of {len(pages)}"
        boxes = f'<div><ol>{site_model.page_numbers(pages, page, root)}</ol><p class="where">{where_now}</p></div>'
    return f'<nav class="turns" aria-label="Pages, {where}">{back}{boxes}{forward}</nav>'


def render_page(site: site_model.Site, page: web_reader.ComicPage) -> str:
    root = "../../"
    _, following = site_model.neighbors(site, page)
    after = f"{root}{following.path}" if following else f"{root}archive.html"
    number = page.source.title.partition(": ")[0]
    art = f'<a class="art" href="{after}">{site.image(page, root, attributes="fetchpriority=high")}</a>'
    end = ""
    if following is None:
        end = (
            '<section class="end"><h2>End of file</h2>'
            f"<p>This is the last page so far. RSS will tell you about new ones: {site_model.render_feeds(site, root)}.</p>"
            f'<p><a href="{root}{site.pages[0].path}">Start again from the beginning</a></p></section>'
        )
    body = (
        f'{render_tabs(site, root, site.pages[0].path)}<div class="folder"><main>'
        f'<h1 class="unseen">{html.escape(page.source.title)}, {page.label}</h1>'
        f"{render_turns(site, page, root, 'top')}{art}{render_turns(site, page, root, 'bottom')}{end}</main>"
        f"{render_form(site, root, page)}</div>"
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
