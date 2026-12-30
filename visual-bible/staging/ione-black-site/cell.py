import bpy
import math
import os
from mathutils import Vector

# Clean scene
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 1440
scene.render.resolution_y = 760

def mat(name, rgba):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = 0.85
    return m

m_wall = mat("Wall", (0.58, 0.62, 0.59, 1))
m_floor = mat("Floor", (0.45, 0.47, 0.45, 1))
m_metal = mat("Metal", (0.38, 0.41, 0.43, 1))
m_blanket = mat("Blanket", (0.52, 0.55, 0.50, 1))
m_pillow = mat("Pillow", (0.90, 0.89, 0.86, 1))
m_steel = mat("Steel", (0.70, 0.73, 0.75, 1))
m_door = mat("Door", (0.34, 0.37, 0.38, 1))
m_skin = mat("Skin", (0.82, 0.68, 0.58, 1))
m_hoodie = mat("Hoodie", (0.32, 0.38, 0.44, 1))
m_jeans = mat("Jeans", (0.22, 0.29, 0.38, 1))

def box(name, loc, dim, m):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = dim
    o.data.materials.append(m)
    return o

# Cell dimensions: 3.6m wide (X: -1.8..1.8), 3.2m deep (Y: 0..3.2), 2.75m high
box("Floor", (0, 1.6, -0.05), (3.6, 3.2, 0.1), m_floor)
box("Ceiling", (0, 1.6, 2.80), (3.6, 3.2, 0.1), m_wall)
box("BackWall", (0, 3.25, 1.375), (3.6, 0.1, 2.75), m_wall)
box("LeftWall", (-1.85, 1.6, 1.375), (0.1, 3.2, 2.75), m_wall)
box("RightWall", (1.85, 1.6, 1.375), (0.1, 3.2, 2.75), m_wall)

# Ceiling strip light
box("LampHousing", (0.15, 1.9, 2.72), (1.1, 0.22, 0.06), m_steel)

# Single institutional metal bunk along back-left wall (X: -1.72..0.28, Y: 2.25..3.15)
box("BedFrame", (-0.72, 2.70, 0.36), (2.0, 0.90, 0.08), m_metal)
for lx in (-1.68, 0.24):
    for ly in (2.28, 3.12):
        box(f"BedLeg_{lx}_{ly}", (lx, ly, 0.18), (0.05, 0.05, 0.36), m_metal)
box("Headboard", (-1.70, 2.70, 0.56), (0.05, 0.90, 0.42), m_metal)
box("Mattress", (-0.72, 2.70, 0.50), (1.94, 0.86, 0.18), m_blanket)
box("Pillow", (-1.45, 2.70, 0.63), (0.42, 0.62, 0.12), m_pillow)

# Adjacent stainless-steel plumbing fixture on BACK-RIGHT wall (X: 0.75..1.65, Y: 2.65..3.18)
# Compact institutional combo: wall-mounted sink + stainless toilet directly beside it sharing the same plumbing wall!
box("PlumbChase", (1.20, 3.14, 0.62), (0.95, 0.14, 1.24), m_steel)
# Sink (left half of plumbing chase)
box("SinkBasin", (0.96, 2.92, 0.86), (0.44, 0.36, 0.16), m_steel)
box("Faucet", (0.96, 3.07, 0.98), (0.06, 0.10, 0.10), m_metal)
# Toilet (right half of plumbing chase, immediately beside sink)
box("ToiletBase", (1.44, 2.86, 0.21), (0.36, 0.54, 0.42), m_steel)
box("ToiletSeat", (1.44, 2.83, 0.43), (0.38, 0.46, 0.04), m_metal)

# Heavy steel cell door on RIGHT wall (Y: 1.05..2.00, X: 1.79)
box("DoorFrame", (1.79, 1.52, 1.06), (0.06, 1.04, 2.12), m_metal)
box("DoorLeaf", (1.78, 1.52, 1.03), (0.04, 0.92, 2.06), m_door)
# Small rectangular barred window in door (Z: 1.38..1.84)
box("WinFrame", (1.75, 1.52, 1.61), (0.05, 0.46, 0.48), m_metal)
for by in (1.39, 1.48, 1.56, 1.65):
    box(f"Bar_{by}", (1.74, by, 1.61), (0.02, 0.02, 0.44), m_steel)

# Lighting
light_data = bpy.data.lights.new(name="CellLight", type='AREA')
light_data.energy = 120
light_data.size = 1.0
light_obj = bpy.data.objects.new(name="CellLight", object_data=light_data)
scene.collection.objects.link(light_obj)
light_obj.location = (0.15, 1.9, 2.60)

def add_aaron_sitting():
    objs = []
    objs.append(box("AaronTorso", (-0.85, 2.42, 0.92), (0.42, 0.24, 0.54), m_hoodie))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.12, location=(-0.85, 2.42, 1.32))
    h = bpy.context.active_object
    h.data.materials.append(m_skin)
    objs.append(h)
    objs.append(box("AaronThighs", (-0.85, 2.18, 0.62), (0.38, 0.44, 0.16), m_jeans))
    return objs

def add_aaron_standing():
    objs = []
    objs.append(box("AaronLegs", (-0.65, 1.75, 0.45), (0.36, 0.22, 0.90), m_jeans))
    objs.append(box("AaronTorso", (-0.65, 1.75, 1.18), (0.42, 0.24, 0.56), m_hoodie))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.12, location=(-0.65, 1.75, 1.60))
    h = bpy.context.active_object
    h.data.materials.append(m_skin)
    objs.append(h)
    return objs

def render_cam(name, loc, target, lens, filepath):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens
    cam_obj = bpy.data.objects.new(name, cam_data)
    scene.collection.objects.link(cam_obj)
    cam_obj.location = Vector(loc)
    direction = Vector(target) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    scene.camera = cam_obj
    scene.render.filepath = filepath
    bpy.ops.render.render(write_still=True)

views_dir = os.path.abspath("visual-bible/staging/ione-black-site/views")
os.makedirs(views_dir, exist_ok=True)

# View 1: ch015 p001 Panel 2 (Aaron bolt upright on bunk, sink+toilet & barred steel door clearly visible on back-right / right!)
sit_objs = add_aaron_sitting()
render_cam("Cam_Cell_P01", (-0.85, -0.45, 1.48), (0.35, 2.25, 1.12), 21, os.path.join(views_dir, "cell-p01-bunk.png"))
for o in sit_objs:
    bpy.data.objects.remove(o, do_unlink=True)

# View 2: ch015 p002 Panel 1 (Aaron standing looking around SAME cell: same bunk, same sink+toilet on back-right wall, same barred door!)
stand_objs = add_aaron_standing()
render_cam("Cam_Cell_P02", (-0.55, -0.55, 1.56), (0.30, 2.25, 1.18), 20, os.path.join(views_dir, "cell-p02-standing.png"))

bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("visual-bible/staging/ione-black-site/cell.blend"))
print("Rendered cell-p01-bunk.png and cell-p02-standing.png cleanly!")
