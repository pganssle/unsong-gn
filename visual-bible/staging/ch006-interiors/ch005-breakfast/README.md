# Chapter 5 Ithaca breakfast staging

[Floor plan](00-plan.png) · [Seating & camera chart](../../seating/ch005-ithaca-breakfast.md) · [Scene](breakfast.blend)

Canonical Ithaca dining room 3D camera views for `ch005` pages `p008`, `p011`, `p012`, `p013`, `p014` P1, and `p015`, matching `visual-bible/staging/ch006-interiors/entry-05/dinner.blend` (`6.80 m × 5.80 m` room, `2.80 m × 1.16 m` eight-seat wooden table, exact seat coordinates, closed West front door with knob on south/left, double-back SW staircase with `62.1 cm` West-end clearance, windowless North wall with NW framed picture + centered navy blue gold-Yud banner + NE tall packed bookshelf, East kitchen doorway, and two sunlit South windows).

All four breakfast characters (`Aaron`, `Ana`, `Brian`, `Erica`) use adult-proportioned (~6.7 anatomical heads) blocking from `visual-bible/staging/adult-blocking/adults.py`. Each camera carries its exact panel aspect ratio from `visual-bible/typography/lettering/layouts/ch005-p*.json` (`60%` render scale).

## Views

- `00-plan.png` — Overhead floor plan with all 8 chairs, 4 named seats, and architectural landmarks.
- `p008-1.png`, `p008-3.png` — Wide arrival establishing shot & Aaron/Brian 2-shot in front of the navy blue gold-Yud banner (zero window behind Brian).
- `p011-1.png`, `p011-2.png` — *The Stevensite Standard* slide-across & start of Erica's 3-ball chair-seat juggling Spiel.
- `p012-1.png`, `p012-3.png`, `p012-4.png` — Wide juggling shot, North-East balance-fumble angle showing the two South windows, and seven-corporations return to chair.
- `p013-1.png`, `p013-2.png` — Marx visionary wide shot & North-West sunlit William Blake crescendo showing Aaron, Ana, and Brian seated watching Erica with both South windows behind.
- `p014-1.png` — Wide floor-tumble shot beside tipped East-end chair with all 3 balls scattering.
- `p015-2.png`, `p015-4.png` — Breakfast rent conversation (Brian raising newspaper under the blue Yud banner, Erica at `North 3`) & intimate full-bleed Aaron/Ana closing corner two-shot.

## Rebuild

Run from the workspace root:

```sh
blender -b --factory-startup -t 8 --python-exit-code 1 -P visual-bible/staging/ch006-interiors/ch005-breakfast/breakfast.py -- --out visual-bible/staging/ch006-interiors/ch005-breakfast --scale 60 --samples 32
```

Pass `--view <name>` (repeatable) to re-render individual cameras. All output PNGs are automatically stripped of `tEXt`/`iTXt`/`zTXt`/`eXIf` metadata chunks.
