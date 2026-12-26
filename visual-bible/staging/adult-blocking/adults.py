"""Reusable metric Blender blocking. Local +Y is forward, Z up. Heights include shoes."""

from math import cos, sin, pi, radians, sqrt
import bpy, bmesh
from mathutils import Vector, Euler

CAST = {
    "Aaron": (1.75, "42577b", "36221f", 0.10, 0.082),
    "Ana": (1.62, "e4c796", "efcc76", 0.09, 0.069),
    "Erica": (1.80, "292733", "201b22", 0.096, 0.073),
    "Pirindiel": (1.95, "729abc", "efbc68", 0.105, 0.080),
}


def material(hexcode):
    mat = bpy.data.materials.get(hexcode)
    if not mat:
        mat = bpy.data.materials.new(hexcode)
        mat.diffuse_color = [
            (int(hexcode[i : i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)
        ] + [1]
        mat.use_nodes = True
        mat.node_tree.nodes["Principled BSDF"].inputs[
            "Base Color"
        ].default_value = mat.diffuse_color
    return mat


def joint(a, b, pole, l1, l2):
    """Two bone solve, preserving lengths and clamping unreachable goals."""
    v = b - a
    axis = v.normalized()
    d = min(l1 + l2, max(abs(l1 - l2) + 1e-6, v.length))
    bend = Vector(pole)
    bend = (bend - axis * axis.dot(bend)).normalized()
    t = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    return a + axis * t + bend * sqrt(max(0, l1 * l1 - t * t)), a + axis * d


def actor(
    name,
    x,
    y,
    deg,
    pose="stand",
    *,
    seat=0.45,
    yaw=0,
    pitch=0,
    lean=0,
    glasses=True,
    wrists=None,
    ankles=None,
    base=0,
    height=None,
    heads=None
):
    """Angles in degrees, positive pitch looks down. Wrist overrides keyed ±1 in local height units."""
    h, coat, hair, span, waist = CAST[name]
    h = height or h
    skin, jeans, shoe, ink = "dfaa82", "344257", "403735", "242131"
    if name == "Erica":
        jeans = "393539"
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = x, y, base
    root.scale = (h,) * 3
    root.rotation_euler.z = radians(deg)
    root.empty_display_size = 0.03
    root["height_m"] = h
    root["pose"] = pose

    def put(mesh, color, p=(0, 0, 0)):
        o = bpy.data.objects.new(name + " " + mesh.name.split(".")[0], mesh)
        bpy.context.collection.objects.link(o)
        o.parent = root
        o.location = p
        mesh.materials.append(material(color))
        for f in mesh.polygons:
            f.use_smooth = True
        return o

    def oval(p, r, c, rot=None):
        mesh = bpy.data.meshes.new("oval")
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=1)
        bm.to_mesh(mesh)
        bm.free()
        o = put(mesh, c, p)
        o.scale = r
        if rot is not None:
            o.rotation_euler = rot.to_euler()
        return o

    def loft(label, rows, c):
        verts = []
        faces = []
        n = 24
        for j, (center, w, d, rot) in enumerate(rows):
            for i in range(n):
                angle = i * 2 * pi / n
                verts.append(center + rot @ Vector((w * cos(angle), d * sin(angle), 0)))
                if j:
                    k = (j - 1) * n + i
                    m = (j - 1) * n + (i + 1) % n
                    faces.append((k, m, m + n, k + n))
        faces.extend(
            [tuple(reversed(range(n))), tuple(range(len(verts) - n, len(verts)))]
        )
        mesh = bpy.data.meshes.new(label)
        mesh.from_pydata(verts, [], faces)
        return put(mesh, c)

    def tube(a, b, profile, c):
        rot = (b - a).to_track_quat("Z", "Y").to_matrix()
        loft("limb", [(a.lerp(b, t), r, r, rot) for t, r in profile], c)

    def line(a, b, r, c):
        tube(a, b, [(0, r), (1, r)], c)

    assert pose in ("stand", "sit", "floor")
    z = {"stand": 0.511, "sit": seat / h + 0.05, "floor": 0.05}[pose]
    hip = Vector((0, 0, z))
    body = Euler((-radians(lean), 0, 0)).to_matrix()

    def torso(u, v, w):
        return hip + body @ Vector((u, v, w - 0.511))

    loft(
        "jacket",
        [
            (torso(0, 0, t), w, d, body)
            for t, w, d in [
                (0.489, 0.092, 0.058),
                (0.538, 0.094, 0.066),
                (0.614, waist, 0.057),
                (0.714, span - 0.006, 0.069),
                (0.774, span + 0.009, 0.060),
                (0.797, span, 0.048),
                (0.813, 0.037, 0.038),
            ]
        ],
        coat,
    )
    oval(hip, (0.095, 0.068, 0.05), jeans)
    line(torso(0, 0, 0.80), torso(0, 0, 0.908), 0.029, skin)
    if name == "Aaron":
        oval(torso(0, -0.042, 0.787), (0.084, 0.049, 0.037), coat, body)
    face = body @ Euler((-radians(pitch), 0, radians(yaw))).to_matrix()

    body_parts = set(root.children)

    def head(u, v, w):
        return torso(0, 0, 0.90) + face @ Vector((u, v + 0.013, w - 0.90))

    loft(
        "face",
        [
            (head(0, v, t), w, d, face)
            for t, v, w, d in [
                (1 - 1 / 7.5, 0.024, 0.014, 0.018),
                (0.88, 0.01, 0.032, 0.036),
                (0.917, 0, 0.043, 0.053),
                (0.946, 0, 0.044, 0.054),
                (0.978, 0, 0.038, 0.042),
                (0.99, 0, 0.022, 0.028),
            ]
        ],
        skin,
    )
    oval(head(0, -0.006, 0.962), (0.049, 0.058, 0.038), hair, face)
    oval(head(0, -0.035, 0.94), (0.046, 0.029, 0.05), hair, face)
    if name == "Ana":
        oval(head(0, -0.063, 0.92), (0.034, 0.031, 0.032), hair, face)
    if name == "Erica":
        for i in range(6):
            tube(
                head(0, -0.055 + i * 0.018, 0.969),
                head(0, -0.081 + i * 0.02, 1.011 + i * 0.003),
                [(0, 0.019), (1, 0.001)],
                hair,
            )
    if name == "Pirindiel":
        for s in (-1, 1):
            oval(head(0.04 * s, -0.018, 0.894), (0.016, 0.035, 0.082), hair, face)
    oval(head(0, 0.052, 0.911), (0.007, 0.011, 0.012), skin, face)
    line(head(-0.011, 0.048, 0.894), head(0.011, 0.048, 0.894), 0.001, "995845")
    for s in (-1, 1):
        oval(head(s * 0.044, 0, 0.915), (0.006, 0.01, 0.013), skin, face)
        oval(head(s * 0.018, 0.049, 0.929), (0.004, 0.003, 0.003), ink, face)
        line(head(s * 0.009, 0.054, 0.94), head(s * 0.028, 0.046, 0.939), 0.0018, hair)
        if name == "Aaron" and glasses:
            for t in [0.917, 0.941]:
                line(head(s * 0.004, 0.056, t), head(s * 0.04, 0.052, t), 0.0017, ink)
            for u, v in [(0.004, 0.056), (0.04, 0.052)]:
                line(head(s * u, v, 0.917), head(s * u, v, 0.941), 0.0017, ink)
            line(head(s * 0.04, 0.052, 0.937), head(s * 0.046, 0, 0.929), 0.0017, ink)
            line(head(0, 0.056, 0.934), head(s * 0.004, 0.056, 0.934), 0.0017, ink)

    # Scale the entire head about the crown, keeping the skeleton unchanged.
    ratio = heads or {"Aaron": 6.2, "Ana": 6.1, "Erica": 7.5, "Pirindiel": 6.95}.get(
        name, 7.5
    )
    scale = 7.5 / ratio
    crown = head(0, 0, 1)
    for obj in set(root.children) - body_parts:
        obj.location = crown + (obj.location - crown) * scale
        obj.scale *= scale
    root["heads"] = ratio
    for s in (-1, 1):
        a = hip + Vector((s * 0.05, 0, 0))
        if pose == "stand":
            k = Vector((s * 0.05, 0, 0.276))
            f = Vector((s * 0.05, 0, 0.045))
            if ankles and s in ankles:
                k, f = joint(a, Vector(ankles[s]), (0, 1, 0), 0.235, 0.231)
        elif pose == "sit":
            # Knees clear the seat; longer shins angle forward.
            kz = min(z, 0.276)
            k = Vector((s * 0.05, sqrt(0.235**2 - (z - kz) ** 2), kz))
            f = Vector(
                (s * 0.05, k.y + sqrt(max(0, 0.231**2 - (kz - 0.045) ** 2)), 0.045)
            )
        else:
            k, f = joint(
                a,
                Vector((-s * 0.076, 0.208 + s * 0.025, 0.035)),
                (s, 0, 0.23),
                0.235,
                0.231,
            )
        assert abs((a - k).length - 0.235) < 1e-5 and abs((f - k).length - 0.231) < 1e-5
        tube(a, k, [(0, 0.049), (0.25, 0.05), (0.67, 0.041), (1, 0.032)], jeans)
        oval(k, (0.033,) * 3, jeans)
        tube(k, f, [(0, 0.032), (0.32, 0.034), (0.83, 0.023), (1, 0.024)], jeans)
        rot = Euler((0, 0, s * 1.72 if pose == "floor" else s * 0.10)).to_matrix()
        oval(
            f + rot @ Vector((0, 0.037, -0.014 if pose == "floor" else -0.022)),
            (0.031, 0.077, 0.023),
            shoe,
            rot,
        )
        shoulder = torso(s * span, 0, 0.779)
        if pose == "stand":
            goal = shoulder + Vector((s * 0.021, 0.035, -0.33))
        elif pose == "sit":
            goal = hip + Vector((s * 0.061, 0.158, 0.063))
        else:
            goal = hip + Vector((s * 0.138, 0.162, 0.105))
        if wrists and s in wrists:
            goal = Vector(wrists[s])
        elbow, wrist = joint(shoulder, goal, (s * 0.36, -1, -0.55), 0.182, 0.148)
        oval(shoulder, (0.032, 0.035, 0.032), coat, body)
        tube(shoulder, elbow, [(0, 0.032), (0.32, 0.033), (1, 0.025)], coat)
        oval(elbow, (0.025,) * 3, coat)
        tube(elbow, wrist, [(0, 0.025), (0.25, 0.027), (1, 0.018)], coat)
        direction = (wrist - elbow).normalized()
        if pose != "stand" and not (wrists and s in wrists):
            direction = Vector((-0.38 * s, 0.88, -0.36)).normalized()
        oval(
            wrist + direction * 0.04,
            (0.019, 0.014, 0.05),
            skin,
            direction.to_track_quat("Z", "Y").to_matrix(),
        )
    return root
