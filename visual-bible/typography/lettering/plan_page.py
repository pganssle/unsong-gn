# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "fonttools",
#   "numpy",
#   "pillow",
# ]
# ///
"""Work out how much room a page's words need, before anything is drawn.

Usage: python3 plan_page.py PLAN.json GUIDE.png LAYOUT.json

A plan gives the panels in pixels on a 2048 x 3072 page, and says where each script line goes:

    {
      "script": ["ch003", 7],
      "panels": {"1": [109, 112, 1939, 812]},
      "place": [{"from": [1, "dialogue", 0], "lines": 4, "corner": "top-right"}]
    }

"corner" can be top, middle or bottom, then left, centre or right. "shift" moves the box by [x, y].
GUIDE.png shows only the panels and the spaces to keep empty. It has no words, so it is safe to give
to an image generator. LAYOUT.json is for letter_page.py: add "art" and the tails once the page is drawn.
"""

import argparse
import dataclasses
import itertools
import json
import pathlib
from collections.abc import Mapping, Sequence
from typing import Final

from PIL import Image, ImageDraw

import letter_page

PAGE: Final = (2048, 3072)
INSET: Final = 26  # from the edge of the panel to the box
QUIET: Final = 22  # empty space to ask for around each box
VOICE: Final[Mapping[str, str]] = {"angelic": "uriel", "speech": "speech", "off_panel": "speech", "voiceover": "voiceover", "telepathy": "telepathy", "verse": "speech"}
CROWDED: Final = 0.40
STRANDED: Final = 0.12  # how strongly to avoid starting a sentence at the end of a line


def even_breaks(script: tuple[str, int], voice: str, place: tuple[int, str, int], count: int, *, split: bool = False) -> tuple[int, ...]:
    """Split a line of the script into a number of lines that are as even as possible."""
    total = word_count(script, place, split=split)
    probe = letter_page.Item(voice, (0, 0), ("",))
    single = letter_page.from_script(script, voice, place, (1,) * total, split=split)

    def width(start: int, end: int) -> float:
        return letter_page.line_width(" ".join(single[start:end]).replace("- ", "-"), probe)

    goal = width(0, total) / count

    def cost_of(start: int, end: int) -> float:
        strands = end < total and letter_page.stranded((" ".join(single[start:end]), ""))
        return (width(start, end) - goal) ** 2 + (STRANDED * goal**2 if strands else 0)

    best: dict[int, tuple[float, tuple[int, ...]]] = {0: (0.0, ())}
    for _ in range(count):
        best = {
            end: min((cost + cost_of(start, end), (*parts, end - start)) for start, (cost, parts) in best.items() if start < end)
            for end in range(1, total + 1)
            if any(start < end for start in best)
        }
    return best[total][1]


def word_count(script: tuple[str, int], place: tuple[int, str, int], *, split: bool = False) -> int:
    entry = script_entry(script, place)
    words = (entry["text"] if isinstance(entry, dict) else entry).replace(" / ", " ").split()
    return sum(len(letter_page.name_parts(word)) if split else 1 for word in words)


def script_entry(script: tuple[str, int], place: tuple[int, str, int]) -> Mapping[str, str] | str:
    chapter, page = script
    board = json.loads((letter_page.PROJECT / f"chapters/{chapter}/storyboard.json").read_text(encoding="utf-8"))
    panels = next(p for p in board["pages"] if p["page"] == page)["panels"]
    panel, kind, index = place
    return next(q for q in panels if q["panel"] == panel)[kind][index]


def positioned(item: letter_page.Item, panel: letter_page.Box, corner: str, shift: Sequence[float]) -> letter_page.Item:
    x0, y0, x1, y1 = letter_page.outer_box(dataclasses.replace(item, at=(0, 0)))
    down, _, across = corner.partition("-")
    left = {"left": panel[0] + INSET, "centre": (panel[0] + panel[2] - x1 + x0) / 2, "right": panel[2] - INSET - (x1 - x0)}[across]
    top = {"top": panel[1] + INSET, "middle": (panel[1] + panel[3] - y1 + y0) / 2, "bottom": panel[3] - INSET - (y1 - y0)}[down]
    return dataclasses.replace(item, at=(round(left - x0 + shift[0]), round(top - y0 + shift[1])))


def area(box: letter_page.Box) -> float:
    return (box[2] - box[0]) * (box[3] - box[1])


def main() -> None:
    parser = argparse.ArgumentParser(description="Work out how much room a page's words need.")
    for name in ("plan", "guide", "layout"):
        parser.add_argument(name, type=pathlib.Path)
    args = parser.parse_args()
    if existing := [str(p) for p in (args.guide, args.layout) if p.exists()]:
        raise SystemExit(f"Already there, archive first: {', '.join(existing)}")
    plan = json.loads(args.plan.read_text(encoding="utf-8"))
    script = (plan["script"][0], plan["script"][1])
    panels = {int(number): tuple(box) for number, box in plan["panels"].items()}

    items: list[tuple[int, letter_page.Item, dict[str, object]]] = []
    for entry in plan["place"]:
        place = tuple(entry["from"])
        voice = {"captions": "caption", "sfx": "sfx"}.get(place[1]) or VOICE[script_entry(script, place)["type"]]
        breaks = tuple(entry.get("breaks") or even_breaks(script, voice, place, entry["lines"], split=entry.get("split", False)))
        wording = {key: entry[key] for key in ("split", "shout", "stress") if key in entry}
        look = {key: entry[key] for key in ("frame", "size", "lead", "angle", "colour", "swell") if key in entry}
        item = letter_page.Item(voice, (0, 0), letter_page.from_script(script, voice, place, breaks, **wording), **look)
        item = positioned(item, panels[place[0]], entry["corner"], entry.get("shift", (0, 0)))
        items.append((place[0], item, {"voice": voice, "at": list(item.at), "from": list(place), "breaks": list(breaks), **wording, **look}))

    warnings = list(letter_page.problems(letter_page.Layout(args.guide, script, tuple(i for _, i, _ in items)), PAGE[1]))
    for number, panel in panels.items():
        boxes = tuple(letter_page.outer_box(i) for n, i, _ in items if n == number)
        share = sum(map(area, boxes)) / area(panel)
        print(f"panel {number}: {panel[2] - panel[0]:.0f} x {panel[3] - panel[1]:.0f}, words cover {share:.0%}", *(f"[{b[2] - b[0]:.0f} x {b[3] - b[1]:.0f}]" for b in boxes))
        if share > CROWDED:
            warnings.append(f"panel {number} is crowded")
        warnings.extend(f"panel {number}: a box leaves the panel" for b in boxes if b[0] < panel[0] or b[1] < panel[1] or b[2] > panel[2] or b[3] > panel[3])
    if warnings:
        raise SystemExit("Not saved:\n" + "\n".join(f"- {w}" for w in warnings))

    guide = Image.new("RGB", PAGE, (250, 246, 236))
    draw = ImageDraw.Draw(guide)
    for panel in panels.values():
        draw.rectangle(panel, fill=(176, 184, 192), outline=(40, 40, 40), width=6)
    for number, item, _ in items:
        x0, y0, x1, y1 = letter_page.outer_box(item)
        panel = panels[number]
        draw.rectangle((max(x0 - QUIET, panel[0] + 6), max(y0 - QUIET, panel[1] + 6), min(x1 + QUIET, panel[2] - 6), min(y1 + QUIET, panel[3] - 6)), fill=(226, 231, 235))
    guide.save(args.guide)
    args.layout.write_text(json.dumps({"art": None, "script": list(script), "items": [entry for _, _, entry in items]}, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
