# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "fonttools",
#   "numpy",
#   "pillow",
# ]
# ///
"""Add the lettering to one comic page, from a small JSON layout file.

Usage: python3 letter_page.py LAYOUT.json OUTPUT.png

The layout gives positions in pixels on a 2048 px wide page:

    {
      "art": "chapters/ch006/clean-art/page-012.png",
      "script": ["ch006", 12],
      "keep_clear": [[1300, 200, 1560, 600]],
      "items": [
        {"voice": "caption", "at": [120, 90], "lines": ["First line", "second line"]},
        {"voice": "speech", "at": [600, 300], "lines": ["HELLO *THERE!*"], "tail": [640, 480]},
        {"voice": "uriel", "at": [900, 300], "lines": ["I Am Busy."], "tail": [1000, 420]},
        {"voice": "telepathy", "at": [500, 900], "lines": ["Oh no."], "room": [380, 820, 620, 980]}
      ]
    }

Instead of "lines", an item can take its words straight from the page's storyboard:

    {"voice": "uriel", "at": [900, 300], "from": [3, "dialogue", 0], "breaks": [3, 4]}

"from" gives the panel, "dialogue" or "captions", and the position in that list, counted from 0.
"breaks" gives the number of words on each line. With "split": true, each part of a long hyphenated Name
counts as a word, so a line can end after a hyphen or an ellipsis. With "shout": true, everything is bold
italic. "stress" lists single words to set in bold italic, counted from 0.

The voices are speech, caption, uriel, telepathy, voiceover and sfx. Use voiceover when the speaker isn't in
the scene shown, such as someone describing a memory.

"at" is the top left corner of a caption or voiceover and the centre of everything else.
*Stars* mean bold italic in speech, and _underscores_ mean italic in captions and telepathy.
Telepathy needs either "room", the inside of a frame that is already in the art, or "frame", which is
"cream" for Aaron or "blue" for Ana and draws one. With "frame", "tail" is where the thought dots lead.
The tail of a speech balloon or one of Uriel's plaques curves by "bend", a share of its length to either side.
At exactly 0 it is a plain triangle with straight edges, as a plaque's is unless it has a "bend". "tail_width" is how wide the opening in the outline is, in pixels. "tail_from" is a point that the base faces, if
that isn't the tip.
The dots of a thought take the same three: they follow the "bend", which is 0 unless it is given, "tail_width" is how
wide the largest dot is, and "tail_from" is the side that they start on, with the first dot right at the edge.
"cover" is an old box that the new one must hide completely.
"elsewhere", next to "items", lists script lines that are lettered in some other way, such as in an open book.
"panels", next to "items", lists the panel boxes. A box must then stay clear of the panel lines or clearly
cross them.
A sound effect takes "angle" in degrees, "colour" ("cream" for ordinary sounds, "gold" for supernatural ones)
and "swell", how much the letters grow. List one that is already drawn in the art under "elsewhere".
"size" and "lead" replace the voice's normal type size and line spacing, for example for singing. "tracking" is extra
space after each letter, as a share of the type size.
"bubble" is the width and height of the whole balloon or box, if it shouldn't just fit its words.
"stands_for" is the script line that an item replaces when its words were changed on purpose. It is empty for an item that was
added and isn't in the script at all.

Nothing is saved if a character is missing from its font, words differ from the script, boxes touch,
a face is covered, or words don't fit. The output is never overwritten.
"""

import argparse
import collections
import dataclasses
import functools
import itertools
import json
import math
import os
import pathlib
import re
import subprocess
from collections.abc import Iterable, Mapping, Sequence
from typing import Final

import numpy as np
from fontTools import ttLib
from PIL import Image, ImageDraw, ImageFilter, ImageFont, features

type Box = tuple[float, float, float, float]
type Point = tuple[float, float]
type Colour = tuple[int, int, int]

PROJECT: Final = pathlib.Path(__file__).resolve().parents[3]
CUSTOM: Final = PROJECT / "visual-bible/typography/fonts/custom"
FRAMES: Final = PROJECT / "visual-bible/typography/assets"
FRAME_INSIDE: Final = (185, 230, 1350, 790)  # the part of each frame drawing that is safe for words
FRAME_FILL: Final[Mapping[str, Colour]] = {"cream": (249, 237, 212), "blue": (214, 238, 251)}
PAGE_WIDTH: Final = 2048
SOFTNESS: Final = 0.4  # blur in pixels, so that the lettering doesn't look sharper than the painting
DOT_RADII: Final = (11, 8, 5)
"""The dots that lead from a thought, from the largest to the smallest."""
DOT_GAP: Final = 5
"""The space between a frame and a first dot that was put at its edge."""
USUAL_BEND: Final[Mapping[str, float]] = {"speech": 0.18, "uriel": 0}
SS: Final = 4  # everything is drawn at four times the size, then shrunk
INK: Final[Colour] = (30, 25, 22)
WHITE: Final[Colour] = (255, 253, 248)
PARCHMENT: Final[Colour] = (246, 236, 216)
VERSE_PARCHMENT: Final[Colour] = (244, 230, 196)
VERSE_EDGE: Final[Colour] = (224, 202, 158)
VERSE_FOLD: Final[Colour] = (206, 179, 132)
SEPIA_INK: Final[Colour] = (44, 34, 26)
RUBRIC: Final[Colour] = (158, 36, 30)
MUSIC_GOLD: Final[Colour] = (182, 130, 38)
COOL_WHITE: Final[Colour] = (232, 240, 247)
IVORY: Final[Colour] = (248, 242, 226)
GOLD: Final[Colour] = (172, 132, 52)
THIN_GOLD: Final[Colour] = (194, 160, 92)
GAP: Final = 14  # least distance between two boxes
BORDER_GAP: Final = 16  # least distance between a box and a panel line, unless the box clearly crosses it
LONGEST_TAIL: Final = 260
LONG_NAME: Final = 4  # a word with this many hyphens and ellipses can be broken after any of them
GLUE: Final = "\u2060"  # marks a part of a Name that has no space after it
SMALL_CAPS: Final = 0.78
USUAL_TRACKING: Final[Mapping[str, float]] = {"uriel": 0.03, "sfx": 0.075}
WORD_SPACE: Final = 0.125  # added to each of Uriel's word spaces, as a share of the type size
BEFORE_T_AND_Y: Final = 0.07  # these letters leave less visible space before them
STRANDED: Final = 0.12  # how strongly to avoid starting a sentence at the end of a line
UNEVEN: Final = 0.8  # a line of narration this much shorter than the widest one is worth a note, unless it is the last
LEAST_GAIN: Final = 0.1  # how much closer to the widest line the shortest one must get, for other breaks to be worth a note
LEAST_ROOM: Final = 10  # between the words and the edge of a "bubble"
LEAST_PADDING: Final = (35, 26)  # beside and above the words in a balloon


@dataclasses.dataclass(frozen=True)
class Voice:
    regular: pathlib.Path
    size: float
    lead: float
    pad_x: float
    pad_y: float
    accent: pathlib.Path | None = None
    centred: bool = True
    small_caps: bool = False
    one_line_size: float | None = None


def find_font(env_var: str, families: Sequence[str], bundled: pathlib.Path | None = None) -> pathlib.Path:
    """Resolve a font via env override or an ordered list of fontconfig family patterns."""
    override = os.environ.get(env_var)
    if override:
        path = pathlib.Path(override).expanduser()
        if not path.is_file():
            raise FileNotFoundError(f"{env_var} points to missing font: {path}")
        return path
    fallback: pathlib.Path | None = None
    for pattern in families:
        proc = subprocess.run(
            ["fc-match", "--format=%{family}\t%{file}", pattern],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0 or "\t" not in proc.stdout:
            continue
        matched_families, _, matched_file = proc.stdout.strip().partition("\t")
        candidate = pathlib.Path(matched_file)
        if not candidate.is_file():
            continue
        fallback = candidate
        requested = pattern.split(":", 1)[0].strip().casefold()
        resolved = {name.strip().casefold() for name in matched_families.split(",") if name.strip()}
        if requested in resolved:
            return candidate
    if bundled is not None and bundled.is_file():
        return bundled
    if fallback is not None:
        return fallback
    raise FileNotFoundError(f"No matching font found for {env_var} (tried {', '.join(families)})")


VOICES: Final[Mapping[str, Voice]] = {
    "speech": Voice(CUSTOM / "UnsongComic-Regular.ttf", 29, 34, 20, 24, CUSTOM / "UnsongComic-BoldItalic.ttf"),
    "caption": Voice(
        find_font(
            "UNSONG_FONT_CAPTION",
            (
                "Futura Std:style=Book",
                "Futura:style=Book",
                "Futura:style=Regular",
                "Jost:style=Regular",
                "Liberation Sans:style=Regular",
                "DejaVu Sans:style=Book",
            ),
        ),
        32,
        40,
        36,
        28,
        find_font(
            "UNSONG_FONT_CAPTION_ITALIC",
            (
                "Futura Std:style=Book Oblique",
                "Futura:style=Oblique",
                "Futura:style=Italic",
                "Jost:style=Italic",
                "Liberation Sans:style=Italic",
                "DejaVu Sans:style=Oblique",
            ),
        ),
        centred=False,
    ),
    "voiceover": Voice(CUSTOM / "UnsongComic-Regular.ttf", 29, 34, 32, 26, CUSTOM / "UnsongComic-BoldItalic.ttf", centred=False),
    "telepathy": Voice(
        find_font(
            "UNSONG_FONT_TELEPATHY",
            (
                "Adobe Caslon Pro:style=Semibold",
                "Adobe Caslon Pro:style=Bold",
                "Adobe Caslon Pro:style=Regular",
                "Libre Caslon Text:style=Bold",
                "Libre Caslon Text:style=Regular",
                "EB Garamond:style=SemiBold",
                "EB Garamond:style=Regular",
                "Liberation Serif:style=Bold",
                "DejaVu Serif:style=Bold",
            ),
        ),
        36,
        42,
        16,
        12,
        find_font(
            "UNSONG_FONT_TELEPATHY_ITALIC",
            (
                "Adobe Caslon Pro:style=Semibold Italic",
                "Adobe Caslon Pro:style=Bold Italic",
                "Adobe Caslon Pro:style=Italic",
                "Libre Caslon Text:style=Italic",
                "EB Garamond:style=SemiBold Italic",
                "EB Garamond:style=Italic",
                "Liberation Serif:style=Bold Italic",
                "DejaVu Serif:style=Bold Italic",
            ),
        ),
    ),
    "uriel": Voice(
        find_font(
            "UNSONG_FONT_URIEL",
            (
                "Adobe Caslon Pro:style=Bold",
                "Adobe Caslon Pro:style=Semibold",
                "Libre Caslon Text:style=Bold",
                "EB Garamond:style=Bold",
                "Liberation Serif:style=Bold",
                "DejaVu Serif:style=Bold",
            ),
        ),
        42,
        50,
        22,
        18,
        small_caps=True,
        one_line_size=46,
    ),
    "verse": Voice(
        find_font(
            "UNSONG_FONT_VERSE",
            (
                "EB Garamond:style=SemiBold",
                "EB Garamond:style=Regular",
                "Adobe Garamond Pro:style=Semibold",
                "Adobe Garamond Pro:style=Regular",
            ),
            bundled=PROJECT / "review/app/fonts/EBGaramond-SemiBold.ttf",
        ),
        33,
        42,
        56,
        36,
        find_font(
            "UNSONG_FONT_VERSE_ROMAN",
            (
                "EB Garamond:style=Italic",
                "Adobe Garamond Pro:style=Italic",
            ),
            bundled=PROJECT / "review/app/fonts/EBGaramond-Italic.ttf",
        ),
        centred=False,
    ),
    "scripture": Voice(
        find_font(
            "UNSONG_FONT_SCRIPTURE",
            (
                "EB Garamond:style=SemiBold",
                "EB Garamond:style=Regular",
                "Adobe Garamond Pro:style=Semibold",
                "Adobe Garamond Pro:style=Regular",
            ),
            bundled=PROJECT / "review/app/fonts/EBGaramond-SemiBold.ttf",
        ),
        30,
        36,
        12,
        10,
        find_font(
            "UNSONG_FONT_SCRIPTURE_ROMAN",
            (
                "EB Garamond:style=Italic",
                "Adobe Garamond Pro:style=Italic",
            ),
            bundled=PROJECT / "review/app/fonts/EBGaramond-Italic.ttf",
        ),
        centred=False,
    ),
    "sfx": Voice(CUSTOM / "UnsongComic-BoldItalic.ttf", 90, 100, 0, 0),
    "ring": Voice(
        find_font(
            "UNSONG_FONT_URIEL",
            (
                "Adobe Caslon Pro:style=Bold",
                "Adobe Caslon Pro:style=Semibold",
                "Libre Caslon Text:style=Bold",
                "EB Garamond:style=Bold",
                "Liberation Serif:style=Bold",
                "DejaVu Serif:style=Bold",
            ),
        ),
        25,
        30,
        0,
        0,
    ),
}

# Sound effects: the colour at the top of the letters, and at the bottom.
EFFECTS: Final[Mapping[str, tuple[Colour, Colour]]] = {
    "cream": ((255, 252, 243), (247, 233, 204)),  # ordinary sounds
    "gold": ((255, 246, 200), (238, 146, 48)),  # supernatural ones
    "siren": ((228, 62, 48), (48, 118, 232)),  # police siren red-to-blue
    "ink": ((36, 32, 29), (36, 32, 29)),  # diegetic dark ink (T-shirt print, pen, delicate SFX)
}

# Plain boxes with no tail: narration, voiceover, and verse parchment scrolls/plaques.
BOXES: Final[Mapping[str, Colour]] = {"caption": PARCHMENT, "voiceover": COOL_WHITE, "verse": VERSE_PARCHMENT}
SPEECH_FILLS: Final[Mapping[str, Colour]] = {"white": WHITE, "cool": COOL_WHITE, "cream": PARCHMENT}
BOX_STYLES: Final[frozenset[str]] = frozenset({"parchment", "borderless", "ribbon", "filigree"})


@dataclasses.dataclass(frozen=True)
class Item:
    voice: str
    at: Point
    lines: tuple[str, ...]
    tail: Point | None = None
    tails: tuple[Point, ...] | None = None
    tail_from: Point | None = None
    bend: float | None = None  # None is the usual bend for the voice
    tail_width: float | None = None
    room: Box | None = None
    cover: Box | None = None
    frame: str | None = None
    size: float | None = None
    lead: float | None = None
    tracking: float | None = None  # None is the usual spacing for the voice
    bubble: tuple[float, float] | None = None  # None fits the words
    margin: float = 1.0  # around the words, as a share of the usual one
    angle: float = 8
    colour: str = "cream"
    swell: float = 0.2
    join: str | None = None
    stands_for: str | None = None
    radio: bool = False
    burst: bool = False
    thought: bool = False
    sms: bool = False
    tail_behind: bool = False
    style: str | None = None
    fill: str | None = None
    centred: bool | None = None
    lowercase: bool = False
    quad: tuple[Point, Point, Point, Point] | None = None
    radius: float | None = None
    behind: tuple[tuple[Point, ...], ...] = ()  # outlines of what is in front of the item in the art

    @property
    def name(self) -> str:
        return f"{self.voice} {self.lines[0]!r}"


@dataclasses.dataclass(frozen=True)
class Layout:
    art: pathlib.Path
    script: tuple[str, int] | None
    items: tuple[Item, ...]
    keep_clear: tuple[Box, ...] = ()
    elsewhere: tuple[str, ...] = ()
    panels: tuple[Box, ...] = ()


@dataclasses.dataclass(frozen=True)
class Piece:
    """Some letters in one font, and how far to move on after them."""

    text: str
    font: ImageFont.FreeTypeFont
    advance: float
    rise: float = 0.0
    colour: Colour | None = None


SUPERSCRIPTS: Final = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789")


@functools.cache
def font_at(path: pathlib.Path, size: float) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size)


