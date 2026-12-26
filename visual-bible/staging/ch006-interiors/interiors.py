"""Blender camera and pose studies for the Ithaca interiors."""

import argparse
from math import atan2, cos, pi, sin
from pathlib import Path
import sys

import bpy
from mathutils import Vector

parser = argparse.ArgumentParser()
parser.add_argument("--out", type=Path, required=True)
parser.add_argument("--samples", type=int, default=5)
parser.add_argument(
    "--view", action="append", help="Render just a named view (repeatable)"
)
parser.add_argument("--room", choices=["kitchen", "common", "yard"], required=True)
parser.add_argument("--scale", type=int, default=100)
parser.add_argument("--close-kitchen", action="store_true")
parser.add_argument("--exit-shot", action="store_true")
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
out = args.out.resolve()
out.mkdir(exist_ok=True, parents=True)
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


import json

base = Path(__file__).resolve().parent
kitchen = args.room == "kitchen"
if any(out.glob("*.png")) or any(out.glob("*.blend")):
    raise ValueError("Use a fresh directory")
metal = "9aa6ad"
ivory = "fff0cf"


def shelf(x, y, height=2.25, a=0):
    def part(u, v, z, w, d, h, col):
        box(
            (x + u * cos(a) - v * sin(a), y + u * sin(a) + v * cos(a), z),
            (w, d, h),
            col,
            a,
        )

    part(0, 0, height / 2, 0.96, 0.31, height, dark)
    for i in range(round(height / 0.36)):
        for j in range(10):
            h = 0.21 + 0.024 * ((j + i) % 5)
            part(
                (j - 4.5) * 0.083,
                -0.13,
                i * 0.36 + 0.06 + h / 2,
                0.08,
                0.14,
                h,
                ["ac4843", "62796b", "ddae53", "436280", "e4d4b6"][(i * 3 + j * 2) % 5],
            )


def door(x, y):
    s = 1 if x < 0 else -1
    for j in [-1, 1]:
        box((x, y + j * 0.57, 1.1), (0.18, 0.09, 2.2), dark)
    box((x, y, 2.17), (0.18, 1.2, 0.1), dark)
    box((x, y, 2.64), (0.1, 1.15, 0.8), wall)
    box((x - s * 0.48, y, 1.1), (0.04, 2, 2.2), "68878b")


def table(x, y, w, d, h):
    box((x, y, h - 0.035), (w, d, 0.07), wood)
    for i in [-1, 1]:
        for j in [-1, 1]:
            box(
                (x + i * (w / 2 - 0.07), y + j * (d / 2 - 0.07), h / 2),
                (0.065, 0.065, h),
                dark,
            )


def room(w, d):
    box((0, 0, -0.05), (w, d, 0.10), "c69569")
    for i in [-1, 1]:
        box((0, i * (d / 2 + 0.05), 1.55), (w, 0.1, 3.1), wall)
        box((0, i * d / 2, 2.86), (w, 0.09, 0.13), dark)
    x = w / 2 if kitchen else -w / 2
    box((x + (0.05 if kitchen else -0.05), 0, 1.55), (0.1, d, 3.1), wall)
    y0 = -d / 2
    for y in ([-1.9, 2.1] if kitchen else [-1.4]):
        door(-x, y)
        box((-x, (y0 + y - 0.57) / 2, 1.55), (0.1, y - 0.57 - y0, 3.1), wall)
        y0 = y + 0.57
    box((-x, (y0 + d / 2) / 2, 1.55), (0.1, d / 2 - y0, 3.1), wall)


