# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "fonttools",
#   "pillow",
# ]
# ///
"""Write src/cap_heights.rs, which says how tall FreeType makes the capitals of the fonts that come with the tool.

Usage: python3 review/engine/tools/cap_heights.py

letter_page.py measures the height of an H in whole pixels, after FreeType has fitted the letter to the pixels. For
OpenType fonts with PostScript outlines that is the height rounded to a pixel. TrueType fonts without instructions, such as
all of ours, go through FreeType's automatic hinting, which can be one pixel off. That is a quarter of a pixel on the
page, and repeating it exactly would take a second copy of the hinter. So this lists the difference for each size.

A font is known by a hash of its contents, so run this again whenever one of them changes.
"""

import pathlib
from collections.abc import Iterator
from typing import Final

from fontTools import ttLib
from fontTools.pens import boundsPen
from PIL import ImageFont, features

ENGINE: Final = pathlib.Path(__file__).resolve().parents[1]
FONTS: Final = (*sorted((ENGINE.parents[1] / "visual-bible/typography/fonts/custom").glob("*.ttf")), *sorted((ENGINE.parent / "app/fonts").glob("*.ttf")))
SIZES: Final = range(24, 801)  # in pixels at the measuring size, which is four times the size of the page
ZERO: Final = 5
CODE: Final = """\
// Made by tools/cap_heights.py with FreeType {version}. Don't edit it by hand.
//
// How many pixels taller than the rounded height FreeType makes a capital, at the measuring size.

pub struct Table {{
    /// Of the font's contents.
    hash: u64,
    /// The difference at each size, plus {zero}, as digits.
    differences: &'static [u8],
}}

const FIRST: f64 = {first}.0;

#[rustfmt::skip]
const TABLES: [Table; {count}] = [
{tables}];

/// The table for a font, if it is one of those that come with the tool.
pub fn find(font: &[u8]) -> Option<&'static Table> {{
    // FNV-1a
    let hash = font.iter().fold(0xcbf2_9ce4_8422_2325_u64, |hash, byte| (hash ^ u64::from(*byte)).wrapping_mul(0x100_0000_01b3));
    TABLES.iter().find(|table| table.hash == hash)
}}

impl Table {{
    pub fn correction(&self, size: f64) -> f64 {{
        let step = (size - FIRST).round().max(0.0) as usize;
        self.differences.get(step).map_or(0.0, |digit| f64::from(*digit) - f64::from(b'{zero}'))
    }}
}}
"""


def hash_of(data: bytes) -> int:
    result = 0xCBF29CE484222325
    for byte in data:
        result = (result ^ byte) * 0x100000001B3 % 2**64
    return result


def differences(path: pathlib.Path) -> Iterator[int]:
    font = ttLib.TTFont(path)
    glyphs = font.getGlyphSet()
    pen = boundsPen.ControlBoundsPen(glyphs)
    glyphs[font.getBestCmap()[ord("H")]].draw(pen)
    for size in SIZES:
        measured = -ImageFont.truetype(str(path), size).getbbox("H", anchor="ls")[1]
        yield measured - int(pen.bounds[3] * size / font["head"].unitsPerEm + 0.5)


def table(path: pathlib.Path) -> str:
    digits = "".join(str(difference + ZERO) for difference in differences(path))
    return f"    // {path.name}\n    Table {{ hash: 0x{hash_of(path.read_bytes()):016x}, differences: b\"{digits}\" }},\n"


def main() -> None:
    fonts = tuple(path for path in FONTS if ord("H") in ttLib.TTFont(path).getBestCmap())
    tables = "".join(map(table, fonts))
    code = CODE.format(version=features.version("freetype2"), first=SIZES.start, count=len(fonts), tables=tables, zero=ZERO)
    (ENGINE / "src/cap_heights.rs").write_text(code, encoding="utf-8")


if __name__ == "__main__":
    main()
