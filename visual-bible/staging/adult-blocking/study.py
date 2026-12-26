"""Run from this folder in Blender background mode, with -- OUTPUT_DIRECTORY."""

import sys
from pathlib import Path
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from adults import actor, material, CAST

out = Path(sys.argv[-1]).resolve()
out.mkdir(exist_ok=False)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.use_stamp_filename = False
sc.world = bpy.data.worlds.new("Sky")
sc.world.color = (0.65, 0.68, 0.75)
sc.render.engine = "CYCLES"
sc.cycles.samples = 5
sc.cycles.max_bounces = 2
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"


def box(x, y, z, w, d, h, c):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z))
    o = bpy.context.object
    o.scale = (w, d, h)
    o.data.materials.append(material(c))


box(0, 0, -0.03, 36, 14, 0.06, "ddd5c9")
for i, name in enumerate(CAST):
    actor(name, i * 0.69 - 1.035, 0, 180)
    actor(name, 6 + i * 0.79 - 1.185, 0, 151, "sit", yaw=13)
    box(6 + i * 0.79 - 1.185, 0.03, 0.36, 0.77, 0.59, 0.18, "809794")
    box(6 + i * 0.79 - 1.185, 0.34, 0.59, 0.77, 0.12, 0.7, "809794")
    box(6 + i * 0.79 - 1.185, 0.03, 0.17, 0.68, 0.5, 0.2, "493636")
actor("Ana", 11.58, 0, 192, "floor", yaw=14, pitch=12)
actor("Aaron", 12.42, 0, 168, "floor", yaw=-14, pitch=12, glasses=False)
for x in [0, 6, 12]:
    bpy.ops.object.light_add(type="AREA", location=(x - 2, -3, 4))
    o = bpy.context.object
    o.data.energy = 340
    o.data.shape = "DISK"
    o.data.size = 3
    o.rotation_euler = (
        (Vector((x, 0, 0.9)) - o.location).to_track_quat("-Z", "Y").to_euler()
    )
for name, x, z, w, h, up in [
    ("standing", 0, 1, 3, 2.2, 0),
    ("seated", 6, 0.80, 3.65, 1.81, 0),
    ("floor", 12, 0.42, 1.95, 1.19, 2),
]:
    bpy.ops.object.camera_add(location=(x, -8, z + up))
    c = sc.camera = bpy.context.object
    c.data.type = "ORTHO"
    c.data.ortho_scale = w
    c.rotation_euler = (
        (Vector((x, 0, z)) - c.location).to_track_quat("-Z", "Y").to_euler()
    )
    sc.render.resolution_x = int(w * 440)
    sc.render.resolution_y = int(h * 440)
    sc.render.filepath = str(out / (name + ".png"))
    bpy.ops.render.render(write_still=True)
