"""Run with blender -b --factory-startup -P entry.py -- --out output/staging-check/dinner"""

import argparse
from math import atan2, cos, pi, sin
from pathlib import Path
import sys

import bpy
from mathutils import Vector

parser = argparse.ArgumentParser()
parser.add_argument("--out", type=Path, required=True)
parser.add_argument("--scale", type=int, default=60)
parser.add_argument("--samples", type=int, default=5)
parser.add_argument(
    "--view", action="append", help="Render just a named view (repeatable)"
)
parser.add_argument("--no-patch", action="store_true")
parser.add_argument("--closer", action="store_true")
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
out = args.out.resolve()
out.mkdir(exist_ok=True, parents=True)
if any(out.glob("*.png")) or (out / "dinner.blend").exists():
    parser.error("Use a fresh output directory to preserve earlier renders")
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
sys.path.insert(0, str(Path(__file__).resolve().parent))
from portable import portable_scene

portable_scene(scene)
scene.render.engine = "CYCLES"
scene.cycles.samples = args.samples
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 3
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.world = bpy.data.worlds.new("Daylight")
scene.world.color = (0.5, 0.55, 0.65)
scene.unit_settings.system = "METRIC"
# Metres. +Y is north. Seat anchors never depend on the camera.
# Name, x, y, facing angle from +Y clockwise, shoulder colour, hair, height adjustment
styles = {
    "Ana": ("edd598", "f6da84", -0.055),
    "Aaron": ("42577b", "36221f", 0.025),
    "Ally": ("22988d", "241c29", -0.02),
    "Bill": ("b74229", "aa6333", 0.04),
    "Eli": ("7c314c", "201a22", 0.02),
    "Zoe": ("f45195", "753925", -0.015),
    "Pirindiel": ("699ed7", "f2c45d", 0.19),
    "Erica": ("242131", "16141b", 0.05),
}
chart = Path(__file__).resolve().parents[2] / "seating/ch006-dinner.md"
seats = []
for row in chart.read_text().splitlines():
    cells = [cell.strip() for cell in row.strip("|").split("|")]
    if len(cells) == 5 and cells[1] in styles:
        _, name, xy, facing, _ = cells
        x, y = map(float, xy.split(","))
        deg = {"north": 0, "east": 90, "south": 180, "west": -90}[facing]
        seats.append((name, x, y, deg, *styles[name]))
if (
    {s[0] for s in seats} != set(styles)
    or len(seats) != 8
    or len({s[1:3] for s in seats}) != 8
):
    raise ValueError("Expected eight distinct people and seats in " + str(chart))
import json

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "adult-blocking"))
from adults import actor
from dining_views import shots
from banner import make_yud

if args.closer:
    from dinner_close import shots, dress

# These cameras belong to the original panel grid. Revised briefs may split shots.
plans = Path(__file__).resolve().parent / "plans"
panels = {
    f"page-{n:03}": json.loads((plans / f"p{n:02}.json").read_text())["panels"]
    for n in range(2, 12)
}
wood, dark, wall = "be8456", "714632", "ead9b5"
materials = {}


def paint(obj, color):
    if color not in materials:
        mat = bpy.data.materials.new(color)
        mat.diffuse_color = [
            pow(int(color[i : i + 2], 16) / 255, 2.2) for i in (0, 2, 4)
        ] + [1]
        mat.use_nodes = True
        mat.node_tree.nodes.get("Principled BSDF").inputs[
            "Base Color"
        ].default_value = mat.diffuse_color
        materials[color] = mat
    obj.data.materials.append(materials[color])
    return obj


import bmesh


def primitive(kind, position):
    mesh = bpy.data.meshes.new(kind)
    bm = bmesh.new()
    if kind == "Block":
        bmesh.ops.create_cube(bm, size=1)
    elif kind == "Oval":
        bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1)
    else:
        bmesh.ops.create_cone(
            bm, cap_ends=True, segments=16, radius1=1, radius2=1, depth=1
        )
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(kind, mesh)
    scene.collection.objects.link(obj)
    obj.location = position
    return obj