def kitchen_set():
    room(4.4, 6)
    table(0, 0.2, 1.3, 0.8, 0.76)
    for x, y, a in [(-0.9, 0.2, -pi / 2), (0.9, 0.2, pi / 2), (0, -0.45, 0)]:
        box((x, y, 0.44), (0.46, 0.44, 0.05), dark, a)
        box((x + 0.2 * sin(a), y - 0.2 * cos(a), 0.71), (0.46, 0.04, 0.54), dark, a)
        for i in [-0.18, 0.18]:
            for j in [-0.18, 0.18]:
                box((x + i, y + j, 0.22), (0.04, 0.04, 0.44), dark)
    box((-0.3, 2.66, 0.46), (0.82, 0.67, 0.92), metal).name = "Stove"
    box((-0.3, 2.315, 0.45), (0.69, 0.04, 0.48), "253244")
    box((-0.3, 2.27, 0.73), (0.66, 0.05, 0.04), dark)
    for x in [-0.50, -0.10]:
        for y in [2.5, 2.81]:
            limb((x, y, 0.92), (x, y, 0.925), 0.09, "303339")
    if args.close_kitchen:
        for z, r, h, c in [
            (1.005, 0.165, 0.165, "bf4b28"),
            (1.087, 0.174, 0.017, "33252c"),
            (1.098, 0.154, 0.007, "db8f46"),
        ]:
            pot = primitive("Rod", (-0.5, 2.51, z))
            pot.scale = (r, r, h)
            paint(pot, c)
    else:
        limb((-0.5, 2.51, 0.95), (-0.5, 2.51, 1.075), 0.164, "b64123")
    box((-0.3, 2.7, 1.91), (0.92, 0.59, 0.15), metal)
    box((-0.3, 2.84, 2.42), (0.44, 0.29, 0.98), metal)
    for x, y, w, d in [(1.35, 2.69, 1.7, 0.62), (1.90, 1.19, 0.60, 2.38)]:
        box((x, y, 0.43), (w, d, 0.86), wood)
        box((x, y, 0.89), (w, d, 0.06), ivory)
    for z in [1.36, 1.78]:
        box((1.06, 2.86, z), (1.12, 0.27, 0.05), dark)
        for j in range(7):
            box(
                (0.62 + 0.14 * j, 2.84, z + 0.11),
                (0.10, 0.1, 0.17),
                ["b65331", "819352", "daa33a"][j % 3],
            )
    box((1.82, 2.66, 1.14), (0.34, 0.38, 0.44), "25293a").name = "Coffee"
    oval((1.82, 2.46, 1.09), (0.135, 0.105, 0.11), metal)
    box((1.88, 1, 0.921), (0.44, 0.65, 0.015), metal).name = "Sink"
    box((1.88, 1, 0.934), (0.37, 0.57, 0.01), "425661")
    limb((2.1, 1, 0.95), (2.1, 1, 1.21), 0.022, metal)
    limb((2.1, 1, 1.21), (1.92, 1, 1.21), 0.022, metal)
    box((1.595, 0.3, 0.45), (0.05, 0.59, 0.84), metal).name = "Dishwasher"
    box((1.56, 0.3, 0.78), (0.04, 0.51, 0.04), dark)
    box((2.16, 1, 1.86), (0.08, 1.44, 1.27), dark)
    for y in [0.67, 1.33]:
        box((2.11, y, 1.86), (0.04, 0.62, 1.12), "96cbd6")
    box((-1.83, 0.4, 0.98), (0.68, 0.93, 1.96), ivory, bevel=0.05).name = "Fridge"
    box((-1.48, 0.4, 1.39), (0.035, 0.92, 0.03), dark)
    box((-1.45, 0.11, 1.01), (0.055, 0.04, 0.53), metal)
    box((1.2, -2.97, 1.1), (1.1, 0.09, 2.2), dark)
    box((1.2, -2.91, 1.1), (0.98, 0.05, 2.1), "598385")
    box((1.2, -2.87, 1.56), (0.78, 0.05, 0.88), "abd5da")
    oval((0.83, -2.84, 0.98), (0.055,) * 3, ivory)
    for s, x, y in [
        ("STOVE", -0.3, 2.67),
        ("SINK", 1.87, 1),
        ("DW", 1.87, 0.3),
        ("FRIDGE", -1.78, 0.4),
        ("COFFEE", 1.79, 2.68),
        ("COMMON", -1.76, 2.1),
        ("DINING", -1.76, -1.9),
        ("YARD", 1.2, -2.72),
    ]:
        label(s, x, y, dark, 0.09)


