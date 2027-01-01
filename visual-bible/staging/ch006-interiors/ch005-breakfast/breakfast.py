"""Build and render the canonical ch005 Ithaca dining room breakfast views.

Run from the workspace root or this directory with:
    blender -b --factory-startup --python-exit-code 1 -P visual-bible/staging/ch006-interiors/ch005-breakfast/breakfast.py -- --out visual-bible/staging/ch006-interiors/ch005-breakfast

Geometry matches visual-bible/staging/ch006-interiors/entry-05/dinner.blend
(room envelope, double-back stairs, closed front door, kitchen doorway, two
South windows, NW framed picture, centered Navy Blue gold-Yud banner, NE tall
bookshelf, and the 2.80 m x 1.16 m eight-seat dining table).
"""

import argparse
from math import atan2, cos, degrees, pi, sin
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Euler, Vector

HERE = Path(__file__).resolve().parent
INTERIORS = HERE.parent
STAGING = INTERIORS.parent
VISUAL_BIBLE = STAGING.parent

sys.path.insert(0, str(INTERIORS))
sys.path.insert(0, str(STAGING / "adult-blocking"))

import adults
from banner import make_yud
from portable import portable_scene

# Add Brian Young (char-012) to the adult-blocking cast without editing adults.py.
# Tall (~1.84 m), broad-shouldered, tan/brown plaid flannel shirt, short brown hair.
adults.CAST["Brian"] = (1.84, "8e6942", "5c3f28", 0.108, 0.088)

LABEL_COLORS = {
    "Aaron": "42577b",
    "Ana": "edd598",
    "Brian": "8e6942",
    "Erica": "242131",
}

parser = argparse.ArgumentParser()
parser.add_argument("--out", type=Path, default=HERE)
parser.add_argument("--scale", type=int, default=60)
parser.add_argument("--samples", type=int, default=32)
parser.add_argument(
    "--view", action="append", help="Render only named views (repeatable)"
)
parser.add_argument(
    "--no-save", action="store_true", help="Skip saving breakfast.blend"
)
argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
args = parser.parse_args(argv)
out = args.out.resolve()
out.mkdir(exist_ok=True, parents=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
portable_scene(scene)
scene.render.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = args.samples
scene.render.resolution_percentage = args.scale
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.world = bpy.data.worlds.new("MorningDaylight")
scene.world.color = (0.45, 0.50, 0.58)
scene.unit_settings.system = "METRIC"

# Read canonical 4-character breakfast seating chart from visual-bible/seating/.
chart = VISUAL_BIBLE / "seating" / "ch005-ithaca-breakfast.md"
seats = {}
for row in chart.read_text().splitlines():
    cells = [cell.strip() for cell in row.strip("|").split("|")]
    if len(cells) == 5 and cells[1] in LABEL_COLORS:
        seat_name, person, xy, facing, _ = cells
        x, y = map(float, xy.split(","))
        seats[person] = (seat_name, x, y, facing)
if set(seats) != set(LABEL_COLORS):
    raise ValueError(f"Expected {sorted(LABEL_COLORS)} in {chart}, got {sorted(seats)}")

# Exact 8-chair canonical dining layout from ch006-dinner.md / entry-05/dinner.blend.
ALL_CHAIRS = [
    ("West end", -1.68, 0.0, "east"),
    ("North 1", -0.86, 0.83, "south"),
    ("North 2", 0.0, 0.83, "south"),
    ("North 3", 0.86, 0.83, "south"),
    ("South 1", -0.86, -0.83, "north"),
    ("South 2", 0.0, -0.83, "north"),
    ("South 3", 0.86, -0.83, "north"),
    ("East end", 1.68, 0.0, "west"),
]
# entry.py facing angles (angle = -deg * pi / 180)
FACING_RAD = {"north": 0.0, "east": -pi / 2, "south": pi, "west": pi / 2}
# adults.py facing degrees (+Y forward, +deg CCW)
ADULT_DEG = {"north": 0.0, "east": -90.0, "south": 180.0, "west": 90.0}

WOOD, DARK, WALL, WAINSCOT, RAIL = "b87c4b", "6b412d", "ead9b5", "f3ebda", "fbf8f0"
materials = {}


def paint(obj, color, emission=0.0, roughness=0.78):
    key = (color, emission, roughness)
    if key not in materials:
        mat = bpy.data.materials.new(color if not emission else f"{color}_em{emission}")
        rgba = [pow(int(color[i : i + 2], 16) / 255, 2.2) for i in (0, 2, 4)] + [1.0]
        mat.diffuse_color = rgba
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Roughness"].default_value = roughness
        if emission:
            bsdf.inputs["Emission Color"].default_value = rgba
            bsdf.inputs["Emission Strength"].default_value = emission
        materials[key] = mat
    obj.data.materials.append(materials[key])
    return obj


def primitive(kind, position, name=None):
    mesh = bpy.data.meshes.new(name or kind)
    bm = bmesh.new()
    if kind == "Block":
        bmesh.ops.create_cube(bm, size=1)
    elif kind == "Oval":
        bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1)
    else:
        bmesh.ops.create_cone(
            bm, cap_ends=True, segments=18, radius1=1, radius2=1, depth=1
        )
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name or kind, mesh)
    scene.collection.objects.link(obj)
    obj.location = position
    return obj


def box(pos, size, color, angle=0.0, bevel=0.012, name=None, emission=0.0, roughness=0.78):
    obj = primitive("Block", pos, name=name)
    for v in obj.data.vertices:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]
    obj.rotation_euler.z = angle
    if bevel:
        mod = obj.modifiers.new("Edge", "BEVEL")
        mod.width, mod.segments = bevel, 2
    return paint(obj, color, emission=emission, roughness=roughness)


def oval(pos, radii, color, angle=0.0, name=None, roughness=0.72):
    obj = primitive("Oval", pos, name=name)
    obj.scale = radii
    obj.rotation_euler.z = angle
    for poly in obj.data.polygons:
        poly.use_smooth = True
    return paint(obj, color, roughness=roughness)


def limb(a, b, radius, color, name=None):
    diff = Vector(b) - Vector(a)
    obj = primitive("Rod", Vector(a) + diff / 2, name=name)
    obj.scale = (radius, radius, diff.length)
    obj.rotation_euler = diff.to_track_quat("Z", "Y").to_euler()
    paint(obj, color)
    oval(a, (radius,) * 3, color)
    oval(b, (radius,) * 3, color)
    return obj


