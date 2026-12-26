#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "pillow",
# ]
# ///
"""Build PDF, CBZ, and fixed-layout EPUB3 releases for the Unsong graphic novel.

Produces:
  - Per-chapter comic books in ``output/chapters/unsong-chNNN.{pdf,cbz,epub}``
  - Per-book graphic novel volumes in ``output/books/unsong-book-N.{pdf,cbz,epub}``

Chapter metadata and book groupings are loaded from ``comic-plan.json`` (Book I)
and ``plans/book*-comic-plan.json`` (Books II–IV). Fonts are resolved via
``fc-match`` unless explicitly supplied on the command line.
"""

from __future__ import annotations

import argparse
from collections.abc import Iterable, Mapping, Sequence
import dataclasses
import datetime
import enum
import io
import itertools
import json
import pathlib
import re
import subprocess
import sys
from typing import Final
import uuid
import xml.sax.saxutils
import zipfile

from PIL import Image, ImageDraw, ImageFont

REPO_ROOT: Final = pathlib.Path(__file__).resolve().parents[1]
PAGE_WIDTH: Final = 1600
PAGE_HEIGHT: Final = 2400
PARCHMENT_BG: Final = (246, 238, 222)
BORDER_GOLD: Final = (168, 130, 58)
INK_DARK: Final = (38, 28, 18)
INK_SUBTITLE: Final = (92, 68, 36)
DEFAULT_COVER: Final = REPO_ROOT / "visual-bible/covers/cover-b-v2-outward.png"
BOOK_PLANS: Final[tuple[tuple[str, pathlib.Path], ...]] = (
    ("book-1", REPO_ROOT / "comic-plan.json"),
    ("book-2", REPO_ROOT / "plans/book2-comic-plan.json"),
    ("book-3", REPO_ROOT / "plans/book3-comic-plan.json"),
    ("book-4", REPO_ROOT / "plans/book4-comic-plan.json"),
)
EPUB_ID_BASE: Final = "https://github.com/pganssle/unsong-gn/"
PAGE_NUM_RE: Final = re.compile(r"^page-(\d+)\.png$")


class OutputFormat(enum.StrEnum):
    PDF = "pdf"
    CBZ = "cbz"
    EPUB = "epub"


@dataclasses.dataclass(frozen=True)
class FontConfig:
    latin_bold: pathlib.Path | None
    latin_regular: pathlib.Path | None
    hebrew_bold: pathlib.Path | None


@dataclasses.dataclass(frozen=True)
class ChapterMeta:
    chapter_id: str
    chapter_number: int | None
    title: str
    book_slug: str
    book_title: str


@dataclasses.dataclass(frozen=True)
class BookPlan:
    slug: str
    title: str
    chapters: tuple[ChapterMeta, ...]


@dataclasses.dataclass(frozen=True)
class BuildStamp:
    """When a file was built and, for published files, which version it is.

    Two builds from the same pages with the same stamp are byte-identical.
    """

    built_at: datetime.datetime
    version: int | None = None
    description: str = ""

    @classmethod
    def now(cls) -> BuildStamp:
        return cls(datetime.datetime.now(datetime.UTC))


@dataclasses.dataclass(frozen=True)
class RenderedPage:
    label: str
    image: Image.Image


def resolve_font(pattern: str, explicit: pathlib.Path | None) -> pathlib.Path | None:
    """Resolve a font path from an explicit override or fontconfig ``fc-match``."""
    if explicit is not None:
        if not explicit.is_file():
            raise FileNotFoundError(f"Font file not found: {explicit}")
        return explicit
    try:
        proc = subprocess.run(
            ["fc-match", "-f", "%{file}", pattern],
            capture_output=True,
            text=True,
            check=False,
        )
    except FileNotFoundError:
        return None
    candidate = proc.stdout.strip()
    if proc.returncode == 0 and candidate:
        path = pathlib.Path(candidate)
        if path.is_file():
            return path
    return None


