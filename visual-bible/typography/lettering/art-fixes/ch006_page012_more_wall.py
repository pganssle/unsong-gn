"""Give page 12's middle row more wall for the balloons, and trim the last panel to match. Nobody is redrawn."""
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageFilter

ADDED = 83
LEFT, RIGHT = 40, 792
WALL = slice(443, 484)  # plain wall in both middle panels
LAST_TOP, LAST_BOTTOM = 826, 1203
LINE = 3
HEADROOM = 836


def main(source: Path, target: Path) -> None:
    art = Image.open(source).convert("RGB")
    page = np.asarray(art).astype(float)
    band = page[:, LEFT:RIGHT]
    wall = band[WALL]
    smooth = np.asarray(Image.fromarray(wall.astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(float)
    grain = wall - smooth
    height = wall.shape[0] + ADDED
    tall = np.asarray(Image.fromarray(smooth.astype(np.uint8)).resize((wall.shape[1], height), Image.Resampling.BICUBIC)).astype(float)
    tiled = np.concatenate([grain, grain[::-1], grain, grain[::-1]])[:height]
    middle = band[WALL.stop : LAST_TOP + LINE]
    top = WALL.start + height
    last_start = top + middle.shape[0]
    inside = LAST_BOTTOM - 2 - last_start
    result = page.copy()
    result[WALL.start : top, LEFT:RIGHT] = tall + tiled
    result[top:last_start, LEFT:RIGHT] = middle
    result[last_start : last_start + inside, LEFT:RIGHT] = band[HEADROOM : HEADROOM + inside]
    Image.fromarray(result.clip(0, 255).round().astype(np.uint8)).save(target)
    print("middle row now ends at", 811 + ADDED, "last panel starts at", LAST_TOP + ADDED, "and shows source rows", HEADROOM, "to", HEADROOM + inside)


main(Path(sys.argv[1]), Path(sys.argv[2]))
