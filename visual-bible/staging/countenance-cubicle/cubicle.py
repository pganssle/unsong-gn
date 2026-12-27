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


# All distances in metres. Aaron faces +Y, east is his mouse hand.
graphite = mat("Graphite", (0.042, 0.052, 0.066))
rubber = mat("Rubber", (0.012, 0.016, 0.022))
keys = mat("Keycaps", (0.09, 0.103, 0.119))
silver = mat("Satin aluminium", (0.29, 0.33, 0.335), 0.45)
felt = mat("Grey fabric", (0.315, 0.349, 0.35), cloth=True)
seat = mat("Charcoal weave", (0.061, 0.082, 0.094), cloth=True)
laminate = mat("Warm grey laminate", (0.55, 0.535, 0.483))
steel = mat("Powder-coated steel", (0.216, 0.246, 0.257), 0.18)
shell = mat("Pewter case", (0.032, 0.036, 0.04), 0.24)
lcd = mat("Unlit smoked display", (0.012, 0.009, 0.009), 0.18)
screen = mat("Blank screen", (0.62, 0.76, 0.81), glow=0.44)
paper = mat("Paper", (0.88, 0.835, 0.725))
pin = mat("Ochre", (0.62, 0.31, 0.086))
note = mat("Butter", (0.875, 0.672, 0.31))
floor = mat("Carpet tile", (0.132, 0.146, 0.149), cloth=True)
wall = mat("Office paint", (0.7, 0.714, 0.67))
tube = mat("Fluorescent", (0.98, 0.98, 0.89), glow=3.4)
glass = mat("Daylight", (0.76, 0.876, 1), glow=1.8)
station = group("01 • Aaron | one full workstation")


def component(n, p=(0, 0, 0)):
    root_obj = obj(n, None, p)
    root_obj.empty_display_type = "PLAIN_AXES"
    root_obj.empty_display_size = 0.045
    return root_obj


def attach(parent):
    for ob in list(g.objects)[list(g.objects).index(parent) + 1 :]:
        ob.parent = parent


# Side panels run parallel to the desk, with a broad open aisle to the south.
shellroot = component("Partitions")
for x, y, w, l in [
    (0, 0.875, 1.96, 0.057),
    (-0.96, -0.015, 0.056, 1.74),
    (0.96, 0.425, 0.056, 0.86),
]:
    box("Fabric", (x, y, 0.781), (w, l, 1.386), felt, 0.009)
    for z in (0.07, 1.484):
        box("Cap rail", (x, y, z), (w + 0.006, l + 0.006, 0.036), silver, 0.006)
for x in (-0.96, 0.96):
    for y in (-0.885, 0.875) if x < 0 else (-0.01, 0.875):
        box("End post", (x, y, 0.776), (0.07, 0.07, 1.458), silver, 0.006)
        box("Leveler", (x, y, 0.03), (0.06, 0.06, 0.06), rubber, 0.006)
for x in [-0.31, 0.31]:
    box("Fabric seam", (x, 0.845, 0.762), (0.009, 0.012, 1.39), silver, 0.002)
for x, z, w, h, m in [
    (0.56, 1.179, 0.171, 0.218, paper),
    (0.709, 1.192, 0.08, 0.079, note),
    (-0.635, 1.13, 0.126, 0.168, paper),
]:
    box("Blank memo", (x, 0.835, z), (w, 0.003, h), m)
    ball("Thumbtack", (x, 0.829, z + h * 0.44), 0.007, pin)
attach(shellroot)
desk = component("Desk")
box("Worktop", (0, 0.427, 0.722), (1.81, 0.786, 0.036), laminate, 0.009)
box("Apron", (0, 0.737, 0.574), (1.71, 0.045, 0.22), steel, 0.004)
for x in (-0.847, 0.847):
    for y in (0.106, 0.74):
        box("Leg", (x, y, 0.352), (0.048, 0.048, 0.704), steel, 0.006)
box("Pedestal", (0.623, 0.427, 0.36), (0.38, 0.64, 0.67), steel, 0.015)
for z, h in [(0.153, 0.238), (0.411, 0.254), (0.62, 0.139)]:
    box("Drawer", (0.623, 0.095, z), (0.371, 0.026, h), felt, 0.005)
    box("Bar pull", (0.623, 0.071, z + h * 0.21), (0.162, 0.028, 0.013), silver, 0.005)
