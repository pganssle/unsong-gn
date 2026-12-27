"""Blender 5.3. Run from this directory, with -- followed by optional view names."""

import bpy
import bmesh
import json
import sys
import math
import random
from pathlib import Path
from mathutils import Vector
from math import sin, cos, pi

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parent / "ch006-interiors"))
from portable import portable_scene

bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
rng = random.Random(32)
data = json.loads((root / "chalk.json").read_text())
X, Y = data["hatch"]


def group(name):
    global g
    g = bpy.data.collections.new(name)
    s.collection.children.link(g)
    return g


def mat(name, col, metal=0, glow=0, wood=False):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*col, 1)
    if not m.node_tree:
        m.use_nodes = True
    t = m.node_tree
    p = t.nodes.get("Principled BSDF")

    def put(k, v):
        p.inputs[k].default_value = v

    put("Base Color", (*col, 1))
    put("Metallic", metal)
    put("Roughness", 0.24 if metal else 0.54)
    if glow:
        put("Emission Color", (*col, 1))
        put("Emission Strength", glow)
    if wood:

        def node(k):
            return t.nodes.new("ShaderNode" + k)

        uv = node("TexCoord")
        mapping = node("Mapping")
        noise = node("TexNoise")
        r = node("ValToRGB")
        mapping.inputs["Scale"].default_value = (6, 0.55, 3)
        noise.inputs["Scale"].default_value = 4
        noise.inputs["Detail"].default_value = 4
        for e, a in zip(r.color_ramp.elements, (0.32, 1.5)):
            e.color = (*(a * v for v in col), 1)
        for a, b in [
            (uv.outputs["Object"], mapping.inputs[0]),
            (mapping.outputs[0], noise.inputs[0]),
            (noise.outputs[0], r.inputs[0]),
            (r.outputs[0], p.inputs[0]),
        ]:
            t.links.new(a, b)
    return m


oak = [
    mat("Oiled oak " + str(i), (0.185 * k, 0.085 * k, 0.038 * k), wood=True)
    for i, k in enumerate([0.85, 0.95, 1, 1.1, 1.18])
]
beam = mat("Black walnut", (0.072, 0.028, 0.014), wood=True)
trim = mat("Carved oak", (0.185, 0.068, 0.024), wood=True)
panel = mat("Chestnut", (0.11, 0.042, 0.019), wood=True)
plaster = mat("Limewash", (0.83, 0.68, 0.47))
stone = mat("Hewn limestone", (0.42, 0.325, 0.23))
dark = mat("Iron", (0.022, 0.018, 0.015), 0.55)
gold = mat("Polished brass", (0.93, 0.52, 0.126), 0.84)
rope = mat("Hemp", (0.38, 0.19, 0.067))
wax = mat("Beeswax", (0.89, 0.68, 0.34))
flame = mat("Flame", (1, 0.42, 0.074), glow=11)
blue = mat("Moonlight", (0.12, 0.29, 0.63), glow=2)
chalk = mat("Chalk", (0.98, 0.91, 0.75), glow=0.38)
splint = mat("Split fibres", (0.52, 0.29, 0.11))


def obj(name, mesh, p=(0, 0, 0), m=None):
    o = bpy.data.objects.new(name, mesh)
    g.objects.link(o)
    o.location = p
    if m:
        o.data.materials.append(m)
    return o


def mesh(name, vs, fs, m, p=(0, 0, 0), bev=0):
    d = bpy.data.meshes.new(name)
    d.from_pydata(vs, [], fs)
    d.update()
    o = obj(name, d, p, m)
    if bev:
        mod = o.modifiers.new("Rounded arris", "BEVEL")
        mod.width = bev
        mod.segments = 2
    return o


def box(n, p, size, m, b=0, rot=0):
    x, y, z = [v * 0.5 for v in size]
    o = mesh(
        n,
        [
            (i * x, j * y, k * z)
            for k in [-1, 1]
            for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        ],
        [
            (3, 2, 1, 0),
            (4, 5, 6, 7),
            (0, 1, 5, 4),
            (1, 2, 6, 5),
            (2, 3, 7, 6),
            (3, 0, 4, 7),
        ],
        m,
        p,
        b,
    )
    o.rotation_euler.z = rot
    return o


