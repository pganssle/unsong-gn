"""Blender 5.3. Run from this directory, with -- followed by optional view names."""

import bpy
import bmesh
import sys
from pathlib import Path
from mathutils import Vector
from math import sin, cos, pi

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parent / "ch006-interiors"))
from portable import portable_scene

bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene


def group(name):
    global g
    g = bpy.data.collections.new(name)
    s.collection.children.link(g)
    return g


def mat(name, col, metal=0, glow=0, cloth=False):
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
    if cloth:
        tex = t.nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = 340
        tex.inputs["Detail"].default_value = 2
        ramp = t.nodes.new("ShaderNodeValToRGB")
        for e, k in zip(ramp.color_ramp.elements, (0.72, 1.28)):
            e.color = (*(k * c for c in col), 1)
        t.links.new(tex.outputs[0], ramp.inputs[0])
        t.links.new(ramp.outputs[0], p.inputs[0])
        put("Roughness", 0.94)
    return m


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


def camera(name, p, target, lens, ortho=0):
    d = bpy.data.cameras.new(name)
    d.lens = lens
    if ortho:
        d.type = "ORTHO"
        d.ortho_scale = ortho
    o = obj(name, d, p)
    o.rotation_euler = (Vector(target) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    return o


# Principal dimensions in metres. The headboard wall is north.
s.unit_settings.system = "METRIC"
oak = mat("Honey oak", (0.345, 0.165, 0.075))
dark = mat("Walnut", (0.139, 0.061, 0.032))
maple = mat("Oak veneer", (0.46, 0.246, 0.127))
cream = mat("Eggshell plaster", (0.76, 0.63, 0.46))
trim = mat("Ivory", (0.88, 0.78, 0.61))
linen = mat("Cotton", (0.93, 0.88, 0.79), cloth=True)
rug = mat("Carpet", (0.115, 0.168, 0.133), cloth=True)
tan = mat("Drapery", (0.56, 0.352, 0.21), cloth=True)
gold = mat("Antique brass", (0.48, 0.285, 0.118), 0.65)
blue = mat("Evening glass", (0.065, 0.13, 0.245), 0.15, 0.54)
black = mat("Graphite", (0.027, 0.022, 0.019))
teal = mat("Sage", (0.152, 0.247, 0.227))
silver = mat("Brushed aluminium", (0.49, 0.54, 0.57), 0.42)
shade = mat("Shade", (0.99, 0.72, 0.32), 0, 1.7)
quilt = mat("Printed coverlet", (0.6, 0.48, 0.31))
# Object-space checks wrap around all sides of both blankets.
t = quilt.node_tree
coords = t.nodes.new("ShaderNodeTexCoord")
scale = t.nodes.new("ShaderNodeVectorMath")
scale.operation = "SCALE"
scale.inputs["Scale"].default_value = 6
t.links.new(coords.outputs["Object"], scale.inputs[0])
sep = t.nodes.new("ShaderNodeSeparateXYZ")
t.links.new(scale.outputs[0], sep.inputs[0])


def mathnode(op, a, b):
    n = t.nodes.new("ShaderNodeMath")
    n.operation = op
    for i, v in enumerate([a, b]):
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            t.links.new(v, n.inputs[i])
    return n.outputs[0]


def stripe(v):
    a = mathnode("PINGPONG", v, 0.5)
    return mathnode(
        "ADD",
        mathnode("LESS_THAN", a, 0.053),
        mathnode(
            "LESS_THAN", mathnode("ABSOLUTE", mathnode("SUBTRACT", a, 0.115), 0), 0.011
        ),
    )


x, y, z = sep.outputs
v = mathnode("ADD", stripe(x), stripe(mathnode("ADD", y, z)))
ramp = t.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].color = (0.69, 0.532, 0.342, 1)
ramp.color_ramp.elements[1].color = (0.384, 0.198, 0.119, 1)
ramp.color_ramp.elements.new(0.5).color = (0.39, 0.39, 0.27, 1)
t.links.new(mathnode("MULTIPLY", v, 0.5), ramp.inputs[0])
t.links.new(ramp.outputs[0], t.nodes.get("Principled BSDF").inputs["Base Color"])


