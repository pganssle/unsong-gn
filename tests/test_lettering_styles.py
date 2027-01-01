"""Tests for historical parchment/verse/scripture/burst/music/multi-tail lettering styles."""
from __future__ import annotations

import pathlib
import sys

import pytest

for package in ("PIL", "numpy", "fontTools"):
    pytest.importorskip(package)

LETTERING = pathlib.Path(__file__).resolve().parents[1] / "visual-bible/typography/lettering"
sys.path.insert(0, str(LETTERING))

from PIL import Image  # noqa: E402
import letter_page  # noqa: E402


def test_new_historical_lettering_voices_render_cleanly() -> None:
    page = Image.new("RGB", (2048, 3072), (160, 145, 125))
    items = (
        letter_page.Item("caption", (120, 100), ("March 14, 1969.", "Washington, DC."), style="parchment", centred=True),
        letter_page.Item("verse", (120, 320), ("Once to every man and nation", "comes the moment to decide,"), style="ribbon"),
        letter_page.Item("verse", (120, 580), ("“I will not cease from mental fight", "Nor let my sword sleep in my hand”"), style="filigree"),
        letter_page.Item("speech", (600, 1000), ("ARE YOU DOING DARK", "RITUALS IN THERE?!"), tail=(460, 1180), burst=True),
        letter_page.Item("speech", (1400, 1000), ("♪ ASAT!",), tail=(1360, 1160)),
        letter_page.Item("speech", (700, 1450), ("WHO'S HE? SOME", "RANDOM NOBODY!"), tails=((520, 1620), (880, 1620))),
        letter_page.Item("speech", (1450, 1450), ("UH, GUYS, HAVE YOU", "EVEN READ THE TORAH?"), tail=(1450, 1620), thought=True, fill="cool"),
        letter_page.Item("caption", (200, 1850), ("Pittsburgh",), style="borderless"),
        letter_page.Item("sfx", (700, 1900), ("WEE-OOO—",), colour="siren", angle=12),
        letter_page.Item("sfx", (1300, 1900), ("wiggle",), colour="ink", lowercase=True, size=48, angle=-10),
        letter_page.Item(
            "scripture",
            (250, 2150),
            ("{1) A}nd it came to pass that in", "the eighth year of Ahab,", "{2)} he spoke unto the Lord."),
            quad=((240, 2150), (920, 2230), (870, 2500), (190, 2420)),
        ),
    )
    layout = letter_page.Layout(art=pathlib.Path("unused.png"), script=None, items=items)
    assert letter_page.problems(layout, page.height) == ()
    out = letter_page.draw_items(page, items)
    assert out.size == (2048, 3072)


def test_plain_strips_rubric_braces_and_music_notes() -> None:
    assert letter_page.plain("{1) A}nd it came to pass") == "1) AND IT CAME TO PASS"
    assert letter_page.plain("♪ ASAT!") == "ASAT!"
