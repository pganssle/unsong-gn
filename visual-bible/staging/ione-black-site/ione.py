"""Blender 5.0+ 3D staging for the Ione UNSONG Black Site (ch015 & ch016).

Run from this directory:
    blender -b --factory-startup --python-exit-code 1 -P ione.py
"""

import sys
from math import radians
from pathlib import Path

import bpy
from mathutils import Vector

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parent / "adult-blocking"))
import adults

# Register chapter-specific adult figures (strictly metric heights)
adults.CAST["Ngo"] = (1.52, "5d3859", "2b262c", 0.086, 0.068)
adults.CAST["GuardA"] = (1.85, "1c1f24", "4a443e", 0.112, 0.088)
adults.CAST["GuardB"] = (1.80, "1c1f24", "8f939a", 0.100, 0.078)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def make_collection(name: str):
    col = bpy.data.collections.new(name)
    scene.collection.children.link(col)
    return col


def make_mat(name: str, rgb: tuple[float, float, float], rough: float = 0.65, metal: float = 0.0, emit: float = 0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1.0)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emit > 0:
        bsdf.inputs["Emission Color"].default_value = (*rgb, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit
    return m


def add_box(col, name: str, center: tuple[float, float, float], size: tuple[float, float, float], mat, rot_z: float = 0.0):
    hx, hy, hz = size[0] * 0.5, size[1] * 0.5, size[2] * 0.5
    verts = [
        (-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
        (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz),
    ]
    faces = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    ob = bpy.data.objects.new(name, mesh)
    col.objects.link(ob)
    ob.location = center
    ob.rotation_euler.z = radians(rot_z)
    ob.data.materials.append(mat)
    return ob


def add_chair(col, name: str, x: float, y: float, rot_z: float, m_seat, m_frame):
    parent = bpy.data.objects.new(name, None)
    col.objects.link(parent)
    parent.location = (x, y, 0.0)
    parent.rotation_euler.z = radians(rot_z)
    parts = [
        add_box(col, f"{name}_seat", (0, 0, 0.44), (0.46, 0.45, 0.04), m_seat),
        add_box(col, f"{name}_back", (0, -0.21, 0.72), (0.45, 0.04, 0.44), m_seat),
        add_box(col, f"{name}_legFL", (-0.20, 0.19, 0.22), (0.03, 0.03, 0.44), m_frame),
        add_box(col, f"{name}_legFR", (0.20, 0.19, 0.22), (0.03, 0.03, 0.44), m_frame),
        add_box(col, f"{name}_legBL", (-0.20, -0.20, 0.42), (0.03, 0.03, 0.84), m_frame),
        add_box(col, f"{name}_legBR", (0.20, -0.20, 0.42), (0.03, 0.03, 0.84), m_frame),
    ]
    for p in parts:
        p.parent = parent
    return parent


def move_actor_to(actor_root, col):
    for ob in [actor_root, *actor_root.children]:
        for old in list(ob.users_collection):
            old.objects.unlink(ob)
        col.objects.link(ob)


def add_camera(col, name: str, loc, target, lens: float, w: int, h: int, ortho: float = 0.0):
    data = bpy.data.cameras.new(name)
    if ortho > 0:
        data.type = "ORTHO"
        data.ortho_scale = ortho
    else:
        data.lens = lens
    data.clip_start = 0.05
    cam = bpy.data.objects.new(name, data)
    col.objects.link(cam)
    cam.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam["width"] = w
    cam["height"] = h
    return cam


def add_area_light(col, name: str, loc, target, energy: float, sx: float, sy: float, color=(0.86, 0.94, 0.88)):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.shape = "RECTANGLE"
    ld.size = sx
    ld.size_y = sy
    ld.energy = energy
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    col.objects.link(lo)
    lo.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    lo.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return lo


# Materials (muted sterile institutional greenish-gray concrete + steel)
m_wall = make_mat("Wall", (0.42, 0.45, 0.43), rough=0.82)
m_floor = make_mat("Floor", (0.28, 0.30, 0.29), rough=0.72)
m_ceil = make_mat("Ceiling", (0.46, 0.48, 0.46), rough=0.85)
m_trim = make_mat("Trim", (0.22, 0.24, 0.24), rough=0.55)
m_table = make_mat("TableTop", (0.31, 0.33, 0.34), rough=0.42)
m_steel = make_mat("Steel", (0.25, 0.27, 0.29), rough=0.35, metal=0.6)
m_door = make_mat("SteelDoor", (0.27, 0.30, 0.31), rough=0.45, metal=0.4)
m_seat = make_mat("ChairSeat", (0.16, 0.18, 0.20), rough=0.75)
m_lamp = make_mat("StripLight", (0.85, 0.95, 0.88), rough=0.2, emit=6.0)

# Coordinate system (meters):
# Conference Room interior: X in [0.0, 5.8], Y in [0.0, 4.2], Z in [0.0, 2.85]
# Door on EAST wall (X = 5.8), Y in [1.65, 2.60] (0.95 m wide, 2.15 m tall), swings INWARD north-west
# Corridor outside EAST wall: X in [5.95, 8.25], Y in [-1.5, 6.5], Z in [0.0, 2.85]
# Table centered at (2.8, 2.2), size 2.80 m (X) x 1.05 m (Y), top at Z = 0.74 m
# Aaron sits at WEST-SOUTH corner of table (left side in viewer's frame looking +Y): X = 1.95, Y = 1.48, facing +Y/+X
# Malia Ngo sits across the near-EAST corner (right side): X = 3.10, Y = 1.60 or East end X = 4.55?
# Wait: Staging rule says "Aaron sits on the left and Ngo is on the right, across the near corner of the table.
# Ngo's two guards stand behind Aaron, one on each side."
# Looking from South (Y=0.1) toward North (+Y):
# - Aaron sits on the LEFT (south-west side of table, X=1.85, Y=1.45, facing north-east toward Ngo)
# - Ngo sits on the RIGHT across the near corner (east end of table, X=4.45 -> too far! Let's make table 2.2m x 1.05m
#   centered at (2.5, 2.35): West X=1.4..3.6, Y=1.825..2.875.
#   Aaron sits on south side near east-center: (2.35, 1.52) facing north-east (deg=-22)
#   Ngo sits across the near-east corner at (3.88, 2.18) facing south-west (deg=62) — "much too close"!
#   And when we look from South-East/South, Aaron is strictly LEFT, Ngo is strictly RIGHT across the near corner,
#   and the east steel door (X=5.8, Y=2.2) is clearly visible to the RIGHT!

c_room = make_collection("01_Architecture")
c_ceil = make_collection("02_Ceiling")
c_furn = make_collection("03_Furniture")
c_door_open = make_collection("04_DoorOpen")
c_door_shut = make_collection("05_DoorShut")
c_actors_interrog = make_collection("06_Actors_Interrogation")
c_actors_entry = make_collection("07_Actors_NgoEntry")
c_actors_ch16 = make_collection("08_Actors_Ch16Corridor")
c_lights = make_collection("09_Lights")
c_cams = make_collection("10_Cameras")

# Floor (room + corridor)
add_box(c_room, "Floor", (4.1, 2.3, -0.05), (9.0, 8.6, 0.10), m_floor)
# North wall (Y = 4.2), West wall (X = 0.0), South wall (Y = 0.0)
add_box(c_room, "Wall_North", (2.9, 4.275, 1.425), (6.0, 0.15, 2.85), m_wall)
add_box(c_room, "Wall_West", (-0.075, 2.1, 1.425), (0.15, 4.4, 2.85), m_wall)
wall_south = add_box(c_room, "Wall_South", (2.9, -0.075, 1.425), (6.0, 0.15, 2.85), m_wall)

# East wall (X = 5.875) with doorway opening Y in [1.75, 2.70], Z in [0, 2.15]
add_box(c_room, "Wall_East_South", (5.875, 0.875, 1.425), (0.15, 1.75, 2.85), m_wall)
add_box(c_room, "Wall_East_North", (5.875, 3.45, 1.425), (0.15, 1.50, 2.85), m_wall)
add_box(c_room, "Wall_East_Header", (5.875, 2.225, 2.50), (0.15, 0.95, 0.70), m_wall)
# Door frame jambs
add_box(c_room, "DoorJamb_S", (5.875, 1.73, 1.075), (0.18, 0.05, 2.15), m_trim)
add_box(c_room, "DoorJamb_N", (5.875, 2.72, 1.075), (0.18, 0.05, 2.15), m_trim)
add_box(c_room, "DoorJamb_T", (5.875, 2.225, 2.165), (0.18, 1.04, 0.05), m_trim)

# Corridor outer wall (East at X = 8.15) + corridor extensions & end walls North/South
add_box(c_room, "Corridor_EastWall", (8.225, 2.3, 1.425), (0.15, 8.6, 2.85), m_wall)
add_box(c_room, "Corridor_West_North", (5.875, 5.4, 1.425), (0.15, 2.4, 2.85), m_wall)
add_box(c_room, "Corridor_West_South", (5.875, -0.8, 1.425), (0.15, 1.6, 2.85), m_wall)
add_box(c_room, "Corridor_End_North", (7.05, 6.55, 1.425), (2.4, 0.15, 2.85), m_wall)
add_box(c_room, "Corridor_End_South", (7.05, -1.95, 1.425), (2.4, 0.15, 2.85), m_wall)

# Baseboards
add_box(c_room, "Base_N", (2.9, 4.19, 0.06), (5.8, 0.02, 0.12), m_trim)
add_box(c_room, "Base_W", (0.01, 2.1, 0.06), (0.02, 4.2, 0.12), m_trim)

# Ceiling + dim fluorescent strip lights
add_box(c_ceil, "Ceiling", (4.1, 2.3, 2.90), (9.0, 8.6, 0.10), m_ceil)
add_box(c_ceil, "StripHousing_Room", (2.6, 2.35, 2.82), (1.8, 0.24, 0.06), m_trim)
add_box(c_ceil, "StripLens_Room", (2.6, 2.35, 2.785), (1.7, 0.18, 0.015), m_lamp)
add_box(c_ceil, "StripLens_Corr1", (7.05, 1.2, 2.79), (0.18, 1.4, 0.015), m_lamp)
add_box(c_ceil, "StripLens_Corr2", (7.05, 3.8, 2.79), (0.18, 1.4, 0.015), m_lamp)

# Steel doors (shut vs swung inward into conference room against north jamb)
add_box(c_door_shut, "Door_Shut", (5.875, 2.225, 1.07), (0.05, 0.93, 2.13), m_door)
# Swung open ~80 deg into corridor (for ch016 p7: door swung open into corridor) or inward into room (ch015 p5)
add_box(c_door_open, "Door_Open_Inward", (5.42, 2.70, 1.07), (0.93, 0.05, 2.13), m_door, rot_z=8)

# Long bare conference table (2.40 m x 1.05 m, top at 0.74 m)
add_box(c_furn, "Table_Top", (2.55, 2.40, 0.72), (2.40, 1.05, 0.04), m_table)
for lx in (1.48, 3.62):
    for ly in (1.98, 2.82):
        add_box(c_furn, f"Table_Leg_{lx}_{ly}", (lx, ly, 0.35), (0.05, 0.05, 0.70), m_steel)

# Chairs:
# Aaron's chair (LEFT side, south edge near east corner, angled slightly toward Ngo)
add_chair(c_furn, "Chair_Aaron", 2.95, 1.56, -24, m_seat, m_steel)
# Ngo's chair (RIGHT side, east end across the near corner of the table, "much too close")
add_chair(c_furn, "Chair_Ngo", 4.02, 2.18, 66, m_seat, m_steel)

# Actors — Interrogation state (ch015 p8-p19):
aaron_sit = adults.actor("Aaron", 2.95, 1.56, -24, pose="sit", seat=0.45, glasses=False)
ngo_sit = adults.actor("Ngo", 4.02, 2.18, 66, pose="sit", seat=0.45, glasses=False, lean=6)
guard_l = adults.actor("GuardA", 1.85, 1.25, -40, pose="stand", glasses=False)
guard_r = adults.actor("GuardB", 2.55, 0.72, -18, pose="stand", glasses=False)
for a in (aaron_sit, ngo_sit, guard_l, guard_r):
    move_actor_to(a, c_actors_interrog)

# Actors — Entry state (ch015 p6: Ngo standing just inside doorway, her 2 tall guards flanking her)
aaron_wait = adults.actor("Aaron", 2.95, 1.56, -75, pose="sit", seat=0.45, glasses=False)
ngo_door = adults.actor("Ngo", 5.25, 2.20, 90, pose="stand", glasses=False)
guard_el = adults.actor("GuardA", 5.65, 1.82, 85, pose="stand", glasses=False)
guard_er = adults.actor("GuardB", 5.65, 2.58, 95, pose="stand", glasses=False)
for a in (aaron_wait, ngo_door, guard_el, guard_er):
    move_actor_to(a, c_actors_entry)

# Actors — ch016 p7 Corridor state (Ngo stepping out east into corridor; Ana flattened against east corridor wall)
ngo_corr = adults.actor("Ngo", 6.25, 2.22, -90, pose="stand", glasses=False, pitch=18)
ana_corr = adults.actor("Ana", 7.85, 2.15, 90, pose="stand", glasses=False)
for a in (ngo_corr, ana_corr):
    move_actor_to(a, c_actors_ch16)

# Lighting (dim institutional fluorescent overhead + subtle corridor spill)
add_area_light(c_lights, "Light_Room", (2.6, 2.35, 2.74), (2.6, 2.35, 0.0), 110.0, 1.6, 0.3, (0.86, 0.94, 0.89))
add_area_light(c_lights, "Light_Corr", (7.05, 2.25, 2.74), (7.05, 2.25, 0.0), 75.0, 0.4, 2.6, (0.84, 0.90, 0.92))
add_area_light(c_lights, "Light_Fill", (3.2, 0.5, 1.8), (3.4, 2.2, 1.0), 18.0, 1.5, 1.0, (0.82, 0.88, 0.86))

# Cameras matching exact narrative views across ch015 and ch016
shots = {
    "plan": (add_camera(c_cams, "cam_plan", (4.1, 2.2, 9.5), (4.1, 2.2, 0.0), 35, 1400, 900, ortho=8.8), "interrog"),
    "p05-wide": (add_camera(c_cams, "cam_p05_wide", (1.35, 0.72, 1.38), (4.45, 2.25, 1.12), 26, 1400, 1200), "entry"),
    "p06-ngo-entry": (add_camera(c_cams, "cam_p06_entry", (4.15, 1.55, 1.18), (5.35, 2.22, 1.15), 32, 1400, 1280), "entry"),
    "p08-corner-two-shot": (add_camera(c_cams, "cam_p08_corner", (3.95, 0.45, 1.18), (3.35, 1.98, 1.04), 38, 1400, 820), "interrog"),
    "p18-aaron-guards": (add_camera(c_cams, "cam_p18_aaron", (4.35, 1.55, 1.24), (2.55, 1.45, 1.16), 30, 1400, 920), "interrog"),
    "ch016-p07-corridor": (add_camera(c_cams, "cam_ch16_p07", (7.05, 4.35, 1.22), (7.05, 2.18, 1.12), 28, 1400, 880), "ch16"),
}

scene.render.engine = "CYCLES"
scene.cycles.samples = 12
scene.cycles.max_bounces = 4
scene.cycles.use_denoising = True
scene.view_settings.view_transform = "AgX"
scene.render.image_settings.color_mode = "RGB"

views_dir = root / "views"
views_dir.mkdir(exist_ok=True)


def set_state(name: str, mode: str):
    cam, _ = shots[name]
    scene.camera = cam
    scene.render.resolution_x = cam["width"]
    scene.render.resolution_y = cam["height"]
    c_ceil.hide_render = c_ceil.hide_viewport = (name == "plan")
    wall_south.hide_render = wall_south.hide_viewport = (name in ("p08-corner-two-shot", "p05-wide"))
    c_door_open.hide_render = c_door_open.hide_viewport = (mode == "interrog")
    c_door_shut.hide_render = c_door_shut.hide_viewport = (mode != "interrog")
    c_actors_interrog.hide_render = c_actors_interrog.hide_viewport = (mode != "interrog")
    c_actors_entry.hide_render = c_actors_entry.hide_viewport = (mode != "entry")
    c_actors_ch16.hide_render = c_actors_ch16.hide_viewport = (mode != "ch16")


set_state("p08-corner-two-shot", "interrog")
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(root / "ione.blend"), compress=True)

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for name, (cam, mode) in shots.items():
    if args and name not in args:
        continue
    set_state(name, mode)
    scene.render.filepath = str(views_dir / f"{name}.png")
    bpy.ops.render.render(write_still=True)
    print(f"Rendered {name}.png")
