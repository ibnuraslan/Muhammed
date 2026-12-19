"""Kitbash Hollow Beast C toward the final brief, to make an image_to_model input / proportion guide.
blender -b -P kitbash_beast_c.py -- <beast_c.glb> <out_dir>
Soft-falloff scales: heavier shoulders, much bigger hands and feet, slightly thicker forearms/shins;
adds emissive eye orbs in the mask sockets, crest discs on the wrist cuffs and a cloth bandage on one finger.
Coordinates are in metres for the creature scaled to 30 m, facing -Y (front camera at -Y).
"""
import bpy, sys, math
import numpy as np
from mathutils import Vector

glb, out = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=glb)
meshes = [o for o in sc.objects if o.type == "MESH"]
bpy.ops.object.select_all(action="DESELECT")
for o in sc.objects:
    o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
# unparent keeping transform, join meshes
for o in meshes:
    mw = o.matrix_world.copy()
    o.parent = None
    o.matrix_world = mw
for o in [o for o in sc.objects if o.type != "MESH"]:
    bpy.data.objects.remove(o)
bpy.ops.object.select_all(action="DESELECT")
for o in meshes:
    o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
if len(meshes) > 1:
    bpy.ops.object.join()
ob = bpy.context.object
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
me = ob.data
n = len(me.vertices)
co = np.empty(n * 3)
me.vertices.foreach_get("co", co)
co = co.reshape(-1, 3)
mn, mx = co.min(0), co.max(0)
s = 30.0 / (mx[2] - mn[2])
cen = (mn + mx) / 2
co = (co - [cen[0], cen[1], mn[2]]) * s
# rotate -90 deg about Z (model faces +X; make it face -Y)
x, y = co[:, 0].copy(), co[:, 1].copy()
co[:, 0], co[:, 1] = y, -x


def bulge(c, R, k, axes=(1, 1, 1)):
    global co
    c = np.array(c, float)
    d = np.linalg.norm(co - c, axis=1)
    w = np.clip(1 - d / R, 0, 1)
    w = w * w * (3 - 2 * w)
    f = 1 + (k - 1) * w
    co = c + (co - c) * (1 + (f[:, None] - 1) * np.array(axes, float))


# shoulders: widen outward and up a little, heavier mass
for sx in (-1, 1):
    bulge([sx * 5.3, 0, 23.6], 6.0, 1.5)
    bulge([sx * 8.2, 0, 13.5], 4.0, 1.35, (1, 1, 0.3))      # forearm thickness
    bulge([sx * 4.2, 0, 6.0], 3.5, 1.25, (1, 1, 0.3))       # shins
# chest broaden slightly (keeps hollow read)
bulge([0, 0, 21.5], 6.0, 1.12, (1, 1, 0.2))
# hands (left of frame x<0, right x>0)
bulge([-9.0, 0, 8.0], 4.0, 1.9)
bulge([10.4, 0, 8.0], 4.0, 1.9)
# feet: scale about ground point so soles stay on z=0
bulge([-4.7, -0.5, 0.0], 3.2, 1.8, (1, 1, 0.6))
bulge([3.6, -0.5, 0.0], 3.2, 1.8, (1, 1, 0.6))
co[:, 2] -= co[:, 2].min()
me.vertices.foreach_set("co", co.ravel())
me.update()


def mat_emit(name, col, st):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value = (*col, 1)
    e.inputs[1].default_value = st
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


def mat_flat(name, col, rough=0.8, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m


dg = bpy.context.evaluated_depsgraph_get()


def hit_front(x, z, y0=-200):
    ok, loc, nor, idx, o, _ = sc.ray_cast(dg, Vector((x, y0, z)), Vector((0, 1, 0)))
    return loc if ok else None


# eyes: find socket depth by ray cast at the socket centres measured on the front render, scaled for the bulge
eye = mat_emit("beast_eye", (1.0, 0.55, 0.15), 4)
for ex, ez in ((-0.75, 27.05), (1.0, 27.05)):
    h = hit_front(ex, ez)
    y = (h.y + 0.25) if h else -2.0
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.42, location=(ex, y, ez), segments=24, ring_count=12)
    bpy.ops.object.shade_smooth()
    bpy.context.object.data.materials.append(eye)
    bpy.context.object.name = "eye"

ADD_PROPS = "--props" in sys.argv
# crest discs on the wrist cuffs (cuff positions from the front render, moved out with the hand bulge)
iron = mat_flat("iron_rust", (0.32, 0.16, 0.08), 0.7, 0.6)
for cx, cz in (((-8.6, 11.8), (10.2, 11.8)) if ADD_PROPS else ()):
    h = hit_front(cx, cz)
    y = (h.y - 0.05) if h else -2.0
    bpy.ops.mesh.primitive_cylinder_add(radius=0.85, depth=0.25, location=(cx, y, cz), rotation=(math.pi / 2, 0, 0))
    disc = bpy.context.object
    disc.data.materials.append(iron)
    # crest relief: two gate leaves + half sun + 7 rays (coarse, reads at review scale)
    for gx in (-0.2, 0.2):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(cx + gx, y - 0.16, cz - 0.2))
        b = bpy.context.object
        b.scale = (0.36, 0.08, 0.6)
        b.data.materials.append(iron)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.28, depth=0.08, location=(cx, y - 0.16, cz + 0.2),
                                        rotation=(math.pi / 2, 0, 0))
    bpy.context.object.data.materials.append(iron)
    for i in range(7):
        a = math.radians(15 + i * 25)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(cx + math.cos(a) * 0.48, y - 0.16, cz + 0.2 + math.sin(a) * 0.48),
                                        rotation=(0, -a, 0))
        r = bpy.context.object
        r.scale = (0.22, 0.06, 0.05)
        r.data.materials.append(iron)

# bandage on a finger of the creature's right hand (screen left)
if ADD_PROPS:
  cloth = mat_flat("bandage", (0.62, 0.58, 0.5), 0.95)
  h = hit_front(-9.6, 5.6)
  y = h.y + 0.4 if h else -1.0
  bpy.ops.mesh.primitive_cylinder_add(radius=0.5, depth=1.2, location=(-9.6, y, 5.6), rotation=(0, math.radians(15), 0))
  bpy.context.object.data.materials.append(cloth)

bpy.ops.export_scene.gltf(filepath=out + "/beast_c_kitbash.glb", export_format="GLB")
print("KITBASH_DONE", n)
