import sys
from math import radians as rd
from pathlib import Path

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1 :]
wide = int(argv[0])

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 22 if wide <= 1152 else 48
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 5
scene.cycles.adaptive_threshold = 0.018
scene.render.resolution_x = wide
scene.render.resolution_y = round(wide * 0.444)
scene.render.resolution_percentage = 100
scene.render.film_transparent = False
scene.render.image_settings.file_format = "PNG"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = -0.26
try:
    pref = bpy.context.preferences.addons["cycles"].preferences
    pref.compute_device_type = "OPTIX"
    pref.get_devices()
    for d in pref.devices:
        d.use = d.type == "OPTIX"
        print("Device", d.name, d.type, d.use)
    if any(d.use for d in pref.devices):
        scene.cycles.device = "GPU"
except (AttributeError, KeyError, RuntimeError, TypeError) as e:
    print(e)
scene.world = bpy.data.worlds.new("Softbox")
scene.world.use_nodes = True
world = scene.world.node_tree.nodes.get("Background")
world.inputs[0].default_value = (0.79, 0.86, 1, 1)
world.inputs[1].default_value = 0.33


def material(name, col, rough, texture=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    tree = m.node_tree
    p = tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*col, 1)
    p.inputs["Roughness"].default_value = rough
    if texture:
        coord = tree.nodes.new("ShaderNodeTexCoord")
        n = tree.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 21.0
        n.inputs["Roughness"].default_value = 0.72
        n.inputs["Detail"].default_value = 2.0
        b = tree.nodes.new("ShaderNodeBump")
        b.inputs["Strength"].default_value = 0.155
        b.inputs["Distance"].default_value = 0.015
        tree.links.new(coord.outputs["Object"], n.inputs[0])
        tree.links.new(n.outputs["Fac"], b.inputs["Height"])
        tree.links.new(b.outputs[0], p.inputs["Normal"])
    return m


def point(o, t):
    o.rotation_euler = (Vector(t) - o.location).to_track_quat("-Z", "Y").to_euler()


def light(name, loc, color, power, w, h, t=(0, 0, 2)):
    d = bpy.data.lights.new(name, "AREA")
    d.energy = power
    d.shape = "RECTANGLE"
    d.size = w
    d.size_y = h
    d.color = color
    obj = bpy.data.objects.new(name, d)
    scene.collection.objects.link(obj)
    obj.location = Vector(loc) * 8
    d.energy *= 64
    d.size *= 8
    d.size_y *= 8
    point(obj, t)


light("box", (-24, -13, 40), (1, 0.948, 0.865), 24600, 23, 32)
light("strip", (-14, 30, 16), (0.82, 0.94, 1), 16000, 32, 11)
light("fill", (30, -10, 16), (0.78, 0.90, 1), 6800, 17, 28)
light("card", (-34, 4, 9), (0.95, 1, 1), 4700, 21, 17)

floor = material("Matte", (0.35, 0.39, 0.397), 0.84)
bpy.ops.mesh.primitive_plane_add(size=2000, location=(0, 0, -0.004))
bpy.context.object.data.materials.append(floor)
jade = material("Laguna", (0.016, 0.175, 0.21), 0.401, True)
mint = material("Sage", (0.27, 0.438, 0.406), 0.37, True)
ROOT = Path(__file__).resolve().parents[1]
ROWS = [
    [1] * 13 + [2],
    [1.5] + [1] * 12 + [1.5],
    [1.75] + [1] * 11 + [2.25],
    [2.25] + [1] * 10 + [2.75],
    [1.25] * 3 + [6.25] + [1.25] * 4,
]
cream = material("Ivory", (0.83, 0.81, 0.721), 0.42, True)
sherbet = material("Mandarin", (0.90, 0.185, 0.044), 0.415, True)
mid = material("Petrol", (0.008, 0.083, 0.103), 0.41, True)
templates = {}


def keycap(u, x, y, mat):
    if u not in templates:
        bpy.ops.wm.stl_import(filepath=str(ROOT / "stl" / f"YLO-{u:g}U.stl"))
        o = bpy.context.object
        bpy.ops.object.shade_smooth_by_angle(angle=rd(33))
        o.data.materials.append(mat)
        templates[u] = o
    else:
        o = templates[u].copy()
        scene.collection.objects.link(o)
    o.material_slots[0].link = "OBJECT"
    o.material_slots[0].material = mat
    o.location = (x, y, 0)


for i, row in enumerate(ROWS):
    x = -7.5
    for j, u in enumerate(row):
        mat = cream if u == 1 else mint
        if i == 0 and j == 0:
            mat = sherbet
        if u in (2.25, 2.75, 2, 6.25):
            mat = jade
        if u == 2.25 and i == 2:
            mat = mid
        keycap(u, (x + u / 2) * 19.05, (2 - i) * 19.05, mat)
        x += u
camloc = (52, -270, 354)
target = (0, 0, 3)
width = 326
bpy.ops.object.camera_add(location=camloc)
cam = scene.camera = bpy.context.object
cam.data.type = "ORTHO"
cam.data.ortho_scale = width
cam.data.clip_end = 2000
point(cam, target)
scene.render.filepath = str(ROOT / "docs" / "YLO-ANSI60.jpg")
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 97
bpy.ops.render.render(write_still=True)