def box(pos, size, color, angle=0, bevel=0.012):
    obj = primitive("Block", pos)
    for v in obj.data.vertices:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]
    obj.rotation_euler.z = angle
    if bevel:
        mod = obj.modifiers.new("Edge", "BEVEL")
        mod.width, mod.segments = bevel, 2
    return paint(obj, color)


def oval(pos, radii, color, angle=0):
    obj = primitive("Oval", pos)
    obj.scale = radii
    obj.rotation_euler.z = angle
    for poly in obj.data.polygons:
        poly.use_smooth = True
    return paint(obj, color)


def limb(a, b, radius, color):
    diff = Vector(b) - Vector(a)
    obj = primitive("Rod", Vector(a) + diff / 2)
    obj.scale = (radius, radius, diff.length)
    obj.rotation_euler = diff.to_track_quat("Z", "Y").to_euler()
    paint(obj, color)
    oval(a, (radius,) * 3, color)
    oval(b, (radius,) * 3, color)


# Single enclosed room with kitchen opening and identifiable opposing walls.
box((0, 0, -0.04), (6.8, 5.8, 0.08), "ba9069")
for y in [-2.9, 2.9]:
    if y < 0:
        box((-0.70, y, 2.85), (8.20, 0.10, 5.70), wall)
    else:
        box((0, y, 1.5), (6.8, 0.1, 3), wall)
    box((0, y * 0.98, 0.11), (6.8, 0.05, 0.22), dark)
    box((0, y * 0.98, 2.74), (6.8, 0.08, 0.12), dark)

box((-3.4, 2.5, 1.5), (0.1, 0.8, 3), wall)
box((-3.4, 1.55, 2.56), (0.1, 1.1, 0.88), wall)
box((-4.4, 1.5, 1.25), (0.05, 3, 2.5), "689a99")
for y in [1.02, 2.08]:
    box((-3.30, y, 1.025), (0.14, 0.06, 2.05), dark)
box((-3.3, 1.55, 2.095), (0.14, 1.13, 0.09), dark)
front = set(scene.objects)
for y in [-1.76, 1.76]:
    box((3.4, y, 1.5), (0.1, 2.32, 3), wall)
    box((3.34, 0.6 * (1 if y > 0 else -1), 1.1), (0.14, 0.1, 2.2), dark)
box((3.4, 0, 2.6), (0.1, 1.2, 0.8), wall)
box((3.34, 0, 2.2), (0.14, 1.36, 0.1), dark)
box((4.1, 0, 1.3), (0.1, 3, 2.6), "54767a")
for x in [-1.16, 0.68]:
    box((x, -2.82, 1.65), (1.48, 0.07, 1.58), dark)
    box((x, -2.77, 1.65), (1.33, 0.04, 1.43), "aacdda")
    box((x, -2.73, 1.65), (0.045, 0.04, 1.45), dark)
    box((x, -2.73, 1.65), (1.34, 0.04, 0.05), dark)
# Provisional dining chart, north elevation. The letter is actual Hebrew yud.
box((-1.94, 2.82, 1.68), (0.73, 0.09, 0.89), dark)
box((-1.94, 2.76, 1.68), (0.64, 0.04, 0.79), "8b9e80")
box((0, 2.78, 1.995), (1.43, 0.034, 1.42), "244262")
limb((-0.84, 2.78, 2.72), (0.84, 2.78, 2.72), 0.033, wood)
for x in (-0.65, 0.65):
    box((x, 2.75, 2), (0.025, 0.02, 1.38), "efc674")
paint(make_yud(), "ffe7a3")
box((2.28, 2.67, 1.08), (1.16, 0.34, 2.16), dark)
for j in range(5):
    for i in range(10):
        h = 0.22 + 0.025 * ((i + j) % 5)
        box(
            (1.83 + i * 0.1, 2.50, 0.09 + j * 0.41 + h / 2),
            (0.094, 0.14, h),
            ["946745", "546769", "814338", "b89042", "557755"][(i + 3 * j) % 5],
        )