def actor(name, x, y, deg, target, pose="sit"):
    color, hair, h = styles[name]
    angle = deg * pi / 180

    def at(a, b, z):
        return (
            x + a * cos(angle) - b * sin(angle),
            y + a * sin(angle) + b * cos(angle),
            z,
        )

    skin = "dfaa7d"
    standing = pose in ("run", "cook", "snap", "lean", "stand", "point", "ears")
    bend = 0.20 if pose in ("lean", "close") else 0.08 if pose == "run" else 0
    hip = 0.92 if standing else 0.54
    z = hip + 0.73 + h - bend * 0.57
    shoulder = z - 0.26
    limb(at(0, 0, hip + 0.04), at(0, bend, shoulder - 0.06), 0.142, color)
    oval(at(0, bend, shoulder), (0.225, 0.13, 0.107), color, angle)
    limb(at(0, bend, shoulder), at(0, bend, z - 0.08), 0.069, skin)
    if name == "Ana":
        box(at(0, 0.13 + bend, shoulder - 0.08), (0.14, 0.04, 0.20), "954969", angle)
    body_angle = angle
    x += -bend * sin(angle)
    y += bend * cos(angle)
    gaze = atan2(x - target[0], target[1] - y)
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
    if name == "Ana":
        oval(at(0, -0.12, z + 0.04), (0.079,) * 3, hair)
    if name == "Erica":
        oval(at(0, 0, z + 0.15), (0.04, 0.14, 0.11), hair, angle)
    angle = body_angle
    x += bend * sin(angle)
    y -= bend * cos(angle)
    for s in [-1, 1]:
        step = 0.37 * s if pose == "run" else 0
        knee = at(
            0.105 * s,
            (0.48 if args.room == "common" else 0.36) if not standing else step * 0.66,
            0.515,
        )
        foot = at(
            0.105 * s,
            (0.51 if args.room == "common" else 0.32) if not standing else step,
            0.10 + (0.17 if step < 0 else 0),
        )
        limb(at(0.105 * s, 0, hip), knee, 0.084, "37465a")
        limb(knee, foot, 0.066, "37465a")
        oval(
            (foot[0] - 0.06 * sin(angle), foot[1] + 0.06 * cos(angle), foot[2] - 0.038),
            (0.073, 0.14, 0.06),
            "392e2a",
            angle,
        )
        elbow = at(s * 0.235, bend + 0.12 - step * 0.6, shoulder - 0.214)
        hand = at(s * 0.155, bend + 0.366 - step, shoulder - 0.19)
        if pose == "ears":
            elbow = at(0.244 * s, 0.18, shoulder - 0.14)
            hand = at(0.125 * s, 0.04, z)
        if pose == "lean":
            hand = at(0.16 * s, 0.52, 0.812)
        if pose in ("finger", "snap") and s == 1:
            hand = at(0.24, 0.29, shoulder + 0.055)
            limb(hand, Vector(hand) + Vector((0, 0, 0.1)), 0.014, skin)
        if pose == "point" and args.exit_shot and s == -1:
            elbow = (x + 0.28, y - 0.15, shoulder)
            hand = (x + 0.49, y - 0.34, shoulder)
            tip = (x + 0.71, y - 0.56, shoulder + 0.04)
            limb(hand, tip, 0.02, wood)
            oval(tip, (0.04, 0.065, 0.02), wood, -2.3)
        if pose == "point" and s == 1 and not args.exit_shot:
            elbow = at(0.16, 0.31, shoulder)
            hand = at(0.13, 0.56, shoulder)
            limb(hand, at(0.13, 0.84, shoulder + 0.08), 0.02, wood)
            oval(at(0.13, 0.85, shoulder + 0.08), (0.042, 0.065, 0.019), wood, angle)
        if pose == "cook" and s == 1:
            limb(hand, (-0.50, 2.51, 1.10), 0.019, wood)
        limb(at(s * 0.18, bend, shoulder), elbow, 0.061, color)
        limb(elbow, hand, 0.048, color)
        oval(hand, (0.048, 0.061, 0.045), skin, angle)
    if name == "Ana" and args.room == "common":
        book = box(
            at(0, bend + 0.38, shoulder - 0.165), (0.29, 0.065, 0.212), "883e26", angle
        )
        book.rotation_euler.x = 0.36 if pose == "shut" else 1.14
    if name == "Aaron" and args.room == "common" and pose == "sit":
        limb(at(0.15, 0.38, 0.79), at(0.15, 0.38, 0.948), 0.039, "e5822c")
        box(at(0.15, 0.38, 0.97), (0.05, 0.05, 0.044), ivory)


