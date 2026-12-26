# Chapter 6 entrance, revision 5

[Page 3 geometry](page-003-blocking.png) · [Lettering clearance](clearance.svg) · [Scene](dinner.blend)

Use these views for camera, scale, position and architecture only. For color, texture, light and faces go directly to the original chapter 2 page 8, chapter 5 page 6 and chapter 6 page 1 references and the locked cards. Only the four page 3 shots have updated figures. Other cameras are included to check sightlines. The saved file opens on 3.1. Each camera carries its own width and height.

Pirindiel stands 1.95 m tall. He bends 28 degrees, folding his wings through the 2.05 m opening. Ana is on the fourth tread from the floor. The lower flight runs south. At the 1.10 m deep landing, the second flight returns north to the hall at 3.18 m. The back of Ana’s chair at x = −1.925 clears the nearest rail cap at x = −2.546 by 62.1 cm.

A 72 × 54 ray sample detected stair wood in 2.1–3, 3.3–4, 4.1–3, 5.3–4, 6.1–2, 7.4, 8.1/3, 9.2–4, 10.2–4 and 11.3. Views 2.1, 4.1 and 11.3 have just a sliver. Check again after any camera change.

To reproduce the panel renders in a fresh directory from ch006-interiors, run

```
blender -b --factory-startup -t 8 --python-exit-code 1 -P entry.py -- --out entry-recheck --samples 3 --scale 56 --view p03-1 --view p03-2 --view p03-3 --view p03-4
```