box((-3.30, 1.55, 1.06), (0.1, 1.04, 2.12), dark)
box((-3.24, 1.55, 1.03), (0.05, 0.91, 2.05), wood)
oval((-3.19, 1.19, 0.97), (0.04,) * 3, "f7c463").name = "Front door - closed knob"
closed = set(scene.objects) - front
front = set(scene.objects)
box((-2.81, 2.04, 1.025), (1, 0.085, 2.05), wood)
oval((-2.42, 1.97, 1), (0.045,) * 3, "efc565")
opened = set(scene.objects) - front
# Double-back stair in enclosed west bay. Both flights meet at a full-width half landing.
before_stairs = set(scene.objects)
rise = 3.18 / 18
run = 0.256
edge = 0.30
turn = edge - 8 * run
# West extension is south of the porch. No window behind the stairs.
box((-4.5, -1.18, 2.85), (0.12, 3.50, 5.7), wall)
box((-3.91, 0.55, 1.57), (1.19, 0.10, 3.14), wall)

box((-3.36, -0.70, 0.76), (0.09, 2.10, 1.52), wall)
box(
    (-3.395, (-2.85 + turn) / 2, 4.5 * rise), (2.09, turn + 2.85, 9 * rise), wood
).name = "Half landing"
box((-3.395, (-2.85 + turn) / 2, 9 * rise - 0.021), (2.09, turn + 2.85, 0.042), dark)
box((-3.90, 0.92, 3.10), (1.12, 1.24, 0.16), wood).name = "Upper landing to hall"
box((-3.90, 2.13, 3.10), (1.12, 1.18, 0.16), wood).name = "Upstairs hallway"
box((-3.36, 0.27, 3.64), (0.08, 0.08, 1), dark)
for flight in range(2):
    cx = -2.85 - 1.05 * flight
    sign = 2 * flight - 1
    y0 = turn if flight else edge
    for i in range(8):
        y = y0 + sign * (i + 0.5) * run
        z = (i + 1 + 9 * flight) * rise
        box((cx, y, (z - 0.036) / 2), (1, run, z - 0.036), wood)
        box((cx, y, z - 0.018), (1.012, run + 0.018, 0.036), dark)
    for side in [-1, 1]:
        rx = cx + 0.466 * side
        ya = y0 + sign * 0.035
        yb = y0 + sign * 8 * run
        za = (1 + 9 * flight) * rise + 0.92
        zb = (9 + 9 * flight) * rise + 0.92
        limb((rx, ya, za), (rx, yb, zb), 0.036, dark)
        for j in range(17):
            t = j / 16
            y = ya * (1 - t) + yb * t
            hi = za * (1 - t) + zb * t
            lo = (j // 2 + 1 + 9 * flight) * rise - 0.03
            w = 0.078 if j in (0, 16) else 0.032
            box((rx, y, (lo + hi) / 2), (w, w, hi - lo), wood)
            if j in (0, 16):
                oval((rx, y, hi + 0.04), (0.058,) * 3, dark)
# Guard at the half landing, outer return wall and ceiling opening.
for i in range(10):
    box((-2.384, turn - i * 0.115, 2.04), (0.04, 0.04, 0.91), wood)
limb((-2.384, turn, 2.51), (-2.384, -2.81, 2.51), 0.036, dark)
box((-2.30, -1.25, 4.31), (0.10, 3.2, 2.56), wall)
box((-3.38, -1.25, 5.66), (2.22, 3.2, 0.14), wall)
for part in set(scene.objects) - before_stairs:
    part["stairwell"] = True
    part.location.x -= 0.22
box((-3.35, 0.74, 1.5), (0.10, 0.53, 3), wall)
box((-3.50, 0.54, 1.5), (0.27, 0.10, 3), wall)
box((-2.52, -1.255, 3.05), (0.14, 3.19, 0.24), dark).name = "Stair fascia"
box((-3.06, 0.328, 3.05), (1.19, 0.14, 0.24), dark).name = "Stair header"
box((-3.06, 0.375, 4.32), (1.11, 0.1, 2.5), wall)
bpy.ops.object.light_add(type="POINT", location=(-3.57, -2.26, 3.64))
bpy.context.object.data.energy = 62
bpy.context.object.data.shadow_soft_size = 0.55
# 2.8 x 1.16 table. Central candles and shared book are orientation landmarks.
box((0, 0, 0.73), (2.8, 1.16, 0.075), wood, bevel=0.025)
for x in (-1.22, 1.22):
    for y in (-0.43, 0.43):
        box((x, y, 0.36), (0.1, 0.1, 0.72), dark)
box((0, 0, 0.771), (2.76, 0.28, 0.006), "edd7af")
if args.closer:
    dress(primitive, paint, box, oval, limb)
else:
    for x in [-0.62, 0.62]:
        limb((x, 0, 0.793), (x, 0, 0.936), 0.029, "fff0c9")
        oval((x, 0, 0.993), (0.015, 0.015, 0.038), "ff911a")
book = []
for x in (() if args.closer else (-0.34, -0.52)):
    book.append(box((x, 0.39, 0.784), (0.17, 0.24, 0.026), "fff1cb"))
labels = []


def label(text, x, y, background, sz=0.11):
    labels.append(box((x, y, 3.15), (0.73, 0.218, 0.014), background))
    bpy.ops.object.text_add(location=(x, y, 3.17))
    obj = bpy.context.object
    obj.data.body = text
    obj.data.align_x = obj.data.align_y = "CENTER"
    obj.data.size = sz * 1.22
    paint(obj, "ffffff" if background != "edd598" else "281907")
    labels.append(obj)


for name, x, y, deg, color, hair, h in seats:
    previous = set(scene.objects)
    angle = -deg * pi / 180

    def at(a, b, z):
        return (
            x + a * cos(angle) - b * sin(angle),
            y + a * sin(angle) + b * cos(angle),
            z,
        )

    box(at(0, 0, 0.44), (0.49, 0.47, 0.05), dark, angle)
    box(at(0, -0.22, 0.71), (0.46, 0.05, 0.56), dark, angle)
    for side in [-1, 1]:
        for d in [-0.18, 0.18]:
            box(at(0.2 * side, d, 0.22), (0.04, 0.04, 0.44), dark, angle)
    label(name, x * 1.28, y * 1.75, color)
    previous = set(scene.objects)
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(x, y, 0))
    root = bpy.context.object
    root.name = name
    root.empty_display_size = 0.08
    skin = "91543c" if name == "Eli" else "dfaa7d"
    z = 1.275 + h
    oval(at(0, 0.015, 0.79 + h / 2), (0.208, 0.135, 0.31 + h / 2), color, angle)
    oval(at(0, -0.004, 1 + h), (0.22, 0.115, 0.103), color, angle)
    limb(at(0, 0.02, z - 0.25), at(0, 0.035, z - 0.08), 0.072, skin)
    # Turn only the heads across the shared corner.
    body_angle = angle
    gaze = body_angle
    if name in ("Ana", "Aaron"):
        target = "Aaron" if name == "Ana" else "Ana"
        other = next(row for row in seats if row[0] == target)
        gaze = atan2(x - other[1], other[2] - y)
    angle = gaze
    oval(at(0, 0.055, z), (0.112, 0.12, 0.146), skin, angle)
    oval(at(0, 0.005, z + 0.063), (0.121, 0.133, 0.106), hair, angle)
    oval(at(0, 0.175, z - 0.008), (0.02, 0.027, 0.024), skin)
    for sign in [-1, 1]:
        oval(at(0.043 * sign, 0.166, z + 0.018), (0.009, 0.008, 0.009), "352735")
        if name == "Aaron":
            for dy in [-0.027, 0.027]:
                box(
                    at(0.046 * sign, 0.179, z + 0.018 + dy),
                    (0.092, 0.008, 0.009),
                    "212332",
                    angle,
                )
            for dx in [0.006, 0.086]:
                box(
                    at(dx * sign, 0.179, z + 0.018),
                    (0.008, 0.008, 0.054),
                    "212332",
                    angle,
                )
            box(
                at(0.106 * sign, 0.108, z + 0.038), (0.009, 0.15, 0.01), "212332", angle
            )
    oval(at(0, -0.036, z + 0.01), (0.114, 0.079, 0.119), hair, angle)
    angle = body_angle
    for sign in [-1, 1]:
        a = 0.17 * sign
        limb(at(a, 0, 1 + h), at(a * 1.39, 0.145, 0.818), 0.066, color)
        limb(at(a * 1.39, 0.145, 0.818), at(a, 0.39, 0.82), 0.045, color)
        oval(at(a, 0.446, 0.804), (0.044, 0.072, 0.028), skin, angle)
        limb(at(a * 0.6, 0, 0.554), at(a * 0.6, 0.365, 0.515), 0.084, "36404f")
        limb(at(a * 0.6, 0.365, 0.515), at(a * 0.6, 0.32, 0.11), 0.063, "36404f")
        oval(at(a * 0.6, 0.4, 0.064), (0.073, 0.14, 0.06), "342c27", angle)
        if name == "Pirindiel":
            oval(at(0.21 * sign, -0.315, 1), (0.151, 0.102, 0.475), "faf4d8", angle)
    angle = gaze
    if name == "Ana":
        oval(at(0, -0.107, z + 0.046), (0.078, 0.075, 0.07), hair)
        angle = body_angle
        if not args.closer and not args.no_patch:
            box(at(0, 0.15, 0.93), (0.125, 0.049, 0.17), "934b74", angle)
    if name in ("Ally", "Zoe", "Pirindiel"):
        oval(
            at(0, -0.039, z - 0.048),
            (0.131, 0.091, 0.155 if name == "Ally" else 0.225),
            hair,
            angle,
        )
    if name == "Erica":
        oval(at(0, 0.01, z + 0.148), (0.042, 0.133, 0.105), hair, angle)
    if name == "Bill":
        for dz in [0.75, 0.86, 0.97]:
            box(at(0, 0.14, dz), (0.245, 0.009, 0.016), "572d29", angle)
    if name == "Eli":
        box(at(0, 0.168, z - 0.042), (0.086, 0.022, 0.021), hair, angle)
    for part in set(scene.objects) - previous - {root}:
        if part not in labels:
            part.parent = root
            part.matrix_parent_inverse = root.matrix_world.inverted()

