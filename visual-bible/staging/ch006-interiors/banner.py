"""Use the painted banner's yud as fixed geometry in all dinner studies."""
import json
from math import pi
from pathlib import Path

import bpy


def make_yud():
    shape = json.loads(Path(__file__).with_name("banner-yud.json").read_text())
    mesh = bpy.data.meshes.new("Yud")
    mesh.from_pydata(shape["vertices"], [], shape["faces"])
    obj = bpy.data.objects.new("Banner - yud", mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = (0, 2.74, 2.02)
    obj.rotation_euler.x = pi / 2
    return obj
