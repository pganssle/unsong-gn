"""Lay planned word boxes over the 3D views without touching the PNGs."""

import argparse, sys, json, os
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1] / "typography/lettering"))
import letter_page as lp

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("plan", type=Path)
parser.add_argument("layout", type=Path)
parser.add_argument("output", type=Path)
args = parser.parse_args()
plan = json.loads(args.plan.read_text())
layout = json.loads(args.layout.read_text())
chapter, p = plan["script"]
if (
    chapter != "ch006"
    or p not in {*range(2, 15), 16, 17}
    or layout["script"] != plan["script"]
):
    parser.error("Use a matching chapter 6 staging plan and layout.")
if args.output.exists() or args.output.suffix != ".svg":
    parser.error("Choose a new .svg file.")


def build():
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 2048 3072" width="2048" height="3072">',
        '<rect width="100%" height="100%" fill="#f8f1e2"/>',
    ]
    for i, (x, y, u, v) in plan["panels"].items():
        if (p, int(i)) in [(8, 2), (11, 2)]:
            continue
        if p < 12:
            choices = (
                ["entry-05"]
                if p == 3
                else ["dining-14-shirts", "dining-14", "dining-13"]
            )
        elif p < 14:
            choices = ["common-03"]
        elif p == 14:
            choices = ["kitchen-04"]
        elif p == 16 and int(i) <= 2:
            choices = ["kitchen-04-exit"]
        else:
            choices = ["yard-03"]
        image = next(
            candidate
            for room in choices
            if (candidate := here / room / f"p{p:02}-{i}.png").is_file()
        )
        path = Path(os.path.relpath(image, args.output.parent)).as_posix()
        lines.append(
            f'<image xlink:href="{path}" x="{x}" y="{y}" width="{u-x}" height="{v-y}"/>'
        )
    for item in layout["items"]:
        v = item["voice"]
        txt = lp.from_script(
            tuple(plan["script"]),
            v,
            item["from"],
            item["breaks"],
            split=item.get("split", False),
            shout=item.get("shout", False),
        )
        obj = lp.Item(
            v,
            tuple(item["at"]),
            txt,
            **{
                k: a
                for k, a in item.items()
                if k not in ["voice", "at", "breaks", "from", "split", "shout"]
            },
        )
        x, y, u, b = lp.outer_box(obj)
        lines.append(
            f'<rect x="{x}" y="{y}" width="{u-x}" height="{b-y}" fill="#faf9ee" fill-opacity=".76" stroke="#a95429" stroke-width="4"/>'
        )
    with args.output.open("x") as stream:
        stream.write("\n".join(lines + ["</svg>"]))


build()
