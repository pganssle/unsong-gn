#!/usr/bin/env python3
"""Build the GitHub Pages site from ``releases.json``.

Writes the pages that ``design.py`` renders, their images, and the RSS feeds
``chapters.xml``, ``books.xml`` and ``pages.xml``. Everything shows only the current version of each
chapter or volume. The files to download stay on GitHub Releases.

With ``--preview`` it builds a draft instead: the site as it would be if the
current commit were released, with the pages that changed since ``--base``.
"""

from __future__ import annotations

import argparse
from collections.abc import Collection, Mapping, Sequence
import dataclasses
import datetime
import email.utils
import html
import pathlib
import shutil
import sys
import tempfile
from typing import Final
import xml.etree.ElementTree as ET

import design
import publish_release
import release_manifest
import site_model
import web_reader

REPO_ROOT: Final = pathlib.Path(__file__).resolve().parents[1]
ATOM: Final = "http://www.w3.org/2005/Atom"
ASSETS_DIR: Final = REPO_ROOT / "site/assets"
MIME_TYPES: Final = {"epub": "application/epub+zip", "cbz": "application/vnd.comicbook+zip", "pdf": "application/pdf"}
CHANGES_STYLE: Final = """
:root { color-scheme: light dark; }
body { margin: 0; font: 16px/1.4 system-ui, sans-serif; }
main, .preview { max-width: 60rem; margin: 0 auto; padding: .75rem 1.25rem; }
h3, p { margin: 0 0 .5rem; font-size: 1rem; }
.pair { display: grid; grid-template-columns: 1fr 1fr; gap: .75rem; margin-bottom: 2rem; }
.pair h3 { grid-column: 1 / -1; }
.pair figure { margin: 0; }
.pair img { display: block; width: 100%; height: auto; }
"""


@dataclasses.dataclass(frozen=True)
class Feed:
    filename: str
    title: str
    description: str
    kinds: frozenset[release_manifest.Kind]


FEEDS: Final = (
    Feed(
        "chapters.xml",
        "Unsong graphic novel: issues",
        "New and revised issues.",
        frozenset({release_manifest.Kind.CHAPTER}),
    ),
    Feed(
        "books.xml",
        "Unsong graphic novel: books",
        "Compiled books and the omnibus, updated whenever an issue in them changes.",
        frozenset({release_manifest.Kind.BOOK, release_manifest.Kind.OMNIBUS}),
    ),
)


PAGES_FEED: Final = Feed(
    "pages.xml",
    "Unsong graphic novel: pages",
    "Every page, with new and redrawn ones first.",
    frozenset({release_manifest.Kind.CHAPTER}),
)


def current_entries(
    manifest: release_manifest.Manifest, kinds: Collection[release_manifest.Kind]
) -> tuple[site_model.Entry, ...]:
    return tuple(
        site_model.Entry(release, artifact) for release, artifact in manifest.latest().values() if artifact.kind in kinds
    )


def file_links(entry: site_model.Entry) -> str:
    return " ".join(
        f'<span><a href="{html.escape(entry.release.file_url(file))}">{file.format.upper()}</a> '
        f"({site_model.readable_size(file.size)})</span>"
        for file in entry.files
    )


def reader_path(issue: release_manifest.Artifact) -> str:
    return web_reader.ComicPage(issue, 0).path


def start_feed(feed: Feed, updated: datetime.datetime | None) -> tuple[ET.Element, ET.Element]:
    """Return a new RSS 2.0 document and the channel to put its items in."""
    ET.register_namespace("atom", ATOM)
    rss = ET.Element("rss", version="2.0")
    channel = ET.SubElement(rss, "channel")
    ET.SubElement(channel, "title").text = feed.title
    ET.SubElement(channel, "link").text = release_manifest.SITE_URL
    ET.SubElement(channel, "description").text = feed.description
    ET.SubElement(channel, "language").text = "en"
    ET.SubElement(
        channel,
        f"{{{ATOM}}}link",
        href=release_manifest.SITE_URL + feed.filename,
        rel="self",
        type="application/rss+xml",
    )
    if updated:
        ET.SubElement(channel, "lastBuildDate").text = email.utils.format_datetime(updated)
    return rss, channel


def finish_feed(rss: ET.Element) -> bytes:
    ET.indent(rss)
    return ET.tostring(rss, encoding="utf-8", xml_declaration=True) + b"\n"