def panel(n, x1, x2, y1, y2, z1, z2, m, b=0):
    return box(
        n,
        ((x1 + x2) / 2, (y1 + y2) / 2, (z1 + z2) / 2),
        (x2 - x1, y2 - y1, z2 - z1),
        m,
        b,
    )


group("01 | Shell")
panel("Carpet", -2.12, 4.45, -3.76, 0.05, -0.09, 0, rug)
panel("North", -2.12, 4.45, 0, 0.09, 0, 2.55, cream)
panel("Skirting", 0, 4.4, -0.022, 0, 0, 0.10, trim)
overscan = panel(
    "Cutaway floor beyond south wall", -2.12, 4.45, -5.08, -3.76, -0.09, 0, rug
)
south = panel("South", -2.12, 4.45, -3.8, -3.7, 0, 2.55, cream)
baseboard = panel("Skirting", -2.12, 4.4, -3.7, -3.68, 0, 0.10, trim)
for a, b, c, d in [
    (-3.7, -3.18, 0, 2.55),
    (-1.25, 0, 0, 2.55),
    (-3.18, -1.25, 0, 0.91),
    (-3.18, -1.25, 2.12, 2.55),
]:
    panel("East", 4.4, 4.5, a, b, c, d, cream)
panel("Skirting", 4.38, 4.4, -3.7, 0, 0, 0.10, trim)
ceiling = group("02 | Ceiling")
panel("Ceiling", -2.12, 4.48, -3.76, 0.05, 2.55, 2.65, trim)
group("03 | Window")
panel("Twilight", 4.45, 4.47, -3.18, -1.25, 0.91, 2.12, blue)
for y in [-3.18, -2.215, -1.25]:
    box("Sash", (4.4, y, 1.515), (0.095, 0.055, 1.27), trim, 0.004)
for z in [0.91, 2.12]:
    box("Trim", (4.38, -2.215, z), (0.126, 2.04, 0.065), trim, 0.006)
rod("Track", (4.28, -3.51, 2.24), (4.28, -0.92, 2.24), 0.012, gold)
for y0 in [-3.49, -1.35]:
    points = [(4.282 + 0.041 * sin(i * pi / 6), y0 + i * 0.0065) for i in range(61)]
    vs = [(x, y, z) for z in [0.84, 2.24] for x, y in points]
    mesh("Pleated linen", vs, [(i, i + 1, i + 62, i + 61) for i in range(60)], tan)
    for z in [0.86, 2.21]:
        line("Hem", [[(x - 0.002, y, z) for x, y in points]], 0.004, tan)
    for i in range(6):
        rod(
            "Hanger",
            (4.28, y0 + 0.078 * i, 2.18),
            (4.28, y0 + 0.078 * i, 2.265),
            0.009,
            gold,
        )
for x, name in [(1.04, "04 | Ana"), (2.65, "05 | Window")]:
    group(name)
    box("Headboard", (x, -0.055, 0.69), (1.08, 0.072, 1.012), oak, 0.024)
    box("Raised panel", (x, -0.093, 0.89), (0.978, 0.025, 0.494), maple, 0.017)
    for dx in [-0.395, 0.395]:
        for y in [-1.90, -0.235]:
            box("Foot", (x + dx, y, 0.122), (0.079, 0.079, 0.244), dark, 0.01)
    box("Base", (x, -1.09, 0.273), (1.0, 1.96, 0.146), oak, 0.023)
    for i in range(15):
        box("Slat", (x, -0.185 - i * 0.129, 0.205), (0.988, 0.099, 0.025), maple, 0.004)
    box("Mattress", (x, -1.09, 0.476), (1.02, 1.98, 0.282), linen, 0.071)
    box("Bedspread", (x, -1.325, 0.466), (1.055, 1.558, 0.337), quilt, 0.057)
    box("Fold", (x, -0.602, 0.629), (1.051, 0.149, 0.041), linen, 0.019)
    for dx in [0]:
        ob = box("Pillow", (x + dx, -0.325, 0.7), (0.774, 0.392, 0.172), linen, 0.078)
        ob.rotation_euler.x = 0.225
        ob.modifiers[0].segments = 6