label("KITCHEN", 3, 0, "42352b")
label("ENTRY", -2.89, 1.55, "42352b")
label("STAIRS", -2.89, -1.15, "42352b")
label("N   /   YUD", 0, 2.49, "42352b", 0.079)
for x, y, power in [(-1.8, 1.65, 145), (1.65, 0.65, 105), (0, -1.9, 90)]:
    bpy.ops.object.light_add(type="AREA", location=(x, y, 2.85))
    lamp = bpy.context.object
    lamp.data.energy = power
    lamp.data.size = 2.2
    lamp.rotation_euler = (
        (Vector((0, 0, 0.8)) - lamp.location).to_track_quat("-Z", "Y").to_euler()
    )
# Emissive plan annotations stay legible above the open ceiling.
for ob in labels:
    old = ob.data.materials[0]
    mat = old.copy()
    tree = mat.node_tree
    em = tree.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = old.diffuse_color
    em.inputs["Strength"].default_value = 2 if old.name == "ffffff" else 0.6
    tree.links.new(em.outputs[0], tree.nodes.get("Material Output").inputs[0])
    ob.data.materials[0] = mat
    ob.visible_diffuse = ob.visible_glossy = False
for label_obj in labels:
    label_obj.visible_shadow = False
# Stage changes are keyed at each panel, independent of the camera.
scene.render.resolution_percentage = args.scale
ceiling = [
    box((0.44, 0, 3.10), (5.92, 5.8, 0.16), wall),
    box((-3.07, 1.61, 3.1), (1.1, 2.58, 0.16), wall),
]
standing = {}