attach(desk)
monitor = component("Monitor", (0, 0.578, 0.74))
box("Stand", (0, 0, 0.013), (0.29, 0.202, 0.026), graphite, 0.009)
box("Neck", (0, 0.038, 0.129), (0.091, 0.046, 0.226), keys, 0.008)
box("Monitor bezel", (0, 0, 0.318), (0.56, 0.048, 0.334), graphite, 0.012)
box("Glass rim", (0, -0.024, 0.319), (0.536, 0.004, 0.307), rubber, 0.002)
box("Blank LCD", (0, -0.026, 0.319), (0.524, 0.002, 0.295), screen)
ball("Indicator", (0.249, -0.026, 0.163), 0.002, note)
attach(monitor)
# Keyboard is a single assembly with individually sculpted blank keycaps.
kb = component("Keyboard", (0, 0.226, 0.74))
box("Tray", (0, 0, 0.011), (0.436, 0.154, 0.021), rubber, 0.007)
for row in range(6):
    units = [1] * 15
    if row in (1, 2, 3):
        units = [1.5] + [1] * 12 + [1.5]
    if row == 0:
        units = [1.25] * 3 + [6.25] + [1.25] * 4
    pos = -0.207
    for n in units:
        box(
            "Blank key",
            (pos + n * 0.00945, -0.052 + row * 0.0207, 0.026),
            (0.0189 * n - 0.002, 0.017, 0.011),
            keys,
            0.002,
        )
        pos += n * 0.0189
    for k in range(6):
        if k < 2 and 1 <= row <= 2:
            continue
        box(
            "Blank key",
            (
                0.089 + k * 0.019 + (0.007 if k >= 2 else 0),
                -0.052 + row * 0.0207,
                0.026,
            ),
            (0.016, 0.017, 0.011),
            keys,
            0.002,
        )
attach(kb)
mouse = component("Mouse", (0.328, 0.212, 0.74))
box("Mouse pad", (0, 0, 0.002), (0.183, 0.223, 0.004), steel, 0.002)
ball("Palm", (0, 0, 0.021), (0.034, 0.059, 0.022), graphite)
ball("Wheel", (0, 0.028, 0.041), (0.004, 0.011, 0.006), rubber)
rod("Split", (0, 0.034, 0.038), (0, 0.054, 0.029), 0.001, rubber)
attach(mouse)
timer = component("Countdown", (0.428, 0.469, 0.74))
for x in [-0.06, 0.06]:
    box("Foot", (x, 0, 0.004), (0.02, 0.058, 0.008), rubber, 0.003)


def rounded(n, position, size, material, bevel):
    ob = box(n, position, size, material, bevel)
    ob.modifiers[0].segments = 5
    return ob


rounded("Housing", (0, 0, 0.056), (0.174, 0.076, 0.102), shell, 0.012)
rounded("Inset lip", (0, -0.034, 0.056), (0.161, 0.014, 0.09), rubber, 0.006)
rounded("Smoked blank", (0, -0.04, 0.056), (0.15, 0.006, 0.078), lcd, 0.003)
for x in [-0.045, 0, 0.045]:
    rounded("Button", (x, -0.005, 0.109), (0.03, 0.014, 0.006), keys, 0.003)
attach(timer)
timer.rotation_euler.z = -0.24
hs = component("Headset", (0.597, 0.264, 0.74))
line(
    "Headband",
    [[(-0.097 * cos(a * pi / 48), 0.127 * sin(a * pi / 48), 0.035) for a in range(49)]],
    0.013,
    graphite,
)
for x in [-0.097, 0.097]:
    rod("Slider", (x, 0, 0.035), (x, -0.044, 0.035), 0.012, silver)
    ball("Headphone", (x, -0.058, 0.037), (0.024, 0.054, 0.037), graphite)
    ball("Ear pad", (x * 0.74, -0.058, 0.037), (0.014, 0.052, 0.035), rubber)
rod("Boom", (-0.11, -0.061, 0.04), (-0.065, -0.184, 0.02), 0.004, graphite)
ball("Mic", (-0.06, -0.185, 0.02), (0.016, 0.008, 0.008), rubber)
attach(hs)
hs.rotation_euler.z = -0.24
for x in [-0.085, 0.091]:
    line(
        "Monitor lead",
        [
            [
                (x, 0.604, 0.918),
                (x, 0.66, 0.765),
                (2 * x, 0.751, 0.746),
                (2 * x, 0.825, 0.743),
                (2 * x, 0.831, 0.44),
            ]
        ],
        0.004,
        rubber,
    )