HEBREW_FONT: Final = find_font("UNSONG_FONT_HEBREW", ("Noto Sans Hebrew:style=Regular", "DejaVu Sans:style=Book"))
MUSIC_FONT: Final = find_font("UNSONG_FONT_MUSIC", ("DejaVu Sans:style=Book", "Noto Music:style=Regular"))
LOWERCASE_SFX_FONT: Final = find_font(
    "UNSONG_FONT_SFX_LOWER",
    ("Adobe Caslon Pro:style=Italic", "DejaVu Serif:style=Italic", "Liberation Serif:style=Italic"),
)


@functools.cache
def characters(path: pathlib.Path) -> frozenset[int]:
    return frozenset(ttLib.TTFont(path, lazy=True).getBestCmap())


def is_hebrew(char: str) -> bool:
    return "\u0590" <= char <= "\u05ff"


def is_music(char: str) -> bool:
    return char in ("\u266a", "\u266b", "\u266c", "\u2669")


def is_centred(item: Item) -> bool:
    return VOICES[item.voice].centred if item.centred is None else item.centred


def item_tails(item: Item) -> tuple[Point, ...]:
    if item.tails:
        return item.tails
    return (item.tail,) if item.tail else ()


def bend_of(item: Item) -> float:
    return USUAL_BEND[item.voice] if item.bend is None else item.bend


def tracking_of(item: Item) -> float:
    return USUAL_TRACKING.get(item.voice, 0) if item.tracking is None else item.tracking


def type_size(item: Item) -> tuple[float, float]:
    voice = VOICES[item.voice]
    single = voice.one_line_size if len(item.lines) == 1 else None
    return item.size or single or voice.size, item.lead or voice.lead


def pieces(line: str, item: Item) -> tuple[Piece, ...]:
    voice, (size, _) = VOICES[item.voice], type_size(item)
    if voice.small_caps:
        return small_capitals(line, voice.regular, size * SS, tracking_of(item))
    if voice.regular.parent == CUSTOM:
        line = line.upper()
    # Support {rubric} crimson spans in scripture voice (and strip safely otherwise).
    if item.voice == "scripture" and "{" in line:
        segments = re.split(r"(\{[^}]*\})", line)
    else:
        segments = [line]
    out: list[Piece] = []
    for seg in segments:
        if not seg:
            continue
        is_rubric = item.voice == "scripture" and seg.startswith("{") and seg.endswith("}")
        chunk = seg[1:-1] if is_rubric else seg
        piece_colour = RUBRIC if is_rubric else None
        parts = re.split(r"[*_]" if voice.accent else r"(?!)", chunk)
        if len(parts) % 2 == 0:
            raise ValueError(f"{item.name}: a star or underscore has no partner")
        fonts = itertools.cycle((voice.regular, voice.accent or voice.regular))
        for text, path in zip(parts, fonts):
            if not text:
                continue
            for run in re.findall(r"[\u0590-\u05ff]+|[\u2669-\u266c]+|[⁰¹²³⁴⁵⁶⁷⁸⁹]+|[^\u0590-\u05ff\u2669-\u266c⁰¹²³⁴⁵⁶⁷⁸⁹]+", text):
                if run[0] in "⁰¹²³⁴⁵⁶⁷⁸⁹":
                    digits = run.translate(SUPERSCRIPTS)
                    f = font_at(path, size * 0.62 * SS)
                    rise = size * 0.36 * SS
                    out.append(Piece(digits, f, f.getlength(digits), rise, piece_colour))
                    continue
                if is_music(run[0]):
                    f = font_at(MUSIC_FONT, size * 1.15 * SS)
                    out.append(Piece(run, f, f.getlength(run), 0.0, MUSIC_GOLD))
                    continue
                chosen = HEBREW_FONT if is_hebrew(run[0]) and ord(run[0]) not in characters(path) else path
                f = font_at(chosen, size * SS)
                if tracking_of(item):
                    out.extend(dataclasses.replace(p, colour=piece_colour) for p in spaced_letters(run, f, tracking_of(item) * size * SS))
                else:
                    out.append(Piece(run, f, f.getlength(run), 0.0, piece_colour))
    return tuple(out)


def spaced_letters(run: str, font: ImageFont.FreeTypeFont, space: float) -> Iterable[Piece]:
    """Separate letters with extra space between them, still kerned."""
    if pathlib.Path(font.path).parent == CUSTOM:
        # The font picks the I without crossbars from its neighbours, which it can't see in single letters.
        run = re.sub(r"(?<=[^\W\d_])I|I(?=[^\W\d_])", "i", run)
    for char, after in zip(run, (*run[1:], "")):
        kern = font.getlength(char + after) - font.getlength(char) - font.getlength(after) if after else 0
        yield Piece(char, font, font.getlength(char) + kern + space)


def small_capitals(line: str, path: pathlib.Path, size: float, tracking: float) -> tuple[Piece, ...]:
    """Title case in capitals of two sizes, letterspaced but still kerned."""
    large, small = font_at(path, size), font_at(path, size * SMALL_CAPS)
    chosen = tuple(small if c.islower() else large for c in line)
    capitals = line.upper()
    result = []
    for i, (char, font) in enumerate(zip(capitals, chosen, strict=True)):
        advance = font.getlength(char)
        if char == " ":
            advance += (WORD_SPACE + (BEFORE_T_AND_Y if capitals[i + 1 : i + 2] in ("T", "Y") and capitals[i - 1].isalpha() else 0)) * size
        elif i + 1 < len(capitals) and capitals[i + 1] != " ":
            pair = capitals[i : i + 2]
            smaller = min(font, chosen[i + 1], key=lambda f: f.size)
            advance += smaller.getlength(pair) - sum(smaller.getlength(c) for c in pair) + tracking * size
        result.append(Piece(char, font, advance))
    return tuple(result)


def line_width(line: str, item: Item) -> float:
    extra = tracking_of(item) * type_size(item)[0] if item.tracking and not VOICES[item.voice].small_caps else 0  # after the last letter
    return sum(p.advance for p in pieces(line, item)) / SS - extra


def capital_height(item: Item) -> float:
    font = font_at(VOICES[item.voice].regular, type_size(item)[0] * SS)
    return -font.getbbox("H", anchor="ls")[1] / SS


def text_size(item: Item) -> tuple[float, float]:
    """Width of the longest line, and height from the first capitals to the last baseline."""
    return max(line_width(line, item) for line in item.lines), (len(item.lines) - 1) * type_size(item)[1] + capital_height(item)


def line_corners(item: Item) -> tuple[Point, ...]:
    """How far the corners of each centred line are from the middle of the words, across and up or down."""
    lead, cap, (_, height) = type_size(item)[1], capital_height(item), text_size(item)
    return tuple(
        (line_width(line, item) / 2, abs(edge))
        for i, line in enumerate(item.lines)
        for edge in (-height / 2 + i * lead, -height / 2 + i * lead + cap)
    )


def margin_of(item: Item) -> float:
    return min(max(item.margin, 0.1), 3.0)


def padding(item: Item) -> tuple[float, float]:
    """Beside and above the words."""
    voice, margin = VOICES[item.voice], margin_of(item)
    return voice.pad_x * margin, voice.pad_y * margin


def least_room(item: Item) -> float:
    """The smallest space between the words and the edge of a "bubble". A small margin makes it smaller."""
    return LEAST_ROOM * min(margin_of(item), 1)


def least_bubble(item: Item) -> tuple[float, float]:
    """The smallest "bubble" that the block of words fits in. Those in a balloon must also clear its rounded corners."""
    width, height = text_size(item)
    if item.frame:
        picture, (x0, y0, x1, y1) = framed(item.frame), FRAME_INSIDE
        scale = max(width / (x1 - x0), height / (y1 - y0))
        return picture.width * scale, picture.height * scale
    room = 2 * (least_room(item) + (18 if item.voice == "uriel" else 4 if item.voice in BOXES else 0))
    return width + room, height + room


def words_fit(item: Item) -> bool:
    """Whether the words fit in the item's "bubble"."""
    if item.bubble is None:
        return True
    if any(have < need for have, need in zip(item.bubble, least_bubble(item), strict=True)):
        return False
    a, b = (length / 2 - least_room(item) for length in item.bubble)
    return item.voice != "speech" or all((x / a) ** ROUND + (y / b) ** ROUND <= 1 for x, y in line_corners(item))


