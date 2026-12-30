# Ione UNSONG Black Site 3D Staging (`ch015` & `ch016`)

Reusable metric Blender model of the Ione UNSONG conference room (`5.8 m × 4.2 m × 2.85 m`) and adjoining steel-door corridor (`2.2 m` wide), built with `adult-blocking/adults.py` proportions (`Aaron` `1.75 m` glasses-free, `Malia Ngo` `1.52 m / 5'0"`, tall UNSONG guards `1.85 m` / `1.80 m`, `Ana` `1.62 m`).

## Floor Plan Lock
- **Conference table** (`2.40 m × 1.05 m`) sits near center; Aaron sits on the **left** (south-west side facing north-east), Malia Ngo sits on the **right** across the near corner (`"much too close"`), and her two tall guards stand behind Aaron.
- **Single heavy steel door** sits on the east (right) wall opening into the stark concrete corridor used in `ch015` p4–p6 and `ch016` p6–p8.
- Use rendered views in `views/` strictly as a **spatial and height-ratio guardrail** (never as a lighting or surface style reference; always anchor painting style to the 3 canonical style benchmark pages).

## Rebuild Views
```sh
blender -b --factory-startup --python-exit-code 1 -P ione.py
```
