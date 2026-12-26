"""Keep local paths out of Blender scenes and their PNG metadata."""

import bpy


def portable_scene(scene):
    scene.render.use_stamp_filename = False
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type == "FILE_BROWSER" and space.params:
                    # Blender retains bytes after the end of shorter path strings.
                    length = len(space.params.directory)
                    space.params.directory = b"//" + b"./" * (length // 2)
                    space.params.directory = b"//"