def balloon_radii(item: Item) -> tuple[float, float]:
    """Half width and half height of a balloon: the smallest rounded one that clears every line, unless it has a "bubble"."""
    if item.bubble:
        return item.bubble[0] / 2, item.bubble[1] / 2
    pad_x, pad_y = padding(item)
    width, height = text_size(item)
    corners = tuple((x + pad_x, y + pad_y / 2) for x, y in line_corners(item))
    options = []
    side, above = (length * margin_of(item) for length in LEAST_PADDING)
    for b in np.arange(height / 2 + above, height / 2 + max(above, LEAST_PADDING[1]) * 3, 1):
        a = max(width / 2 + side, *(x / (1 - (y / b) ** ROUND) ** (1 / ROUND) for x, y in corners))
        options.append((a * b * (1 + 0.15 * abs(math.log(a / b / 1.8))), a, float(b)))
    return min(options)[1:]


TAIL_DEPTH: Final = 14  # how far inside the balloon each corner of the tail starts
ROUND: Final = 2.7  # 2 is an ellipse; higher numbers are squarer
RADIO_SPIKE: Final = 28  # outward reach of spikes on a jagged radio speech balloon


@functools.cache
def effect(item: Item) -> Image.Image:
    """Draw a sound effect at twice its size: heavy, slightly uneven letters that grow as they rise."""
    size = type_size(item)[0] * 2
    if item.colour == "ink":
        if item.lowercase:
            lines = list(item.lines)
            font = font_at(LOWERCASE_SFX_FONT, size)
        else:
            lines = [line.replace("I", "i") for line in item.lines]
            font = font_at(VOICES["sfx"].regular, size)
        lead = round(size * 1.15)
        widths = [font.getlength(line) for line in lines]
        canvas = Image.new("L", (round(max(widths) + size * 2), round(lead * len(lines) + size * 2)))
        draw = ImageDraw.Draw(canvas)
        for row, (line, w) in enumerate(zip(lines, widths, strict=True)):
            draw.text(((canvas.width - w) / 2, size + row * lead), line, font=font, fill=255, anchor="lt")
        box = canvas.getbbox()
        alpha = np.asarray(canvas.crop(box), float)
        colours = np.broadcast_to(np.array(EFFECTS["ink"][0], float), (*alpha.shape, 3))
        picture = np.dstack([colours, alpha]).round().astype("uint8")
        turned = Image.fromarray(picture, "RGBA").rotate(item.angle, Image.Resampling.BICUBIC, expand=True)
        return turned.crop(turned.getchannel("A").getbbox())
    lines = [line.replace("I", "i") for line in item.lines]  # the font keeps the I without crossbars under i
    if len(lines) == 1:
        letters = lines[0]
        canvas = Image.new("L", (round(size * (len(letters) + 2)), round(size * 3)))
        fill, edge = ImageDraw.Draw(canvas), canvas.copy()
        outline = ImageDraw.Draw(edge)
        x, baseline = size, size * 2
        for i, letter in enumerate(letters):
            grown = size * (1 + item.swell * (i / max(len(letters) - 1, 1) - 0.5))
            font = font_at(VOICES["sfx"].regular, grown)
            y = baseline + grown * (0.035 if i % 2 else -0.035)
            fill.text((x, y), letter, font=font, fill=255, anchor="ls")
            outline.text((x, y), letter, font=font, fill=255, anchor="ls", stroke_width=round(size * 0.08), stroke_fill=255)
            x += font.getlength(letter) + size * tracking_of(item)
    else:
        max_len = max(len(ln) for ln in lines)
        lead = round(size * 1.18)
        canvas = Image.new("L", (round(size * (max_len + 3)), round(lead * len(lines) + size * 2.5)))
        fill, edge = ImageDraw.Draw(canvas), canvas.copy()
        outline = ImageDraw.Draw(edge)
        total_chars = max(sum(len(ln) for ln in lines) - 1, 1)
        seen = 0
        for row, letters in enumerate(lines):
            # Measure line width first to centre each stacked row
            widths = []
            for j, letter in enumerate(letters):
                grown = size * (1 + item.swell * ((seen + j) / total_chars - 0.5))
                widths.append((letter, grown, font_at(VOICES["sfx"].regular, grown)))
            row_w = sum(f.getlength(ch) + size * tracking_of(item) for ch, _, f in widths) - size * tracking_of(item)
            x = (canvas.width - row_w) / 2
            baseline = size * 1.6 + row * lead
            for j, (letter, grown, font) in enumerate(widths):
                y = baseline + grown * (0.035 if (seen + j) % 2 else -0.035)
                fill.text((x, y), letter, font=font, fill=255, anchor="ls")
                outline.text((x, y), letter, font=font, fill=255, anchor="ls", stroke_width=round(size * 0.08), stroke_fill=255)
                x += font.getlength(letter) + size * tracking_of(item)
            seen += len(letters)
    box = edge.getbbox()
    top, bottom = (np.array(c, float) for c in EFFECTS[item.colour])
    down = np.linspace(0, 1, box[3] - box[1])[:, None, None] ** 1.3
    inside = np.asarray(canvas.crop(box), float)[..., None] / 255
    colours = (top + (bottom - top) * down) * inside + np.array(INK, float) * (1 - inside)
    picture = np.dstack([colours, np.asarray(edge.crop(box), float)]).round().astype("uint8")
    turned = Image.fromarray(picture, "RGBA").rotate(item.angle, Image.Resampling.BICUBIC, expand=True)
    return turned.crop(turned.getchannel("A").getbbox())


def outer_box(item: Item) -> Box:
    x, y = item.at
    if item.voice == "ring":
        r = item.radius or 240.0
        return x - r - 24, y - r - 24, x + r + 24, y + r + 24
    if item.voice == "sfx":
        picture = effect(item)
        return x - picture.width / 4, y - picture.height / 4, x + picture.width / 4, y + picture.height / 4
    pad_x, pad_y = padding(item)
    width, height = text_size(item)
    if item.voice == "speech":
        if item.thought:
            pts = thought_outline(item)
            xs, ys = zip(*pts, strict=True)
            return min(xs) - 8, min(ys) - 8, max(xs) + 8, max(ys) + 8
        a, b = balloon_radii(item)
        extra = RADIO_SPIKE if (item.radio or item.burst) else 0
        return x - a - extra, y - b - extra, x + a + extra, y + b + extra
    if item.voice == "scripture":
        if item.quad:
            xs, ys = zip(*item.quad, strict=True)
            return min(xs), min(ys), max(xs), max(ys)
        w, h = item.bubble or (width + 2 * voice.pad_x, height + 2 * voice.pad_y)
        return x, y, x + w, y + h
    if item.voice in BOXES:
        w, h = item.bubble or (width + 2 * pad_x, height + 2 * pad_y)
        extra = RADIO_SPIKE if item.radio else 0
        return x - extra, y - extra, x + w + extra, y + h + extra
    if item.frame:
        scale = frame_scale(item)
        picture = framed(item.frame)
        mid_x, mid_y = (FRAME_INSIDE[0] + FRAME_INSIDE[2]) / 2, (FRAME_INSIDE[1] + FRAME_INSIDE[3]) / 2
        return x - mid_x * scale, y - mid_y * scale, x + (picture.width - mid_x) * scale, y + (picture.height - mid_y) * scale
    border = 14 if item.voice == "uriel" else 0  # gold line, gap and thin line
    half_w, half_h = width / 2 + pad_x + border, height / 2 + pad_y + border
    if item.bubble:
        half_w, half_h = item.bubble[0] / 2, item.bubble[1] / 2
    own = x - half_w, y - half_h, x + half_w, y + half_h
    if item.cover is None:
        return own
    x0, y0, x1, y1 = item.cover
    return min(own[0], x0 - 5), min(own[1], y0 - 5), max(own[2], x1 + 5), max(own[3], y1 + 5)


@functools.cache
def framed(colour: str) -> Image.Image:
    """A telepathy frame with its flat green background made transparent."""
    pixels = np.asarray(Image.open(FRAMES / f"telepathy-frame-{colour}-chroma.png").convert("RGB"), float)
    red, green, blue = np.moveaxis(pixels, -1, 0)
    spill = np.clip(green - np.maximum(red, blue), 0, None)
    # The pale blue inside is a little green too, so only strong green counts as background.
    alpha = 1 - np.clip((spill - 30) / 190, 0, 1)
    clean = np.stack([red, np.where(spill > 30, np.maximum(red, blue), green), blue], -1)
    return Image.fromarray(np.dstack([clean, alpha * 255]).round().astype("uint8"), "RGBA")


def frame_scale(item: Item) -> float:
    if item.bubble:
        return item.bubble[0] / framed(item.frame).width
    width, height = text_size(item)
    pad_x, pad_y = padding(item)
    x0, y0, x1, y1 = FRAME_INSIDE
    return max((width + 2 * pad_x) / (x1 - x0), (height + 2 * pad_y) / (y1 - y0), 0.24)


def text_centre(item: Item) -> Point:
    if item.frame:
        return item.at
    x0, y0, x1, y1 = outer_box(item)
    return (x0 + x1) / 2, (y0 + y1) / 2


def plain(text: str) -> str:
    """Reduce a line to what must match between the page and the script."""
    swaps = {"’": "'", "‘": "'", "“": '"', "”": '"', "…": "...", "–": "-", "—": "-", "--": "-", "*": "", "_": "", "{": "", "}": "", "♪": ""}
    for old, new in swaps.items():
        text = text.replace(old, new)
    text = re.sub(r"\s*\.\.\.\s*", "...", text.replace(" / ", " "))
    return re.sub(r"\s+", " ", text).strip().upper().removesuffix(".")


def joined(lines: Iterable[str]) -> str:
    return re.sub(r"(?<=\w-) (?=\w)", "", " ".join(lines))


def script_panels(chapter: str, page: int) -> Sequence[Mapping[str, object]]:
    board = json.loads((PROJECT / f"chapters/{chapter}/storyboard.json").read_text(encoding="utf-8"))
    for entry in board["pages"]:
        if entry["page"] == page:
            return entry["panels"]
    raise SystemExit(f"The script of {chapter} has no page {page}.")


def script_lines(chapter: str, page: int) -> tuple[str, ...]:
    panels = script_panels(chapter, page)
    spoken = tuple((d["type"], d["text"]) for q in panels for d in q["dialogue"])
    sounds = tuple(("sfx", s["text"]) for q in panels for s in q.get("sfx", ()))
    captions = tuple(("caption", c["text"] if isinstance(c, dict) else c) for q in panels for c in q.get("captions", ()))
    return tuple(t.strip().removeprefix("[").removesuffix("]") if kind == "telepathy" else t for kind, t in (*spoken, *captions, *sounds))


def script_words(script: tuple[str, int], voice: str, place: tuple[int, str, int], *, split: bool = False, stress: Sequence[int] = ()) -> tuple[str, ...]:
    """The words of one line of the script, in the capitals that its voice uses."""
    panel, kind, index = place
    found = next((q for q in script_panels(*script) if q["panel"] == panel), {}).get(kind, ())
    if index >= len(found):
        raise SystemExit(f"The script has no panel {panel}, {kind} {index}.")
    entry = found[index]
    text = (entry["text"] if isinstance(entry, dict) else entry).replace("'", "’")
    if voice == "telepathy":
        text = text.strip().removeprefix("[").removesuffix("]")
    text = text.replace(" / ", " ")  # a slash in the script marks the end of a line of verse
    words = text.upper().split() if voice in ("speech", "voiceover", "sfx") else text.split()
    if voice == "uriel":
        words = [re.sub(r"[^\W\d_]", lambda m: m[0].upper(), w.lower(), count=1) for w in words]
    words = [f"*{word}*" if i in stress else word for i, word in enumerate(words)]
    if split:
        words = [part + (GLUE if part is not parts[-1] else "") for word in words for parts in (name_parts(word),) for part in parts]
    return tuple(words)