group("06 | Shared nightstand")
nx = 1.845
box("Cabinet", (nx, -0.253, 0.336), (0.45, 0.447, 0.552), oak, 0.018)
box("Top", (nx, -0.26, 0.627), (0.485, 0.485, 0.046), maple, 0.009)
for z in [0.238, 0.471]:
    box("Drawer", (nx, -0.49, z), (0.403, 0.032, 0.204), maple, 0.007)
    ball("Pull", (nx, -0.519, z), (0.028, 0.019, 0.016), gold)
# A cheap four-colour landscape print mounted under a narrow frame.
art = group("06b | Budget landscape")
box("Frame", (nx, -0.028, 1.71), (1.024, 0.047, 0.562), dark, 0.012)
box("Mat", (nx, -0.053, 1.71), (0.968, 0.008, 0.51), trim)
box(
    "Sky",
    (nx, -0.059, 1.71),
    (0.87, 0.004, 0.423),
    mat("Apricot sky", (0.84, 0.45, 0.23)),
)
ball("Sun", (nx + 0.224, -0.064, 1.786), (0.064, 0.002, 0.064), shade)
for i, (m, heights) in enumerate(
    [
        (tan, [0.07, 0.09, 0.17, 0.13, 0.03, 0.09, 0.02, 0.05]),
        (teal, [0.02, -0.03, 0.03, -0.02, 0.01, -0.045, 0.03, 0.08]),
        (blue, [-0.085] * 8),
    ]
):
    y = -0.07 - 0.004 * i
    vs = [(nx - 0.435 + j * 0.87 / 7, y, 1.71 + h) for j, h in enumerate(heights)]
    mesh(
        "Hills",
        vs + [(nx + 0.435, y, 1.5), (nx - 0.435, y, 1.5)],
        [tuple(reversed(range(10)))],
        m,
    )
group("07 | Writing desk")
box("Desktop", (4.08, -2.38, 0.736), (0.606, 1.26, 0.048), maple, 0.012)
for x in [3.842, 4.319]:
    box("Apron", (x, -2.38, 0.678), (0.045, 1.15, 0.082), oak, 0.005)
    for y in [-2.944, -1.816]:
        box("Desk leg", (x, y, 0.356), (0.064, 0.064, 0.712), oak, 0.007)
box("Pencil drawer", (3.814, -2.38, 0.674), (0.022, 0.89, 0.075), maple, 0.005)
ball("Knob", (3.789, -2.38, 0.674), (0.016, 0.025, 0.012), gold)
group("08 | Chair")
for x in [3.545, 3.904]:
    for y in [-2.661, -2.299]:
        box("Chair leg", (x, y, 0.221), (0.04, 0.04, 0.442), oak, 0.006)
        if x < 3.6:
            box("Stile", (x, y, 0.679), (0.043, 0.043, 0.484), oak, 0.005)
box("Seat", (3.727, -2.48, 0.446), (0.425, 0.435, 0.059), maple, 0.015)
box("Seat pad", (3.738, -2.48, 0.484), (0.376, 0.411, 0.04), tan, 0.016)
box("Chair rail", (3.545, -2.48, 0.889), (0.048, 0.424, 0.086), maple, 0.007)
for j in range(-2, 3):
    box("Slat", (3.545, -2.48 + j * 0.057, 0.66), (0.023, 0.032, 0.384), oak, 0.005)
group("09 | Reading lamp")
x, y = 4.102, -1.959
ball("Base", (x, y, 0.779), (0.098, 0.098, 0.019), gold)
rod("Stem", (x, y, 0.78), (x, y, 1.164), 0.014, gold)
ball("Spindle", (x, y, 0.918), (0.044, 0.044, 0.116), oak)
vs = []
for z, r in [(1.048, 0.161), (1.268, 0.089)]:
    ring("Binding", x, y, z, r, 0.004, gold)
    vs.extend(
        (x + r * cos(i * pi / 32), y + r * sin(i * pi / 32), z) for i in range(65)
    )
