# Countenance · Aaron’s workstation

Use [the overhead plan](views/plan.png) for placement, [the desk](views/desk.png) for details and [the timer](views/timer.png) for countdown close-ups. [Open the Blender scene](countenance.blend). All thirteen views use one workstation. Keep the monitor and timer blank for lettering.

## Fixed positions

Aaron faces +Y. His right is +X. Desk height is 74 cm, drawers are on the right, and the top measures 181 × 78.6 cm. The right partition ends at the front corner of the desk. The officer can approach from Aaron’s right or from the aisle behind him. With a reverse camera the officer can appear on the left of the image.

| Prop | Center in metres (X, Y) | How to draw it |
| --- | --- | --- |
| One monitor | 0, 0.578 | Dark landscape bezel, one central support, low rectangular foot |
| One keyboard | 0, 0.226 | In front of monitor, numeric keypad on right |
| One mouse | 0.328, 0.212 | On pad immediately right of keyboard |
| One countdown timer | 0.428, 0.469 | Right of monitor, behind mouse, turned toward Aaron. Rounded charcoal case 17.4 cm wide, smoked black face, three buttons on top. Letter the time in red LED digits as on chapter 1 page 6. |
| One headset | 0.597, 0.264 | Beside mouse on right, in front of timer. Move to Aaron’s head if worn. |
| One chair | 0, −0.391 | High back, headrest, armrests and five casters |

The older pages disagree about the timer location. This layout uses the right side seen in chapter 1 panels 2.2 and 6.3. The case follows 6.2. Preserve the physical positions even when the shot hides a prop. Use character cards and the approved paintings for people and color.

## Camera guide

- [Three-quarter cutaway](views/layout.png) and [aisle](views/aisle.png) show chair and entrance.
- [Officer’s approach](views/opening.png) looks across the desk toward the side opening.
- [Above the screen](views/front.png) and [looking up](views/reaction.png) show empty backgrounds behind Aaron for front-facing shots.
- [Office at ceiling height](views/rows.png) and [high establishing shot](views/farm.png) show the surrounding rows.

Collection 07 holds optional scale figures, hidden by default. See [the reverse angle](views/scale.png), [from Aaron’s left](views/scale-side.png) and [the aisle clearance](views/scale-wide.png). The standing officer is 1.80 m and Aaron’s standing height is 1.75 m. His seat is 51 cm above the floor. The figures show scale only.

Collection 01 contains Aaron’s props, each movable as a named parent. Collection 02 repeats this workstation 62 times. Hide 02 for the cutaway and overhead plan. Hide 04 for these and the high establishing view. Use 1200 × 1200 for the plan and 1400 × 900 for all other views. All dimensions are staging choices.

Run `blender -b --python-exit-code 1 -P cubicle.py` here to rebuild with Blender 5.3. Append `-- desk timer` to render just those images without saving the blend file. The saved scene has no external assets.