def from_script(script: tuple[str, int], voice: str, place: tuple[int, str, int], breaks: Sequence[int], *, split: bool = False, shout: bool = False, stress: Sequence[int] = ()) -> tuple[str, ...]:
    """Take one line of the script and break it."""
    words, (panel, kind, index) = script_words(script, voice, place, split=split, stress=stress), place
    if sum(breaks) != len(words):
        raise SystemExit(f"Panel {panel}, {kind} {index} has {len(words)} words, but the breaks add up to {sum(breaks)}.")
    ends = tuple(itertools.accumulate(breaks))
    lines = tuple(" ".join(words[end - n : end]).replace(GLUE + " ", "").removesuffix(GLUE) for end, n in zip(ends, breaks, strict=True))
    return tuple(f"*{line}*" for line in lines) if shout else lines


def name_parts(word: str) -> tuple[str, ...]:
    """Cut a long hyphenated Name after each hyphen or ellipsis. Other words stay whole."""
    return tuple(re.findall(r"…?[^-…]+[-…]?", word)) if word.count("-") + word.count("…") >= LONG_NAME else (word,)


def stranded(lines: Sequence[str]) -> tuple[str, ...]:
    """Lines that end with the first one to three words of a new sentence."""
    return tuple(line for line in lines[:-1] if re.search(r"[.!?…][”’\"']?(?: [^\s.!?…]+){1,3}$", line))


def even_breaks(words: Sequence[str], count: int, item: Item) -> tuple[int, ...]:
    """The number of words on each of "count" lines that makes them as even as possible, in the type of the item."""

    def width(start: int, end: int) -> float:
        return line_width(" ".join(words[start:end]).replace("- ", "-").replace(GLUE + " ", "").removesuffix(GLUE), item)

    total = len(words)
    goal = width(0, total) / count

    def cost_of(start: int, end: int) -> float:
        strands = end < total and stranded((" ".join(words[start:end]), ""))
        return (width(start, end) - goal) ** 2 + (STRANDED * goal**2 if strands else 0)

    best: dict[int, tuple[float, tuple[int, ...]]] = {0: (0.0, ())}
    for _ in range(count):
        best = {
            end: min((cost + cost_of(start, end), (*parts, end - start)) for start, (cost, parts) in best.items() if start < end)
            for end in range(1, total + 1)
            if any(start < end for start in best)
        }
    return best[total][1]


def shortest_share(lines: Sequence[str], item: Item) -> float:
    """The shortest line's share of the widest one. The last line doesn't count, because it may end early."""
    widths = tuple(line_width(line, item) for line in lines)
    return min(widths[:-1], default=0) / max(widths) if len(widths) > 1 else 1


def pauses(lines: Sequence[str]) -> int:
    """How many lines before the last end at a pause, such as a sentence or a line of verse. Those breaks are usually meant."""
    return sum(bool(re.search(r"[.!?…,;:–—][”’\"']*$", line)) for line in lines[:-1])


def better_breaks(item: Item) -> tuple[int, ...] | None:
    """Breaks that make uneven narration clearly more even on as many lines, in a box that is no wider."""
    if item.voice not in BOXES or shortest_share(item.lines, item) >= UNEVEN:
        return None
    words = tuple(" ".join(item.lines).split())
    if any(mark in word for word in words for mark in "*_") or len(words) < len(item.lines):
        return None  # emphasis can run over several words, and a break inside it would lose its partner
    breaks = even_breaks(words, len(item.lines), item)
    lines = tuple(" ".join(words[end - n : end]) for end, n in zip(itertools.accumulate(breaks), breaks, strict=True))
    narrower = max(line_width(line, item) for line in lines) <= text_size(item)[0]
    gains = shortest_share(lines, item) >= shortest_share(item.lines, item) + LEAST_GAIN
    keeps_sense = pauses(lines) >= pauses(item.lines) and len(stranded(lines)) <= len(stranded(item.lines))
    opens_quote = any(re.search(r"(?:^| )[“‘][^ ”’]+$", line) for line in lines[:-1])
    return breaks if narrower and gains and keeps_sense and not opens_quote else None


def overlap(a: Box, b: Box, gap: float = 0) -> bool:
    return a[0] < b[2] + gap and b[0] < a[2] + gap and a[1] < b[3] + gap and b[1] < a[3] + gap


def advisories(layout: Layout, height: float) -> tuple[str, ...]:
    """Soft layout notes that print in letter() without blocking a save."""
    notes = []
    notes.extend(f"{a.name} and {b.name} are too close" for a, b in itertools.combinations(layout.items, 2) if not (a.join and a.join == b.join) and overlap(outer_box(a), outer_box(b), GAP))
    for item in layout.items:
        box = outer_box(item)
        if breaks := better_breaks(item):
            notes.append(f"{item.name}: its lines are uneven; \"breaks\": {list(breaks)} would be more even")
        if layout.script and item.stands_for is not None:
            notes.append(f"{item.name}: its words were changed from the script's {item.stands_for!r}" if item.stands_for else f"{item.name}: it isn't in the script")
        if item.tail and not item.frame:
            length = math.dist(item.tail, (min(max(item.tail[0], box[0]), box[2]), min(max(item.tail[1], box[1]), box[3])))
            if length > LONGEST_TAIL:
                notes.append(f"{item.name}: its tail is {length:.0f} px long, over {LONGEST_TAIL}")
        middle = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        for panel in (q for q in layout.panels if item.voice not in ("sfx", "ring") and q[0] <= middle[0] <= q[2] and q[1] <= middle[1] <= q[3]):
            gaps = box[0] - panel[0], box[1] - panel[1], panel[2] - box[2], panel[3] - box[3]
            notes.extend(f"{item.name}: {gap:.0f} px from the {side} panel line" for side, gap in zip(("left", "top", "right", "bottom"), gaps, strict=True) if abs(gap) < BORDER_GAP)
    return tuple(notes)


def is_in_front(item: Item, area: Box) -> bool:
    """Whether something in this area was traced to be in front of the item."""
    return any(overlap((min(xs), min(ys), max(xs), max(ys)), area) for xs, ys in (zip(*shape, strict=True) for shape in item.behind))


def words_in_script(item: Item) -> str:
    """The script line that an item accounts for."""
    return joined(item.lines) if item.stands_for is None else item.stands_for


def problems(layout: Layout, height: float) -> tuple[str, ...]:
    found = []
    for item in layout.items:
        voice, box = VOICES[item.voice], outer_box(item)
        have = (characters(voice.regular) & characters(voice.accent or voice.regular)) | characters(HEBREW_FONT) | characters(MUSIC_FONT)
        if item.voice == "sfx" and item.lowercase:
            have = have | characters(LOWERCASE_SFX_FONT)
        text = ("".join(item.lines).upper() if (voice.small_caps or (voice.regular.parent == CUSTOM and not item.lowercase)) else "".join(item.lines)).translate(SUPERSCRIPTS)
        if missing := {c for c in text if ord(c) not in have and c not in "*_{}"}:
            found.append(f"{item.name}: missing from the font: {sorted(missing)}")
        if item.voice == "telepathy" and not (item.room or item.frame):
            found.append(f"{item.name}: needs a room or a frame")
        if not words_fit(item):
            found.append(f"{item.name}: the words don't fit in its bubble")
        if item.room:
            r, (w, h) = item.room, text_size(item)
            if abs(item.at[0] - (r[0] + r[2]) / 2) + w / 2 + padding(item)[0] > (r[2] - r[0]) / 2 or abs(item.at[1] - (r[1] + r[3]) / 2) + h / 2 + padding(item)[1] > (r[3] - r[1]) / 2:
                found.append(f"{item.name}: doesn't fit inside its frame")
        if not (0 <= box[0] and 0 <= box[1] and box[2] <= PAGE_WIDTH and box[3] <= height):
            found.append(f"{item.name}: runs off the page")
        found.extend(f"{item.name}: covers {tuple(round(v) for v in clear)}, which must stay clear" for clear in layout.keep_clear if overlap(box, clear) and not is_in_front(item, clear))
    for item, other in itertools.permutations(layout.items, 2):
        if item.join and item.join == other.join:
            continue
        if item.tail_behind:
            continue
        if item.tail and not item.frame and any(overlap((x, y, x, y), outer_box(other), 4) for x, y in tail_points(item)):
            found.append(f"the tail of {item.name} touches {other.name}")
    if layout.script:
        wanted = collections.Counter(plain(t) for t in script_lines(*layout.script))
        got = collections.Counter(text for text in (*(plain(words_in_script(i)) for i in layout.items), *map(plain, layout.elsewhere)) if text)
        found.extend(f"in the script but not on the page: {t}" for t in (wanted - got))
        found.extend(f"on the page but not in the script: {t}" for t in (got - wanted))
    return tuple(found)


def curve(start: Point, control: Point, end: Point, steps: int = 40) -> tuple[Point, ...]:
    t = np.linspace(0, 1, steps)[:, None]
    p0, p1, p2 = (np.array(p, float) for p in (start, control, end))
    return tuple(map(tuple, (1 - t) ** 2 * p0 + 2 * t * (1 - t) * p1 + t**2 * p2))


def radio_box_outline(box: Box) -> tuple[Point, ...]:
    """A sharp-edged rectangular radio/PA caption box with crisp jagged teeth along its four straight edges."""
    x0, y0, x1, y1 = box[0] + RADIO_SPIKE, box[1] + RADIO_SPIKE, box[2] - RADIO_SPIKE, box[3] - RADIO_SPIKE
    spike = RADIO_SPIKE * 0.72
    pts: list[Point] = []
    edges = (
        ((x0, y0), (x1, y0), (0.0, -1.0)),
        ((x1, y0), (x1, y1), (1.0, 0.0)),
        ((x1, y1), (x0, y1), (0.0, 1.0)),
        ((x0, y1), (x0, y0), (-1.0, 0.0)),
    )
    for edge_idx, (start, end, normal) in enumerate(edges):
        sx, sy = start
        ex, ey = end
        length = math.hypot(ex - sx, ey - sy)
        pts.append((sx + normal[0] * 3.0, sy + normal[1] * 3.0))
        teeth = max(2, round(length / 72))
        for k in range(1, 2 * teeth):
            t = k / (2 * teeth)
            px = sx + (ex - sx) * t
            py = sy + (ey - sy) * t
            if k % 2 == 1:
                reach = spike * (0.7 + 0.3 * (0.5 + 0.5 * math.sin((edge_idx * 7 + k) * 2.1)))
                pts.append((px + normal[0] * reach, py + normal[1] * reach))
            else:
                pts.append((px - normal[0] * 3.5, py - normal[1] * 3.5))
    return tuple(pts)


def radio_box_tail(item: Item, box: Box) -> tuple[Point, ...]:
    """A crisp lightning-bolt zigzag tail extending from a rectangular radio/PA caption box."""
    inner = (box[0] + RADIO_SPIKE, box[1] + RADIO_SPIKE, box[2] - RADIO_SPIKE, box[3] - RADIO_SPIKE)
    base_pt, way, half = plaque_base(item, inner)
    root = np.array(base_pt, float)
    tip = np.array(item.tail, float)
    stem = tip - root
    length = float(np.linalg.norm(stem))
    direction = stem / max(length, 1e-9)
    side = np.array((-direction[1], direction[0]))
    jog = min(22.0, max(12.0, length * 0.12))
    mid_w = min(10.0, half * 0.55)
    inward = -direction * 8.0
    left_base = root + np.array(way, float) * half + inward
    right_base = root - np.array(way, float) * half + inward

    def loc(along_f: float, perp_px: float) -> Point:
        p = root + direction * (along_f * length) + side * perp_px
        return float(p[0]), float(p[1])

    return (
        (float(left_base[0]), float(left_base[1])),
        loc(0.54, jog + mid_w),
        loc(0.46, -jog + mid_w),
        (float(tip[0]), float(tip[1])),
        loc(0.36, -jog - mid_w),
        loc(0.44, jog - mid_w),
        (float(right_base[0]), float(right_base[1])),
    )


