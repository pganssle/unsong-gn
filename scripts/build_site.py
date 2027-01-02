#!/usr/bin/env python3
"""Build the GitHub Pages site from ``releases.json``.

Writes the HTML pages rendered by ``design.py``, their web-sized images, and
the RSS feeds ``chapters.xml``, ``books.xml``, and ``pages.xml``. Only the
current version of each chapter or volume is shown; downloadable release files
are hosted on GitHub Releases.

With ``--preview``, builds a preview of the site as it would look if the
current commit were released, along with the review tool for pages changed
since ``--base``.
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
import review_app
import review_data
import site_model
import web_reader

REPO_ROOT: Final = pathlib.Path(__file__).resolve().parents[1]
ATOM: Final = "http://www.w3.org/2005/Atom"
ASSETS_DIR: Final = REPO_ROOT / "site/assets"
BUILD_CACHE: Final = REPO_ROOT / "output/review-build"
"""Where the review tool's compiled parts are kept."""
MIME_TYPES: Final = {"epub": "application/epub+zip", "cbz": "application/vnd.comicbook+zip", "pdf": "application/pdf"}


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
    "Every page, newest and redrawn pages first.",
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


def start_feed(feed: Feed, updated: datetime.datetime | None) -> tuple[ET.Element, ET.Element]:
    """Create a new RSS 2.0 document and return ``(rss, channel)``."""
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
        read_url = release_manifest.SITE_URL + web_reader.issue_path(artifact) if artifact.pages else ""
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


@dataclasses.dataclass(frozen=True)
class Draft:
    """What the review tool shows about a pull request, besides its pages."""

    head: str = ""
    """The commit that was merged into the target branch. Only this one can be linked to."""
    target: str = ""
    """The tip of the branch that it targets."""
    main: str = ""
    head_label: str = ""
    base_label: str = ""
    reviewed: tuple[str, ...] = ()
    """Earlier commits of the pull request that the review tool can compare with."""


def write_review(
    preview: web_reader.Preview,
    base: str,
    output_dir: pathlib.Path,
    repository: pathlib.Path,
    draft: Draft,
    build_cache: pathlib.Path,
) -> review_data.Comparison:
    """Write the review tool as ``changes.html``, unless no page changed. Return the changes."""
    head = review_data.resolve(repository, "HEAD")
    comparison = review_data.compare(
        review_data.snapshot(repository, base, draft.base_label),
        review_data.snapshot(repository, head, draft.head_label or f"#{preview.number}"),
    )
    if not comparison.pages:
        return comparison
    apps = output_dir / preview.image_base / "review-app"
    sources = review_app.Sources.at(repository, head)
    app = review_app.build(sources, build_cache, apps)

    def public(*commits: str) -> tuple[review_data.Snapshot, ...]:
        return tuple(review_data.snapshot(repository, commit) for commit in dict.fromkeys(commits) if commit)

    review_data.write_files(
        repository,
        comparison,
        review_data.Context(
            pull=review_data.PullRequest(preview.number, preview.title),
            image_base=preview.image_base,
            site="index.html",
            engine_error=app.engine_error,
        ),
        review_data.issue_titles(repository, head),
        output_dir,
        (public(draft.target, draft.main), public(draft.head, draft.target, draft.main)),
        public(*draft.reviewed),
    )
    page = review_app.render_page(
        sources,
        f"Changes in #{preview.number} – Unsong",
        f"{preview.image_base}review-app/{app.key}/",
        "review.json",
    )
    (output_dir / "changes.html").write_text(page, encoding="utf-8")
    return comparison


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
    draft: Draft = Draft(),
    build_cache: pathlib.Path = BUILD_CACHE,
) -> review_data.Comparison:
    """Build a draft of the site from the current commit and return what changed since ``base``."""
    now = datetime.datetime.now(datetime.UTC)
    with tempfile.TemporaryDirectory() as temporary:
        covers_dir = pathlib.Path(temporary)
        for path in (repository / publish_release.COVERS_DIR).glob("*.jpg"):
            shutil.copyfile(path, covers_dir / path.name)
        manifest = preview_manifest(repository, published, covers_dir, now)
        cover_names = copy_covers(covers_dir, output_dir)
    pages, sizes = web_reader.make_images(manifest, repository, output_dir, cover_names, preview)
    changes = write_review(preview, base, output_dir, repository, draft, build_cache)
    write_pages(site_model.Site(manifest, pages, sizes, preview, changes.summary), output_dir)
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
    draft.add_argument("--pull-head", default="", help="the newest commit of the pull request, to link to")
    draft.add_argument("--pull-base", default="", help="the newest commit of the branch it targets")
    draft.add_argument("--main", default="", help="the commit of main that both were merged into")
    draft.add_argument("--head-label", default="", help="the pull request's branch")
    draft.add_argument("--base-label", default="", help="the branch it targets")
    draft.add_argument("--build-cache", type=pathlib.Path, default=BUILD_CACHE, help="where to keep the compiled review tool")
    draft.add_argument("--reviewed", action="append", default=[], help="an earlier commit that was reviewed (repeatable)")
    args = parser.parse_args(argv)
    manifest = release_manifest.load(args.manifest)
    if args.preview is None:
        build_site(manifest, args.output_dir, args.covers, args.repository)
        web_reader.remove_unused_images(args.output_dir)
    else:
        preview = web_reader.Preview(args.preview, args.title, args.image_base)
        published = {release.tag for release in manifest.releases}
        details = Draft(args.pull_head, args.pull_base, args.main, args.head_label, args.base_label, tuple(args.reviewed))
        changes = build_preview(
            preview, args.base, published, args.output_dir, args.repository, details, args.build_cache
        )
        print(changes.summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