for k in range(3):
    box(
        "Paper stack",
        (-0.723, 0.66, 0.746 + 0.012 * k),
        (0.195, 0.271, 0.012),
        paper,
        0.002,
        0.03 * k - 0.14,
    )
chair = component("Swivel chair", (0, -0.391, 0))
for j in range(5):
    t = j * 2 * pi / 5 + 0.34
    u, v = cos(t), sin(t)
    rod("Spoke", (0, 0, 0.142), (0.303 * u, 0.303 * v, 0.083), 0.026, graphite)
    for a in [-0.014, 0.014]:
        ball(
            "Caster",
            (0.303 * u + a * v, 0.303 * v - a * u, 0.037),
            (0.039, 0.025, 0.037),
            rubber,
        )
rod("Gas lift", (0, 0, 0.102), (0, 0, 0.4), 0.045, graphite)
rod("Chrome piston", (0, 0, 0.24), (0, 0, 0.41), 0.032, silver)
rounded("Pan", (0, 0, 0.419), (0.47, 0.441, 0.068), graphite, 0.032)
rounded("Cushion", (0, 0, 0.474), (0.49, 0.46, 0.091), seat, 0.045)
for x in (-0.294, 0.294):
    rod("Arm mount", (x * 0.63, 0, 0.413), (x, 0, 0.414), 0.02, graphite)
    rod("Arm rest support", (x, 0, 0.41), (x, 0, 0.653), 0.018, graphite)
    rounded("Arm rest", (x, 0, 0.674), (0.066, 0.242, 0.043), graphite, 0.019)