@dataclasses.dataclass(frozen=True)
class PageHistory:
    """When a page's current image was first released, and whether it replaced another one."""

    released: datetime.datetime
    redrawn: bool


def page_histories(manifest: release_manifest.Manifest) -> Mapping[tuple[str, str], PageHistory]:
    """Find the history of every image, by issue ID and blob.

    A page that only moved to another number has the same image, so it doesn't count as new.
    """
    histories: dict[tuple[str, str], PageHistory] = {}
    names: set[tuple[str, str]] = set()
    for release in manifest.releases:
        for artifact in release.artifacts:
            for page in artifact.pages:
                redrawn = (artifact.id, page.name) in names
                histories.setdefault((artifact.id, page.blob), PageHistory(release.date, redrawn))
            names |= {(artifact.id, page.name) for page in artifact.pages}
    return histories


def render_pages_feed(manifest: release_manifest.Manifest) -> bytes:
    """Render a feed with one item for each page of the comic. A redrawn page is a new item."""
    histories = page_histories(manifest)
    pages = [page for page in web_reader.released_pages(manifest) if page.blob]
    # Pages released together are a second apart, so that readers keep them in order.
    dated = sorted(
        (
            (histories[page.source.id, page.blob].released + datetime.timedelta(seconds=place), page)
            for place, page in enumerate(pages)
        ),
        key=lambda pair: pair[0],
        reverse=True,
    )
    rss, channel = start_feed(PAGES_FEED, dated[0][0] if dated else None)
    for date, page in dated:
        issue = page.source.title.partition(": ")[0]
        redrawn = " (redrawn)" if histories[page.source.id, page.blob].redrawn else ""
        url = release_manifest.SITE_URL + page.path
        image = release_manifest.SITE_URL + page.image
        item = ET.SubElement(channel, "item")
        ET.SubElement(item, "title").text = f"{issue}, {page.label}{redrawn}"
        ET.SubElement(item, "link").text = url
        ET.SubElement(item, "guid", isPermaLink="false").text = (
            f"{release_manifest.REPOSITORY_URL}#{page.source.id}-{page.blob}"
        )
        ET.SubElement(item, "pubDate").text = email.utils.format_datetime(date)
        alt = html.escape(f"{page.source.title}, {page.label}")
        ET.SubElement(item, "description").text = (
            f'<p><a href="{html.escape(url)}"><img src="{html.escape(image)}" alt="{alt}"></a></p>'
        )
    return finish_feed(rss)


def render_feed(feed: Feed, manifest: release_manifest.Manifest) -> bytes:
    """Render a feed of files. A new version gets a new GUID, so readers show it as unread."""
    entries = sorted(current_entries(manifest, feed.kinds), key=lambda entry: entry.release.date, reverse=True)
    rss, channel = start_feed(feed, entries[0].release.date if entries else None)
    for entry in entries:
        artifact = entry.artifact
        item = ET.SubElement(channel, "item")
        draft = ", draft" if artifact.draft else ""
        ET.SubElement(item, "title").text = f"{artifact.title} (v{artifact.version}{draft})"
        read_url = release_manifest.SITE_URL + reader_path(artifact) if artifact.pages else ""
        ET.SubElement(item, "link").text = read_url or entry.release.url
        ET.SubElement(item, "guid", isPermaLink="false").text = f"{release_manifest.REPOSITORY_URL}#{artifact.label}"
        ET.SubElement(item, "pubDate").text = email.utils.format_datetime(entry.release.date)
        contents = f"<p>{html.escape(entry.contents)}</p>" if entry.contents else ""
        read_link = f'<p><a href="{html.escape(read_url)}">Read online</a></p>' if read_url else ""
        notes = html.escape(entry.release.notes.strip()).replace("\n", "<br>")
        ET.SubElement(item, "description").text = (
            f"<p>{notes}</p>{contents}{read_link}<p>{file_links(entry)}</p>"
        )
        # RSS allows one attachment per item. The description links to every format.
        preferred = entry.files[0]
        ET.SubElement(
            item,
            "enclosure",
            url=entry.release.file_url(preferred),
            length=str(preferred.size),
            type=MIME_TYPES[preferred.format],
        )
    return finish_feed(rss)


@dataclasses.dataclass(frozen=True)
class PageChange:
    """A finished page that a pull request adds or changes."""

    page: web_reader.ComicPage
    before: str
    """The blob of the page it replaces. Empty for a new page."""