def disc(pos, radius, height, color, name=None, roughness=0.45):
    obj = primitive("Rod", pos, name=name)
    obj.scale = (radius, radius, height)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    return paint(obj, color, roughness=roughness)


# =============================================================================
# 1. CANONICAL ROOM ENVELOPE (EXACT MATCH TO entry-05/dinner.blend)
# =============================================================================
box((0, 0, -0.04), (6.8, 5.8, 0.08), "b38860", name="Floor", roughness=0.72)

# North & South walls + wainscoting chair rail + baseboards + crown molding
for y in (-2.9, 2.9):
    if y < 0:
        box((-0.70, y, 2.85), (8.20, 0.10, 5.70), WALL, name="Wall - South", roughness=0.86)
    else:
        box((0, y, 1.5), (6.8, 0.1, 3.0), WALL, name="Wall - North", roughness=0.86)
    inner_y = y * 0.98
    box((0, inner_y, 0.56), (6.76, 0.018, 0.68), WAINSCOT, bevel=0, name="Wainscot", roughness=0.84)
    box(
        (0, inner_y - (0.018 if y > 0 else -0.018), 0.92),
        (6.76, 0.036, 0.055),
        RAIL,
        bevel=0.006,
        name="Chair rail",
        roughness=0.75,
    )
    box((0, inner_y, 0.11), (6.8, 0.05, 0.22), DARK)
    box((0, inner_y, 2.74), (6.8, 0.08, 0.12), DARK)

# West wall (entry doorway + closed front door with knob on south/left)
box((-3.4, 2.5, 1.5), (0.1, 0.8, 3.0), WALL, name="Wall - West NW", roughness=0.86)
box((-3.4, 1.55, 2.56), (0.1, 1.1, 0.88), WALL, name="Wall - West over entry", roughness=0.86)
box((-4.4, 1.5, 1.25), (0.05, 3.0, 2.5), "689a99", name="Porch backing")
for y in (1.02, 2.08):
    box((-3.30, y, 1.025), (0.14, 0.06, 2.05), DARK)
box((-3.3, 1.55, 2.095), (0.14, 1.13, 0.09), DARK)
# Closed front door (exact entry-05 geometry & knob position y=1.19)
box((-3.30, 1.55, 1.06), (0.1, 1.04, 2.12), DARK, name="Front door - frame")
box((-3.24, 1.55, 1.03), (0.05, 0.91, 2.05), WOOD, name="Front door - leaf")
oval((-3.19, 1.19, 0.97), (0.04,) * 3, "f7c463", name="Front door - closed knob", roughness=0.30)

# East wall + open kitchen doorway (x = +3.4)
for y in (-1.76, 1.76):
    box((3.4, y, 1.5), (0.1, 2.32, 3.0), WALL, name="Wall - East", roughness=0.86)
    box((3.34, y, 0.56), (0.02, 2.28, 0.68), WAINSCOT, bevel=0, roughness=0.84)
    box((3.325, y, 0.92), (0.036, 2.28, 0.055), RAIL, bevel=0.006, roughness=0.75)
    box((3.34, y, 0.11), (0.05, 2.30, 0.22), DARK)
    box((3.34, 0.6 * (1 if y > 0 else -1), 1.1), (0.14, 0.1, 2.2), DARK)
box((3.34, 0, 2.74), (0.08, 5.8, 0.12), DARK, name="Crown - East")
box((3.4, 0, 2.6), (0.1, 1.2, 0.8), WALL, roughness=0.86)
box((3.34, 0, 2.2), (0.14, 1.36, 0.1), DARK)
box((4.1, 0, 1.3), (0.1, 3.0, 2.6), "bfd0c6", name="Kitchen beyond wall", roughness=0.86)

# South wall: TWO bright morning daylight windows (exact entry-05 coordinates!)
for idx, x in enumerate((-1.16, 0.68), 1):
    box((x, -2.82, 1.65), (1.48, 0.07, 1.58), DARK, name=f"Window - South {idx} frame")
    box(
        (x, -2.77, 1.65),
        (1.33, 0.04, 1.43),
        "b8e0f7",
        bevel=0.0,
        emission=0.85,
        roughness=0.20,
        name=f"Window - South {idx} glass",
    )
    box((x, -2.73, 1.65), (0.045, 0.04, 1.45), DARK)
    box((x, -2.73, 1.65), (1.34, 0.04, 0.05), DARK)

# North wall fixtures (windowless!): NW framed watercolor, centered NAVY BLUE gold-Yud banner, NE tall bookshelf
box((-1.94, 2.82, 1.68), (0.73, 0.09, 0.89), DARK, name="Framed picture - frame")
box((-1.94, 2.76, 1.68), (0.64, 0.04, 0.79), "839978", name="Framed picture - canvas")

# Navy Blue cloth banner with Gold trim & Gold Hebrew Yud (exact entry-05 geometry!)
box((0, 2.78, 1.995), (1.43, 0.034, 1.42), "1d3a5c", name="Banner - cloth", roughness=0.88)
limb((-0.84, 2.78, 2.72), (0.84, 2.78, 2.72), 0.033, WOOD, name="Banner - rod")
for x in (-0.65, 0.65):
    box((x, 2.75, 2.0), (0.025, 0.02, 1.38), "e8b948", name="Banner - gold trim", roughness=0.55)
paint(make_yud(), "ffe078", roughness=0.50)

# Tall wooden bookshelf at North-East packed with colorful books (exact entry-05 geometry!)
box((2.28, 2.67, 1.08), (1.16, 0.34, 2.16), DARK, name="Bookshelf - case")
for j in range(5):
    box((2.28, 2.62, 0.08 + j * 0.41), (1.08, 0.30, 0.03), WOOD, bevel=0.004)
    for i in range(10):
        h = 0.22 + 0.025 * ((i + j) % 5)
        box(
            (1.83 + i * 0.1, 2.50, 0.09 + j * 0.41 + h / 2),
            (0.094, 0.14, h),
            ["946745", "546769", "814338", "b89042", "557755"][(i + 3 * j) % 5],
            bevel=0.004,
        )

