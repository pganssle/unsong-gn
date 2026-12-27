#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy", "pillow"]
# ///
"""Shift Codex's art toward the book's original watercolor palette.

The change is a fixed formula, so it never redraws anything and costs no image
quota. Run it on Codex's original art, not on a page that was already adjusted.

    uv run scripts/match_palette.py standard page-clean.png page-graded.png
    uv run scripts/match_palette.py office page-clean.png page-graded.png

Use `office` for the cool gray Countenance pages and `standard` for the rest.
If Codex already painted the office walls a neutral gray, use `office-neutral`,
because `office` would turn them green. Always compare the result by eye with
a finished page: the tint of Codex's art varies from one painting to the next.
"""

import argparse
import dataclasses
import pathlib
import types
import typing
from collections.abc import Mapping

import numpy as np
import PIL.Image


@dataclasses.dataclass(frozen=True, slots=True)
class Recipe:
    """Settings in OKLab, where lightness runs from 0 to 1."""

    warm_strength: float
    """Multiplier for the strength of warm colors."""
    cool_strength: float
    """Multiplier for the strength of cool colors."""
    green_red: float
    """Tint added to the midtones: negative is greener, positive is redder."""
    blue_yellow: float
    """Tint added to the midtones: negative is bluer, positive is yellower."""
    lift: float
    """Lightness added to the midtones."""


# Fitted to the panels of ch001 pages 1 (standard), 2 (office) and 5
# (office-neutral).
RECIPES: typing.Final[Mapping[str, Recipe]] = types.MappingProxyType(
    {
        "standard": Recipe(0.80, 0.72, -0.001, 0.005, 0.0),
        "office": Recipe(0.80, 0.60, -0.0125, -0.008, 0.025),
        "office-neutral": Recipe(0.85, 0.65, 0.0, -0.003, 0.01),
    }
)

RGB_TO_LMS: typing.Final = np.array(
    (
        (0.4122214708, 0.5363325363, 0.0514459929),
        (0.2119034982, 0.6806995451, 0.1073969566),
        (0.0883024619, 0.2817188376, 0.6299787005),
    )
)
LMS_TO_LAB: typing.Final = np.array(
    (
        (0.2104542553, 0.7936177850, -0.0040720468),
        (1.9779984951, -2.4285922050, 0.4505937099),
        (0.0259040371, 0.7827717662, -0.8086757660),
    )
)


def rgb_to_lab(rgb: np.ndarray) -> np.ndarray:
    linear = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    return np.cbrt(linear @ RGB_TO_LMS.T) @ LMS_TO_LAB.T


def lab_to_rgb(lab: np.ndarray) -> np.ndarray:
    lms = (lab @ np.linalg.inv(LMS_TO_LAB).T) ** 3
    linear = np.clip(lms @ np.linalg.inv(RGB_TO_LMS).T, 0.0, 1.0)
    return np.where(
        linear <= 0.0031308, linear * 12.92, 1.055 * linear ** (1 / 2.4) - 0.055
    )


def grade(rgb: np.ndarray, recipe: Recipe) -> np.ndarray:
    """Apply a recipe to RGB values between 0 and 1."""
    lightness, a, b = np.moveaxis(rgb_to_lab(rgb), -1, 0)
    coolness = np.clip(0.5 - 0.75 * b / (np.hypot(a, b) + 1e-6), 0.0, 1.0)
    strength = recipe.warm_strength + coolness * (
        recipe.cool_strength - recipe.warm_strength
    )
    # Black ink and white paper stay put; midtones get the full tint.
    midtone = 4 * lightness * (1 - lightness)
    return lab_to_rgb(
        np.stack(
            (
                lightness + recipe.lift * midtone,
                a * strength + recipe.green_red * midtone,
                b * strength + recipe.blue_yellow * midtone,
            ),
            axis=-1,
        )
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.partition("\n")[0])
    parser.add_argument("recipe", choices=tuple(RECIPES))
    parser.add_argument("source", type=pathlib.Path)
    parser.add_argument("output", type=pathlib.Path)
    args = parser.parse_args()

    if args.output.exists():
        parser.error(f"{args.output} already exists; archive it first")

    with PIL.Image.open(args.source) as image:
        rgb = np.asarray(image.convert("RGB"), dtype=np.float64) / 255
    graded = grade(rgb, RECIPES[args.recipe])
    PIL.Image.fromarray(np.rint(graded * 255).astype(np.uint8)).save(args.output)


if __name__ == "__main__":
    main()