def burst_outline(item: Item) -> tuple[Point, ...]:
    """A jagged comic shout burst balloon: concave scalloped valleys meeting sharp outward points."""
    a, b = balloon_radii(item)
    perimeter = math.pi * (3 * (a + b) - math.sqrt((3 * a + b) * (a + 3 * b)))
    spikes = max(14, round(perimeter / 78))
    # Sample evenly by arc-length around the superellipse so spikes stay crisp on all 4 sides
    t_dense = np.linspace(0.0, 2 * math.pi, 1440, endpoint=False)
    rx = item.at[0] + a * np.sign(np.cos(t_dense)) * np.abs(np.cos(t_dense)) ** (2 / ROUND)
    ry = item.at[1] + b * np.sign(np.sin(t_dense)) * np.abs(np.sin(t_dense)) ** (2 / ROUND)
    arc = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(rx, append=rx[0]), np.diff(ry, append=ry[0])))])
    targets = np.linspace(0.0, arc[-1], spikes, endpoint=False)
    base_x = np.interp(targets, arc[:-1], rx)
    base_y = np.interp(targets, arc[:-1], ry)
    mid_targets = (targets + arc[-1] / (2 * spikes)) % arc[-1]
    mid_x = np.interp(mid_targets, arc[:-1], rx)
    mid_y = np.interp(mid_targets, arc[:-1], ry)
    cx, cy = item.at
    pts: list[Point] = []
    for i in range(spikes):
        nxt = (i + 1) % spikes
        v0 = np.array([base_x[i] - cx, base_y[i] - cy], float)
        v1 = np.array([base_x[nxt] - cx, base_y[nxt] - cy], float)
        vm = np.array([mid_x[i] - cx, mid_y[i] - cy], float)
        u0 = v0 / max(float(np.linalg.norm(v0)), 1e-6)
        u1 = v1 / max(float(np.linalg.norm(v1)), 1e-6)
        um = vm / max(float(np.linalg.norm(vm)), 1e-6)
        push0 = RADIO_SPIKE * (0.72 + 0.28 * (0.5 + 0.5 * math.sin(i * 2.3)))
        push1 = RADIO_SPIKE * (0.72 + 0.28 * (0.5 + 0.5 * math.sin(nxt * 2.3)))
        p0 = (float(base_x[i] + u0[0] * push0), float(base_y[i] + u0[1] * push0))
        p1 = (float(base_x[nxt] + u1[0] * push1), float(base_y[nxt] + u1[1] * push1))
        valley = (float(mid_x[i] - um[0] * 10.0), float(mid_y[i] - um[1] * 10.0))
        pts.extend(curve(p0, valley, p1, steps=10)[:-1])
    return tuple(pts)


def solve_perspective(dst: Sequence[Point], src: Sequence[Point]) -> tuple[float, ...]:
    """8-coefficient matrix mapping output image pixels (dst) back into source coordinates (src)."""
    matrix = []
    rhs = []
    for (x, y), (u, v) in zip(dst, src, strict=True):
        matrix.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        matrix.append([0, 0, 0, x, y, 1, -v * x, -v * y])
        rhs.extend((u, v))
    coeffs = np.linalg.solve(np.array(matrix, float), np.array(rhs, float))
    return tuple(float(c) for c in coeffs)


