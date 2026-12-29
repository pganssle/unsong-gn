# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "numpy",
#   "pillow",
# ]
# ///
"""Find pages saved under the wrong number.

When a chapter gains pages, its layouts and clean art must be renumbered along
with its finished pages. A layout that keeps its old number is later rendered
over another page. This reports finished pages that show the same picture, and
layouts and clean art that belong to a page with a different number.
"""

from __future__ import annotations

import functools
import json
import pathlib
import re
import sys
from collections.abc import Iterator, Mapping
from typing import Final

import numpy as np
from PIL import Image

LAYOUTS: Final = pathlib.PurePosixPath("visual-bible/typography/lettering/layouts")
LAYOUT_NAME: Final = re.compile(r"(ch\d{3})-p(\d{2,3})\.json")
PAGE_NAME: Final = re.compile(r"page-(\d{3})\.png")
THUMBNAIL: Final = (48, 72)
SAME_PICTURE: Final = 0.95
"""Different pages have never scored above 0.85, and copies score almost 1."""


def thumbnail(path: pathlib.Path) -> np.ndarray:
    """Return a small gray copy, scaled so that brightness and contrast don't matter."""
    with Image.open(path) as image:
        pixels = np.asarray(image.convert("L").resize(THUMBNAIL), dtype=float)
    return (pixels - pixels.mean()) / (pixels.std() + 1e-6)


def likeness(first: np.ndarray, second: np.ndarray) -> float:
    """Return about 1 for the same picture and about 0 for unrelated ones."""
    return float((first * second).mean())


def numbered_pages(folder: pathlib.Path) -> Mapping[int, pathlib.Path]:
    return {
        int(match[1]): path
        for path in sorted(folder.glob("page-*.png"))
        if (match := PAGE_NAME.fullmatch(path.name))
    }


def art_by_source(root: pathlib.Path, chapter: str) -> Iterator[tuple[str, int, pathlib.Path]]:
    """Yield a label, the claimed page number and the art for each layout and clean page."""
    for number, path in numbered_pages(root / "chapters" / chapter / "clean-art").items():
        yield path.relative_to(root).as_posix(), number, path
    for layout in sorted((root / LAYOUTS).glob(f"{chapter}-p*.json")):
        if match := LAYOUT_NAME.fullmatch(layout.name):
            art = pathlib.Path(json.loads(layout.read_text(encoding="utf-8"))["art"])
            yield layout.name, int(match[2]), root / art


def problems(root: pathlib.Path, chapter: str) -> tuple[str, ...]:
    """Describe every page of ``chapter`` that seems to have the wrong number."""
    look = functools.cache(thumbnail)
    finished = {
        number: look(path)
        for number, path in numbered_pages(root / "chapters" / chapter / "finished-pages").items()
    }

    def found() -> Iterator[str]:
        for first, picture in finished.items():
            for second, other in finished.items():
                if first < second and likeness(picture, other) >= SAME_PICTURE:
                    yield f"{chapter}: finished pages {first} and {second} are the same picture"
        for label, number, art in art_by_source(root, chapter):
            if not art.is_file():
                # Art outside chapters/ may be a local file that Git doesn't store.
                if art.is_relative_to(root / "chapters"):
                    yield f"{chapter}: {label} uses art that doesn't exist"
                continue
            stated = PAGE_NAME.fullmatch(art.name)
            if art.parent.name == "clean-art" and stated and int(stated[1]) != number:
                yield f"{chapter}: {label} uses the clean art of page {int(stated[1])}"
            if number not in finished:
                continue
            picture = look(art)
            best = max(finished, key=lambda page: likeness(picture, finished[page]))
            if best != number and likeness(finished[best], finished[number]) < SAME_PICTURE:
                yield f"{chapter}: {label} looks like finished page {best}, not {number}"

    return tuple(found())


def chapters(root: pathlib.Path) -> tuple[str, ...]:
    return tuple(sorted(path.parent.name for path in root.glob("chapters/ch*/finished-pages")))


def main() -> int:
    root = pathlib.Path(__file__).resolve().parents[1]
    found = tuple(problem for chapter in chapters(root) for problem in problems(root, chapter))
    print("\n".join(found) or "Every page has the right number.")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