A = (-0.9, 0.2)
B = (0.9, 0.2)
E = (0, -0.45)
S = (-0.3, 1.96)


def kitchen_pose(n):
    if n.startswith("p14"):
        actor("Aaron", *A, -90, S if n.endswith("1") else B)
        actor("Ana", *B, 90, A, ["sit", "stand", "lean", "sit"][int(n[-1]) - 1])
        if n.endswith("1"):
            actor("Erica", *S, 70, (-1, 1.53), "cook")
        elif n.endswith("2"):
            actor("Erica", -0.19, 1.94, 180, B, "snap")
        else:
            actor(
                "Erica", *E, 39 if n.endswith("4") else 0, A if n.endswith("4") else B
            )
        if n.endswith(("3", "4")):
            box((0.24, 0.19, 0.78), (0.45, 0.36, 0.032), ivory, 0.14)
    elif n == "p16-1":
        actor("Erica", *S, -24, (0.3, 1.22), "cook")
        actor("Ana", -0.68, 1.12, -28, S, "stand")
    else:
        if args.exit_shot:
            import kitchen_exit

            actor("Ana", *kitchen_exit.ana, (-2.2, -1.9), "run")
            actor("Erica", *kitchen_exit.erica, (-1.52, -2.52), "point")
            return
        actor("Ana", -1.49, -1.83, 96, (-2.2, -1.9), "run")
        actor("Erica", 0.48, 1.30, -169, (1.2, -3), "point")


kviews = {
    "p14-1": ((0.60, -2.81, 2.63), (-0.07, 0.48, 1.13), 43),
    "p14-2": ((-0.40, -2.79, 1.05), (-0.06, 0.53, 1.17), 43),
    "p14-3": ((0, -1.89, 2.31), (0, 0.25, 1.14), 34),
    "p14-4": ((-1.12, -2.46, 1.91), (-0.10, 0.10, 1.16), 38),
    "p16-1": ((1.92, 1.21, 1.71), (-0.60, 0.92, 1.42), 24),
    "p16-2": ((1.95, 2.32, 2.19), (-0.25, -0.39, 1.15), 21),
}


# Set construction
def common_set():
    room(6.8, 5)
    box((-0.3, 2.455, 1.77), (2.64, 0.08, 2.15), dark)
    for x in [-1.18, -0.3, 0.58]:
        for z in [1.25, 2.27]:
            box((x, 2.4, z), (0.824, 0.04, 0.98), "acd5e9")
    for x in [-1.51, 0.91]:
        for j in range(4):
            limb(
                (x + j * 0.046, 2.33, 0.12),
                (x + j * 0.046, 2.33, 2.88),
                0.049,
                "b88c57",
            )
    for x in [-2.2, 1.6]:
        shelf(x, 2.32)
    shelf(3.19, 1, 0.86, -pi / 2)
    box((3.16, 0.17, 0.23), (0.46, 0.53, 0.46), "ac773c")
    for y, z in [(1.46, 1.94), (0.74, 1.65), (0.24, 1.83), (1.99, 1.45), (0.17, 0.83)]:
        box((3.32, y, z), (0.06, 0.37, 0.49), dark)
        box((3.28, y, z), (0.03, 0.31, 0.42), "a3b59e")
    table(-1.84, 1.57, 0.52, 0.52, 0.57)
    box((-0.3, 0.36, 0.013), (3.74, 1.68, 0.026), "99362c")
    box((-0.3, 0.36, 0.03), (3.58, 1.53, 0.01), "dea053")
    box((-0.3, 0.36, 0.04), (3.47, 1.43, 0.01), "a4422f")
    for j in range(7):
        box((-1.77 + j * 0.49, 0.36, 0.048), (0.24, 0.24, 0.006), "ebac61", pi / 4)
    box((-0.3, 1.8, 0.23), (2.4, 0.99, 0.38), "b17947", bevel=0.10)
    for x in [-0.83, 0.23]:
        box((x, 1.67, 0.392), (1.06, 0.76, 0.14), "daa566", bevel=0.065)
        box((x, 2.132, 0.686), (1.06, 0.31, 0.765), "cf935c", bevel=0.14)
    for x in [-1.408, 0.808]:
        box((x, 1.8, 0.48), (0.22, 0.99, 0.57), "d2985a", bevel=0.1)
    for s, x, y in [
        ("Aaron", -0.9, 1.7),
        ("Ana", 0.3, 1.7),
        ("KITCHEN", 2.91, -1.4),
        ("WINDOW", -0.3, 2.34),
        ("BOOKS", -2.2, 2.32),
        ("BOOKS", 1.6, 2.32),
    ]:
        label(s, x, y, styles[s][0] if s in styles else dark, 0.093)


