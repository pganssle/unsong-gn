"""Open every promoted set in Blender and verify its panel cameras and reference PNGs."""

from pathlib import Path
import struct
import xml.etree.ElementTree as ET

import bpy

base = Path(__file__).resolve().parent
sets = {
    "dining-13": ("dinner", 34, None),
    "dining-14": ("dinner", 6, None),
    "dining-14-shirts": ("dinner", 34, {"p09-2", "p10-2"}),
    "entry-05": ("dinner", 34, {f"p03-{i}" for i in range(1, 5)}),
    "kitchen-04": ("kitchen", 4, None),
    "kitchen-04-exit": ("kitchen", 2, None),
    "common-03": ("common", 8, None),
    "yard-03": ("yard", 5, None),
}

for folder, (name, count, subset) in sets.items():
    directory = base / folder
    bpy.ops.wm.open_mainfile(filepath=str(directory / (name + ".blend")))
    scene = bpy.context.scene
    assert not any(f.packed_file for f in bpy.data.fonts), folder
    assert not bpy.utils.blend_paths(), folder
    assert all(
        sp.params.directory == b"//"
        for screen in bpy.data.screens
        for area in screen.areas
        for sp in area.spaces
        if sp.type == "FILE_BROWSER" and sp.params
    ), folder
    if name == "dinner":
        knob = scene.objects["Front door - closed knob"]
        assert abs(knob.location.y - 1.19) < 0.001, folder
        glyph = scene.objects["Banner - yud"]
        assert (
            glyph.type == "MESH"
            and len(glyph.data.vertices) == 175
            and glyph.active_material
        )
    markers = scene.timeline_markers
    assert len(markers) == count + 1, (folder, len(markers))
    shots = set()
    for marker in markers:
        scene.frame_set(marker.frame)
        cam = marker.camera
        assert scene.camera == cam and cam.name == marker.name, (folder, marker.name)
        if subset and cam.name not in subset:
            continue
        shots.add(cam.name)
        scale = scene.render.resolution_percentage
        expected = tuple(cam[k] * scale // 100 for k in ("width", "height"))
        path = directory / (cam.name + ".png")
        with path.open("rb") as f:
            f.seek(16)
            actual = struct.unpack(">II", f.read(8))
        assert actual == expected, (path, actual, expected)
    assert len(shots) == (len(subset) if subset else count + 1)
    if name == "yard":
        assert sum(o.name.startswith("Flame ") for o in scene.objects) == 4
    if name == "kitchen":
        assert sum(o.name.startswith("Stove") for o in scene.objects) == 1
    print(folder, count, "panel cameras,", len(shots), "PNG checks,", scale, "%")
for svg in base.rglob("*.svg"):
    for ref in ET.parse(svg).iter("{http://www.w3.org/2000/svg}image"):
        path = svg.parent / ref.attrib["{http://www.w3.org/1999/xlink}href"]
        assert path.is_file(), path
print("Checked all staging sets and SVG links.")