@dataclasses.dataclass(frozen=True)
class Changes:
    pages: tuple[PageChange, ...]
    removed: tuple[str, ...]
    """Pages that no longer exist, such as ``Issue 3, page 7``."""

    @property
    def summary(self) -> str:
        new = sum(not change.before for change in self.pages)
        counts = ((len(self.pages) - new, "changed"), (new, "new"), (len(self.removed), "removed"))
        parts = [f"{count} page{'s' if count != 1 else ''} {what}" for count, what in counts if count]
        return ", ".join(parts) or "No finished pages changed"


def find_changes(repository: pathlib.Path, base: str, manifest: release_manifest.Manifest) -> Changes:
    """Compare the finished pages in the current commit with those in ``base``."""
    before = publish_release.committed_chapters(repository, base)
    after = publish_release.committed_chapters(repository)
    issues = {artifact.id: artifact for _, artifact in manifest.latest().values()}
    changed: list[PageChange] = []
    removed: list[str] = []
    for issue in sorted((issues[chapter_id] for chapter_id in after), key=web_reader.issue_order):
        old = {page.name: page.blob for page in before[issue.id].pages} if issue.id in before else {}
        new = {page.name: page.blob for page in after[issue.id].pages}
        # A page that only moved to another number has the same image, so it didn't change.
        gone = {name: blob for name, blob in old.items() if blob not in new.values()}
        changed += (
            PageChange(web_reader.ComicPage(issue, number, blob), gone.get(name, ""))
            for number, (name, blob) in enumerate(new.items(), start=1)
            if blob not in old.values()
        )
        heading = issue.title.partition(": ")[0]
        removed += (
            f"{heading}, page {number}"
            for number, (name, blob) in enumerate(old.items(), start=1)
            if name in gone and new.get(name, blob) in old.values()
        )
    for chapter_id in sorted(before.keys() - after.keys()):
        removed += (f"{chapter_id}, {page.name}" for page in before[chapter_id].pages)
    return Changes(tuple(changed), tuple(removed))


def preview_manifest(
    repository: pathlib.Path,
    published: Collection[str],
    covers_dir: pathlib.Path,
    now: datetime.datetime,
) -> release_manifest.Manifest:
    """Return what the manifest would be if the current commit were released, drafts included.

    Files that can't be downloaded yet are left out, and so are the tags of
    releases that aren't in ``published``. New covers are saved in ``covers_dir``.
    """
    manifest = release_manifest.load(repository / publish_release.MANIFEST_NAME)
    with tempfile.TemporaryDirectory() as temporary:
        staging = pathlib.Path(temporary)
        publish_release.write_shared_files(repository, staging)
        plan = publish_release.make_plan(repository, staging, manifest, include_drafts=True)
        artifacts = tuple(
            release_manifest.Artifact(
                id=planned.id,
                kind=planned.kind,
                version=planned.version,
                title=publish_release.artifact_title(planned, staging),
                fingerprint=planned.fingerprint,
                draft=planned.draft,
                files=(),
                pages=planned.pages,
                contents=planned.contents,
            )
            for planned in plan.artifacts
        )
        for planned in plan.artifacts:
            if planned.kind is not release_manifest.Kind.CHAPTER:
                publish_release.write_cover(staging, covers_dir / f"{planned.id}.jpg")
    releases = (
        release
        if release.tag in published
        else dataclasses.replace(
            release,
            tag="",
            artifacts=tuple(dataclasses.replace(artifact, files=()) for artifact in release.artifacts),
        )
        for release in manifest.releases
    )
    return release_manifest.Manifest((*releases, release_manifest.Release("", now, "", "", artifacts)))


def render_changes(changes: Changes, preview: web_reader.Preview) -> str:
    """Render the changed pages next to the ones they replace."""

    def figure(blob: str, caption: str, link: str = "") -> str:
        image = (
            f'<img src="{preview.image_base}{web_reader.image_path(blob)}" loading="lazy" '
            f'width="1400" height="2100" alt="{caption}">'
        )
        return f'<figure>{f'<a href="{link}">{image}</a>' if link else image}<figcaption class="meta">{caption}</figcaption></figure>'

    rows = "\n".join(
        f'<section class="pair"><h3><a href="{change.page.path}">'
        f"{html.escape(change.page.source.title)}, {change.page.label}</a></h3>"
        f'{figure(change.before, "Before") if change.before else ""}'
        f'{figure(change.page.blob, "After" if change.before else "New", change.page.path)}</section>'
        for change in changes.pages
    )
    removed = f"<p>Removed: {html.escape('; '.join(changes.removed))}</p>" if changes.removed else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>Changes in #{preview.number} – Unsong</title>