mesh("Parchment", vs, [(i, i + 1, i + 66, i + 65) for i in range(64)], shade)
light("Reading pool", (x, y, 1.037), 12, 0.067)
group("10 | Vestibule and bathroom")
panel("Bath partition", -0.11, 0, -2.26, 0, 0, 2.55, cream)
for a, b in [(-2.12, -1.29), (-0.47, 0)]:
    panel("Pocket wall", a, b, -2.37, -2.26, 0, 2.55, cream)
panel("Header", -1.29, -0.47, -2.37, -2.26, 2.1, 2.55, cream)
panel("West wall", -2.21, -2.12, -2.58, 0, 0, 2.55, trim)
panel("Latch wall", -2.21, -2.12, -3.7, -3.48, 0, 2.55, trim)
panel("Door header", -2.21, -2.12, -3.48, -2.58, 2.08, 2.55, trim)
panel("Tile floor", -2.12, -0.11, -2.26, 0, 0, 0.02, trim)
for i in range(10):
    for j in range(12):
        box(
            "Tile",
            (-0.224 - 0.2 * i, -0.009, 0.12 + j * 0.2),
            (0.197, 0.017, 0.197),
            trim,
            0.003,
        )
rod("Towel hook", (-1.55, -0.018, 1.64), (-1.55, -0.114, 1.64), 0.02, gold)
for j in range(9):
    box(
        "Towel",
        (-1.55 + 0.033 * (j - 4), -0.089 + 0.019 * sin(j * 2), 1.31),
        (0.048, 0.038, 0.636 - 0.029 * abs(j - 4)),
        tan,
        0.017,
    )
panel("Vanity", -2.1, -1.59, -2.24, -1.12, 0, 0.82, oak, 0.012)
panel("Counter", -2.115, -1.55, -2.235, -1.08, 0.82, 0.867, trim, 0.01)
ball("Basin", (-1.82, -1.64, 0.894), (0.188, 0.261, 0.075), linen)
mirror = mat("Mirror", (0.95, 0.95, 0.95), 1)
mirror.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.003
box("Mirror frame", (-2.086, -1.65, 1.55), (0.058, 1.06, 1.216), dark, 0.008)
box("Mirror", (-2.052, -1.65, 1.55), (0.016, 1.0, 1.156), mirror)
for i in range(10):
    for j in range(12):
        box(
            "Return tile",
            (-0.126, -0.118 - 0.21 * i, 0.12 + j * 0.2),
            (0.019, 0.207, 0.197),
            trim,
            0.003,
        )
box("Hand towel", (-0.16, -1.31, 1.244), (0.057, 0.249, 0.762), tan, 0.022)
rod("Bar", (-0.18, -1.1, 1.622), (-0.18, -1.51, 1.622), 0.013, gold)
group("11 | Corridor")
panel("Corridor floor", -4.05, -2.12, -9, 4, -0.04, 0, rug)
panel("Hall", -4.08, -4.01, -9, 4, 0, 2.55, cream)
for i in [-7, -4, -1, 2]:
    box("Neighbour", (-3.978, i, 1.03), (0.067, 0.91, 2.06), oak)
    light("Hall light", (-3.1, i, 2.34), 48, 0.35)


def door(name, a):
    col = group(name)

    def part(n, u, h, w, size, m):
        box(
            n,
            (-2.153 + u * sin(a) + w * cos(a), -3.47 + u * cos(a) - w * sin(a), h),
            size,
            m,
            0.005,
            -a,
        )

    part("Leaf", 0.44, 1.034, 0, (0.047, 0.88, 2.064), oak)
    for sign in [-1, 1]:
        part("Handle", 0.78, 0.965, sign * 0.059, (0.096, 0.064, 0.066), gold)
    return col


shut = door("12 | Closed", 0)
ajar = door("13 | Peeking", 0.34)