def person(who, x, y, deg, offset=0, action=""):
    key = (who, x, y, deg, offset, action)
    if key in standing:
        return key
    old = set(scene.objects)
    a = deg * pi / 180
    c, hair, dh = styles[who]
    skin = "dfaa7d"

    def pos(u, v, z):
        if action == "lean":
            v += max(0, z - 0.86) * 0.44
        return (x + u * cos(a) - v * sin(a), y + u * sin(a) + v * cos(a), z + offset)

    if action in ("duck", "offer", "descend", "receive", "look", "reply"):
        lean = 28 if action == "duck" else 0
        wrists = None
        if who == "Pirindiel":
            wrists = {
                s: (
                    0.025 * s + (0.069 if lean else 0),
                    0.354 if lean else 0.255,
                    0.586 if lean else 0.695,
                )
                for s in (-1, 1)
            }
        elif action == "descend":
            wrists = {1: (0.093, 0.10, 0.696)}
        elif action == "receive":
            wrists = {s: (0.055 * s, 0.251, 0.726) for s in (-1, 1)}
        elif action == "reply":
            wrists = {s: (0.109 * s, 0.045, 0.55) for s in (-1, 1)}
        root = actor(
            who,
            x,
            y,
            deg,
            lean=lean,
            base=offset,
            wrists=wrists,
            ankles=(
                {-1: (-0.05, -0.154, 0.045 + rise / 1.62)}
                if action == "descend"
                else None
            ),
            pitch=-3 if lean else 5 if action == "descend" else 0,
        )
        if action in ("reply", "receive", "look"):
            # Sloped jacket shoulders and raised collar around the base of the neck.
            h = root["height_m"]
            oval(pos(0, 0, 0.79 * h), (0.114 * h, 0.056 * h, 0.036 * h), c, a)
            oval(
                pos(0, 0, (0.814 if who == "Erica" else 0.804) * h),
                (0.058 * h, 0.044 * h, 0.029 * h),
                c,
                a,
            )
        if who == "Pirindiel":
            # Folded feather tips above the shoulders, entirely within the jambs.
            for s in [-1, 1]:
                for i in range(6):
                    b = pos(s * (0.19 + 0.037 * i), -0.18 - 0.015 * i, 1.39 - 0.035 * i)
                    obj = oval(b, (0.073, 0.085, 0.636 - 0.041 * i), "f9efd4", a)
                    obj.rotation_euler.x = -0.13
            v = 0.78 if lean else 0.59
            lift = 0 if lean else 0.23
            shift = 0.105 if lean else 0
            for i in range(-2, 3):
                limb(
                    pos(shift, v - 0.06, lift + 1.03),
                    pos(shift * 2 + 0.059 * i, v + 0.025, lift + 1.38 - 0.035 * abs(i)),
                    0.009,
                    dark,
                )
                oval(
                    pos(shift * 2 + 0.059 * i, v + 0.025, lift + 1.38 - 0.035 * abs(i)),
                    (0.032, 0.025, 0.028),
                    "945534",
                )
        if action == "descend":
            box(pos(0.24, 0.13, 0.89), (0.28, 0.19, 0.33), "bf9558", a)
            for dx in [-0.09, 0, 0.09]:
                box(pos(0.24 + dx, 0.13, 1.06), (0.057, 0.155, 0.20), "77563c", a)
                limb(pos(0.24 + dx, 0.13, 1.04), pos(0.16, 0.16, 1.13), 0.012, dark)
        standing[key] = set(scene.objects) - old
        return key
    z = 1.64 + dh
    if action == "lean":
        z -= 0.21
    for s in [-1, 1]:
        stride = 0.36 * s if action == "charge" else 0
        knee = pos(0.1 * s, stride * 0.45, 0.5)
        limb(pos(0.1 * s, 0, 0.95), knee, 0.084, "35425c")
        limb(knee, pos(0.1 * s, stride, 0.09), 0.066, "35425c")
        oval(pos(0.1 * s, stride + 0.06, 0.08), (0.073, 0.14, 0.066), dark, a)
        if who == "Pirindiel":
            oval(pos(0.28 * s, -0.27, 1.42), (0.21, 0.12, 0.61), "fffbe9", a)
        hand = pos(0.18 * s, 0.41, z - 0.46)
        if action == "spoon" and s == -1:
            hand = pos(-0.30, 0.31, 1.61)
            limb(hand, pos(-0.35, 0.41, 1.91), 0.014, wood)
            oval(pos(-0.35, 0.42, 1.94), (0.046, 0.023, 0.069), wood)
        if action == "ladle" and s == 1:
            hand = pos(0.29, 0.3, 1.55)
            limb(hand, pos(0.37, 0.31, 1.92), 0.021, wood)
            oval(pos(0.37, 0.31, 1.94), (0.066, 0.032, 0.085), wood)
        if action == "cake":
            hand = pos(0.19 * s, 0.4, 1.43)
        if action == "pull":
            hand = (-0.88 + s * 0.11, 0.42, 1.68)
        if action == "charge" and s == 1:
            hand = pos(0.21, 0.46, 1.63)
            limb(hand, pos(0.22, 0.94, 2.32), 0.04, "ffaf35")
        elbow = pos(0.23 * s, 0.15, z - 0.49)
        if action == "pull":
            elbow = tuple((Vector(pos(0.18 * s, 0, z - 0.25)) + Vector(hand)) / 2)
        limb(pos(0.18 * s, 0, z - 0.25), elbow, 0.059, c)
        limb(elbow, hand, 0.045, c)
        oval(hand, (0.057,) * 3, skin)
    if action == "cake":
        limb(pos(0, 0.4, 1.45), pos(0, 0.4, 1.61), 0.22, "5f3727")
    limb(pos(0, 0, 0.99), pos(0, 0, z - 0.29), 0.16, c)
    oval(pos(0, 0, z - 0.28), (0.226, 0.13, 0.11), c, a)
    limb(pos(0, 0, z - 0.26), pos(0, 0, z - 0.1), 0.072, skin)
    oval(pos(0, 0.05, z), (0.113, 0.12, 0.15), skin, a)
    oval(pos(0, 0, z + 0.07), (0.12, 0.14, 0.106), hair, a)
    oval(pos(0, 0.174, z), (0.022, 0.031, 0.021), skin)
    for s in [-1, 1]:
        oval(pos(0.045 * s, 0.164, z + 0.026), (0.009,) * 3, dark)
        if who == "Aaron":
            box(pos(0.048 * s, 0.174, z + 0.022), (0.092, 0.012, 0.05), "23354a", a)
    if who == "Erica":
        oval(pos(0, 0, z + 0.14), (0.041, 0.14, 0.11), hair, a)
    if who == "Ana":
        oval(pos(0, -0.11, z + 0.05), (0.08,) * 3, hair)
    if who in ["Zoe", "Ally", "Pirindiel"]:
        oval(pos(0, -0.07, z - 0.06), (0.125, 0.08, 0.215), hair, a)
    standing[key] = set(scene.objects) - old
    return key