<style>{CHANGES_STYLE}</style>
</head>
<body>
<div class="preview"><p><a href="{preview.url}">#{preview.number}</a>: {html.escape(preview.title)}
· {changes.summary} · <a href="index.html">Preview the site</a></p></div>
<main>
{removed}
{rows}
</main>
</body>
</html>
"""


def write_pages(site: site_model.Site, output_dir: pathlib.Path) -> None:
    shutil.copytree(ASSETS_DIR, output_dir / "assets", dirs_exist_ok=True)
    for path, content in design.render(site).items():
        target = output_dir / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")


def build_site(
    manifest: release_manifest.Manifest,
    output_dir: pathlib.Path,
    covers_dir: pathlib.Path | None = None,
    repository: pathlib.Path = REPO_ROOT,
) -> None:
    """Build the public site. Images left by earlier builds are kept for reuse."""
    cover_names = copy_covers(covers_dir, output_dir)
    pages, sizes = web_reader.make_images(manifest, repository, output_dir, cover_names)
    write_pages(site_model.Site(manifest, pages, sizes), output_dir)
    for feed in FEEDS:
        (output_dir / feed.filename).write_bytes(render_feed(feed, manifest))
    (output_dir / PAGES_FEED.filename).write_bytes(render_pages_feed(manifest))


def build_preview(
    preview: web_reader.Preview,
    base: str,
    published: Collection[str],
    output_dir: pathlib.Path,
    repository: pathlib.Path = REPO_ROOT,
) -> Changes:
    """Build a draft of the site from the current commit and return what changed since ``base``."""
    now = datetime.datetime.now(datetime.UTC)
    with tempfile.TemporaryDirectory() as temporary:
        covers_dir = pathlib.Path(temporary)
        for path in (repository / publish_release.COVERS_DIR).glob("*.jpg"):
            shutil.copyfile(path, covers_dir / path.name)
        manifest = preview_manifest(repository, published, covers_dir, now)
        cover_names = copy_covers(covers_dir, output_dir)
    changes = find_changes(repository, base, manifest)
    pages, sizes = web_reader.make_images(manifest, repository, output_dir, cover_names, preview)
    write_pages(site_model.Site(manifest, pages, sizes, preview, changes.summary), output_dir)
    if changes.pages or changes.removed:
        blobs = {blob for change in changes.pages for blob in (change.before, change.page.blob) if blob}
        web_reader.write_images(repository, blobs, output_dir / preview.image_base)
        (output_dir / "changes.html").write_text(render_changes(changes, preview), encoding="utf-8")
    return changes


def copy_covers(covers_dir: pathlib.Path | None, output_dir: pathlib.Path) -> frozenset[str]:
    """Copy the covers into the site and return their filenames."""
    output_dir.mkdir(parents=True, exist_ok=True)
    covers = tuple(sorted(covers_dir.glob("*.jpg"))) if covers_dir is not None else ()
    for path in covers:
        (output_dir / "covers").mkdir(exist_ok=True)
        shutil.copyfile(path, output_dir / "covers" / path.name)
    return frozenset(path.name for path in covers)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--manifest", type=pathlib.Path, default=REPO_ROOT / "releases.json")
    parser.add_argument("--covers", type=pathlib.Path, default=REPO_ROOT / "site/covers")
    parser.add_argument("--repository", type=pathlib.Path, default=REPO_ROOT, help="where to read released pages from")
    parser.add_argument("--output-dir", type=pathlib.Path, default=REPO_ROOT / "output/site")
    draft = parser.add_argument_group("previewing a pull request")
    draft.add_argument("--preview", type=int, metavar="NUMBER", help="build a draft for this pull request")
    draft.add_argument("--title", default="", help="the pull request's title")
    draft.add_argument("--base", default="origin/main", help="the commit to compare pages with")
    draft.add_argument("--image-base", default="", help="path from the output folder to a site to share images with")
    args = parser.parse_args(argv)
    manifest = release_manifest.load(args.manifest)
    if args.preview is None:
        build_site(manifest, args.output_dir, args.covers, args.repository)
        web_reader.remove_unused_images(args.output_dir)
    else:
        preview = web_reader.Preview(args.preview, args.title, args.image_base)
        published = {release.tag for release in manifest.releases}
        print(build_preview(preview, args.base, published, args.output_dir, args.repository).summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