def sarah(name, x, y, z, angle=0, opened=False):
    col = group(name)

    def part(n, u, v, w, size, m, b=0.003):
        return box(
            n,
            (
                x + u * cos(angle) - v * sin(angle),
                y + u * sin(angle) + v * cos(angle),
                z + w,
            ),
            size,
            m,
            b,
            angle,
        )

    part("Laptop", 0, 0, 0.009, (0.237, 0.349, 0.018), silver, 0.006)
    if opened:
        part("Keyboard", 0, 0, 0.019, (0.12, 0.298, 0.003), black, 0.001)
        part("Raised lid", 0.112, 0, 0.134, (0.009, 0.349, 0.237), silver)
        part(
            "Light",
            0.106,
            0,
            0.134,
            (0.004, 0.324, 0.212),
            mat("White screen", (0.79, 0.88, 1), 0, 3),
        )
        light(
            "Display",
            (x + 0.095, y, z + 0.145),
            5,
            0.25,
            (0.8, 0.88, 1),
            (x - 0.5, y, 1.19),
        )
    else:
        part("Seam", 0, 0, 0.018, (0.232, 0.345, 0.002), black, 0.001)
        part("Lid", 0, 0, 0.023, (0.237, 0.349, 0.008), silver)
        for u, v in [(-0.065, 0.07), (-0.081, 0.086), (0.053, -0.101), (0.026, -0.098)]:
            part(
                "Scratch", u, v, 0.0271, (0.001, 0.034, 0.0003), trim, 0
            ).rotation_euler.z += 0.73
    return col


closed = sarah("14 | Sarah at desk", 4.015, -2.487, 0.76)
opened = sarah("15 | Reading", 4.015, -2.487, 0.76, opened=True)
bed = sarah("16 | Sarah on quilt", 1.24, -1.707, 0.635, -1.16)
group("17 | Lighting")
light("Bounce", (1.41, -3.28, 2.41), 195, 2.5, (1, 0.84, 0.68), (1.82, -0.76, 0.7))
light("Sky", (4.24, -2.25, 1.69), 64, 1.28, (0.53, 0.68, 1), (1.0, -1.6, 0.8))
light("Soft fill", (0.6, -0.55, 2.31), 68, 1.3, (1, 0.88, 0.7), (2.6, -2.3, 0.3))
light("Bath", (-1.1, -1.09, 2.325), 78, 0.12, (1, 0.91, 0.84), (-0.89, -1, 0.5))
light("Entry", (-1.61, -3.145, 2.347), 42, 0.31)
sys.path.insert(0, str(root.parent / "adult-blocking"))
from adults import actor

pacing = group("18 | Pacing check")
for x in [1.01, 2.24, 3.206]:
    figure = actor("Ana", x, -2.825, -112)
    for ob in [figure, *figure.children]:
        for old in list(ob.users_collection):
            old.objects.unlink(ob)
        pacing.objects.link(ob)
underbed = group("18b | Under-bed bounce")
light("Inspection fill", (1.10, -0.688, 0.097), 0.54, 0.06, (1, 0.89, 0.74))
light("Under footboard", (1.325, -1.46, 0.094), 0.32, 0.06, (1, 0.91, 0.83))
group("19 | Cameras")
shots = {}


def shot(n, p, q, lens, w=1280, h=680, prop=None, ortho=0):
    cam = camera(n, p, q, lens, ortho)
    cam.data.clip_start = 0.012
    cam["width"] = w
    cam["height"] = h
    shots[n] = (cam, w, h, prop)


