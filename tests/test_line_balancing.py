from __future__ import annotations

import json
import pathlib
import sys

import pytest

for package in ("PIL", "numpy", "fontTools"):
    pytest.importorskip(package)

LETTERING = pathlib.Path(__file__).resolve().parents[1] / "visual-bible/typography/lettering"
sys.path.insert(0, str(LETTERING))

import balance_captions  # noqa: E402
import letter_page  # noqa: E402

UNEVEN = ("The rain", "kept falling on the roof of the old house", "all night long until morning")


def item(*lines: str, voice: str = "caption") -> letter_page.Item:
    return letter_page.Item(voice, (100, 100), lines)


@pytest.mark.parametrize("voice", ["caption", "voiceover"])
def test_uneven_narration_gets_better_breaks(voice: str) -> None:
    before = item(*UNEVEN, voice=voice)
    breaks = letter_page.better_breaks(before)
    assert breaks is not None
    assert len(breaks) == len(UNEVEN)
    assert sum(breaks) == len(" ".join(UNEVEN).split())


@pytest.mark.parametrize(
    "unchanged",
    [
        pytest.param(item("Short."), id="one line"),
        pytest.param(item("The rain kept falling", "on the roof all night"), id="already even"),
        pytest.param(item("The rain kept falling on the roof", "all night."), id="short last line"),
        pytest.param(item("Bill Dodd.", "A washed-up physics student."), id="ends at a sentence"),
        pytest.param(item("The rain", "kept _falling on the roof_ of the old house", "all night long"), id="emphasis"),
        pytest.param(item(*UNEVEN, voice="speech"), id="balloon"),
    ],
)
def test_deliberate_breaks_are_left_alone(unchanged: letter_page.Item) -> None:
    assert letter_page.better_breaks(unchanged) is None


def test_letter_page_suggests_the_breaks() -> None:
    before = item(*UNEVEN)
    notes = letter_page.advisories(letter_page.Layout(pathlib.Path("art.png"), None, (before,)), 3072)
    assert any(str(list(letter_page.better_breaks(before) or ())) in note for note in notes)


def test_balancing_a_layout_changes_only_the_uneven_lines() -> None:
    layout = {
        "art": "art.png",
        "items": [
            {"voice": "caption", "at": [100, 100], "lines": list(UNEVEN), "size": 29},
            {"voice": "speech", "at": [600, 600], "lines": ["HI"]},
        ],
    }
    result = balance_captions.balanced(json.dumps(layout, indent=1))
    after = json.loads(result)
    lines = after["items"][0].pop("lines")
    del layout["items"][0]["lines"]
    assert after == layout
    assert " ".join(lines) == " ".join(UNEVEN)
    assert letter_page.text_size(item(*lines))[0] <= letter_page.text_size(item(*UNEVEN))[0]
    assert balance_captions.balanced(result) == result


def test_a_page_with_nothing_uneven_is_unchanged() -> None:
    text = '{"art": "art.png", "items": [{"voice": "caption", "at": [1, 2], "lines": ["Hello."]}]}'
    assert balance_captions.balanced(text) == text
