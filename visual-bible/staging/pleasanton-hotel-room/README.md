# Pleasanton hotel room · chapter 12

Open [pleasanton.blend](pleasanton.blend) with Blender 5.3.1. The opening view matches [the pacing shot](views/p11-1.png). [Plan](views/plan.png) looks down with north at the top. [Elevation](views/elevation.png) compares the beds directly. [Scale](views/scale.png) uses three positions of the same 1.62 m adult to check the walk. Use the clean views for placement and the character cards for acting and dress.

## Room

The sleeping area measures 4.40 × 3.70 m, with a 2.55 m ceiling. The northwest corner is (0, 0) and the room extends east and south. The entry and bathroom extend west, outside that rectangle. They are inferred for the door and mirror inserts. The bathroom models only the parts in shot. The glass stands in for the second-floor view over the parking lot.

- Two parallel 1.02 × 1.98 m mattresses have centers at x = 1.04 and 2.65 m. The foot aisle is 1.60 m deep. Sarah rests on the left bed in 11.1 and 11.3. The underside is open for 8.2.
- The nightstand is 48.5 cm wide in a 59 cm gap. Collection 06b holds the inexpensive landscape. Hide it to match the earlier bare wall. The pillow count and carpet follow page 8.
- The second mattress leaves 1.24 m to the east wall. The 1.26 m desk spans y = −3.01 to −1.75 m. The 1.93 m window spans −3.18 to −1.25 m, extending half a metre farther toward the headboards. The desk holds the only lamp. The chair is tucked in.
- In 9.5 Ana can sit on the window-side bed with her shadow cast left. In 11.1 she walks past the foot of both beds. For these two cameras and the scale check, the south wall is invisible to the camera and a strip of carpet continues outside the set to fill the frame. Use the plan for the real limit.

## Views

| Page | Reference |
|---|---|
| 7 | [From the pillow to the desk](views/p07-5.png). The prop is closed. The staging lights stay up for clarity. |
| 8 | [Desk](views/p08-1.png), [under the bed](views/p08-2.png), [curtain](views/p08-3.png), [door crack](views/p08-4.png), [over the lid](views/p08-5.png) |
| 9 | [Reading](views/p09-1.png), [both beds and the desk lamp](views/p09-5.png). The imaginary scenes have no room view. |
| 10 | [Locked mirror for panels 1–3](views/p10-1-3.png), [hand](views/p10-4.png), [bag sequence](views/p10-5.png) |
| 11 | [Pacing](views/p11-1.png), [against the bed](views/p11-2.png), [lid detail](views/p11-3.png), [boot](views/p11-4.png) |

[Desk detail](views/desk.png) shows chair and lamp placement. The silver laptop is a scale prop. Add markings, hand props, characters and narrative lighting in the artwork.

## Rebuild

Run from this folder. The generator imports the shared adult figure and portability helpers from the adjacent staging directories. The saved scene is self-contained. Make a copy before overwriting an approved version.

```sh
blender -b --factory-startup --python-exit-code 1 -P hotel.py
blender -b --factory-startup --python-exit-code 1 -P hotel.py -- preview p09-5 p11-1 scale
```

The first command saves the scene and renders all views. The second writes selected small proofs under `preview/`. Omit `preview` for full resolution. Use `-- save` to save only the model. Each camera stores its pixel width and height. In a manual view, toggle the ceiling for the plan, collections 12–13 for the door, 14–16 for the laptop and 18 for the scale figures. The generator sets visibility for each shot.
