from __future__ import annotations

import json
import pathlib

import pytest

for package in ("PIL", "numpy"):
    pytest.importorskip(package)

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

import check_page_numbers  # noqa: E402

REPOSITORY = pathlib.Path(__file__).resolve().parents[1]
CHAPTER = "ch001"


def draw(path: pathlib.Path, seed: int) -> None:
    """Save a picture that depends only on ``seed``."""
    path.parent.mkdir(parents=True, exist_ok=True)
    blocks = np.random.default_rng(seed).integers(0, 256, size=(12, 8), dtype=np.uint8)
    Image.fromarray(blocks).resize((96, 144), Image.Resampling.NEAREST).save(path)


def write_layout(root: pathlib.Path, name: str, art: str) -> None:
    path = root / check_page_numbers.LAYOUTS / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"art": art}), encoding="utf-8")


@pytest.fixture
def book(tmp_path: pathlib.Path) -> pathlib.Path:
    """A chapter of three pages, all numbered correctly."""
    for page in (1, 2, 3):
        for folder in ("finished-pages", "clean-art"):
            draw(tmp_path / f"chapters/{CHAPTER}/{folder}/page-{page:03}.png", seed=page)
        write_layout(
            tmp_path, f"{CHAPTER}-p{page:03}.json", f"chapters/{CHAPTER}/clean-art/page-{page:03}.png"
        )
    return tmp_path


def test_correct_numbers_pass(book: pathlib.Path) -> None:
    assert check_page_numbers.chapters(book) == (CHAPTER,)
    assert check_page_numbers.problems(book, CHAPTER) == ()


def test_copied_finished_page_is_reported(book: pathlib.Path) -> None:
    draw(book / f"chapters/{CHAPTER}/finished-pages/page-001.png", seed=3)
    assert (
        f"{CHAPTER}: finished pages 1 and 3 are the same picture"
        in check_page_numbers.problems(book, CHAPTER)
    )


def test_layout_with_another_pages_clean_art_is_reported(book: pathlib.Path) -> None:
    write_layout(book, f"{CHAPTER}-p001.json", f"chapters/{CHAPTER}/clean-art/page-003.png")
    assert (
        f"{CHAPTER}: {CHAPTER}-p001.json uses the clean art of page 3"
        in check_page_numbers.problems(book, CHAPTER)
    )


@pytest.mark.parametrize("name", [f"{CHAPTER}-p001.json", f"{CHAPTER}-p01.json"])
def test_layout_that_kept_its_old_number_is_reported(book: pathlib.Path, name: str) -> None:
    draw(book / "elsewhere/art.png", seed=3)
    write_layout(book, name, "elsewhere/art.png")
    assert check_page_numbers.problems(book, CHAPTER) == (
        f"{CHAPTER}: {name} looks like finished page 3, not 1",
    )


def test_clean_art_that_kept_its_old_number_is_reported(book: pathlib.Path) -> None:
    draw(book / f"chapters/{CHAPTER}/clean-art/page-001.png", seed=3)
    assert (
        f"{CHAPTER}: chapters/{CHAPTER}/clean-art/page-001.png looks like finished page 3, not 1"
        in check_page_numbers.problems(book, CHAPTER)
    )


def test_missing_art_is_reported(book: pathlib.Path) -> None:
    write_layout(book, f"{CHAPTER}-p002.json", f"chapters/{CHAPTER}/art/missing.png")
    assert check_page_numbers.problems(book, CHAPTER) == (
        f"{CHAPTER}: {CHAPTER}-p002.json uses art that doesn't exist",
    )


def test_missing_local_art_is_ignored(book: pathlib.Path) -> None:
    write_layout(book, f"{CHAPTER}-p002.json", "local/missing.png")
    assert check_page_numbers.problems(book, CHAPTER) == ()


def test_unfinished_pages_and_other_files_are_ignored(book: pathlib.Path) -> None:
    draw(book / f"chapters/{CHAPTER}/clean-art/page-004.png", seed=4)
    draw(book / f"chapters/{CHAPTER}/clean-art/page-001-panel4-edit.png", seed=3)
    write_layout(book, f"{CHAPTER}-p004.json", f"chapters/{CHAPTER}/clean-art/page-004.png")
    assert check_page_numbers.problems(book, CHAPTER) == ()


@pytest.mark.parametrize("chapter", check_page_numbers.chapters(REPOSITORY))
def test_the_real_book_is_numbered_correctly(chapter: str) -> None:
    assert check_page_numbers.problems(REPOSITORY, chapter) == ()