def stage(k):
    change = {}
    if k < 41:
        change.update(Ana=None, Pirindiel=None, Erica=(3.04, 0, 90))
        if k <= 24:
            change["Zoe"] = None
        if k == 23:
            change.update(
                Aaron=(-2.94, 0.71, -5),
                Zoe=(-3.03, 1.58, -133),
                Erica=(-1.76, 1.99, 54, 0, "ladle"),
            )
        if k == 31:
            change.update(
                Pirindiel=(-3.22, 1.505, -90, 0, "duck"), Aaron=None, Erica=None
            )
        if k == 32:
            change.update(
                Erica=(-2.24, 0.98, -107, 0, "reply"),
                Aaron=(-1.42, 1.11, 97, 0, "look"),
            )
        if k == 33:
            change.update(
                Pirindiel=(-2.91, 1.47, -130, 0, "offer"),
                Erica=(-2.05, 0.74, 49, 0, "receive"),
                Aaron=None,
            )
        if k == 34:
            change.update(
                Ana=(-3.07, -0.642, -9, 4 * rise, "descend"), Erica=None, Aaron=None
            )
    elif k <= 43:
        change["Erica"] = None
    elif k in (61, 91):
        change["Erica"] = (1.65, 0.43, 95)
    elif k == 71:
        change["Erica"] = (3.02, 0, 90)
    elif k in (72, 73, 74, 81, 103, 104):
        change["Erica"] = None
    if args.closer and k == 61:
        change["Erica"] = (1.65, 0.43, 112, 0, "spoon")
    if k == 93:
        change["Erica"] = None
    if k == 101:
        change["Erica"] = (1.72, -0.31, 125, 0, "lean")
    if k == 103:
        change.update(Ana=(-1.68, 0, -90, 0.47), Pirindiel=(-0.86, -1.27, 0))
    if k in (104, 111):
        change.update(
            Ana=(-1.58, 0.18, -67, 0, "pull"),
            Ally=(-0.35, 0.71, 116, 0, "pull"),
            Pirindiel=(-0.86, -1.27, 0),
        )
    if k == 104:
        change["Pirindiel"] = (-1.45, -1.37, -28)
    if k >= 111:
        change.update(
            Erica=(3.03, 0, 94, 0, "cake"),
            Pirindiel=(1.36, -1.42, -86, 0, "charge") if k == 111 else (2, -0.7, -58),
        )
    if k == 113:
        change["Aaron"] = (-0.86, 1.23, 180)
    return change