def draw_parchment_rect(big: Image.Image, draw: ImageDraw.ImageDraw, p0: Point, p1: Point, fill: Colour, *, filigree: bool = False) -> None:
    """Warm hand-painted parchment box with subtle vignette shading, soft drop shadow, and optional corner filigree."""
    x0, y0 = round(p0[0]), round(p0[1])
    x1, y1 = round(p1[0]), round(p1[1])
    w, h = max(x1 - x0, 2), max(y1 - y0, 2)
    # Soft ambient drop shadow
    sh = Image.new("RGBA", big.size, (0, 0, 0, 0))
    sh_draw = ImageDraw.Draw(sh)
    off = 6 * SS
    sh_draw.rectangle([x0 + off, y0 + off, x1 + off, y1 + off], fill=(28, 20, 14, 72))
    sh = sh.filter(ImageFilter.GaussianBlur(5 * SS))
    big.paste(Image.alpha_composite(big.convert("RGBA"), sh).convert("RGB"))
    # Watercolor vignette parchment fill
    yy, xx = np.mgrid[0:h, 0:w]
    nx = np.abs((xx / max(w - 1, 1)) * 2.0 - 1.0)
    ny = np.abs((yy / max(h - 1, 1)) * 2.0 - 1.0)
    edge = np.clip(np.maximum(nx, ny) ** 2.6, 0.0, 1.0)[..., None]
    base = np.array(fill, float)
    rim = np.array(VERSE_EDGE, float)
    # Subtle warm organic watercolor drift
    drift = (np.sin(xx / (28.0 * SS)) * np.cos(yy / (22.0 * SS)))[..., None] * 3.5
    patch = np.clip(base * (1 - 0.55 * edge) + rim * (0.55 * edge) + drift, 0, 255).round().astype("uint8")
    big.paste(Image.fromarray(patch, "RGB"), (x0, y0))
    if filigree:
        draw.rectangle([x0, y0, x1, y1], outline=(132, 98, 38), width=5 * SS)
        ins = 11 * SS
        draw.rectangle([x0 + ins, y0 + ins, x1 - ins, y1 - ins], outline=GOLD, width=2 * SS)
        # Ornate gilded corner medallions/scrollwork flourishes
        arm = min(38 * SS, w // 5, h // 4)
        for cx, sx in ((x0 + ins, 1), (x1 - ins, -1)):
            for cy, sy in ((y0 + ins, 1), (y1 - ins, -1)):
                # Curved corner bracket + gold dot
                c_pts = curve((cx + sx * arm, cy + sy * 4 * SS), (cx + sx * 10 * SS, cy + sy * 10 * SS), (cx + sx * 4 * SS, cy + sy * arm), steps=18)
                draw.line(list(c_pts), fill=GOLD, width=3 * SS)
                r = 5 * SS
                dx, dy = cx + sx * 14 * SS, cy + sy * 14 * SS
                draw.ellipse([dx - r, dy - r, dx + r, dy + r], fill=GOLD, outline=SEPIA_INK, width=SS)
    else:
        draw.rectangle([x0, y0, x1, y1], outline=INK, width=4 * SS)
        ins = 8 * SS
        if w > 30 * SS and h > 30 * SS:
            draw.rectangle([x0 + ins, y0 + ins, x1 - ins, y1 - ins], outline=(196, 178, 146), width=max(1, round(1.5 * SS)))


def draw_parchment_ribbon(big: Image.Image, draw: ImageDraw.ImageDraw, p0: Point, p1: Point) -> None:
    """Aged curled parchment scroll ribbon for verse (Lowell / Blake), with shaded rolled ends and gentle shadow."""
    x0, y0 = round(p0[0]), round(p0[1])
    x1, y1 = round(p1[0]), round(p1[1])
    w, h = max(x1 - x0, 2), max(y1 - y0, 2)
    curl_w = min(22 * SS, max(12 * SS, w // 14))
    curl_drop = min(14 * SS, max(8 * SS, h // 8))
    # Subtle arched scroll contour (gentle organic bow)
    bow = min(7 * SS, max(3 * SS, h // 24))
    top_edge = curve((x0 + curl_w // 2, y0), ((x0 + x1) / 2, y0 - bow), (x1 - curl_w // 2, y0), steps=24)
    bot_edge = curve((x1 - curl_w // 2, y1), ((x0 + x1) / 2, y1 + bow), (x0 + curl_w // 2, y1), steps=24)
    body = (*top_edge, (x1, y0 + curl_drop // 2), (x1 - curl_w // 3, (y0 + y1) / 2), (x1, y1 - curl_drop // 2), *bot_edge, (x0, y1 - curl_drop // 2), (x0 + curl_w // 3, (y0 + y1) / 2), (x0, y0 + curl_drop // 2))
    # Tucked curl tabs behind upper-left & lower-right ends
    left_curl = [(x0, y0 + curl_drop // 2), (x0 - curl_w // 2, y0 + curl_drop), (x0 - curl_w // 3, y1 - curl_drop // 2), (x0 + curl_w // 2, y1)]
    right_curl = [(x1, y0 + curl_drop // 2), (x1 + curl_w // 2, y0 + curl_drop), (x1 + curl_w // 3, y1 - curl_drop // 2), (x1 - curl_w // 2, y1)]
    # Ambient shadow
    sh = Image.new("RGBA", big.size, (0, 0, 0, 0))
    sh_draw = ImageDraw.Draw(sh)
    off = 6 * SS
    sh_draw.polygon([(px + off, py + off) for px, py in body], fill=(32, 22, 14, 78))
    sh = sh.filter(ImageFilter.GaussianBlur(5 * SS))
    big.paste(Image.alpha_composite(big.convert("RGBA"), sh).convert("RGB"))
    # Draw darker underside curls first
    for curl in (left_curl, right_curl):
        draw.polygon(curl, fill=VERSE_FOLD, outline=SEPIA_INK)
        draw.line([*curl, curl[0]], fill=SEPIA_INK, width=round(2.8 * SS), joint="curve")
    # Paint shaded aged parchment body through polygon mask
    mask = Image.new("L", big.size, 0)
    ImageDraw.Draw(mask).polygon(body, fill=255)
    bx0, by0, bx1, by1 = mask.getbbox()
    bw, bh = max(bx1 - bx0, 1), max(by1 - by0, 1)
    yy, xx = np.mgrid[0:bh, 0:bw]
    nx = np.abs((xx / max(bw - 1, 1)) * 2.0 - 1.0)
    ny = np.abs((yy / max(bh - 1, 1)) * 2.0 - 1.0)
    edge = np.clip(np.maximum(nx, ny) ** 2.3, 0.0, 1.0)[..., None]
    patch = np.clip(np.array(VERSE_PARCHMENT, float) * (1 - 0.65 * edge) + np.array(VERSE_EDGE, float) * (0.65 * edge), 0, 255).round().astype("uint8")
    tex = Image.new("RGB", big.size, VERSE_PARCHMENT)
    tex.paste(Image.fromarray(patch, "RGB"), (bx0, by0))
    big.paste(tex, (0, 0), mask)
    draw.line([*body, body[0]], fill=SEPIA_INK, width=round(3.2 * SS), joint="curve")


def draw_scripture(art: Image.Image, item: Item) -> None:
    """Typeset Book of Jezuboad scripture in Garamond with rubricated crimson initials, optionally perspective- and curve-warped onto parchment."""
    width, height = text_size(item)
    pad = 16
    w_px = round((width + 2 * pad) * SS)
    h_px = round((height + 2 * pad) * SS)
    layer = Image.new("RGBA", (w_px, h_px), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    baseline = (pad + capital_height(item)) * SS
    lead_px = type_size(item)[1] * SS
    for line in item.lines:
        px = ((width - line_width(line, item)) / 2 + pad) * SS if is_centred(item) else pad * SS
        for piece in pieces(line, item):
            draw.text((px, baseline - piece.rise), piece.text, font=piece.font, fill=(*(piece.colour or SEPIA_INK), 255), anchor="ls")
            px += piece.advance
        baseline += lead_px
    if item.quad:
        bend = max(-2.0, min(2.0, item.bend or 0.0))
        src_pts = [(0.0, 0.0), (float(w_px), 0.0), (float(w_px), float(h_px)), (0.0, float(h_px))]
        if bend:
            fwd = solve_perspective(src_pts, list(item.quad))
            a, b, c, d, e, f, g, h = fwd
            sample_xs: list[float] = []
            sample_ys: list[float] = []
            for t in np.linspace(0.0, 1.0, 25):
                sx = float(t) * w_px
                dy = bend * w_px * 4.0 * float(t) * (1.0 - float(t))
                for sy in (dy, h_px + dy):
                    denom = g * sx + h * sy + 1.0
                    if abs(denom) > 1e-9:
                        sample_xs.append((a * sx + b * sy + c) / denom)
                        sample_ys.append((d * sx + e * sy + f) / denom)
            x0 = max(0, math.floor(min(sample_xs)) - 6)
            y0 = max(0, math.floor(min(sample_ys)) - 6)
            x1 = min(art.width, math.ceil(max(sample_xs)) + 6)
            y1 = min(art.height, math.ceil(max(sample_ys)) + 6)
            bw, bh = x1 - x0, y1 - y0
            local_dst = [(qx - x0, qy - y0) for qx, qy in item.quad]
            ia, ib, ic, id_, ie, if_, ig, ih = solve_perspective(local_dst, src_pts)
            # 2x supersampled exact inverse perspective + parabolic page-arch lookup
            sub = 2
            yy, xx = np.mgrid[0 : bh * sub, 0 : bw * sub]
            dx = (xx + 0.5) / sub
            dy_grid = (yy + 0.5) / sub
            denom = ig * dx + ih * dy_grid + 1.0
            sx = (ia * dx + ib * dy_grid + ic) / denom
            sy_c = (id_ * dx + ie * dy_grid + if_) / denom
            u = sx / max(w_px, 1)
            sy = sy_c - bend * w_px * 4.0 * u * (1.0 - u)
            arr = np.asarray(layer, float)
            valid = (sx >= 0.0) & (sx <= w_px - 1.001) & (sy >= 0.0) & (sy <= h_px - 1.001)
            sx_c = np.clip(sx, 0.0, max(w_px - 1.001, 0.0))
            sy_cl = np.clip(sy, 0.0, max(h_px - 1.001, 0.0))
            ix = sx_c.astype(np.int32)
            iy = sy_cl.astype(np.int32)
            fx = (sx_c - ix)[..., None]
            fy = (sy_cl - iy)[..., None]
            top = arr[iy, ix] * (1.0 - fx) + arr[iy, ix + 1] * fx
            bot = arr[iy + 1, ix] * (1.0 - fx) + arr[iy + 1, ix + 1] * fx
            sampled = (top * (1.0 - fy) + bot * fy) * valid[..., None]
            fg = sampled.reshape(bh, sub, bw, sub, 4).mean(axis=(1, 3))
            warped = Image.fromarray(np.clip(fg, 0, 255).round().astype("uint8"), "RGBA").filter(ImageFilter.GaussianBlur(0.35))
        else:
            xs, ys = zip(*item.quad, strict=True)
            x0, y0, x1, y1 = math.floor(min(xs)) - 4, math.floor(min(ys)) - 4, math.ceil(max(xs)) + 4, math.ceil(max(ys)) + 4
            local_dst = [(qx - x0, qy - y0) for qx, qy in item.quad]
            coeffs = solve_perspective(local_dst, src_pts)
            warped = layer.transform((x1 - x0, y1 - y0), Image.Transform.PERSPECTIVE, coeffs, Image.Resampling.BICUBIC)
            warped = warped.filter(ImageFilter.GaussianBlur(0.35))
        # Multiply blend so dark ink absorbs naturally into painted parchment grain and spine shading
        bg = np.asarray(art.crop((x0, y0, x1, y1)), float)
        fg = np.asarray(warped, float)
        a = (fg[..., 3:4] / 255.0) * 0.90
        mult = (bg * fg[..., :3]) / 255.0
        out = np.clip(bg * (1.0 - a) + mult * a, 0, 255).round().astype("uint8")
        art.paste(Image.fromarray(out, "RGB"), (x0, y0))
    else:
        small = layer.resize((round(w_px / SS), round(h_px / SS)), Image.Resampling.LANCZOS)
        x0, y0 = round(item.at[0]), round(item.at[1])
        bg = np.asarray(art.crop((x0, y0, x0 + small.width, y0 + small.height)), float)
        fg = np.asarray(small, float)
        a = (fg[..., 3:4] / 255.0) * 0.90
        mult = (bg * fg[..., :3]) / 255.0
        out = np.clip(bg * (1.0 - a) + mult * a, 0, 255).round().astype("uint8")
        art.paste(Image.fromarray(out, "RGB"), (x0, y0))


def thought_outline(item: Item) -> tuple[Point, ...]:
    """A classic comic fluffy cloud thought balloon with rounded outward puffs and crisp inward cusps."""
    a, b = balloon_radii(item)
    perimeter = math.pi * (3 * (a + b) - math.sqrt((3 * a + b) * (a + 3 * b)))
    puffs = max(10, round(perimeter / 84))
    # Place puff centres evenly by arc-length around a slightly inset superellipse,
    # then trace the outer envelope of those overlapping circles for crisp inward cusps.
    t_dense = np.linspace(0, 2 * math.pi, 1440, endpoint=False)
    ia, ib = a * 0.90, b * 0.86
    rx = item.at[0] + ia * np.sign(np.cos(t_dense)) * np.abs(np.cos(t_dense)) ** (2 / ROUND)
    ry = item.at[1] + ib * np.sign(np.sin(t_dense)) * np.abs(np.sin(t_dense)) ** (2 / ROUND)
    arc = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(rx, append=rx[0]), np.diff(ry, append=ry[0])))])
    targets = np.linspace(0.0, arc[-1], puffs, endpoint=False)
    cx = np.interp(targets, arc[:-1], rx)
    cy = np.interp(targets, arc[:-1], ry)
    chord = arc[-1] / puffs
    radius = chord * 0.64

    pts: list[Point] = []
    n = len(cx)
    for i in range(n):
        c0 = np.array([cx[i], cy[i]])
        c_prev = np.array([cx[(i - 1) % n], cy[(i - 1) % n]])
        c_next = np.array([cx[(i + 1) % n], cy[(i + 1) % n]])

        def outer_intersection(ca: np.ndarray, cb: np.ndarray) -> np.ndarray:
            d = cb - ca
            dist = float(np.linalg.norm(d))
            mid = (ca + cb) / 2
            h = math.sqrt(max(radius * radius - (dist / 2) ** 2, 1.0))
            # Normal pointing outward from balloon centre
            nrm = np.array([d[1], -d[0]]) / max(dist, 1e-6)
            p1, p2 = mid + nrm * h, mid - nrm * h
            centre = np.array(item.at, float)
            return p1 if np.linalg.norm(p1 - centre) > np.linalg.norm(p2 - centre) else p2

        p_start = outer_intersection(c_prev, c0)
        p_end = outer_intersection(c0, c_next)
        a0 = math.atan2(p_start[1] - c0[1], p_start[0] - c0[0])
        a1 = math.atan2(p_end[1] - c0[1], p_end[0] - c0[0])
        # Choose the arc that bulges outward from the balloon centre
        diff_ccw = (a1 - a0) % (2 * math.pi)
        mid_ccw = c0 + radius * np.array([math.cos(a0 + diff_ccw / 2), math.sin(a0 + diff_ccw / 2)])
        mid_cw = c0 + radius * np.array([math.cos(a0 - (2 * math.pi - diff_ccw) / 2), math.sin(a0 - (2 * math.pi - diff_ccw) / 2)])
        centre = np.array(item.at, float)
        if np.linalg.norm(mid_ccw - centre) >= np.linalg.norm(mid_cw - centre):
            angles = np.linspace(a0, a0 + diff_ccw, 24, endpoint=False)
        else:
            angles = np.linspace(a0, a0 - (2 * math.pi - diff_ccw), 24, endpoint=False)
        for ang in angles:
            pts.append((float(c0[0] + radius * math.cos(ang)), float(c0[1] + radius * math.sin(ang))))
    return tuple(pts)


def balloon_outline(item: Item) -> tuple[Point, ...]:
    a, b = balloon_radii(item)
    t = np.linspace(0, 2 * math.pi, 720, endpoint=False)
    x = item.at[0] + a * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** (2 / ROUND)
    y = item.at[1] + b * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** (2 / ROUND)
    return tuple(zip(x.tolist(), y.tolist()))


def radio_balloon_outline(item: Item) -> tuple[Point, ...]:
    """A superellipse speech balloon with crisp electric-radio jagged teeth around its rim."""
    ring = np.array(balloon_outline(item), float)
    closed = np.vstack([ring, ring[:1]])
    along = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(closed, axis=0).T))])
    total = float(along[-1])
    teeth = max(12, round(total / 76.0))
    if teeth % 2 == 1:
        teeth += 1
    cx, cy = item.at
    spike = RADIO_SPIKE * 0.64  # ~18 px outward reach, safely inside RADIO_SPIKE outer_box margin
    pts: list[Point] = []
    for k in range(2 * teeth):
        dist = (k / (2 * teeth)) * total
        px = float(np.interp(dist, along, closed[:, 0]))
        py = float(np.interp(dist, along, closed[:, 1]))
        # Outward normal from local tangent along the superellipse rim
        d_prev = (dist - 4.0) % total
        d_next = (dist + 4.0) % total
        tx = float(np.interp(d_next, along, closed[:, 0]) - np.interp(d_prev, along, closed[:, 0]))
        ty = float(np.interp(d_next, along, closed[:, 1]) - np.interp(d_prev, along, closed[:, 1]))
        nx, ny = ty, -tx
        norm = math.hypot(nx, ny) or 1.0
        nx, ny = nx / norm, ny / norm
        # Ensure normal points outward from balloon centre
        if nx * (px - cx) + ny * (py - cy) < 0:
            nx, ny = -nx, -ny
        if k % 2 == 1:
            reach = spike * (0.72 + 0.28 * (0.5 + 0.5 * math.sin(k * 2.3)))
            pts.append((px + nx * reach, py + ny * reach))
        else:
            pts.append((px - nx * 2.5, py - ny * 2.5))
    return tuple(pts)


def inside_balloon(point: np.ndarray, centre: np.ndarray, a: float, b: float) -> np.ndarray:
    """Move a point toward the centre until it is well inside the outline, so that no corner shows."""
    offset = point - centre
    distance = float(np.linalg.norm(offset))
    edge = distance * (abs(offset[0] / a) ** ROUND + abs(offset[1] / b) ** ROUND) ** (-1 / ROUND)
    return centre + offset / distance * min(distance, edge - TAIL_DEPTH)


def tail_opening(item: Item, root: np.ndarray, width: float) -> tuple[np.ndarray, np.ndarray]:
    """The two points on a balloon's outline that are this far apart, with the root midway between them."""
    ring = np.array(balloon_outline(item))
    ring = np.vstack([ring, ring[:1]])
    along = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(ring, axis=0).T))])
    x, y = (root - np.array(item.at, float)) / balloon_radii(item)
    turn = math.atan2(math.copysign(abs(y) ** (ROUND / 2), y), math.copysign(abs(x) ** (ROUND / 2), x)) % (2 * math.pi)
    before = min(int(turn / (2 * math.pi) * (len(ring) - 1)), len(ring) - 2)
    start = along[before] + np.linalg.norm(root - ring[before])

    def either_side(distance: float) -> tuple[np.ndarray, np.ndarray]:
        places = (start + distance) % along[-1], (start - distance) % along[-1]
        first, second = (np.array([np.interp(place, along, ring[:, k]) for k in (0, 1)]) for place in places)
        return first, second

    low, high = 0.0, along[-1] / 4
    for _ in range(40):
        middle = (low + high) / 2
        first, second = either_side(middle)
        low, high = (middle, high) if np.linalg.norm(first - second) < width else (low, middle)
    return either_side(low)


def balloon_tail(item: Item) -> tuple[Point, ...]:
    """A tail that starts inside the balloon and narrows to a point. Without a bend, its edges are straight."""
    centre, tip = np.array(item.at, float), np.array(item.tail, float)
    a, b = balloon_radii(item)
    anchor = np.array(item.tail_from, float) if item.tail_from else tip
    away = (anchor - centre) / np.linalg.norm(anchor - centre)
    reach = (abs(away[0] / a) ** ROUND + abs(away[1] / b) ** ROUND) ** (-1 / ROUND)
    root = centre + away * reach
    stem = tip - root
    length = float(np.linalg.norm(stem))
    direction = stem / length
    side = np.array((-direction[1], direction[0]))
    half, bend = min(19.0, 0.45 * min(a, b)), bend_of(item)
    if item.radio:
        base_half = half if item.tail_width is None else item.tail_width / 2
        s = side * (-1.0 if bend < 0 else 1.0)
        jog = min(22.0, max(12.0, length * 0.12))
        mid_w = min(10.0, base_half * 0.55)
        left_base = inside_balloon(root + s * base_half, centre, a, b)
        right_base = inside_balloon(root - s * base_half, centre, a, b)
        def loc(along_f: float, perp_px: float) -> Point:
            p = root + direction * (along_f * length) + s * perp_px
            return float(p[0]), float(p[1])
        return (
            (float(left_base[0]), float(left_base[1])),
            loc(0.54, jog + mid_w),
            loc(0.46, -jog + mid_w),
            (float(tip[0]), float(tip[1])),
            loc(0.36, -jog - mid_w),
            loc(0.44, jog - mid_w),
            (float(right_base[0]), float(right_base[1])),
        )
    middle = (root + tip) / 2 + side * bend * length
    if item.tail_width is not None or bend == 0:
        # The edges start on the outline itself, so the opening is exactly as wide as asked wherever it is.
        ends = tail_opening(item, root, 2 * half if item.tail_width is None else item.tail_width)
        first, second = (curve(tuple(end), tuple(middle + (end - root) / 2), tuple(tip)) for end in ends)
        hidden = tuple(tuple(inside_balloon(end, centre, a, b)) for end in ends)
        return (hidden[0], *first, *reversed(second), hidden[1])
    # Tails without a width keep the shape that finished pages were lettered with.
    left, right = (inside_balloon(root + side * half * way, centre, a, b) for way in (1, -1))
    return (*curve(tuple(left), tuple(middle + side * half * 0.45), tuple(tip)), *reversed(curve(tuple(right), tuple(middle - side * half * 0.45), tuple(tip))))


def plaque_base(item: Item, box: Box) -> tuple[Point, Point, float]:
    """The middle of the tail's base, the direction of the edge it is on, and half its width."""
    x0, y0, x1, y1 = box
    tx, ty = item.tail
    middle_x, middle_y = (x0 + x1) / 2, (y0 + y1) / 2
    if item.tail_from:
        dx, dy = item.tail_from[0] - middle_x, item.tail_from[1] - middle_y
        upright = abs(dx) * (y1 - y0) > abs(dy) * (x1 - x0)
        before = (dx if upright else dy) < 0
        stretch = (x1 - x0) / 2 / abs(dx) if upright else (y1 - y0) / 2 / max(abs(dy), 1e-9)
        along = middle_y + dy * stretch if upright else middle_x + dx * stretch
    else:
        upright = y0 <= ty <= y1
        before = (tx < x0) if upright else (ty < y0)
        if upright:
            along = min(max(ty, y0 + 60), y1 - 60) if y1 - y0 > 120 else middle_y
        else:
            along = min(max(tx - 0.35 * (tx - middle_x), x0 + 46), x1 - 46)
    low, high = (y0 + 10, y1 - 10) if upright else (x0 + 10, x1 - 10)  # clear of the corners
    half = min(item.tail_width / 2 if item.tail_width is not None else 20 if upright else 22, (high - low) / 2)
    along = min(max(along, low + half), high - half)
    if upright:
        return (x0 + 3 if before else x1 - 3, along), (0, 1), half
    return (along, y0 + 3 if before else y1 - 3), (1, 0), half


def plaque_tail(item: Item, box: Box) -> tuple[Point, ...]:
    """A tail from the edge of a plaque: one corner, the tip and the other corner, with more points if it bends."""
    base, way, half = plaque_base(item, box)
    left, right = ((base[0] + way[0] * w, base[1] + way[1] * w) for w in (-half, half))
    if (bend := bend_of(item)) == 0:
        return left, item.tail, right
    stem = item.tail[0] - base[0], item.tail[1] - base[1]
    middle = (base[0] + item.tail[0]) / 2 - stem[1] * bend, (base[1] + item.tail[1]) / 2 + stem[0] * bend
    first, second = ((middle[0] + way[0] * w, middle[1] + way[1] * w) for w in (-half * 0.45, half * 0.45))
    return (*curve(left, first, item.tail), *reversed(curve(right, second, item.tail)))


def has_dots(item: Item) -> bool:
    """Whether an item's tail is a trail of dots. Joined balloons are always plain."""
    return bool(item.frame) if item.voice == "telepathy" else item.voice == "speech" and item.thought and not item.join


def thought_dots(item: Item) -> tuple[tuple[Point, float], ...]:
    """The dots that lead from a thought or a telepathy frame, as centres and radii. There are none if the tip is too close."""
    if not (item.tail and has_dots(item)):
        return ()
    centre, tip = np.array(item.at, float), np.array(item.tail, float)
    away = (np.array(item.tail_from, float) if item.tail_from else tip) - centre
    distance = float(np.linalg.norm(away))
    if distance <= 1e-6:
        return ()
    way = away / distance
    scale = 1.0 if item.tail_width is None else item.tail_width / (2 * DOT_RADII[0])
    spare = max(scale - 1, 0) * DOT_RADII[0]  # larger dots start further out
    if item.frame:
        x0, y0, x1, y1 = outer_box(item)
        edge = min(abs((x1 - x0) / 2 / away[0]) if away[0] else math.inf, abs((y1 - y0) / 2 / away[1]) if away[1] else math.inf)
        start, shares = centre + away * edge + way * spare, (0.12, 0.5, 0.88)
    else:
        # Start beyond the furthest part of the cloud in this direction, so that no dot touches a puff.
        cloud = np.asarray(thought_outline(item), float) - centre
        along, across = cloud @ way, np.abs(cloud[:, 1] * way[0] - cloud[:, 0] * way[1])
        near = along[(along > 0) & (across < 42.0)]
        reach = float(near.max()) if len(near) else float(np.hypot(*balloon_radii(item)))
        start, shares = centre + way * (reach + 16.0 + spare), (0.18, 0.55, 0.90)
        if float(np.linalg.norm(tip - start) if item.tail_from else (tip - start) @ way) <= 20.0:
            return ()
    if item.tail_from:
        # Partway to the tip, the first dot could be on top of the words.
        start, shares = start + way * ((DOT_GAP + DOT_RADII[0]) if item.frame else 0), (0, *shares[1:])
    span = tip - start
    bulge = np.array((-span[1], span[0])) * (item.bend or 0)
    places = (start + span * share + bulge * (2 * share * (1 - share)) for share in shares)
    return tuple(((float(x), float(y)), radius * scale) for (x, y), radius in zip(places, DOT_RADII, strict=True))


def tail_points(item: Item) -> tuple[Point, ...]:
    """Points along the edges of an item's tail."""
    if has_dots(item):
        turns = np.linspace(0, 2 * math.pi, 8, endpoint=False).tolist()
        return tuple((x + r * math.cos(turn), y + r * math.sin(turn)) for (x, y), r in thought_dots(item) for turn in turns)
    if item.voice == "speech":
        return balloon_tail(item)
    if item.voice in BOXES and item.radio:
        return radio_box_tail(item, outer_box(item))
    shape = plaque_tail(item, outer_box(item))
    if len(shape) > 3:
        return shape
    left, tip, right = shape
    return tuple((base[0] + (tip[0] - base[0]) * t, base[1] + (tip[1] - base[1]) * t) for base in (left, right) for t in np.linspace(0, 1, 40))


def draw_ring(art: Image.Image, item: Item) -> None:
    """Draw circular emblem ring text: lines[0] clockwise along top arc, optional lines[1] upright along bottom arc."""
    cx, cy = item.at
    radius = item.radius or 250.0
    size = (item.size or VOICES["ring"].size) * SS
    track = item.tracking if item.tracking is not None else 0.08
    font = font_at(VOICES["ring"].regular, size)
    pad = round(size * 1.4 / SS) + 12
    area = (math.floor(cx - radius - pad), math.floor(cy - radius - pad), math.ceil(cx + radius + pad), math.ceil(cy + radius + pad))
    big = art.crop(area).resize(((area[2] - area[0]) * SS, (area[3] - area[1]) * SS), Image.Resampling.LANCZOS).convert("RGBA")
    rcx, rcy = (cx - area[0]) * SS, (cy - area[1]) * SS
    R = radius * SS

    def place_arc(text: str, bottom: bool) -> None:
        if not text:
            return
        advs = [font.getlength(ch) + size * track for ch in text]
        total_w = sum(advs) - size * track
        total_ang = total_w / R
        # Top arc runs left-to-right clockwise around -pi/2; bottom arc runs left-to-right counter-clockwise around +pi/2
        ang = (math.pi / 2 + total_ang / 2) if bottom else (-math.pi / 2 - total_ang / 2)
        for ch, adv in zip(text, advs, strict=True):
            ch_w = font.getlength(ch)
            mid_ang = ang - (ch_w / 2) / R if bottom else ang + (ch_w / 2) / R
            if ch.strip():
                cell = round(size * 2.2)
                glyph = Image.new("RGBA", (cell, cell), (0, 0, 0, 0))
                gd = ImageDraw.Draw(glyph)
                gd.text((cell / 2, cell / 2), ch, font=font, fill=(*INK, 255), anchor="mm")
                # Rotate so baseline tangents the circle cleanly
                deg = -math.degrees(mid_ang + math.pi / 2) if not bottom else -math.degrees(mid_ang - math.pi / 2)
                rot = glyph.rotate(deg, Image.Resampling.BICUBIC, expand=True)
                px = rcx + R * math.cos(mid_ang) - rot.width / 2
                py = rcy + R * math.sin(mid_ang) - rot.height / 2
                big.alpha_composite(rot, (round(px), round(py)))
            ang = ang - adv / R if bottom else ang + adv / R

    if len(item.lines) >= 1:
        place_arc(item.lines[0], bottom=False)
    if len(item.lines) >= 2:
        place_arc(item.lines[1], bottom=True)
        # Small separator dots at 3 o'clock and 9 o'clock
        draw = ImageDraw.Draw(big)
        dot_r = size * 0.14
        for a_deg in (180.0, 0.0):
            dx = rcx + R * math.cos(math.radians(a_deg))
            dy = rcy + R * math.sin(math.radians(a_deg))
            draw.ellipse((dx - dot_r, dy - dot_r, dx + dot_r, dy + dot_r), fill=(*INK, 255))
    art.paste(big.convert("RGB").resize((area[2] - area[0], area[3] - area[1]), Image.Resampling.LANCZOS), area[:2])


def draw_item(art: Image.Image, item: Item) -> None:
    """Draw one item, with its words, onto the page."""
    if item.voice == "scripture":
        draw_scripture(art, item)
        return
    if item.voice == "ring":
        draw_ring(art, item)
        return
    box = outer_box(item)
    if item.voice == "sfx":
        picture = effect(item)
        small = picture.resize((round(picture.width / 2), round(picture.height / 2)), Image.Resampling.LANCZOS)
        art.paste(small, (round(box[0]), round(box[1])), small)
        return
    tails = item_tails(item)
    reach = (*box, *(coord for t in tails for coord in t))
    margin = 28 if (item.voice == "verse" or item.style in ("parchment", "ribbon", "filigree")) else 12
    area = (math.floor(min(reach[0::2])) - margin, math.floor(min(reach[1::2])) - margin, math.ceil(max(reach[0::2])) + margin, math.ceil(max(reach[1::2])) + margin)
    dots = tuple(dot for t in tails for dot in thought_dots(dataclasses.replace(item, tail=t, tails=None))) if has_dots(item) else ()
    if dots or (tails and not has_dots(item) and (item.voice in USUAL_BEND or item.radio)):  # a wide or strongly bent tail can bulge out further than its ends
        all_pts: list[Point] = []
        for t in tails:
            sub = dataclasses.replace(item, tail=t, tails=None)
            pts = radio_box_tail(sub, box) if (item.voice in BOXES and item.radio) else tail_points(sub)
            all_pts.extend(pts)
        if all_pts:
            xs, ys = zip(*all_pts, strict=True)
            area = (min(area[0], math.floor(min(xs)) - 5), min(area[1], math.floor(min(ys)) - 5), max(area[2], math.ceil(max(xs)) + 5), max(area[3], math.ceil(max(ys)) + 5))
    big = art.crop(area).resize(((area[2] - area[0]) * SS, (area[3] - area[1]) * SS), Image.Resampling.LANCZOS)
    draw = ImageDraw.Draw(big)

    def up(points: Iterable[Point]) -> list[Point]:
        return [((x - area[0]) * SS, (y - area[1]) * SS) for x, y in points]

    def joined_shape(shapes: Sequence[Sequence[Point]], fill: Colour, edge: Colour, width: float) -> None:
        # Outlines first and fills second, so that the shapes merge without a line between them.
        for shape in shapes:
            ring = up((*shape, *shape[:2]))
            draw.line(ring, fill=edge, width=round(2 * width * SS), joint="curve")
        for shape in shapes:
            draw.polygon(up(shape), fill=fill)

    def draw_dots(fill: Colour, line: float) -> None:
        for centre, radius in dots:
            (px, py), r = up((centre,))[0], radius * SS
            draw.ellipse((px - r, py - r, px + r, py + r), fill=fill, outline=INK, width=round(line * SS))

    x0, y0, x1, y1 = box
    if item.voice == "speech":
        speech_fill = SPEECH_FILLS.get(item.fill or "white", WHITE)
        if item.thought:
            joined_shape((thought_outline(item),), speech_fill, INK, 3.5)
            draw_dots(speech_fill, 3.0)
        elif item.burst:
            tail_shapes = tuple(balloon_tail(dataclasses.replace(item, tail=t, tails=None, bend=0 if item.bend is None else item.bend)) for t in tails)
            joined_shape((burst_outline(item), *tail_shapes), speech_fill, INK, 3.5)
        elif item.radio:
            tail_shapes = tuple(balloon_tail(dataclasses.replace(item, tail=t, tails=None)) for t in tails)
            joined_shape((radio_balloon_outline(item), *tail_shapes), speech_fill, INK, 3.5)
        else:
            tail_shapes = tuple(balloon_tail(dataclasses.replace(item, tail=t, tails=None)) for t in tails)
            joined_shape((balloon_outline(item), *tail_shapes), speech_fill, INK, 3.5)
    elif item.voice in BOXES:
        if item.sms:
            sms_blue: Colour = (25, 130, 252)
            r = 26 * SS
            p0, p1 = up(((x0, y0), (x1, y1)))
            draw.rounded_rectangle([p0[0], p0[1], p1[0], p1[1]], radius=r, fill=sms_blue)
            # Small iMessage-style tick at bottom-right
            tick = up(((x1 - 24, y1 - 8), (x1 + 10, y1 + 4), (x1 - 4, y1 - 22)))
            draw.polygon(tick, fill=sms_blue)
        elif item.radio:
            joined_shape((radio_box_outline(box), *((radio_box_tail(item, box),) if item.tail else ())), BOXES[item.voice], INK, 3.5)
        elif item.voice == "verse":
            p0, p1 = up(((x0, y0), (x1, y1)))
            if item.style == "filigree":
                draw_parchment_rect(big, draw, p0, p1, VERSE_PARCHMENT, filigree=True)
            else:
                draw_parchment_ribbon(big, draw, p0, p1)
        elif item.style == "parchment":
            p0, p1 = up(((x0, y0), (x1, y1)))
            draw_parchment_rect(big, draw, p0, p1, BOXES[item.voice], filigree=False)
        elif item.style == "borderless":
            pass
        else:
            draw.rectangle([*up(((x0, y0),))[0], *up(((x1, y1),))[0]], fill=BOXES[item.voice], outline=INK, width=4 * SS)
    elif item.voice == "uriel":
        inset = ((x0 + 5, y0 + 5), (x1 - 5, y0 + 5), (x1 - 5, y1 - 5), (x0 + 5, y1 - 5))
        draw.rectangle([*up(((x0, y0),))[0], *up(((x1, y1),))[0]], fill=GOLD)
        tail = (plaque_tail(item, (x0 + 5, y0 + 5, x1 - 5, y1 - 5)),) if item.tail else ()
        for shape in tail:
            draw.line(up(shape), fill=GOLD, width=10 * SS, joint="curve")
        for shape in (inset, *tail):
            draw.polygon(up(shape), fill=IVORY)
        draw.rectangle([*up(((x0 + 12, y0 + 12),))[0], *up(((x1 - 12, y1 - 12),))[0]], outline=THIN_GOLD, width=2 * SS)

    elif item.frame:
        picture = framed(item.frame).resize((round((x1 - x0) * SS), round((y1 - y0) * SS)), Image.Resampling.LANCZOS)
        left, top = up(((x0, y0),))[0]
        big.paste(picture, (round(left), round(top)), picture)
        draw_dots(FRAME_FILL[item.frame], 2.5)

    text_fill = WHITE if item.sms else (SEPIA_INK if item.voice == "verse" else INK)
    cx, cy = text_centre(item)
    width, height = text_size(item)
    baseline = cy - height / 2 + capital_height(item)
    for line in item.lines:
        x = cx - (line_width(line, item) if is_centred(item) else width) / 2
        px, py = up(((x, baseline),))[0]
        for piece in pieces(line, item):
            if item.style == "borderless":
                draw.text((px, py - piece.rise), piece.text, font=piece.font, fill=piece.colour or text_fill, anchor="ls", stroke_width=round(2.5 * SS), stroke_fill=PARCHMENT)
            else:
                draw.text((px, py - piece.rise), piece.text, font=piece.font, fill=piece.colour or text_fill, anchor="ls")
            px += piece.advance
        baseline += type_size(item)[1]
    art.paste(big.resize((area[2] - area[0], area[3] - area[1]), Image.Resampling.LANCZOS), area[:2])


def draw_joined_speech(art: Image.Image, group: Sequence[Item]) -> None:
    """Draw connected speech balloons sharing one merged outline and white interior."""
    xs: list[float] = []
    ys: list[float] = []
    for item in group:
        x0, y0, x1, y1 = outer_box(item)
        xs.extend((x0, x1))
        ys.extend((y0, y1))
        if item.tail:
            tx, ty = zip(*tail_points(item), strict=True)
            xs.extend(tx)
            ys.extend(ty)
    area = (math.floor(min(xs)) - 12, math.floor(min(ys)) - 12, math.ceil(max(xs)) + 12, math.ceil(max(ys)) + 12)
    big = art.crop(area).resize(((area[2] - area[0]) * SS, (area[3] - area[1]) * SS), Image.Resampling.LANCZOS)
    draw = ImageDraw.Draw(big)

    def up(points: Iterable[Point]) -> list[Point]:
        return [((x - area[0]) * SS, (y - area[1]) * SS) for x, y in points]

    shapes: list[Sequence[Point]] = []
    for item in group:
        shapes.append(balloon_outline(item))
        if item.tail:
            shapes.append(balloon_tail(item))
    for shape in shapes:
        draw.line(up((*shape, *shape[:2])), fill=INK, width=round(2 * 3.5 * SS), joint="curve")
    for shape in shapes:
        draw.polygon(up(shape), fill=WHITE)
    for item in group:
        cx, cy = text_centre(item)
        width, height = text_size(item)
        baseline = cy - height / 2 + capital_height(item)
        for line in item.lines:
            x = cx - (line_width(line, item) if VOICES[item.voice].centred else width) / 2
            px, py = up(((x, baseline),))[0]
            for piece in pieces(line, item):
                draw.text((px, py - piece.rise), piece.text, font=piece.font, fill=INK, anchor="ls")
                px += piece.advance
            baseline += type_size(item)[1]
    art.paste(big.resize((area[2] - area[0], area[3] - area[1]), Image.Resampling.LANCZOS), area[:2])


def settle(before: Image.Image, after: Image.Image) -> Image.Image:
    """Soften the lettering very slightly and give it the page's own paper grain."""
    grey = np.asarray(before.convert("L"), float)
    margin = grey - np.asarray(before.convert("L").filter(ImageFilter.GaussianBlur(8)), float)
    strength = float(np.clip(margin[20:90, 300:1700].std() / grey[20:90, 300:1700].mean(), 0.004, 0.012))
    old, new = np.asarray(before, int), np.asarray(after, int)
    changed = Image.fromarray(((old != new).any(-1) * 255).astype("uint8")).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.6))
    mask = np.asarray(changed, float)[..., None] / 255
    noise = np.random.default_rng(7).normal(size=grey.shape)
    noise = noise + np.roll(noise, 1, 0) + np.roll(noise, 1, 1) + np.roll(noise, (1, 1), (0, 1))  # grain about two pixels wide
    soft = np.asarray(after.filter(ImageFilter.GaussianBlur(SOFTNESS)), float) * (1 + strength * noise[..., None] / 2)
    return Image.fromarray(np.clip(np.asarray(after, float) * (1 - mask) + soft * mask, 0, 255).round().astype("uint8"))


def frozen(value: object) -> object:
    return tuple(map(frozen, value)) if isinstance(value, list) else value


def load_item(entry: Mapping[str, object], script: Sequence[object] | None) -> Item:
    fields = {key: frozen(value) for key, value in entry.items() if key not in ("from", "breaks", "split", "shout", "stress")}
    if unknown := fields.keys() - {field.name for field in dataclasses.fields(Item)}:
        raise SystemExit(f"This version of letter_page.py doesn't know the field {', '.join(sorted(unknown))}.")
    if "from" in entry:
        fields["lines"] = from_script(tuple(script), entry["voice"], tuple(entry["from"]), entry["breaks"], split=entry.get("split", False), shout=entry.get("shout", False), stress=entry.get("stress", ()))
    if any(len(shape) < 3 for shape in fields.get("behind", ())):
        raise SystemExit("Each shape in \"behind\" needs at least three points.")
    return Item(**fields)


def load_layout(path: pathlib.Path) -> Layout:
    raw = json.loads(path.read_text(encoding="utf-8"))
    script = raw.get("script")
    return Layout(
        art=PROJECT / raw["art"],
        script=(script[0], script[1]) if script else None,
        items=tuple(load_item(entry, script) for entry in raw["items"]),
        keep_clear=frozen(raw.get("keep_clear", [])),
        elsewhere=frozen(raw.get("elsewhere", [])),
        panels=frozen(raw.get("panels", [])),
    )


def uncover(before: Image.Image, after: Image.Image, shapes: Sequence[Sequence[Point]]) -> None:
    """Put back what was there before an item was drawn, inside the outlines of what is in front of it."""
    for shape in shapes:
        xs, ys = zip(*shape, strict=True)
        x0, y0 = max(math.floor(min(xs)), 0), max(math.floor(min(ys)), 0)
        x1, y1 = min(math.ceil(max(xs)) + 1, after.width), min(math.ceil(max(ys)) + 1, after.height)
        if x0 >= x1 or y0 >= y1:
            continue
        mask = Image.new("L", ((x1 - x0) * SS, (y1 - y0) * SS), 0)
        ImageDraw.Draw(mask).polygon([((x - x0) * SS, (y - y0) * SS) for x, y in shape], fill=255)
        after.paste(before.crop((x0, y0, x1, y1)), (x0, y0), mask.resize((x1 - x0, y1 - y0), Image.Resampling.BOX))


def draw_items(page: Image.Image, items: Sequence[Item]) -> Image.Image:
    """Draw all the lettering on a copy of the page. Joined balloons are drawn together, in the place of the first one."""
    lettered = page.copy()
    drawn_joins: set[str] = set()
    for item in items:
        is_joined = item.voice == "speech" and bool(item.join)
        if is_joined and item.join in drawn_joins:
            continue
        group = [other for other in items if other.voice == "speech" and other.join == item.join] if is_joined else [item]
        shapes = [shape for member in group for shape in member.behind]
        before = lettered.copy() if shapes else lettered
        if is_joined:
            drawn_joins.add(item.join)
            draw_joined_speech(lettered, group)
        else:
            draw_item(lettered, item)
        uncover(before, lettered, shapes)
    return settle(page, lettered)


def letter(layout: Layout) -> Image.Image:
    if not features.check("raqm"):
        raise SystemExit("Pillow needs Raqm, or the speech font can't choose the right I.")
    art = Image.open(layout.art).convert("RGB")
    page = art.resize((PAGE_WIDTH, round(art.height * PAGE_WIDTH / art.width)), Image.Resampling.LANCZOS)
    for item in layout.items:
        for line in stranded(item.lines):
            print(f"Note: {item.name}: a new sentence starts at the end of the line {line!r}")
    for note in advisories(layout, page.height):
        print(f"Note: {note}")
    if found := problems(layout, page.height):
        raise SystemExit("Not saved:\n" + "\n".join(f"- {p}" for p in found))
    return draw_items(page, layout.items)


def main() -> None:
    parser = argparse.ArgumentParser(description="Add the lettering to one comic page.")
    parser.add_argument("layout", type=pathlib.Path)
    parser.add_argument("output", type=pathlib.Path)
    args = parser.parse_args()
    if args.output.exists():
        raise SystemExit(f"{args.output} already exists. Archive it first.")
    letter(load_layout(args.layout)).save(args.output)


if __name__ == "__main__":
    main()