def resolve_fonts(
    latin_bold: pathlib.Path | None = None,
    latin_regular: pathlib.Path | None = None,
    hebrew_bold: pathlib.Path | None = None,
) -> FontConfig:
    """Find the divider-page fonts, preferring any given explicitly."""
    return FontConfig(
        latin_bold=resolve_font("Liberation Serif:style=Bold", latin_bold)
        or resolve_font("DejaVu Serif:style=Bold", None),
        latin_regular=resolve_font("Liberation Serif:style=Regular", latin_regular)
        or resolve_font("DejaVu Serif:style=Book", None),
        hebrew_bold=resolve_font("Noto Serif Hebrew:style=Bold", hebrew_bold)
        or resolve_font("Noto Rashi Hebrew:style=Regular", None),
    )


def load_truetype(path: pathlib.Path | None, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    if path is not None:
        return ImageFont.truetype(str(path), size)
    return ImageFont.load_default(size=size)


def is_hebrew_char(ch: str) -> bool:
    code = ord(ch)
    return 0x0590 <= code <= 0x05FF


def split_script_runs(text: str) -> tuple[tuple[str, bool], ...]:
    """Split text into contiguous ``(segment, is_hebrew)`` runs."""
    if not text:
        return ()
    runs: list[tuple[str, bool]] = []
    current_chars: list[str] = [text[0]]
    current_hebrew = is_hebrew_char(text[0])
    for ch in text[1:]:
        heb = is_hebrew_char(ch)
        if heb == current_hebrew:
            current_chars.append(ch)
        else:
            runs.append(("".join(current_chars), current_hebrew))
            current_chars = [ch]
            current_hebrew = heb
    runs.append(("".join(current_chars), current_hebrew))
    return tuple(runs)


def parse_chapter_number(chapter_id: str) -> int | None:
    match = re.search(r"(\d+)$", chapter_id)
    return int(match.group(1)) if match else None


def load_book_plans(repo_root: pathlib.Path) -> tuple[tuple[BookPlan, ...], Mapping[str, ChapterMeta]]:
    """Load book and chapter metadata from comic-plan JSON files."""
    plans: list[BookPlan] = []
    chapter_index: dict[str, ChapterMeta] = {}
    for slug, rel_path in BOOK_PLANS:
        plan_path = repo_root / rel_path.relative_to(REPO_ROOT)
        if not plan_path.is_file():
            continue
        raw = json.loads(plan_path.read_text(encoding="utf-8"))
        book_title = str(raw.get("book", slug.replace("-", " ").title()))
        chapters: list[ChapterMeta] = []
        for entry in raw.get("chapters", ()):
            ch_id = str(entry.get("id", "")).strip()
            if not ch_id:
                continue
            meta = ChapterMeta(
                chapter_id=ch_id,
                chapter_number=parse_chapter_number(ch_id),
                title=str(entry.get("title", ch_id)),
                book_slug=slug,
                book_title=book_title,
            )
            chapters.append(meta)
            chapter_index[ch_id] = meta
        plans.append(BookPlan(slug=slug, title=book_title, chapters=tuple(chapters)))
    return tuple(plans), chapter_index


def collect_chapter_pages(repo_root: pathlib.Path, chapter_id: str) -> tuple[tuple[int, pathlib.Path], ...]:
    """Return sorted ``(page_number, path)`` pairs from ``chapters/<id>/finished-pages/``."""
    finished_dir = repo_root / "chapters" / chapter_id / "finished-pages"
    if not finished_dir.is_dir():
        return ()
    found: dict[int, pathlib.Path] = {}
    for entry in sorted(finished_dir.iterdir()):
        match = PAGE_NUM_RE.match(entry.name)
        if match and entry.is_file():
            found[int(match.group(1))] = entry
    return tuple(sorted(found.items()))


def discover_completed_chapters(repo_root: pathlib.Path) -> tuple[str, ...]:
    """Return all chapter IDs that have at least one finished page."""
    chapters_dir = repo_root / "chapters"
    if not chapters_dir.is_dir():
        return ()
    completed: list[str] = []
    for entry in sorted(chapters_dir.iterdir()):
        if entry.is_dir() and collect_chapter_pages(repo_root, entry.name):
            completed.append(entry.name)
    return tuple(completed)


def fit_on_page(img_path: pathlib.Path, bg: tuple[int, int, int] = PARCHMENT_BG) -> Image.Image:
    """Scale and center an artwork image onto the canonical portrait page canvas."""
    with Image.open(img_path) as raw:
        im = raw.convert("RGB")
    canvas = Image.new("RGB", (PAGE_WIDTH, PAGE_HEIGHT), bg)
    scale = min(PAGE_WIDTH / im.width, PAGE_HEIGHT / im.height)
    new_w = int(im.width * scale)
    new_h = int(im.height * scale)
    resized = im.resize((new_w, new_h), Image.Resampling.LANCZOS)
    canvas.paste(resized, ((PAGE_WIDTH - new_w) // 2, (PAGE_HEIGHT - new_h) // 2))
    return canvas


def wrap_subtitle_lines(
    draw: ImageDraw.ImageDraw,
    subtitle: str,
    latin_font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    hebrew_font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    max_width: int,
) -> tuple[str, ...]:
    """Wrap a subtitle into lines that fit within ``max_width`` pixels."""
    words = subtitle.split()
    if not words:
        return ()
    lines: list[str] = []
    current = words[0]
    for word in words[1:]:
        candidate = f"{current} {word}"
        width = measure_mixed_text(draw, candidate, latin_font, hebrew_font)
        if width <= max_width:
            current = candidate
        else:
            lines.append(current)
            current = word
    lines.append(current)
    return tuple(lines)


def measure_mixed_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    latin_font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    hebrew_font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
) -> float:
    total = 0.0
    for segment, is_heb in split_script_runs(text):
        font = hebrew_font if is_heb else latin_font
        bbox = draw.textbbox((0, 0), segment, font=font)
        total += bbox[2] - bbox[0]
    return total


def make_divider(title: str, subtitle: str, fonts: FontConfig) -> Image.Image:
    """Render a parchment chapter divider page with Latin + Hebrew font support."""
    canvas = Image.new("RGB", (PAGE_WIDTH, PAGE_HEIGHT), PARCHMENT_BG)
    draw = ImageDraw.Draw(canvas)
    draw.rectangle([80, 80, PAGE_WIDTH - 80, PAGE_HEIGHT - 80], outline=BORDER_GOLD, width=5)
    draw.rectangle([100, 100, PAGE_WIDTH - 100, PAGE_HEIGHT - 100], outline=BORDER_GOLD, width=2)

    f_title = load_truetype(fonts.latin_bold, 92)
    f_sub = load_truetype(fonts.latin_regular, 52)
    f_heb = load_truetype(fonts.hebrew_bold or fonts.latin_bold, 56)

    tb = draw.textbbox((0, 0), title, font=f_title)
    tw = tb[2] - tb[0]
    draw.text(((PAGE_WIDTH - tw) // 2, 960), title, fill=INK_DARK, font=f_title)

    lines = wrap_subtitle_lines(draw, subtitle, f_sub, f_heb, max_width=PAGE_WIDTH - 280)
    y = 1120
    for line in lines:
        runs: list[tuple[str, ImageFont.FreeTypeFont | ImageFont.ImageFont, float]] = []
        total_w = 0.0
        for segment, is_heb in split_script_runs(line):
            font = f_heb if is_heb else f_sub
            bbox = draw.textbbox((0, 0), segment, font=font)
            width = float(bbox[2] - bbox[0])
            runs.append((segment, font, width))
            total_w += width
        x = (PAGE_WIDTH - total_w) / 2
        for segment, font, width in runs:
            draw.text((x, y), segment, fill=INK_SUBTITLE, font=font)
            x += width
        y += 76
    return canvas


def collect_gallery_pages(repo_root: pathlib.Path, fonts: FontConfig) -> tuple[RenderedPage, ...]:
    """Collect optional character and setting reference-card gallery pages."""
    ref_dir = repo_root / "visual-bible/reference-cards"
    if not ref_dir.is_dir():
        return ()
    cards = sorted(p for p in ref_dir.iterdir() if p.suffix.lower() == ".png" and p.exists())
    if not cards:
        return ()
    pages: list[RenderedPage] = [
        RenderedPage("Reference Gallery", make_divider("Reference Gallery", "Character & Setting Cards", fonts))
    ]
    for card in cards:
        pages.append(RenderedPage(f"gallery/{card.stem}", fit_on_page(card)))
    return tuple(pages)


def display_path(path: pathlib.Path) -> str:
    """Show a path relative to the repository when it is inside it."""
    return str(path.relative_to(REPO_ROOT) if path.is_relative_to(REPO_ROOT) else path)


def versioned_title(title: str, stamp: BuildStamp) -> str:
    return title if stamp.version is None else f"{title} [v{stamp.version}]"


def add_to_zip(
    zf: zipfile.ZipFile,
    name: str,
    data: str | bytes,
    stamp: BuildStamp,
    compress_type: int = zipfile.ZIP_DEFLATED,
) -> None:
    """Add a member dated from the stamp instead of the current time."""
    info = zipfile.ZipInfo(name, date_time=stamp.built_at.astimezone(datetime.UTC).timetuple()[:6])
    info.external_attr = 0o644 << 16
    zf.writestr(info, data, compress_type=compress_type)


def write_pdf(pages: Sequence[RenderedPage], output_path: pathlib.Path, title: str, stamp: BuildStamp) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    built_at = stamp.built_at.astimezone(datetime.UTC).timetuple()
    pages[0].image.save(
        output_path,
        "PDF",
        resolution=150.0,
        save_all=True,
        append_images=[p.image for p in pages[1:]],
        title=versioned_title(title, stamp),
        subject=stamp.description,
        creationDate=built_at,
        modDate=built_at,
    )


def write_cbz(pages: Sequence[RenderedPage], output_path: pathlib.Path, title: str, stamp: BuildStamp) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as cbz:
        for idx, page in enumerate(pages, 1):
            buf = io.BytesIO()
            page.image.save(buf, "JPEG", quality=90)
            add_to_zip(cbz, f"{idx:03d}.jpg", buf.getvalue(), stamp)
        add_to_zip(
            cbz,
            "ComicInfo.xml",
            '<?xml version="1.0" encoding="UTF-8"?>\n<ComicInfo>\n'
            f"  <Title>{xml.sax.saxutils.escape(versioned_title(title, stamp))}</Title>\n"
            "  <Series>Unsong</Series>\n"
            f"  <Summary>{xml.sax.saxutils.escape(stamp.description)}</Summary>\n"
            "  <Writer>Scott Alexander (adapted)</Writer>\n"
            f"  <PageCount>{len(pages)}</PageCount>\n"
            "</ComicInfo>\n",
            stamp,
        )


def write_epub(
    pages: Sequence[RenderedPage],
    output_path: pathlib.Path,
    title: str,
    identifier: str,
    stamp: BuildStamp,
) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    escaped_title = xml.sax.saxutils.escape(versioned_title(title, stamp))
    # Stable across versions, so e-readers see an update rather than a new book.
    book_id = uuid.uuid5(uuid.NAMESPACE_URL, EPUB_ID_BASE + identifier)
    modified = stamp.built_at.astimezone(datetime.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    description = (
        f"    <dc:description>{xml.sax.saxutils.escape(stamp.description)}</dc:description>\n"
        if stamp.description
        else ""
    )
    with zipfile.ZipFile(output_path, "w") as zf:
        add_to_zip(zf, "mimetype", "application/epub+zip", stamp, compress_type=zipfile.ZIP_STORED)
        add_to_zip(
            zf,
            "META-INF/container.xml",
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">\n'
            '  <rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles>\n'
            "</container>",
            stamp,
        )
        manifest_items: list[str] = []
        spine_items: list[str] = []
        nav_items: list[str] = []
        for idx, page in enumerate(pages, 1):
            img_name = f"images/p{idx:03d}.jpg"
            xhtml_name = f"text/p{idx:03d}.xhtml"
            escaped_label = xml.sax.saxutils.escape(page.label)
            buf = io.BytesIO()
            page.image.save(buf, "JPEG", quality=88)
            add_to_zip(zf, f"OEBPS/{img_name}", buf.getvalue(), stamp)
            props = ' properties="cover-image"' if idx == 1 else ""
            manifest_items.append(f'    <item id="img{idx}" href="{img_name}" media-type="image/jpeg"{props}/>')
            manifest_items.append(f'    <item id="p{idx}" href="{xhtml_name}" media-type="application/xhtml+xml"/>')
            spine_items.append(f'    <itemref idref="p{idx}"/>')
            if idx == 1 or "/" not in page.label:
                nav_items.append(f'      <li><a href="{xhtml_name}">{escaped_label}</a></li>')
            add_to_zip(
                zf,
                f"OEBPS/{xhtml_name}",
                f'<?xml version="1.0" encoding="UTF-8"?>\n'
                f'<html xmlns="http://www.w3.org/1999/xhtml"><head><title>{escaped_label}</title>'
                f'<meta name="viewport" content="width={PAGE_WIDTH}, height={PAGE_HEIGHT}"/>'
                f"<style>body{{margin:0;padding:0;background:#000;}}"
                f"img{{width:100%;height:100%;object-fit:contain;display:block;}}</style>"
                f'</head><body><img src="../{img_name}" alt="{escaped_label}"/></body></html>',
                stamp,
            )
        add_to_zip(
            zf,
            "OEBPS/nav.xhtml",
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops">'
            f"<head><title>{escaped_title}</title></head><body><nav epub:type=\"toc\"><h1>Contents</h1><ol>\n"
            + "\n".join(nav_items)
            + "\n</ol></nav></body></html>",
            stamp,
        )
        add_to_zip(
            zf,
            "OEBPS/content.opf",
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<package xmlns="http://www.w3.org/2007/opf" version="3.0" unique-identifier="uid">\n'
            '  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">\n'
            f'    <dc:identifier id="uid">urn:uuid:{book_id}</dc:identifier>\n'
            f"    <dc:title>{escaped_title}</dc:title>\n"
            "    <dc:creator>Scott Alexander (adapted)</dc:creator>\n"
            "    <dc:language>en</dc:language>\n"
            f"{description}"
            f'    <meta property="dcterms:modified">{modified}</meta>\n'
            '    <meta property="rendition:layout">pre-paginated</meta>\n'
            '    <meta property="rendition:orientation">portrait</meta>\n'
            '    <meta property="rendition:spread">auto</meta>\n'
            "  </metadata>\n"
            "  <manifest>\n"
            '    <item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>\n'
            + "\n".join(manifest_items)
            + "\n  </manifest>\n  <spine>\n"
            + "\n".join(spine_items)
            + "\n  </spine>\n</package>",
            stamp,
        )


def write_formats(
    pages: Sequence[RenderedPage],
    output_stem: pathlib.Path,
    title: str,
    formats: Iterable[OutputFormat],
    stamp: BuildStamp,
) -> tuple[pathlib.Path, ...]:
    written: list[pathlib.Path] = []
    for fmt in formats:
        target = output_stem.with_suffix(f".{fmt.value}")
        if fmt is OutputFormat.PDF:
            write_pdf(pages, target, title, stamp)
        elif fmt is OutputFormat.CBZ:
            write_cbz(pages, target, title, stamp)
        elif fmt is OutputFormat.EPUB:
            write_epub(pages, target, title, output_stem.name, stamp)
        written.append(target)
    return tuple(written)


def chapter_heading(chapter_id: str, meta: ChapterMeta | None) -> tuple[str, str]:
    """Return the comic's issue number and the title, which names the novel's chapters."""
    if meta is not None and meta.chapter_number is not None:
        return (f"Issue {meta.chapter_number}", meta.title)
    if meta is not None:
        return (chapter_id.upper(), meta.title)
    num = parse_chapter_number(chapter_id)
    return (f"Issue {num}" if num is not None else chapter_id.upper(), chapter_id)


def build_chapter_release(
    repo_root: pathlib.Path,
    chapter_id: str,
    chapter_index: Mapping[str, ChapterMeta],
    output_dir: pathlib.Path,
    formats: Sequence[OutputFormat],
    fonts: FontConfig,
    stamp: BuildStamp,
) -> tuple[pathlib.Path, ...]:
    """Build a standalone per-chapter release."""
    page_files = collect_chapter_pages(repo_root, chapter_id)
    if not page_files:
        raise ValueError(f"No finished pages found for {chapter_id}")
    heading, subtitle = chapter_heading(chapter_id, chapter_index.get(chapter_id))
    pages: list[RenderedPage] = [RenderedPage(heading, make_divider(heading, subtitle, fonts))]
    for num, img_path in page_files:
        pages.append(RenderedPage(f"{chapter_id}/page-{num:03d}", fit_on_page(img_path)))
    stem = output_dir / "chapters" / f"unsong-{chapter_id}"
    title = f"Unsong — {heading}: {subtitle}"
    written = write_formats(pages, stem, title, formats, stamp)
    print(f"Built {chapter_id} ({len(pages)} pages): {', '.join(display_path(p) for p in written)}")
    return written


def build_book_release(
    repo_root: pathlib.Path,
    plan: BookPlan,
    output_dir: pathlib.Path,
    formats: Sequence[OutputFormat],
    fonts: FontConfig,
    cover_path: pathlib.Path | None,
    include_galleries: bool,
    stamp: BuildStamp,
) -> tuple[pathlib.Path, ...]:
    """Build a graphic novel volume containing all completed chapters in a book."""
    completed_meta: list[tuple[ChapterMeta, tuple[tuple[int, pathlib.Path], ...]]] = []
    for meta in plan.chapters:
        ch_pages = collect_chapter_pages(repo_root, meta.chapter_id)
        if ch_pages:
            completed_meta.append((meta, ch_pages))
    if not completed_meta:
        raise ValueError(f"No completed chapters found for {plan.slug}")

    pages: list[RenderedPage] = []
    if cover_path is not None and cover_path.is_file():
        pages.append(RenderedPage("Cover", fit_on_page(cover_path)))

    for meta, ch_pages in completed_meta:
        heading, subtitle = chapter_heading(meta.chapter_id, meta)
        pages.append(RenderedPage(heading, make_divider(heading, subtitle, fonts)))
        for num, img_path in ch_pages:
            pages.append(RenderedPage(f"{meta.chapter_id}/page-{num:03d}", fit_on_page(img_path)))

    if include_galleries:
        pages.extend(collect_gallery_pages(repo_root, fonts))

    # Numbering restarts in some books, so a range only makes sense while it keeps rising.
    numbers = tuple(meta.chapter_number for meta, _ in completed_meta if meta.chapter_number is not None)
    rising = all(a < b for a, b in itertools.pairwise(numbers))
    if len(numbers) != len(completed_meta) or not rising:
        range_label = f"{len(completed_meta)} Issues"
    elif len(numbers) == 1:
        range_label = f"Issue {numbers[0]}"
    else:
        range_label = f"Issues {numbers[0]}–{numbers[-1]}"

    stem = output_dir / "books" / f"unsong-{plan.slug}"
    title = f"Unsong — {plan.title} ({range_label})"
    written = write_formats(pages, stem, title, formats, stamp)
    print(
        f"Built {plan.slug} ({len(completed_meta)} chapters, {len(pages)} pages): "
        f"{', '.join(display_path(p) for p in written)}"
    )
    return written


def parse_formats(raw: str) -> tuple[OutputFormat, ...]:
    parsed: list[OutputFormat] = []
    for token in raw.split(","):
        cleaned = token.strip().lower()
        if cleaned:
            parsed.append(OutputFormat(cleaned))
    if not parsed:
        raise argparse.ArgumentTypeError("At least one output format must be specified.")
    return tuple(dict.fromkeys(parsed))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Build PDF, CBZ, and fixed-layout EPUB3 releases for Unsong.",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Build all completed chapters and all books with completed chapters.",
    )
    parser.add_argument(
        "--chapters",
        nargs="*",
        metavar="CHAPTER_ID",
        help="Build per-chapter releases (omit IDs to build all completed chapters).",
    )
    parser.add_argument(
        "--books",
        nargs="*",
        metavar="BOOK_SLUG",
        help="Build per-book volumes such as book-1 (omit slugs to build all books with completed chapters).",
    )
    parser.add_argument(
        "--formats",
        type=parse_formats,
        default=(OutputFormat.PDF, OutputFormat.CBZ, OutputFormat.EPUB),
        help="Comma-separated output formats from pdf,cbz,epub (default: pdf,cbz,epub).",
    )
    parser.add_argument(
        "--include-galleries",
        action="store_true",
        help="Append character and setting reference-card galleries to book volumes (omitted by default).",
    )
    parser.add_argument(
        "--output-dir",
        type=pathlib.Path,
        default=REPO_ROOT / "output",
        help="Output directory for generated releases (default: output/).",
    )
    parser.add_argument(
        "--cover",
        type=pathlib.Path,
        default=DEFAULT_COVER,
        help="Cover image for book volumes (default: visual-bible/covers/cover-b-v2-outward.png).",
    )
    parser.add_argument("--latin-bold-font", type=pathlib.Path, default=None, help="Override Latin bold font file.")
    parser.add_argument(
        "--latin-regular-font", type=pathlib.Path, default=None, help="Override Latin regular font file."
    )
    parser.add_argument("--hebrew-font", type=pathlib.Path, default=None, help="Override Hebrew bold font file.")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if not args.all and args.chapters is None and args.books is None:
        parser.error("Specify at least one of --all, --chapters, or --books.")

    fonts = resolve_fonts(args.latin_bold_font, args.latin_regular_font, args.hebrew_font)
    stamp = BuildStamp.now()

    book_plans, chapter_index = load_book_plans(REPO_ROOT)
    plan_by_slug = {plan.slug: plan for plan in book_plans}
    completed_chapters = discover_completed_chapters(REPO_ROOT)
    output_dir = args.output_dir if args.output_dir.is_absolute() else REPO_ROOT / args.output_dir
    cover_path = args.cover if args.cover.is_absolute() else REPO_ROOT / args.cover

    target_chapters: tuple[str, ...] = ()
    if args.all or args.chapters is not None:
        if args.chapters:
            target_chapters = tuple(args.chapters)
        else:
            target_chapters = completed_chapters

    target_books: tuple[BookPlan, ...] = ()
    if args.all or args.books is not None:
        if args.books:
            unknown = [slug for slug in args.books if slug not in plan_by_slug]
            if unknown:
                parser.error(f"Unknown book slug(s): {', '.join(unknown)}")
            target_books = tuple(plan_by_slug[slug] for slug in args.books)
        else:
            target_books = tuple(
                plan
                for plan in book_plans
                if any(collect_chapter_pages(REPO_ROOT, ch.chapter_id) for ch in plan.chapters)
            )

    for chapter_id in target_chapters:
        build_chapter_release(REPO_ROOT, chapter_id, chapter_index, output_dir, args.formats, fonts, stamp)

    for plan in target_books:
        build_book_release(
            REPO_ROOT,
            plan,
            output_dir,
            args.formats,
            fonts,
            cover_path=cover_path,
            include_galleries=args.include_galleries,
            stamp=stamp,
        )

    return 0


if __name__ == "__main__":
    sys.exit(main())