def common_pose(n):
    run = n == "p13-4"
    close = n in ("p12-2", "p12-4")
    a = (1.11, 0.19) if run else (-0.9, 1.7)
    b = (0.3, 1.7)
    actor(
        "Aaron",
        *a,
        -128 if run else -119 if close else -164,
        (3.4, -1.4) if run else b,
        "run" if run else "close" if close else "sit",
    )
    actor(
        "Ana",
        *b,
        -157 if run else 119 if close else 161,
        a,
        (
            "finger"
            if n == "p12-3"
            else "shut" if n == "p13-3" else "close" if close else "sit"
        ),
    )


cviews = {
    "p12-1": ((0.05, -2.28, 1.65), (0.29, 1.64, 0.96), 27),
    "p12-2": ((-0.3, -0.76, 1.4), (-0.3, 1.68, 1.19), 48),
    "p12-3": ((-1.53, -0.61, 1.47), (-0.43, 1.66, 1.14), 40),
    "p12-4": ((-0.3, 0.19, 1.32), (-0.3, 1.65, 1.21), 31),
    "p13-1": ((0.86, -0.73, 1.66), (-0.29, 1.65, 1.07), 46),
    "p13-2": ((-1.55, 1.32, 1.42), (0.29, 1.78, 1.31), 57),
    "p13-3": ((-0.3, -1.43, 1.41), (-0.3, 1.65, 1.04), 48),
    "p13-4": ((-3.24, -2.40, 1.49), (0.55, 0.63, 1.04), 29),
}


def yard_set():
    box((0, 0, -0.06), (20, 20, 0.12), "598154")
    box((-1, 6.5, 2.02), (7.5, 3.5, 4.04), "bd8050")
    for j in (-1, 1):
        roof = box((-1 + j * 2, 6.5, 4.77), (4.52, 3.8, 0.15), "443a4a")
        roof.rotation_euler.y = j * 0.38
    for x in [-4, -2.9, -0.5, 0.54, 1.7]:
        for z in [1.33, 3.16]:
            box((x, 4.71, z), (0.79, 0.1, 1.04), "493643")
            box((x, 4.64, z), (0.66, 0.06, 0.93), "9c7942")
    box((-1.61, 4.65, 1.07), (1, 0.21, 2.14), "598385")
    box((5, 0, 0.8), (0.13, 11, 1.6), wood)
    box((0, -5.5, 0.8), (10, 0.1, 1.6), wood)
    for x in [-4, 4]:
        limb((x, 3, 0), (x, 3, 2.59), 0.19, dark)
        oval((x, 3, 2.92), (1.22, 1.32, 1.48), "32604a")
    for i in range(4):
        a = i * pi / 2
        x, y = 1.2 * cos(a), 1.2 * sin(a)
        limb((x, y, 0.043), (x, y, 0.195), 0.045, ivory)
        oval((x, y, 0.283), (0.023, 0.023, 0.051), "ff9a22").name = f"Flame {i+1}"
        bpy.ops.object.light_add(type="POINT", location=(x, y, 0.31))
        lamp = bpy.context.object
        lamp.data.energy = 6
        lamp.data.color = (1, 0.49, 0.13)
        for j in range(1, 12):
            t = j / 12
            box(
                (x * (1 - t) - y * t, y * (1 - t) + x * t, 0.008),
                (0.093, 0.045, 0.015),
                ["ffe085", "fc6262", "678cfc", "f79cf8"][j % 4],
                a - pi / 4,
            )
    label("HOUSE", 0, 2.41, dark)
    label("Aaron", -0.51, -0.36, styles["Aaron"][0])
    label("Ana", 0.51, -0.36, styles["Ana"][0])