rod("Chair spine", (0, -0.148, 0.414), (0, -0.309, 1.187), 0.032, graphite)
rounded(
    "Frame", (0, -0.286, 0.801), (0.477, 0.082, 0.57), graphite, 0.039
).rotation_euler.x = 0.12
rounded(
    "Backrest", (0, -0.235, 0.802), (0.433, 0.082, 0.541), seat, 0.04
).rotation_euler.x = 0.12
rounded("Headrest", (0, -0.291, 1.183), (0.335, 0.127, 0.183), seat, 0.062)
attach(chair)
farm = group("02 • Other cubicles")
for i in range(-4, 5):
    for j in range(-3, 4):
        if i == j == 0:
            continue
        x = i * 2.02 + 1.19 * ((i + 1) // 2)
        y = j * 2.96
        instance = obj("Neighbour", None, (x, y, 0))
        instance.instance_type = "COLLECTION"
        instance.instance_collection = station
        instance.empty_display_size = 0.1
room = group("03 • Perimeter")
box("Contract carpet", (0, 0, -0.044), (28, 23, 0.086), floor)
for side in [-1, 1]:
    box("End wall", (side * 13, 0, 1.7), (0.12, 23, 3.4), wall)
    box("Spandrel", (0, side * 11, 0.47), (26, 0.1, 0.94), wall)
    box("Windows", (0, side * 11, 2.1), (26, 0.088, 2.32), glass)
    for i in range(-10, 11):
        box("Mullion", (i * 1.27, side * 10.95, 2.1), (0.066, 0.088, 2.32), silver)
    box("Transom", (0, side * 10.94, 2.72), (26, 0.09, 0.055), silver)
    for j in [-6, 0, 6]:
        box(
            "Pillar",
            ((6.84 if side == 1 else -4.63), j, 1.63),
            (0.32, 0.32, 3.26),
            wall,
            0.008,
        )
ceil = group("04 • Suspended ceiling")
box("Acoustic ceiling", (0, 0, 3.28), (26.3, 22.2, 0.08), wall)
for i in range(-11, 12):
    box("Runner", (i * 1.2, 0, 3.234), (0.018, 22, 0.013), silver)
for j in range(-18, 19):
    box("Cross tee", (0, j * 0.6, 3.234), (26, 0.016, 0.013), silver)
for i in range(-5, 6):
    for j in range(-4, 5):
        x = i * 2.4 + 0.6
        y = j * 2.4 + 0.3
        box("Troffer", (x, y, 3.216), (1.177, 0.57, 0.045), silver)
        for q in [-0.12, 0.12]:
            box("Diffuser", (x, y + q, 3.188), (1.094, 0.202, 0.018), tube, 0.008)
group("05 • Office lighting")
for x in [-9, -4.5, 0, 4.5, 9]:
    for y in [-8, -4, 0, 4, 8]:
        light("Ceiling wash", (x, y, 3.13), 105, 3.2, (1, 0.984, 0.926), (x, y, 0))
for y in [-10.62, 10.62]:
    light("North light", (0, y, 2.2), 1240, 10, (0.71, 0.84, 1), (0, 0, 1.3))
group("06 • Cameras")
cams = {
    "desk": camera("Over shoulder", (-0.36, -0.72, 1.54), (0.018, 0.42, 0.916), 29),
    "timer": camera(
        "Countdown detail", (0.139, -0.166, 1.018), (0.427, 0.467, 0.80), 73
    ),
    "aisle": camera("Officer arrival", (1.59, -1.48, 1.53), (-0.034, 0.005, 0.821), 32),
    "front": camera(
        "From above screen", (0.032, 0.517, 1.254), (0.0, -0.413, 1.128), 25
    ),
    "plan": camera("Aaron overhead", (0, -0.012, 3), (0, -0.012, 0), 35, 2.27),
    "rows": camera("Fluorescent rows", (-4.1, -7.385, 2.48), (2.92, 0.65, 1.01), 28),
    "farm": camera("Countenance", (-6.23, -9.94, 7.8), (0.01, -0.1, 0.56), 38),
    "layout": camera("Three quarter", (1.62, -2.8, 3.1), (0, 0.035, 0.715), 37),
    "opening": camera(
        "Officer position", (-0.75, -0.07, 1.39), (0.97, -0.43, 1.15), 28
    ),
    "reaction": camera("Screen POV", (0.057, 0.542, 1.137), (0.012, -0.397, 1.48), 26),
}
args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
figures = group("07 • Optional scale figures")
sys.path.insert(0, str(root.parent / "adult-blocking"))
from adults import actor, CAST

CAST["Officer"] = (1.8, "222932", "211f25", 0.106, 0.088)
CAST["Aaron"] = (1.75, "535963", "36221f", 0.1, 0.082)
for figure in [
    actor(
        "Aaron",
        0,
        -0.399,
        0,
        pose="sit",
        seat=0.509,
        yaw=-52,
        pitch=-14,
        wrists={-1: (-0.09, 0.205, 0.489), 1: (0.09, 0.205, 0.489)},
    ),
    actor("Officer", 1.13, -0.413, 90, pitch=20),
]:
    for ob in [figure, *figure.children]:
        for old in list(ob.users_collection):
            old.objects.unlink(ob)
        figures.objects.link(ob)
figures.hide_render = True
figures.hide_viewport = True
group("08 • Blocking cameras")
cams["scale"] = camera(
    "Two figures", (-0.764, 0.464, 1.463), (0.399, -0.402, 1.144), 27
)
cams["scale-wide"] = camera(
    "Officer clearance", (0.35, -1.958, 2.22), (0.25, -0.042, 0.99), 28
)
cams["scale-side"]=camera("From left",(-.82,-.86,1.48),(.396,-.291,1.222),23)
s.render.engine = "CYCLES"
s.cycles.samples = 5
s.cycles.max_bounces = 3
s.cycles.use_denoising = True
s.render.resolution_percentage = 100
s.render.resolution_x = 1400
s.render.resolution_y = 900
s.world = bpy.data.worlds.new("Office")
s.world.color = (0.18, 0.21, 0.24)
s.view_settings.view_transform = "AgX"
s.view_settings.exposure = 0.2
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_mode = "RGB"
s.render.filepath = "//views/"
s.camera = cams["desk"]
s.render.use_persistent_data = True
for screen_ui in bpy.data.screens:
    for area in screen_ui.areas:
        if area.type == "VIEW_3D":
            sp = area.spaces.active
            sp.region_3d.view_perspective = "CAMERA"
            sp.overlay.show_overlays = False
            sp.shading.color_type = "MATERIAL"
portable_scene(s)
if not args or "save" in args:
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(
        filepath=str(root / "countenance.blend"), compress=True, copy=True
    )
for name, cam in cams.items():
    if args and name not in args:
        continue
    s.camera = cam
    figures.hide_render = figures.hide_viewport = not name.startswith("scale")
    ceil.hide_render = name in ["farm", "layout", "plan"]
    farm.hide_render = name in ["plan", "layout"]
    w, h = (1200, 1200) if name == "plan" else (1400, 900)
    if "preview" in args:
        w //= 2
        h //= 2
        s.cycles.samples = 2
    s.render.resolution_x = w
    s.render.resolution_y = h
    s.render.filepath = str(
        root / ("preview" if "preview" in args else "views") / (name + ".png")
    )
    bpy.ops.render.render(write_still=True)