shot("plan", (1.13, -1.84, 9), (1.13, -1.84, 0), 35, 1500, 906, closed, 7.03)
shot("p07-5", (0.12, -0.72, 1.10), (3.95, -1.96, 0.83), 28, 1400, 804, closed)
shot("p08-1", (3.12, -3.59, 1.029), (3.834, -2.399, 0.87), 33, 1400, 738, closed)
shot("p08-2", (1.08, -0.41, 0.094), (1.04, -2.45, 0.124), 31, 800, 1100, closed)
shot("p08-3", (3.09, -2.672, 1.62), (4.24, -1.34, 1.453), 46, 830, 1140, closed)
shot("p08-4", (-2.86, -2.614, 1.51), (-2.063, -2.611, 1.48), 48, 830, 1140, closed)
shot("p08-5", (4.365, -2.5, 1.075), (3.646, -2.235, 1.111), 24, 1400, 760, opened)
shot("p09-1", (4.337, -2.89, 1.193), (3.624, -2.432, 1.208), 29, 1220, 822, opened)
shot("p09-5", (1.486, -4.34, 1.166), (2.62, -1.22, 1.041), 25, 1400, 526, opened)
shot("p10-1-3", (-1.328, -1.66, 1.482), (-2.05, -1.66, 1.482), 32, 940, 940)
shot("p10-4", (1.20, -3.58, 1.439), (2.842, -2.28, 1.36), 51, 920, 920)
shot("p10-5", (0.531, -3.64, 1.47), (2.372, -2.21, 1.225), 43, 1400, 744)
shot("p11-1", (0.32, -5.84, 1.21), (2.279, -1.594, 0.755), 29, 1536, 818, bed)
shot("scale", (0.32, -5.84, 1.21), (2.279, -1.594, 0.755), 29, 1536, 818, bed)
shot("p11-2", (2.08, -3.518, 0.82), (1.188, -2.087, 0.635), 39, 966, 890)
shot("p11-3", (1.276, -2.319, 1.301), (1.24, -1.707, 0.65), 61, 966, 890, bed)
shot("p11-4", (3.445, -3.53, 0.638), (2.094, -2.043, 0.586), 41, 1400, 718)
shot("desk", (2.389, -3.585, 1.656), (4.036, -2.235, 1.004), 31, 1280, 960, closed)
shot("elevation", (2.2, -3.675, 1.21), (2.2, -1, 1.21), 25, 1400, 810, bed, 4.42)
s.render.engine = "CYCLES"
s.cycles.samples = 8
s.cycles.max_bounces = 4
s.cycles.use_denoising = True
s.render.resolution_percentage = 100
s.world = bpy.data.worlds.new("Night")
s.world.color = (0.085, 0.107, 0.162)
s.view_settings.view_transform = "AgX"
s.view_settings.exposure = -0.59
s.render.image_settings.color_mode = "RGB"
s.render.filepath = "//views/"
s.render.use_persistent_data = True


def setup(n):
    cam, w, h, prop = shots[n]
    s.camera = cam
    underbed.hide_render = underbed.hide_viewport = n != "p08-2"
    overscan.hide_viewport = overscan.hide_render = n not in ["scale", "p11-1", "p09-5"]
    for ob in [south, baseboard]:
        ob.hide_viewport = n in ["p11-1", "p09-5", "scale"]
        ob.hide_render = n in ["p11-1", "scale"]
        ob.visible_camera = n not in ["p11-1", "p09-5", "scale"]
    pacing.hide_render = pacing.hide_viewport = n != "scale"
    s.render.resolution_x = w
    s.render.resolution_y = h
    for c in [closed, opened, bed, ajar, shut, ceiling]:
        visible = (
            c == prop
            or (c == ajar if n == "p08-4" else c == shut)
            or (c == ceiling and n != "plan")
        )
        c.hide_render = c.hide_viewport = not visible


setup("p11-1")
for screen_ui in bpy.data.screens:
    for area in screen_ui.areas:
        if area.type == "VIEW_3D":
            sp = area.spaces.active
            sp.region_3d.view_perspective = "CAMERA"
            sp.overlay.show_overlays = False
            sp.shading.color_type = "MATERIAL"
portable_scene(s)
args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
if not args or "save" in args:
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(
        filepath=str(root / "pleasanton.blend"), compress=True, copy=True
    )
for n in shots:
    if args and "all" not in args and n not in args:
        continue
    setup(n)
    if "preview" in args:
        s.render.resolution_percentage = 37
        s.cycles.samples = 2
    s.render.filepath = str(
        (root / "preview" if "preview" in args else root / "views") / (n + ".png")
    )
    bpy.ops.render.render(write_still=True)