def yard_pose(n):
    actor("Aaron", -0.35, 0, -90, (0.35, 0), "stand")
    actor("Ana", 0.35, 0, 90, (-0.35, 0), "ears" if n == "p17-3" else "stand")


yviews = {
    "p16-3": ((0, -5.19, 1.17), (0, 0.7, 1.91), 21),
    "p16-4": ((0, -1.81, 1.64), (0, 0, 1.59), 33),
    "p17-1": ((0, -1.48, 1.68), (-0.06, 0, 1.62), 31),
    "p17-2": ((0.12, -1.77, 1.64), (0, 0, 1.54), 39),
    "p17-3": ((-0.16, -2.51, 1.64), (0, 0, 1.41), 44),
}
if args.room == "yard":
    yard_set()
    views = yviews
    pose = yard_pose
    scene.world.color = (0.14, 0.19, 0.34)
elif kitchen:
    kitchen_set()
    views = kviews
    if args.close_kitchen:
        sys.path.insert(0, str(base))
        from kitchen_close import views, dress

        dress(box, oval, limb)
        if args.exit_shot:
            from kitchen_exit import views
    pose = kitchen_pose
    for s, x, y in [("Aaron", *A), ("Ana", *B), ("Erica", *E)]:
        label(s, x, y, styles[s][0])
else:
    common_set()
    views = cviews
    pose = common_pose
scene.render.resolution_percentage = args.scale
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
cameras = {}
for name, (eye, aim, lens) in views.items():
    bpy.ops.object.camera_add(location=eye)
    cam = bpy.context.object
    cam.name = name
    cam.rotation_euler = (Vector(aim) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    cameras[name] = cam
    cam.data.sensor_fit = "HORIZONTAL"
    page, panel = name[1:].split("-")
    x, y, u, v = json.loads((base / f"plans/p{page}.json").read_text())["panels"][panel]
    cam["width"], cam["height"] = u - x, v - y
bpy.ops.object.camera_add(location=(0, 0, 8))
top = bpy.context.object
top.name = "00-plan"
top.data.type = "ORTHO"
top.data.ortho_scale = 6.44 if kitchen else 7.22
top["width"], top["height"] = (1240, 1640) if kitchen else (1640, 1240)
cameras[top.name] = top
scene.frame_end = len(cameras)


def visible_only(objects, frames):
    for obj in objects:
        for frame in range(1, scene.frame_end + 1):
            obj.hide_render = obj.hide_viewport = frame not in frames
            obj.keyframe_insert(data_path="hide_render", frame=frame)
            obj.keyframe_insert(data_path="hide_viewport", frame=frame)


visible_only(labels, [scene.frame_end])
if args.room != "yard":
    ceiling = box((0, 0, 3.15), (7, 6.2, 0.08), ivory)
    visible_only([ceiling], range(1, scene.frame_end))
for t, (name, cam) in enumerate(cameras.items(), 1):
    marker = scene.timeline_markers.new(name, frame=t)
    marker.camera = cam
    if cam == top:
        continue
    old = set(scene.objects)
    pose(name)
    visible_only(
        set(scene.objects) - old,
        (
            [t, scene.frame_end]
            if t == (2 if args.exit_shot else 4 if kitchen else 1)
            else [t]
        ),
    )


def select(t, cam):
    scene.frame_set(t)
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y = cam["width"], cam["height"]


for t, (name, cam) in enumerate(cameras.items(), 1):
    if args.view and name not in args.view:
        continue
    select(t, cam)
    scene.render.filepath = str(out / (name + ".png"))
    bpy.ops.render.render(write_still=True)
select(1, next(iter(cameras.values())))
scene.render.filepath = "//review-"
bpy.ops.wm.save_as_mainfile(filepath=str(out / (args.room + ".blend")), compress=True)
