# Staging a scene

Start with [project status](../../STATUS.md), the [review checklist](../../docs/review-checklist.md) and the [seating charts](../seating/). The figures and rooms answer questions about scale, eyelines, movement and who sits next to whom. Choose framing for the action. One wide shot usually establishes a room. On a reaction or a joke, get close enough to read the expression and keep foreground furniture clear of the gesture. Use the character cards and original painted benchmarks for appearance.

## Chapter 6

| Scene | Open first | What to keep |
|---|---|---|
| Dinner, pages 2–11 | [Seat coordinates](../seating/ch006-dinner.md) and [entry-05](ch006-interiors/entry-05/dinner.blend) | The latest door, stairs and window apply throughout the dinner. The table stays fixed. Leave 62 cm behind Ana’s chair. See the [entrance notes](ch006-interiors/entry-05/README.md). |
| Common room, pages 12–13 | [common-03](ch006-interiors/common-03/common.blend) | Couch positions and room layout. Use the adult study below for seated bodies. |
| Kitchen, pages 14 and 16 | [kitchen-04](ch006-interiors/kitchen-04/kitchen.blend) and [kitchen-04-exit](ch006-interiors/kitchen-04-exit/kitchen.blend) | One stove, fixed fixtures, seating and the route outside. |
| Yard, pages 16–17 | [yard-03](ch006-interiors/yard-03/yard.blend) | Exterior positions and four flames. |

Seen from inside, the west door opens inward on the right. The closed knob belongs on the left (south). The saved models include this correction. Older PNGs may still show the knob on the opposite side.

The original cameras use the panel sizes in the adjacent `plans/` directory. Page 2 now has six panels. Its four older views still show the seats, but use the [current panel grid](../seating/ch006-dinner-panels.json) for new art. Rebuild the lettering plan from the revised script before trying a new overlay.
The older dinner images still answer seat questions. [dining-13](ch006-interiors/dining-13/) covers 34 shots. [dining-14](ch006-interiors/dining-14/) gives closer views for 6.1–2, 7.1, 9.3–4 and 10.1. [dining-14-shirts](ch006-interiors/dining-14-shirts/) corrects Ana’s shirt on 9.2 and 10.2. Their staircases are obsolete. Follow the current briefs for framing, especially pages 3 and 10. The orchestra in 8.2 and the scroll wheel in 11.2 are separate inserts.

Use [study 04](adult-blocking/study-04/) for standing, seated and cross-legged adults. Only the page 3 shots in entry-05 use the updated figures. The older figures have large heads and short torsos. For new scenes import `actor` from [adults.py](adult-blocking/adults.py). Aaron and Ana measure about 6.7 anatomical heads tall, or 6.2 and 6.1 with hair included. Coordinates are metres, north is +Y, and a 180° turn faces south. Set `glasses=False` after Aaron removes his glasses. [Chapter 7’s bedroom](../seating/ch007-bedroom.md) is provisional.

## Check or rebuild

Use Blender 5.3.1. The banner’s Hebrew letter is stored as geometry in `banner-yud.json`. The seat reader expects the five columns in the dinner chart. Keep each coordinate pair in one cell.

Run these examples from `visual-bible/staging/ch006-interiors/`. Use a fresh output directory for each run. Preserve any superseded files before replacement.

```sh
blender -b --factory-startup --python-exit-code 1 -P verify.py
blender -b --factory-startup --python-exit-code 1 -P entry.py -- --out output/staging-check/entry --scale 56 --samples 3 --view p03-4
blender -b --factory-startup --python-exit-code 1 -P interiors.py -- --room kitchen --close-kitchen --out output/staging-check/kitchen --scale 100 --view p14-4
blender -b --factory-startup --python-exit-code 1 -P ../adult-blocking/study.py -- output/staging-check/adult
```

Blender switches cameras and poses at timeline markers. The last marker is the plan. For a manual render set the resolution to the camera’s custom `width` and `height` before applying the percentage scale. Repeat `--view` for a subset or omit it for every camera.

- In `interiors.py` add `--exit-shot` to the kitchen command for 16.1–2. Use `--room common` or `--room yard` without kitchen flags at scale 62 for the other rooms.
- For the historical seat checks use `dinner_north.py` at scale 46 for dining-13, `--closer` at 100 for dining-14, or `--no-patch --view p09-2 --view p10-2` at 46 for dining-14-shirts.

## Reserve space for lettering

The [plans](ch006-interiors/plans/) and SVG overlays preserve the original estimates. Before painting, check them against the current script and panel sizes. With the [lettering prerequisites](../../README.md) installed, run the planner on a working copy and overlay its boxes on the reference views.

```sh
work=$(mktemp -d)
python3 ../../typography/lettering/plan_page.py plans/p03.json "$work/guide.png" "$work/layout.json"
python3 clearance.py plans/p03.json "$work/layout.json" "$work/clearance.svg"
```

Inspect the SVG beside the brief. Keep faces, hands and important props clear. On the finished painting, check the actual mouths and reading order before placing tails. Production layouts live in [lettering/layouts](../typography/lettering/layouts/).