def line(n, paths, r, m):
    d = bpy.data.curves.new(n, "CURVE")
    d.dimensions = "3D"
    d.bevel_depth = r
    d.bevel_resolution = 1
    d.use_fill_caps = True
    for path in paths:
        sp = d.splines.new("POLY")
        sp.points.add(len(path) - 1)
        sp.points.foreach_set("co", [v for pt in path for v in (*pt, 1)])
    return obj(n, d, m=m)


def rod(n, a, b, r, m):
    return line(n, [[a, b]], r, m)


def ring(n, x, y, z, r, w, m):
    return line(
        n,
        [[(x + r * cos(i * pi / 96), y + r * sin(i * pi / 96), z) for i in range(193)]],
        w,
        m,
    )


def ball(n, p, r, m):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=1)
    d = bpy.data.meshes.new(n)
    bm.to_mesh(d)
    bm.free()
    for f in d.polygons:
        f.use_smooth = True
    o = obj(n, d, p, m)
    o.scale = r if isinstance(r, tuple) else (r,) * 3
    return o


def light(n, p, power, size=1, color=(1, 0.64, 0.34), target=None):
    d = bpy.data.lights.new(n, "AREA" if target else "POINT")
    d.energy = power
    d.color = color
    o = obj(n, d, p)
    if target:
        d.shape = "DISK"
        d.size = size
        o.rotation_euler = (
            (Vector(target) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
        )
    else:
        d.shadow_soft_size = size
    return o


group("01 • Oak floor and cellar")
a, b = X - 0.55, X + 0.55
c, d = Y - 0.45, Y + 0.45
for left, right, count in [(-9, a, 33), (a, b, 6), (b, 9, 55)]:
    w = (right - left) / count
    for i in range(count):
        for start, end in [(-11, c), (d, 11)] if left == a else [(-11, 11)]:
            y = start
            while y < end - 0.001:
                v = min(end, y + rng.uniform(1.3 if y == start else 3.1, 5.6))
                if end - v < 0.86:
                    v = end
                box(
                    "Floorboard",
                    (left + w * (i + 0.5), (y + v) / 2, -0.055),
                    (w - 0.005, v - y - 0.005, 0.11),
                    rng.choice(oak),
                    0.002,
                )
                y = v
for x in (a - 0.06, b + 0.06):
    box("Joist", (x, Y, -0.35), (0.12, 1.14, 0.52), beam)
for y in (c - 0.06, d + 0.06):
    box("Trimmer", (X, y, -0.35), (1.1, 0.12, 0.52), beam)
for i in range(10):
    box(
        "Cellar steps",
        (X, d - 0.135 - i * 0.27, -0.32 - 0.2 * i),
        (0.99, 0.27, 0.08),
        panel,
        0.01,
    )
box("Cellar floor", (X, Y, -2.5), (6, 8, 0.15), beam)
group("02 • Chalk | north +Y")
line(
    "Lower 48 and DC",
    [[(x, y, 0.004) for x, y in path] for path in data["lines"]],
    0.013,
    chalk,
)
ring("Ritual circle", 0, 0, 0.005, 7.25, 0.019, chalk)
closed = group("03 • Closed | pages 5–9")
for i in range(5):
    box(
        "Flush hatch leaf",
        (a + 0.116 + i * 0.217, Y, -0.036),
        (0.214, 0.883, 0.072),
        beam if i % 2 else panel,
        0.003,
    )
for x in (X - 0.36, X + 0.36):
    box("Strap hinge", (x, d - 0.064, 0.004), (0.068, 0.195, 0.009), dark, 0.003)
    rod("Hinge pin", (x - 0.042, d, 0.012), (x + 0.042, d, 0.012), 0.013, dark)
    for v in (0.046, 0.123):
        ball("Rivet", (x, d - v, 0.01), 0.008, gold)
ring("Recessed iron pull", X, c + 0.118, 0.009, 0.057, 0.008, dark)
broken = group("04 • Splintered | page 10 onward")


def shard(x, y, w, length, angle, tilt):
    pts = [(-w / 2, 0), (w / 2, 0)] + [
        (w * (0.5 - j / 8), length * rng.uniform(0.45, 1)) for j in range(9)
    ]
    k = len(pts)
    o = mesh(
        "Shattered oak",
        [(u, v, h) for h in [0, 0.038] for u, v in pts],
        [tuple(reversed(range(k))), tuple(range(k, k * 2))]
        + [(j, (j + 1) % k, (j + 1) % k + k, j + k) for j in range(k)],
        rng.choice(oak),
        (x, y, 0.002),
        0.002,
    )
    o.data.materials.append(splint)
    for f in o.data.polygons[4:-1]:
        f.material_index = 1
    o.rotation_euler = (tilt, 0, angle)


for i in range(5):
    shard(
        a + 0.11 + i * 0.22, d, 0.21, rng.uniform(0.24, 0.57), 0, rng.uniform(0.1, 1.13)
    )
for i in range(26):
    ang = rng.uniform(-pi, pi)
    rad = rng.uniform(0.87, 1.55)
    shard(
        X + rad * cos(ang),
        Y + rad * sin(ang),
        rng.uniform(0.014, 0.086),
        rng.uniform(0.08, 0.44),
        ang - pi / 2,
        0,
    )
group("05 • Plaster, wainscot and joinery")


def wall(x, y, length, ang):
    def piece(n, u, v, z, w, t, h, m):
        box(
            n,
            (x + u * cos(ang) - v * sin(ang), y + u * sin(ang) + v * cos(ang), z),
            (w, t, h),
            m,
            0.008,
            ang,
        )

    piece("Plaster", 0, -0.106, 3.5, length, 0.2, 7, plaster)
    piece("Wainscot", 0, 0.02, 0.66, length, 0.052, 1.32, panel)
    for z, h, t in [
        (0.09, 0.18, 0.16),
        (0.215, 0.055, 0.11),
        (1.21, 0.11, 0.1),
        (1.315, 0.076, 0.16),
        (1.38, 0.06, 0.12),
        (5.92, 0.24, 0.29),
    ]:
        piece("Moulding", 0, t / 2, z, length, t, h, trim if t < 0.15 else beam)
    count = round(length / 0.92)
    for j in range(count):
        piece(
            "Stile",
            (j + 0.5) * length / count - length / 2,
            0.067,
            0.69,
            0.078,
            0.047,
            0.94,
            trim,
        )


wall(0, 11, 18, pi)
wall(0, -11, 18, 0)
wall(-9, 0, 22, -pi / 2)
wall(9, -5.15, 11.7, pi / 2)
wall(9, 7.15, 7.7, pi / 2)
box("Lintel plaster", (9.11, 2, 5.2), (0.2, 2.6, 3.6), plaster)
for y in (0.7, 3.3):
    box("Door jamb", (8.97, y, 1.7), (0.45, 0.235, 3.4), beam, 0.02)
    box("Door casing", (8.72, y, 1.7), (0.08, 0.12, 3.4), trim, 0.01)
box("Oak lintel", (8.95, 2, 3.43), (0.48, 3.06, 0.28), beam, 0.025)
box("Cornice", (8.9, 2, 3.63), (0.53, 3.23, 0.12), trim, 0.015)
box("Threshold", (9.45, 2, -0.05), (1.25, 2.6, 0.1), stone)
for y in (0.04, 3.96):
    box("Open door", (9.39, y, 1.64), (0.09, 1.38, 3.28), panel, 0.02)
    box("Open door raised panel", (9.33, y, 1.64), (0.05, 1.15, 2.91), trim, 0.02)
box("Exterior", (10.94, 2, 2), (0.1, 10, 8), blue)
light("Light from the doorway", (9.2, 2, 2), 650, 2, (0.48, 0.64, 1), (2, 0, 0))


def window(sx, y):
    x = 8.93 * sx
    pts = [(-1, 1.62), (1, 1.62)] + [
        (cos(i * pi / 32), 4.15 + 1.27 * sin(i * pi / 32)) for i in range(33)
    ]
    mesh(
        "Cobalt glass", [(x, y + u, z) for u, z in pts], [tuple(range(len(pts)))], blue
    )
    x -= sx * 0.05
    line("Arched casing", [[(x, y + u, z) for u, z in pts + [pts[0]]]], 0.095, beam)
    for u in [-0.5, 0, 0.5]:
        rod(
            "Mullion",
            (x, y + u, 1.62),
            (x, y + u, 4.15 + 1.26 * (1 - u * u) ** 0.5),
            0.035,
            beam,
        )
    for z in [2.41, 3.28, 4.15]:
        rod("Transom", (x, y - 1, z), (x, y + 1, z), 0.036, beam)
    box("Sill", (x, y, 1.6), (0.34, 2.36, 0.13), trim, 0.02)
    light("Window", (x - sx * 0.2, y, 3.6), 130, 1.7, (0.38, 0.58, 1), (0, y - 2, 1))


for sx in [-1, 1]:
    for y in [-8, -3.9, 2, 7.9]:
        if sx == 1 and y == 2:
            continue
        window(sx, y)
# North hearth
box("Chimney", (0, 10.64, 5), (3.65, 0.75, 6.3), stone, 0.06)
box("Firebox", (0, 10.32, 1.07), (2.8, 0.82, 2.14), dark)
for x in [-1.65, 1.65]:
    box("Fireplace jamb", (x, 10.38, 1.08), (0.55, 1.14, 2.16), stone, 0.025)
    box("Plinth", (x, 10.35, 0.17), (0.72, 1.24, 0.34), stone, 0.02)
for z, h, w in [(2.18, 0.44, 3.93), (2.49, 0.17, 4.22), (0.085, 0.17, 4.3)]:
    box("Hearth", (0, 10.26, z), (w, 1.48, h), stone, 0.024)
for x in (-1, 1):
    for k in range(0 if x == 1 else 1, 5):
        box("Grate", (x * k * 0.206, 9.85, 0.41), (0.033, 0.29, 0.42), dark, 0.01)
    for k in range(3 if x == 1 else 0):
        rod(
            "Firewood",
            (-1.07, 9.99 + k * 0.09, 0.26 + k * 0.12),
            (1.08, 9.99 + k * 0.09, 0.26 + k * 0.12),
            0.089,
            beam,
        )
    box("Hearth trim", (x * 1.49, 9.79, 1.1), (0.095, 0.08, 1.88), stone, 0.012)
    for h in (1.9, 2.04):
        box("Mantel trim", (x * 0.91, 9.74, h), (1.82, 0.09, 0.08), stone, 0.009)
group("06 • Hammer beams and ridge")
for sx in [-1, 1]:
    angle = sx * math.atan(3 / 9)
    box(
        "Ceiling", (sx * 4.5, 0, 7.78), (9.65, 22, 0.17), panel
    ).rotation_euler.y = angle
    for k in range(1, 9):
        box("Purlin", (sx * k, 0, 9.1 - k / 3), (0.15, 22, 0.2), trim, 0.012)
    for y in [-10.75, -6, -1, 5, 10.75]:
        box("Post", (sx * 8.76, y, 3.05), (0.43, 0.46, 6.1), beam, 0.024)
        box("Capital", (sx * 8.7, y, 5.6), (0.65, 0.62, 0.34), trim, 0.02)
        box(
            "Rafter", (sx * 4.5, y, 7.36), (9.51, 0.42, 0.4), beam, 0.02
        ).rotation_euler.y = angle
        for k in range(8):
            t = (k + 0.5) * pi / 16
            box(
                "Brace",
                (sx * (5.35 + 3.3 * cos(t)), y, 3.9 + 3.3 * sin(t)),
                (0.67, 0.34, 0.28),
                beam,
                0.008,
            ).rotation_euler.y = sx * (t - pi / 2)
box("Ridge", (0, 0, 8.79), (0.4, 22, 0.44), beam, 0.025)
for y in (-11, 11):
    mesh("Gable", [(-9, y, 6), (9, y, 6), (0, y, 9.3)], [(0, 1, 2)], plaster)
group("07 • Candle and moonlight")


def candle(x, y, z):
    rod("Candle", (x, y, z), (x, y, z + 0.23), 0.038, wax)
    ball("Flame", (x, y, z + 0.289), (0.026, 0.026, 0.074), flame)


for x in (-4.85, 4.85):
    for y in (-5, 5):
        for r, z in [(0.94, 5.14), (0.94, 5.28), (0.87, 5.22)]:
            ring("Candle crown", x, y, z, r, 0.04, dark)
        rod("Suspension", (x, y, 6.58), (x, y, 7.55), 0.025, dark)
        for j in range(12):
            t = j * pi / 6
            u = x + 0.94 * cos(t)
            v = y + 0.94 * sin(t)
            rod("Rim", (u, v, 5.14), (u, v, 5.32), 0.022, dark)
            if j % 3 == 0:
                rod("Chain", (u, v, 5.25), (x, y, 6.6), 0.019, dark)
            candle(u, v, 5.32)
        light("Crown wash", (x, y, 5.64), 570, 1.2)
for x, y in [(x, y) for x in (-8.36, 8.36) for y in (-6, -1, 5)] + [
    (x, 10.1) for x in (-6, -3, 3, 6)
]:
    rod("Standard", (x, y, 0), (x, y, 2), 0.04, dark)
    ball("Foot", (x, y, 0.08), (0.27, 0.27, 0.084), dark)
    candle(x, y, 2)
    for sign in (-1, 1):
        tip = (
            x + (0.22 * sign if y > 9 else 0),
            y + (0.22 * sign if y < 9 else 0),
            1.87,
        )
        rod("Arm", (x, y, 1.56), tip, 0.026, gold)
        candle(*tip)
    light("Sconce", (x, y, 2.32), 95, 0.34, (1, 0.5, 0.17))
light("Fill", (0, -3, 6.65), 1200, 7, (1, 0.85, 0.72), (0, 1, 0))
light("Softbox", (0, -9, 4.6), 820, 6, (1, 0.76, 0.53), (0, 1, 1.4))
light("Roof bounce", (0, 0, 4.7), 510, 6, (1, 0.67, 0.42), (0, 0, 9))
pend = group("08 • Pendulum | rotate at ridge")
pivot = obj("Swing pivot", None, (0, 0, 8.58))
pivot.empty_display_size = 0.3
z = -7.21
ball("Brass bob", (0, 0, z), 0.385, gold)
ring("Equator", 0, 0, z, 0.383, 0.015, trim)
for h in (0.343, 0.366):
    ring("Collar", 0, 0, z + h, (0.385**2 - h * h) ** 0.5, 0.015, gold)
rod("Socket", (0, 0, (z + 0.31)), (0, 0, z + 0.44), 0.062, gold)
ring("Bail", 0, 0, 0, 0.096, 0.024, gold).rotation_euler.x = pi / 2
bpy.data.objects["Bail"].location.z = z + 0.48
rod("Hemp core", (0, 0, -0.04), (0, 0, z + 0.53), 0.029, rope)
for j in range(3):
    strand = []
    for i in range(1501):
        t = i * pi / 5 + j * 2 * pi / 3
        strand.append((0.025 * cos(t), 0.025 * sin(t), -0.04 + (z + 0.57) * i / 1500))
    line("Hawser", [strand], 0.019, rope)
for h in (z + 0.62, -4.82, -2.53, -0.27):
    for i in range(5):
        o = ring("Binding", 0, 0, 0, 0.064, 0.028, rope)
        o.location.z = h + i * 0.042
        o.rotation_euler.y = 0.23
    line(
        "Knot",
        [
            [
                (0.087 * cos(t * 0.5), 0.08 * sin(t), h + 0.08 + 0.163 * sin(t * 0.5))
                for t in (i * pi / 32 for i in range(129))
            ]
        ],
        0.034,
        rope,
    )
for o in pend.objects:
    if o != pivot:
        o.parent = pivot


def set_swing(x, y):
    pivot.rotation_euler = (
        Vector((x, y, -((z * z - x * x - y * y) ** 0.5)))
        .to_track_quat("-Z", "Y")
        .to_euler()
    )


def state(opened, plan=False):
    for col, hidden in [(closed, opened), (broken, not opened), (pend, plan)]:
        col.hide_render = hidden
        col.hide_viewport = hidden
        # Allow a view layer override in the saved project.
    set_swing(-0.19, 0.12)


group("09 • Cameras")


def camera(name, p, target, lens, ortho=0):
    d = bpy.data.cameras.new(name)
    d.lens = lens
    if ortho:
        d.type = "ORTHO"
        d.ortho_scale = ortho
    o = obj(name, d, p)
    o.rotation_euler = (Vector(target) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    return o


wide = camera("South gallery", (0, -10.52, 4.45), (0, 0.9, 1.26), 19)
plan = camera("Floor survey", (0, 0, 4.94), (0, 0, 0), 32, 15.75)
detail = camera("Wyoming", (X - 0.25, Y - 2.4, 3.9), (X, Y, 0), 42)
east = camera("Facing exit", (-7.68, -4.89, 2.1), (4.8, 1.6, 1.5), 24)
reverse = camera("Police entry", (8.84, 2.04, 1.66), (-1, 0, 1.24), 22)
low = camera("Across the breach", (-5.25, -2.86, 1.36), (X, Y, 0.77), 26)
chase = camera("Across the map", (7.2, -5.3, 1.04), (-1.25, 1.4, 1.45), 31)
s.render.engine = "CYCLES"
s.cycles.samples = 8
s.cycles.use_denoising = True
s.cycles.max_bounces = 3
s.render.resolution_percentage = 100
s.render.image_settings.file_format = "PNG"
s.world = bpy.data.worlds.new("Night")
s.world.color = (0.08, 0.1, 0.17)
s.view_settings.view_transform = "AgX"
s.view_settings.exposure = -0.75
s.camera = wide
s.render.resolution_x = 1500
s.render.resolution_y = 900
s.render.filepath = "//views/"
s.render.use_stamp = False
s.render.use_file_extension = True
s.render.use_persistent_data = True
s.render.image_settings.color_mode = "RGB"
s.render.film_transparent = False
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == "VIEW_3D":
            sp = area.spaces.active
            sp.region_3d.view_perspective = "CAMERA"
            sp.overlay.show_overlays = False
            sp.shading.color_type = "MATERIAL"
portable_scene(s)
views = [
    ("south", wide, False),
    ("plan", plan, False),
    ("hatch", detail, False),
    ("hatch-broken", detail, True),
    ("south-broken", wide, True),
    ("exit", east, False),
    ("entrance", reverse, True),
    ("breach", low, True),
    ("tracking", chase, False),
    ("plan-broken", plan, True),
]
args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
if "preview" not in args and "views-only" not in args:
    for opened, name in [(False, "hall"), (True, "hall-broken")]:
        state(opened)
        bpy.context.view_layer.update()
        bpy.ops.wm.save_as_mainfile(
            filepath=str(root / (name + ".blend")), compress=True, copy=True
        )
for key, cam, opened in views:
    if args and key not in args:
        continue
    state(opened, cam == plan)
    if key == "tracking":
        set_swing(X, Y)
    s.camera = cam
    w, h = (1600, 1600) if cam == plan else (1500, 900)
    if "preview" in args:
        w //= 2
        h //= 2
        s.cycles.samples = 2
    s.render.resolution_x = w
    s.render.resolution_y = h
    s.render.filepath = str(
        root / ("preview" if "preview" in args else "views") / (key + ".png")
    )
    bpy.ops.render.render(write_still=True)
