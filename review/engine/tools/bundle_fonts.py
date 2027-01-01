# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "fonttools",
# ]
# ///
"""Make the small fonts in review/app/fonts from the originals in the google/fonts repository.

Usage: python3 review/engine/tools/bundle_fonts.py FOLDER

FOLDER is where to keep the downloads. All of these fonts are under the SIL Open Font License, and none of them
reserves its name. They stand in for commercial fonts that not every reader has, so one weight of each
is enough, and only the characters that the lettering can need.

Run cap_heights.py afterwards, because it knows each font by its contents.
"""

import argparse
import dataclasses
import pathlib
import shutil
import urllib.parse
import urllib.request
from collections.abc import Iterable, Sequence
from typing import Final

from fontTools import subset, ttLib
from fontTools.varLib import instancer

SOURCE: Final = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
FONTS: Final = pathlib.Path(__file__).resolve().parents[2] / "app/fonts"
# Latin with its accents, and the punctuation, superscripts and arrows found in the scripts.
LATIN: Final = (*range(0x20, 0x7F), *range(0xA0, 0x180), 0x1E24, 0x1E25, 0x1E62, 0x1E63, *range(0x2010, 0x2028), 0x2030, 0x2032, 0x2033, 0x2039, 0x203A, 0x2044, 0x2070, *range(0x2074, 0x207A), 0x20AC, 0x2122, 0x2212)


@dataclasses.dataclass(frozen=True)
class Font:
    family: str
    file: str
    weight: int | None
    result: str
    characters: Sequence[int] = LATIN


BUNDLED: Final = (
    Font("jost", "Jost[wght].ttf", 400, "Jost-Regular.ttf"),
    Font("jost", "Jost-Italic[wght].ttf", 400, "Jost-Italic.ttf"),
    Font("librecaslontext", "LibreCaslonText[wght].ttf", 400, "LibreCaslonText-Regular.ttf"),
    Font("librecaslontext", "LibreCaslonText[wght].ttf", 700, "LibreCaslonText-Bold.ttf"),
    Font("librecaslontext", "LibreCaslonText-Italic[wght].ttf", 400, "LibreCaslonText-Italic.ttf"),
    Font("ebgaramond", "EBGaramond[wght].ttf", 400, "EBGaramond-Regular.ttf"),
    Font("ebgaramond", "EBGaramond[wght].ttf", 600, "EBGaramond-SemiBold.ttf"),
    Font("ebgaramond", "EBGaramond-Italic[wght].ttf", 400, "EBGaramond-Italic.ttf"),
    Font("notosanshebrew", "NotoSansHebrew[wdth,wght].ttf", 400, "NotoSansHebrew-Regular.ttf", (0x20, 0xA0, *range(0x590, 0x600), 0x25CC, *range(0xFB1D, 0xFB50))),
    Font("notomusic", "NotoMusic-Regular.ttf", None, "NotoMusic-Regular.ttf", (0x20, *range(0x2669, 0x2670))),
)


def download(folder: pathlib.Path, family: str, file: str) -> pathlib.Path:
    path = folder / family / file
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(SOURCE + urllib.parse.quote(f"{family}/{file}")) as response:
            path.write_bytes(response.read())
    return path


def shrink(source: pathlib.Path, weight: int | None, characters: Iterable[int], result: pathlib.Path) -> None:
    font = ttLib.TTFont(source, recalcTimestamp=False)
    update_names = weight is not None and weight not in (400, 700)
    if weight is not None:
        axes = {axis.axisTag: axis.defaultValue for axis in font["fvar"].axes} | {"wght": weight}
        font = instancer.instantiateVariableFont(font, axes, inplace=True, updateFontNames=update_names)
    name_ids = [0, 1, 2, 3, 4, 5, 6, 13, 14, *( (16, 17) if update_names else () )]
    options = subset.Options(layout_features=["ccmp", "locl", "calt", "liga", "clig", "rlig", "kern", "mark", "mkmk", "rvrn"], name_IDs=name_ids, notdef_outline=True)
    subsetter = subset.Subsetter(options)
    subsetter.populate(unicodes=characters)
    subsetter.subset(font)
    font.save(result)


def main() -> None:
    parser = argparse.ArgumentParser(description="Make the small fonts that the review tool includes.")
    parser.add_argument("folder", type=pathlib.Path)
    folder = parser.parse_args().folder
    FONTS.mkdir(parents=True, exist_ok=True)
    for font in BUNDLED:
        shrink(download(folder, font.family, font.file), font.weight, font.characters, FONTS / font.result)
        shutil.copyfile(download(folder, font.family, "OFL.txt"), FONTS / f"OFL-{font.family}.txt")
        print(f"{font.result}: {(FONTS / font.result).stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
