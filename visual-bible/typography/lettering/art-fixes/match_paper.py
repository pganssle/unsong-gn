"""Recolor the paper around the panels to the book's cream. Nothing inside a panel changes."""
from collections.abc import Sequence
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageFilter

CREAM = np.array((249.0, 243.0, 228.0))
PANELS: dict[str, Sequence[tuple[int, int, int, int]]] = {
    "010": ((44, 46, 408, 484), (422, 46, 786, 484), (44, 497, 786, 850), (44, 863, 786, 1203)),
    "013": ((45, 46, 436, 616), (450, 46, 786, 616), (45, 632, 408, 1202), (422, 632, 786, 1202)),
    "014": ((43, 46, 409, 617), (422, 46, 788, 617), (43, 631, 409, 1202), (422, 631, 788, 1202)),
    "015": ((45, 46, 786, 325), (45, 341, 786, 616), (45, 632, 786, 910), (45, 926, 786, 1202)),
}


def blurred(plane: np.ndarray, radius: float) -> np.ndarray:
    return np.asarray(Image.fromarray(plane.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius))).astype(float)


def main(name: str, source: Path, target: Path) -> None:
    page = np.asarray(Image.open(source).convert("RGB")).astype(float)
    outside = np.ones(page.shape[:2], bool)
    for x0, y0, x1, y1 in PANELS[name]:
        outside[y0 : y1 + 1, x0 : x1 + 1] = False
    paper = outside & (page.min(2) > 40) & (page[..., 0] > 190)
    weight = np.maximum(blurred(paper * 255.0, 6), 1) / 255
    light = page.mean(2)
    ratio = light / np.maximum(blurred(light * paper, 6) / weight, 60)
    grain = 1 + 0.3 * (ratio.clip(0.93, 1.05) - 1)
    line = ((0.90 - ratio) / 0.15).clip(0, 1)
    shade = grain * (1 - line) + ratio * line
    result = page.copy()
    result[outside] = (CREAM * shade[..., None])[outside]
    Image.fromarray(result.clip(0, 255).round().astype(np.uint8)).save(target)
    changed = np.abs(result - page).max(2) > 0
    print(name, "pixels changed inside the panels:", int((changed & ~outside).sum()), "paper now", result[8, 8].round(), result[1238, 400].round())


main(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]))