# Exact entry-05 double-back staircase in West bay (62.1 cm clearance behind West-end chair)
before_stairs = set(scene.objects)
stair_upper_hide = []
rise = 3.18 / 18
run = 0.256
edge = 0.30
turn = edge - 8 * run
box((-4.5, -1.18, 2.85), (0.12, 3.50, 5.7), WALL, roughness=0.86)
box((-3.91, 0.55, 1.57), (1.19, 0.10, 3.14), WALL, roughness=0.86)
box((-3.36, -0.70, 0.76), (0.09, 2.10, 1.52), WALL, roughness=0.86)
box(
    (-3.395, (-2.85 + turn) / 2, 4.5 * rise),
    (2.09, turn + 2.85, 9 * rise),
    WOOD,
    name="Half landing",
)
box((-3.395, (-2.85 + turn) / 2, 9 * rise - 0.021), (2.09, turn + 2.85, 0.042), DARK)
stair_upper_hide.append(
    box((-3.90, 0.92, 3.10), (1.12, 1.24, 0.16), WOOD, name="Upper landing to hall")
)
stair_upper_hide.append(
    box((-3.90, 2.13, 3.10), (1.12, 1.18, 0.16), WOOD, name="Upstairs hallway")
)
stair_upper_hide.append(box((-3.36, 0.27, 3.64), (0.08, 0.08, 1.0), DARK))
for flight in range(2):
    cx = -2.85 - 1.05 * flight
    sign = 2 * flight - 1
    y0 = turn if flight else edge
    for i in range(8):
        y = y0 + sign * (i + 0.5) * run
        z = (i + 1 + 9 * flight) * rise
        box((cx, y, (z - 0.036) / 2), (1.0, run, z - 0.036), WOOD)
        box((cx, y, z - 0.018), (1.012, run + 0.018, 0.036), DARK)
    for side in (-1, 1):
        rx = cx + 0.466 * side
        ya = y0 + sign * 0.035
        yb = y0 + sign * 8 * run
        za = (1 + 9 * flight) * rise + 0.92
        zb = (9 + 9 * flight) * rise + 0.92
        limb((rx, ya, za), (rx, yb, zb), 0.036, DARK)
        for j in range(17):
            t = j / 16
            y = ya * (1 - t) + yb * t
            hi = za * (1 - t) + zb * t
            lo = (j // 2 + 1 + 9 * flight) * rise - 0.03
            w = 0.078 if j in (0, 16) else 0.032
            box((rx, y, (lo + hi) / 2), (w, w, hi - lo), WOOD)
            if j in (0, 16):
                oval((rx, y, hi + 0.04), (0.058,) * 3, DARK)
for i in range(10):
    box((-2.384, turn - i * 0.115, 2.04), (0.04, 0.04, 0.91), WOOD)
limb((-2.384, turn, 2.51), (-2.384, -2.81, 2.51), 0.036, DARK)
stair_upper_hide.append(box((-2.30, -1.25, 4.31), (0.10, 3.2, 2.56), WALL, roughness=0.86))
stair_upper_hide.append(box((-3.38, -1.25, 5.66), (2.22, 3.2, 0.14), WALL, roughness=0.86))
for part in set(scene.objects) - before_stairs:
    part["stairwell"] = True
    part.location.x -= 0.22
box((-3.35, 0.74, 1.5), (0.10, 0.53, 3.0), WALL, roughness=0.86)
box((-3.50, 0.54, 1.5), (0.27, 0.10, 3.0), WALL, roughness=0.86)
stair_upper_hide.append(box((-2.52, -1.255, 3.05), (0.14, 3.19, 0.24), DARK, name="Stair fascia"))
stair_upper_hide.append(box((-3.06, 0.328, 3.05), (1.19, 0.14, 0.24), DARK, name="Stair header"))
stair_upper_hide.append(box((-3.06, 0.375, 4.32), (1.11, 0.1, 2.5), WALL, roughness=0.86))

ceiling = [
    box((0.44, 0, 3.10), (5.92, 5.8, 0.16), WALL, name="Ceiling - main", roughness=0.88),
    box((-3.07, 1.61, 3.10), (1.1, 2.58, 0.16), WALL, name="Ceiling - entry", roughness=0.88),
] + stair_upper_hide

# =============================================================================
# 2. LONG 8-SEAT DINING TABLE & 8 WOODEN DINING CHAIRS
# =============================================================================
# Exact entry-05 tabletop (2.80 m x 1.16 m, top at z = 0.7675 m)
box((0, 0, 0.73), (2.80, 1.16, 0.075), WOOD, bevel=0.025, name="Table - top", roughness=0.68)
for x in (-1.22, 1.22):
    for y in (-0.43, 0.43):
        box((x, y, 0.36), (0.10, 0.10, 0.72), DARK, name="Table - leg")


def make_chair(label_name, x, y, facing):
    """Build a wooden dining chair with slatted backrest (exact entry-05 envelope)."""
    root = bpy.data.objects.new(f"Chair - {label_name}", None)
    scene.collection.objects.link(root)
    root.location = (x, y, 0.0)
    root.rotation_euler.z = FACING_RAD[facing]
    root.empty_display_size = 0.08

    def part(pos, size, color=DARK, bevel=0.008):
        o = box(pos, size, color, bevel=bevel, roughness=0.72)
        o.parent = root
        return o

    # Wooden seat (top at z = 0.465 m, 0.49 x 0.47 m)
    part((0, 0, 0.44), (0.49, 0.47, 0.05), WOOD, bevel=0.01)
    # Four legs
    for sx in (-1, 1):
        for sy in (-0.18, 0.18):
            part((0.20 * sx, sy, 0.22), (0.04, 0.04, 0.44), DARK)
    # Slatted backrest at local y = -0.22, z from 0.44 to 0.99
    for sx in (-1, 1):
        part((0.21 * sx, -0.22, 0.715), (0.042, 0.045, 0.55), DARK)
    part((0, -0.22, 0.96), (0.46, 0.048, 0.065), DARK)
    part((0, -0.22, 0.53), (0.40, 0.036, 0.04), DARK)
    for sx in (-0.11, 0.0, 0.11):
        part((sx, -0.22, 0.745), (0.034, 0.028, 0.40), WOOD, bevel=0.005)
    return root


chairs = {name: make_chair(name, x, y, f) for name, x, y, f in ALL_CHAIRS}

# =============================================================================
# 3. BALANCED MORNING DAYLIGHT (FROM SOUTH WINDOWS + WARM ROOM FILL)
# =============================================================================
for x, energy in ((-1.16, 115), (0.68, 125)):
    bpy.ops.object.light_add(type="AREA", location=(x, -2.42, 1.85))
    sun = bpy.context.object
    sun.name = f"Morning Window Light {x:+.2f}"
    sun.data.energy = energy
    sun.data.size = 1.45
    sun.data.color = (1.0, 0.94, 0.82)
    sun.rotation_euler = (
        (Vector((x * 0.35, 0.9, 0.75)) - sun.location)
        .to_track_quat("-Z", "Y")
        .to_euler()
    )

for x, y, power in ((-1.7, 1.45, 72), (1.65, 0.85, 68), (0.0, -0.35, 42)):
    bpy.ops.object.light_add(type="AREA", location=(x, y, 2.76))
    lamp = bpy.context.object
    lamp.data.energy = power
    lamp.data.size = 2.4
    lamp.data.color = (1.0, 0.96, 0.90)
    lamp.rotation_euler = (
        (Vector((0, 0.15, 0.8)) - lamp.location).to_track_quat("-Z", "Y").to_euler()
    )

bpy.ops.object.light_add(type="POINT", location=(-3.57, -2.26, 3.64))
bpy.context.object.data.energy = 50
bpy.context.object.data.shadow_soft_size = 0.55

# =============================================================================
# 4. OVERHEAD FLOOR-PLAN LABELS (VISIBLE ONLY ON 00-plan)
# =============================================================================
labels = []


def add_label(text, x, y, background, sz=0.095, width=None):
    w = width or max(0.74, len(text) * sz * 0.82)
    labels.append(box((x, y, 3.25), (w, 0.22, 0.014), background, bevel=0.004))
    bpy.ops.object.text_add(location=(x, y, 3.275))
    obj = bpy.context.object
    obj.data.body = text
    obj.data.align_x = obj.data.align_y = "CENTER"
    obj.data.size = sz * 1.18
    paint(obj, "ffffff" if background != "edd598" else "281907")
    labels.append(obj)


add_label("Aaron (W)", -1.80, -0.68, LABEL_COLORS["Aaron"], 0.092, 0.98)
add_label("Ana (N1)", -0.95, 1.48, LABEL_COLORS["Ana"], 0.092, 0.82)
add_label("Brian (N2)", 0.00, 1.48, LABEL_COLORS["Brian"], 0.092, 0.88)
add_label("N3 (Erica p15)", 1.04, 1.48, "5c5045", 0.072, 0.96)
add_label("Erica (E)", 1.92, -0.68, LABEL_COLORS["Erica"], 0.092, 0.94)
add_label("N / BLUE YUD BANNER", 0.0, 2.48, "1d3a5c", 0.082, 1.72)
add_label("BOOKS", 2.28, 2.34, "5c3d28", 0.085, 0.78)
add_label("PICTURE", -1.94, 2.48, "4f6349", 0.080, 0.86)
add_label("KITCHEN", 2.94, 0.0, "42352b", 0.085, 0.84)
add_label("ENTRY", -2.86, 1.55, "42352b", 0.085, 0.74)
add_label("STAIRS", -3.35, -1.35, "42352b", 0.090, 0.84)
add_label("SOUTH WINDOW", -1.16, -2.48, "3c6c8c", 0.080, 1.32)
add_label("SOUTH WINDOW", 0.68, -2.48, "3c6c8c", 0.080, 1.32)

for ob in labels:
    old = ob.data.materials[0]
    mat = old.copy()
    tree = mat.node_tree
    em = tree.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = old.diffuse_color
    em.inputs["Strength"].default_value = 1.6 if old.name.startswith("ffffff") else 0.72
    tree.links.new(em.outputs[0], tree.nodes.get("Material Output").inputs[0])
    ob.data.materials[0] = mat
    ob.visible_shadow = False


# =============================================================================
# 5. PROPS & CHARACTER HELPERS
# =============================================================================
def look_yaw(from_xy, to_xy, body_deg):
    """Compute local head yaw (degrees, clamped) to look from from_xy to to_xy."""
    dx = to_xy[0] - from_xy[0]
    dy = to_xy[1] - from_xy[1]
    world_deg = degrees(atan2(-dx, dy))  # +Y = 0, +X = -90, -Y = 180, -X = +90
    diff = (world_deg - body_deg + 180) % 360 - 180
    return max(-68.0, min(68.0, diff))


def make_mug(x, y, z=0.768, color="f2ece0"):
    return [
        disc((x, y, z + 0.052), 0.043, 0.104, color, name="Mug", roughness=0.35),
        disc((x, y, z + 0.102), 0.036, 0.008, "5a341c", name="Coffee", roughness=0.25),
    ]


def make_plate(x, y, z=0.768, toast=True):
    objs = [disc((x, y, z + 0.009), 0.135, 0.016, "f5f0e2", name="Plate", roughness=0.35)]
    if toast:
        objs.append(box((x - 0.02, y, z + 0.024), (0.10, 0.095, 0.014), "c9924b", 0.15, bevel=0.003))
    return objs


def make_newspaper(x, y, z, angle_z=0.0, tilt_x=0.35):
    """Single folded newspaper held by Brian (open V-fold)."""
    objs = []
    for side in (-1, 1):
        sheet = box(
            (
                x + side * 0.125 * cos(angle_z),
                y + side * 0.125 * sin(angle_z),
                z,
            ),
            (0.25, 0.012, 0.34),
            "efe8d5",
            angle=angle_z - side * 0.24,
            bevel=0.002,
            name="Newspaper",
            roughness=0.88,
        )
        sheet.rotation_euler.x = tilt_x
        objs.append(sheet)
        for dz, w in ((0.11, 0.20), (0.04, 0.18), (-0.03, 0.18), (-0.10, 0.16)):
            stripe = box(
                (
                    x + side * 0.125 * cos(angle_z) - 0.008 * sin(angle_z),
                    y + side * 0.125 * sin(angle_z) + 0.008 * cos(angle_z),
                    z + dz * cos(tilt_x),
                ),
                (w, 0.004, 0.018),
                "555048",
                angle=angle_z - side * 0.24,
                bevel=0.0,
                roughness=0.90,
            )
            stripe.rotation_euler.x = tilt_x
            objs.append(stripe)
    return objs


def make_magazine(x, y, z=0.774, angle=0.35):
    """The Stevensite Standard issue slid onto the table in p011-1."""
    return [
        box((x, y, z), (0.23, 0.30, 0.010), "f5efe0", angle, bevel=0.002, name="Stevensite Standard"),
        box(
            (x - 0.08 * sin(angle), y + 0.08 * cos(angle), z + 0.006),
            (0.19, 0.045, 0.003),
            "26476d",
            angle,
            bevel=0.0,
        ),
    ]


def make_balls(coords, radius=0.058):
    """Exactly three bright colored juggling balls: red, yellow, blue."""
    colors = ("cc221a", "e8b416", "1e5cc2")
    names = ("Ball - Red", "Ball - Yellow", "Ball - Blue")
    return [
        oval(p, (radius,) * 3, c, name=n, roughness=0.30)
        for p, c, n in zip(coords, colors, names)
    ]


def spawn_actor(name, x, y, deg, pose="stand", **kwargs):
    """Spawn an adult-proportioned (~6.7 heads) actor with matte fabric/skin shaders."""
    before = set(scene.objects)
    if name == "Brian" and "heads" not in kwargs:
        kwargs["heads"] = 6.6
    root = adults.actor(name, x, y, deg, pose=pose, **kwargs)
    new_objs = set(scene.objects) - before
    for o in new_objs:
        if o.type == "MESH" and o.active_material:
            bsdf = o.active_material.node_tree.nodes.get("Principled BSDF")
            if bsdf:
                bsdf.inputs["Roughness"].default_value = 0.78
    return root, new_objs


# =============================================================================
# 6. PANEL SPECIFICATIONS (EXACT ASPECT RATIOS FROM ch005-p*.json)
# =============================================================================
# Tuple: (width, height, eye, aim, lens_mm)
VIEWS = {
    "p008-1": (2048, 1516, (-2.18, -2.38, 1.66), (0.28, 0.62, 1.24), 20.0),
    "p008-3": (893, 1405, (-0.28, -0.52, 1.38), (-0.26, 0.92, 1.36), 29.0),
    "p011-1": (824, 1912, (-0.10, -0.78, 1.44), (-1.42, 0.36, 1.28), 30.0),
    "p011-2": (966, 1912, (-0.82, -2.24, 1.68), (0.68, 0.42, 1.36), 24.5),
    "p012-1": (895, 1403, (-2.18, -2.24, 1.68), (0.24, 0.48, 1.38), 22.0),
    "p012-3": (816, 1405, (2.78, 1.48, 1.62), (0.28, -0.18, 1.20), 24.5),
    "p012-4": (972, 1405, (-0.88, -2.22, 1.66), (0.64, 0.45, 1.42), 24.5),
    "p013-1": (1824, 963, (-2.18, -2.28, 1.66), (0.24, 0.50, 1.46), 21.5),
    "p013-2": (1824, 1038, (-2.12, 2.52, 1.66), (0.22, -0.35, 1.32), 21.5),
    "p014-1": (1823, 688, (0.35, -2.76, 1.66), (0.45, 0.32, 0.88), 17.5),
    "p015-2": (895, 1095, (-1.62, -1.96, 1.54), (-0.28, 0.55, 1.24), 25.5),
    "p015-4": (2048, 984, (0.14, -1.22, 1.32), (-1.36, 0.44, 1.18), 34.0),
}

# Chair overrides per view: {view_name: {chair_name: (loc, rot_xyz_rad)}}
CHAIR_STATE = {
    "p008-3": {
        "North 1": ((-1.08, 0.86, 0.0), (0.0, 0.0, FACING_RAD["south"] + 0.14)),
    },
    # Erica slides the East-end chair ~26 cm back from the table so both boots & seat clear tabletop sightlines
    "p011-2": {"East end": ((1.96, -0.14, 0.0), (0.0, 0.0, FACING_RAD["west"] + 0.18))},
    "p012-1": {"East end": ((1.96, -0.10, 0.0), (0.0, 0.0, FACING_RAD["west"] + 0.14))},
    "p012-3": {"East end": ((1.86, 0.0, 0.0), (0.0, -0.10, FACING_RAD["west"]))},
    "p012-4": {"East end": ((1.96, -0.14, 0.0), (0.0, 0.0, FACING_RAD["west"] + 0.18))},
    "p013-1": {"East end": ((1.96, -0.10, 0.0), (0.0, 0.0, FACING_RAD["west"] + 0.14))},
    "p013-2": {"East end": ((1.86, 0.0, 0.0), (0.0, 0.0, FACING_RAD["west"]))},
    # Tipped-over East-end chair clearly visible beside/behind fallen Erica
    "p014-1": {
        "East end": ((2.35, 0.35, 0.24), (1.48, 0.14, FACING_RAD["west"] - 0.55)),
    },
}

DEFAULT_CHAIR_POSE = {
    name: ((x, y, 0.0), (0.0, 0.0, FACING_RAD[f])) for name, x, y, f in ALL_CHAIRS
}


def build_view_actors(view_name):
    """Build actors and view-specific props for one panel; return set of new objects."""
    before = set(scene.objects)

    ax, ay = seats["Aaron"][1:3]  # (-1.68, 0.0)
    nx, ny = seats["Ana"][1:3]  # (-0.86, 0.83)
    bx, by = seats["Brian"][1:3]  # (0.0, 0.83)
    ex, ey = seats["Erica"][1:3]  # (1.68, 0.0)
    erica_chair_x = 1.82  # squarely on the slid-back East-end chair seat (x=1.86)

    if view_name == "00-plan":
        spawn_actor("Aaron", ax, ay, ADULT_DEG["east"], pose="sit", seat=0.465)
        spawn_actor("Ana", nx, ny, ADULT_DEG["south"], pose="sit", seat=0.465)
        spawn_actor("Brian", bx, by, ADULT_DEG["south"], pose="sit", seat=0.465)
        spawn_actor("Erica", ex, ey, ADULT_DEG["west"], pose="sit", seat=0.465)
        make_mug(bx + 0.22, by - 0.42)
        make_newspaper(bx, by - 0.44, 0.82, angle_z=pi, tilt_x=0.8)

    elif view_name == "p008-1":
        spawn_actor(
            "Aaron",
            ax,
            ay,
            ADULT_DEG["east"],
            pose="sit",
            seat=0.465,
            lean=54,
            pitch=28,
            wrists={-1: (-0.06, 0.34, 0.46), 1: (0.06, 0.37, 0.46)},
        )
        spawn_actor(
            "Ana",
            -1.72,
            0.66,
            -148.0,
            pose="stand",
            yaw=-8,
            pitch=8,
            wrists={-1: (-0.11, 0.06, 0.56), 1: (0.14, 0.22, 0.61)},
        )
        spawn_actor(
            "Brian",
            bx,
            by,
            ADULT_DEG["south"],
            pose="sit",
            seat=0.465,
            lean=6,
            pitch=16,
            wrists={-1: (-0.11, 0.22, 0.52), 1: (0.11, 0.22, 0.52)},
        )
        make_newspaper(bx, by - 0.43, 0.98, angle_z=pi, tilt_x=0.35)
        make_mug(bx - 0.26, by - 0.44)
        spawn_actor(
            "Erica",
            2.76,
            -0.06,
            106.0,
            pose="stand",
            yaw=6,
            pitch=4,
            ankles={-1: (-0.05, 0.14, 0.045), 1: (0.05, -0.12, 0.06)},
            wrists={-1: (-0.12, 0.08, 0.50), 1: (0.12, 0.14, 0.54)},
        )

    elif view_name == "p008-3":
        spawn_actor(
            "Aaron",
            -0.60,
            0.92,
            -164.0,
            pose="stand",
            lean=14,
            yaw=-24,
            pitch=10,
            wrists={-1: (-0.11, 0.08, 0.54), 1: (0.09, 0.23, 0.45)},
        )
        spawn_actor(
            "Brian",
            bx,
            by,
            ADULT_DEG["south"],
            pose="sit",
            seat=0.465,
            lean=4,
            yaw=look_yaw((bx, by), (-0.60, 0.92), ADULT_DEG["south"]) * 0.55,
            pitch=-6,
            wrists={-1: (-0.12, 0.24, 0.45), 1: (0.12, 0.24, 0.45)},
        )
        make_newspaper(bx, by - 0.43, 0.86, angle_z=pi, tilt_x=0.72)
        make_mug(bx + 0.28, by - 0.42)

    elif view_name == "p011-1":
        spawn_actor(
            "Aaron",
            ax,
            ay,
            ADULT_DEG["east"],
            pose="sit",
            seat=0.465,
            lean=6,
            yaw=26,
            pitch=-10,
            wrists={-1: (-0.09, 0.22, 0.45), 1: (0.06, 0.17, 0.58)},
        )
        # Buttered toast held cleanly in Aaron's right hand just below chin
        box((-1.38, -0.06, 1.03), (0.085, 0.018, 0.095), "cf9850", 0.25, bevel=0.004)
        spawn_actor(
            "Erica",
            -1.26,
            0.78,
            176.0,
            pose="stand",
            lean=22,
            yaw=-24,
            pitch=16,
            wrists={-1: (-0.11, 0.08, 0.54), 1: (0.02, 0.36, 0.43)},
        )
        spawn_actor(
            "Ana",
            nx,
            ny,
            ADULT_DEG["south"],
            pose="sit",
            seat=0.465,
            yaw=-35,
            wrists={-1: (-0.07, 0.22, 0.50), 1: (0.07, 0.22, 0.50)},
        )
        make_magazine(-1.18, 0.20, 0.774, angle=0.25)
        make_plate(-1.24, -0.12, toast=False)
        make_mug(-1.22, -0.32)

    elif view_name in ("p011-2", "p012-1", "p012-4", "p013-1"):
        ec_x = 1.92
        ec_y = -0.14 if view_name in ("p011-2", "p012-4") else -0.10
        aaron_wrists = (
            {-1: (-0.08, 0.24, 0.46), 1: (0.08, 0.18, 0.57)}
            if view_name == "p012-1"
            else {-1: (-0.09, 0.24, 0.46), 1: (0.09, 0.24, 0.46)}
        )
        spawn_actor(
            "Aaron",
            ax,
            ay,
            ADULT_DEG["east"],
            pose="sit",
            seat=0.465,
            lean=4,
            yaw=look_yaw((ax, ay), (ec_x, ec_y), ADULT_DEG["east"]),
            pitch=-14,
            wrists=aaron_wrists,
        )
        spawn_actor(
            "Ana",
            nx,
            ny,
            ADULT_DEG["south"],
            pose="sit",
            seat=0.465,
            yaw=look_yaw((nx, ny), (ec_x, ec_y), ADULT_DEG["south"]),
            pitch=-16,
            wrists={-1: (-0.06, 0.20, 0.58), 1: (0.06, 0.20, 0.58)},
        )
        spawn_actor(
            "Brian",
            bx,
            by,
            ADULT_DEG["south"],
            pose="sit",
            seat=0.465,
            lean=4,
            yaw=look_yaw((bx, by), (ec_x, ec_y), ADULT_DEG["south"])
            * (0.25 if view_name == "p011-2" else 0.7),
            pitch=8 if view_name == "p011-2" else -16,
            wrists={-1: (-0.11, 0.23, 0.50), 1: (0.11, 0.23, 0.50)},
        )
        spawn_actor(
            "Erica",
            ec_x,
            ec_y,
            118.0,
            pose="stand",
            base=0.465,
            yaw=6,
            pitch=6,
            wrists={-1: (-0.19, 0.16, 0.63), 1: (0.19, 0.16, 0.65)},
        )
        # Wide 3-ball arc perpendicular to the SW->NE sightline (zero overlap with Erica's face!)
        make_balls(
            [
                (ec_x, ec_y, 2.56),
                (ec_x - 0.22, ec_y + 0.44, 2.18),
                (ec_x + 0.24, ec_y - 0.44, 2.18),
            ],
            radius=0.058,
        )
        make_newspaper(
            bx, by - 0.43, 0.92 if view_name == "p011-2" else 0.85, angle_z=pi, tilt_x=0.55
        )
        if view_name == "p012-1":
            make_mug(ax + 0.34, ay - 0.14, z=0.96)
        else:
            make_mug(ax + 0.42, ay - 0.14)
        make_plate(ax + 0.42, ay + 0.08)
        make_mug(nx + 0.16, ny - 0.44)
        make_plate(nx - 0.05, ny - 0.44)
        make_mug(bx + 0.26, by - 0.44)

    elif view_name == "p012-3":
        # Erica loses balance on East-end chair (BOTH boots strictly clear of tabletop!),
        # 3 vivid balls bounce wildly across the wooden table toward recoiling Aaron.
        spawn_actor(
            "Erica",
            1.84,
            0.0,
            96.0,
            pose="stand",
            base=0.465,
            lean=22,
            pitch=16,
            ankles={-1: (-0.06, -0.02, 0.045), 1: (0.07, 0.09, 0.13)},
            wrists={-1: (-0.25, 0.24, 0.62), 1: (0.24, 0.34, 0.58)},
        )
        make_balls([(0.82, -0.14, 0.84), (0.20, 0.06, 1.08), (-0.42, -0.14, 1.24)], radius=0.058)
        spawn_actor(
            "Aaron",
            ax,
            ay,
            ADULT_DEG["east"],
            pose="sit",
            seat=0.465,
            lean=-14,
            pitch=-4,
            wrists={-1: (-0.11, 0.22, 0.55), 1: (0.12, 0.22, 0.58)},
        )
        spawn_actor(
            "Ana",
            nx,
            ny,
            ADULT_DEG["south"],
            pose="sit",
            seat=0.465,
            yaw=look_yaw((nx, ny), (1.84, 0.0), ADULT_DEG["south"]),
            pitch=-6,
            wrists={-1: (-0.09, 0.22, 0.49), 1: (0.09, 0.22, 0.49)},
        )
        spawn_actor(
            "Brian",
            bx,
            by,
            ADULT_DEG["south"],
            pose="sit",
            seat=0.465,
            yaw=look_yaw((bx, by), (1.84, 0.0), ADULT_DEG["south"]),
            pitch=-8,
            wrists={-1: (-0.11, 0.23, 0.48), 1: (0.11, 0.23, 0.48)},
        )
        make_newspaper(bx, by - 0.43, 0.84, angle_z=pi, tilt_x=0.78)
        make_mug(ax + 0.42, ay - 0.14)
        make_plate(ax + 0.42, ay + 0.08)
        make_mug(nx + 0.16, ny - 0.44)

    elif view_name == "p013-2":
        spawn_actor(
            "Aaron",
            ax,
            ay,
            ADULT_DEG["east"],
            pose="sit",
            seat=0.465,
            lean=4,
            yaw=look_yaw((ax, ay), (erica_chair_x, ey), ADULT_DEG["east"]),
            pitch=-16,
            wrists={-1: (-0.09, 0.24, 0.46), 1: (0.09, 0.24, 0.46)},
        )
        spawn_actor(
            "Ana",
            nx,
            ny,
            ADULT_DEG["south"] + 22.0,
            pose="sit",
            seat=0.465,
            yaw=look_yaw((nx, ny), (erica_chair_x, ey), ADULT_DEG["south"] + 22.0),
            pitch=-18,
            wrists={-1: (-0.07, 0.22, 0.50), 1: (0.07, 0.22, 0.50)},
        )
        spawn_actor(
            "Brian",
            bx,
            by,
            ADULT_DEG["south"] + 24.0,
            pose="sit",
            seat=0.465,
            yaw=look_yaw((bx, by), (erica_chair_x, ey), ADULT_DEG["south"] + 24.0),
            pitch=-20,
            wrists={-1: (-0.11, 0.22, 0.48), 1: (0.11, 0.22, 0.48)},
        )
        # Erica standing squarely on East-end chair seat, right arm flung straight skyward
        # (cleanly below ceiling/crown), left arm cradling all 3 vivid colored balls!
        spawn_actor(
            "Erica",
            erica_chair_x,
            ey,
            78.0,
            pose="stand",
            base=0.465,
            yaw=8,
            pitch=-8,
            wrists={-1: (-0.11, 0.15, 0.62), 1: (0.28, 0.10, 1.05)},
        )
        make_balls([(1.64, -0.22, 1.56), (1.57, -0.14, 1.62), (1.71, -0.12, 1.62)], radius=0.052)
        make_newspaper(bx, by - 0.43, 0.84, angle_z=pi, tilt_x=0.78)
        make_mug(ax + 0.42, ay - 0.14)
        make_plate(ax + 0.42, ay + 0.08)
        make_mug(nx + 0.16, ny - 0.44)

    elif view_name == "p014-1":
        spawn_actor(
            "Aaron",
            ax,
            ay,
            ADULT_DEG["east"],
            pose="sit",
            seat=0.465,
            lean=6,
            yaw=-14,
            pitch=12,
            wrists={-1: (-0.09, 0.24, 0.46), 1: (0.09, 0.24, 0.46)},
        )
        spawn_actor(
            "Ana",
            nx,
            ny,
            ADULT_DEG["south"],
            pose="sit",
            seat=0.465,
            yaw=look_yaw((nx, ny), (2.00, -0.44), ADULT_DEG["south"]),
            pitch=14,
            wrists={-1: (-0.08, 0.22, 0.48), 1: (0.08, 0.22, 0.48)},
        )
        spawn_actor(
            "Brian",
            bx,
            by,
            ADULT_DEG["south"],
            pose="sit",
            seat=0.465,
            yaw=look_yaw((bx, by), (2.00, -0.44), ADULT_DEG["south"]),
            pitch=16,
            wrists={-1: (-0.11, 0.23, 0.47), 1: (0.11, 0.23, 0.47)},
        )
        # Erica tumbled cleanly onto open floorboards near East end (fully inside frame!)
        spawn_actor(
            "Erica",
            2.12,
            -0.08,
            116.0,
            pose="sit",
            seat=0.05,
            lean=-24,
            yaw=10,
            pitch=-12,
            wrists={-1: (-0.14, -0.10, 0.08), 1: (0.06, 0.35, 0.38)},
        )
        make_balls([(1.65, -0.10, 0.54), (1.82, 0.08, 0.98), (2.22, 0.06, 1.24)], radius=0.058)
        make_newspaper(bx, by - 0.43, 0.84, angle_z=pi, tilt_x=0.78)
        make_mug(ax + 0.42, ay - 0.14)
        make_plate(ax + 0.42, ay + 0.08)
        make_mug(nx + 0.16, ny - 0.44)
        make_plate(nx - 0.05, ny - 0.44)

    elif view_name in ("p015-2", "p015-4"):
        aaron_lean = 16 if view_name == "p015-2" else 8
        aaron_target = (0.86, 0.83) if view_name == "p015-2" else (nx, ny)
        spawn_actor(
            "Aaron",
            ax,
            ay,
            ADULT_DEG["east"],
            pose="sit",
            seat=0.465,
            lean=aaron_lean,
            yaw=look_yaw((ax, ay), aaron_target, ADULT_DEG["east"]),
            pitch=2,
            wrists={-1: (-0.09, 0.25, 0.46), 1: (0.09, 0.25, 0.46)},
        )
        ana_target = (0.86, 0.83) if view_name == "p015-2" else (ax, ay)
        ana_body_deg = ADULT_DEG["south"] - (0.0 if view_name == "p015-2" else 22.0)
        spawn_actor(
            "Ana",
            nx,
            ny,
            ana_body_deg,
            pose="sit",
            seat=0.465,
            yaw=look_yaw((nx, ny), ana_target, ana_body_deg),
            pitch=2,
            wrists={-1: (-0.05, 0.20, 0.56), 1: (0.05, 0.20, 0.56)},
        )
        news_z = 1.12 if view_name == "p015-2" else 0.94
        brian_wrists = (
            {-1: (-0.11, 0.22, 0.60), 1: (0.11, 0.22, 0.60)}
            if view_name == "p015-2"
            else {-1: (-0.11, 0.22, 0.50), 1: (0.11, 0.22, 0.50)}
        )
        spawn_actor(
            "Brian",
            bx,
            by,
            ADULT_DEG["south"],
            pose="sit",
            seat=0.465,
            lean=2,
            pitch=8,
            wrists=brian_wrists,
        )
        e3x, e3y = 0.86, 0.83
        spawn_actor(
            "Erica",
            e3x,
            e3y,
            ADULT_DEG["south"] - 18.0,
            pose="sit",
            seat=0.465,
            lean=10,
            yaw=look_yaw((e3x, e3y), (ax, ay), ADULT_DEG["south"] - 18.0),
            wrists={-1: (-0.10, 0.24, 0.46), 1: (0.11, 0.24, 0.48)},
        )
        make_newspaper(
            bx, by - 0.41, news_z, angle_z=pi, tilt_x=0.18 if view_name == "p015-2" else 0.45
        )
        make_plate(ax + 0.42, ay + 0.08)
        make_mug(ax + 0.42, ay - 0.14)
        make_plate(nx - 0.04, ny - 0.44)
        if view_name == "p015-4":
            # Centered cleanly between Ana's two raised palms
            make_mug(nx - 0.10, ny - 0.27, z=0.85)
        else:
            make_mug(nx + 0.18, ny - 0.44)
        make_mug(bx + 0.26, by - 0.44)
        make_plate(e3x, e3y - 0.44)
        make_mug(e3x - 0.22, e3y - 0.44)

    return set(scene.objects) - before


# =============================================================================
# 7. CAMERAS, TIMELINE MARKERS & PER-FRAME VISIBILITY
# =============================================================================
cameras = {}
for name, (w, h, eye, aim, lens) in VIEWS.items():
    cam_data = bpy.data.cameras.new(name)
    cam = bpy.data.objects.new(name, cam_data)
    scene.collection.objects.link(cam)
    cam.location = eye
    cam.rotation_euler = (Vector(aim) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    cam.data.sensor_fit = "HORIZONTAL"
    cam.data.lens = lens
    cam["width"], cam["height"] = w, h
    cameras[name] = cam

bpy.ops.object.camera_add(location=(-0.38, 0.0, 8.2))
top = bpy.context.object
top.name = "00-plan"
top.data.type = "ORTHO"
top.data.ortho_scale = 8.15
top["width"], top["height"] = 1800, 1548
cameras["00-plan"] = top

scene.frame_end = len(cameras)
all_frames = list(range(1, scene.frame_end + 1))


def visible_only(objects, frames):
    frame_set = set(frames)
    for obj in objects:
        for f in all_frames:
            val = f not in frame_set
            obj.hide_render = obj.hide_viewport = val
            obj.keyframe_insert(data_path="hide_render", frame=f)
            obj.keyframe_insert(data_path="hide_viewport", frame=f)


plan_frame = len(cameras)
visible_only(labels, [plan_frame])
visible_only(ceiling, [f for f in all_frames if f != plan_frame])

for f, (name, cam) in enumerate(cameras.items(), 1):
    marker = scene.timeline_markers.new(name, frame=f)
    marker.camera = cam
    overrides = CHAIR_STATE.get(name, {})
    for cname, chair_obj in chairs.items():
        loc, rot = overrides.get(cname, DEFAULT_CHAIR_POSE[cname])
        chair_obj.location = loc
        chair_obj.rotation_euler = Euler(rot, "XYZ")
        chair_obj.keyframe_insert(data_path="location", frame=f)
        chair_obj.keyframe_insert(data_path="rotation_euler", frame=f)
    view_objs = build_view_actors(name)
    visible_only(view_objs, [f])


def select_view(frame_idx, cam):
    scene.frame_set(frame_idx)
    scene.camera = cam
    scene.render.resolution_x = int(cam["width"])
    scene.render.resolution_y = int(cam["height"])


def strip_png_metadata(path: Path) -> None:
    """Remove all tEXt, iTXt, zTXt, and eXIf chunks from a rendered PNG."""
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"Not a PNG file: {path}")
    cleaned = bytearray(data[:8])
    pos = 8
    while pos < len(data):
        length = int.from_bytes(data[pos : pos + 4], "big")
        ctype = data[pos + 4 : pos + 8]
        end = pos + 12 + length
        if ctype not in (b"tEXt", b"iTXt", b"zTXt", b"eXIf"):
            cleaned.extend(data[pos:end])
        pos = end
    path.write_bytes(cleaned)


if not args.no_save:
    select_view(1, cameras["p008-1"])
    scene.render.filepath = "//review-"
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "breakfast.blend"), compress=True)

for f, (name, cam) in enumerate(cameras.items(), 1):
    if args.view and name not in args.view:
        continue
    select_view(f, cam)
    png_path = out / f"{name}.png"
    scene.render.filepath = str(png_path)
    bpy.ops.render.render(write_still=True)
    strip_png_metadata(png_path)
    print(
        f"Rendered {name}.png ({scene.render.resolution_x * args.scale // 100}x{scene.render.resolution_y * args.scale // 100})"
    )
