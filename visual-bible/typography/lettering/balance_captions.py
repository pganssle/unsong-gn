# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "fonttools",
#   "numpy",
#   "pillow",
# ]
# ///
"""Even out the lines of uneven captions and voiceovers in layout files.

Usage: python3 balance_captions.py LAYOUT.json...

letter_page.py prints a note about each of these. This makes the changes that the notes suggest, and touches
nothing else in the file. A box keeps its place and its number of lines, and never gets wider. Lines that end
at a pause are left alone, because those breaks are usually meant.
"""

import argparse
import itertools
import json
import pathlib
from collections.abc import Mapping, Sequence

import editor
import letter_page


def even_change(index: int, entry: Mapping[str, object], script: Sequence[object] | None) -> editor.Change | None:
    """The change that makes one item's lines more even, if there is a clearly better way to break them."""
    item = letter_page.load_item(entry, script)
    breaks = letter_page.better_breaks(item)
    if breaks is None or entry.get("split"):
        return None  # with "split", the breaks count parts of words
    if "from" in entry:
        return editor.Change(index, "breaks", breaks)
    words = " ".join(item.lines).split()
    ends = itertools.accumulate(breaks)
    return editor.Change(index, "lines", tuple(" ".join(words[end - n : end]) for end, n in zip(ends, breaks, strict=True)))


def balanced(text: str) -> str:
    """The text of a layout with its uneven narration evened out."""
    raw = json.loads(text)
    found = (even_change(index, entry, raw.get("script")) for index, entry in enumerate(raw["items"]))
    return editor.apply_changes(text, tuple(change for change in found if change is not None))


def main() -> None:
    parser = argparse.ArgumentParser(description="Even out the lines of uneven captions and voiceovers.")
    parser.add_argument("layouts", type=pathlib.Path, nargs="+")
    for path in parser.parse_args().layouts:
        before = path.read_bytes().decode("utf-8")
        after = balanced(before)
        if after != before:
            path.write_bytes(after.encode("utf-8"))
        print(f"{path.name}: {'evened out' if after != before else 'nothing to change'}")


if __name__ == "__main__":
    main()