from dinner_close import shots as tighter

shots = {
    **shots,
    **tighter,
    31: ((-1.19, 1.36, 1.40), (-3.2, 1.53, 1.21), 38),
    32: ((-2.09, -0.28, 1.55), (-1.83, 1.11, 1.81), 33),
    33: ((-1.69, 2.42, 1.43), (-2.48, 1.12, 1.71), 26),
    34: ((-1.36, 1.37, 1.61), (-3.13, -0.73, 1.57), 25.4),
}
poses = {k: stage(k) for k in shots}
active = {
    k: {person(w, *v) for w, v in state.items() if v} for k, state in poses.items()
}
cams = {}
for k, (eye, aim, lens) in shots.items():
    pg, i = divmod(k, 10)
    name = f"p{pg:02}-{i}"
    x, y, u, v = panels[f"page-{pg:03}"][str(i)]
    cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    scene.collection.objects.link(cam)
    cam.location = eye
    cam.rotation_euler = (Vector(aim) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    cam.data.sensor_fit = "HORIZONTAL"
    cam.data.lens = lens
    if k == 111:
        cam.data.clip_start = 2.82
    cam["width"], cam["height"] = u - x, v - y
    cams[k] = cam
bpy.ops.object.camera_add(location=(0, 0, 8))
top = bpy.context.object
top.name = "00-plan"
top.data.type = "ORTHO"
top.data.ortho_scale = 7.12
top["width"], top["height"] = 1280, 1100
cams[0] = top
scene.frame_end = len(cams)


def hide(objects, value, t):
    for ob in objects:
        if t == 1 or ob.hide_render != value:
            if t > 1:
                ob.keyframe_insert(data_path="hide_render", frame=t - 1)
                ob.keyframe_insert(data_path="hide_viewport", frame=t - 1)
            ob.hide_render = ob.hide_viewport = value
            ob.keyframe_insert(data_path="hide_render", frame=t)
            ob.keyframe_insert(data_path="hide_viewport", frame=t)


for t, (k, cam) in enumerate(cams.items(), 1):
    scene.timeline_markers.new(cam.name, frame=t).camera = cam
    angel = scene.objects["Pirindiel"]
    angel.rotation_euler.z = -1.06 if k == 61 else 0
    angel.keyframe_insert(data_path="rotation_euler", frame=t)
    hide(closed, k in (23, 31), t)
    hide(opened, k not in (23, 31), t)
    hide(labels, k != 0, t)
    hide(ceiling, k == 0, t)
    for who in styles:
        hide(scene.objects[who].children, who in poses.get(k, {}), t)
    for key, objects in standing.items():
        hide(objects, key not in active.get(k, set()), t)
    for i, ob in enumerate(book):
        ob.location = (
            (-0.98 + i * 0.17, 0.42, 1.68)
            if k in (104, 111)
            else (-0.52 + i * 0.18, 0.39, 0.784)
        )
        ob.keyframe_insert(data_path="location", frame=t)


def frame(t, cam):
    scene.frame_set(t)
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y = cam["width"], cam["height"]


frame(list(cams).index(31) + 1, cams[31])
scene.render.filepath = "//review-"
bpy.ops.wm.save_as_mainfile(filepath=str(out / "dinner.blend"), compress=True)
for t, cam in enumerate(cams.values(), 1):
    if args.view and cam.name not in args.view:
        continue
    frame(t, cam)
    scene.render.filepath = str(out / (cam.name + ".png"))
    bpy.ops.render.render(write_still=True)
