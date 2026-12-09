"""Render the soldier's x-ray film (the texture on the tent lightbox) from the x-ray island of a stage-A build.
blender -b a.blend --python 00_xray_film.py -- <out.png>
A front orthographic view of the skull with the bullet lodged, in an x-ray look: bones glow white at their silhouettes,
the bullet is solid white, the background black."""
import bpy, sys
from mathutils import Vector
out = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
O = bpy.data.objects
XR = O["XR_Root"]; W0 = XR.matrix_world.translation.copy()
keep = {"XR_SkullWhole"}
before = set(O)
bpy.ops.import_scene.gltf(filepath="/tmp/claude-0/s/585996970075/scratchpad/glb/skull.glb" if len(sys.argv) < sys.argv.index("--") + 3 else sys.argv[sys.argv.index("--") + 2])
new = [o for o in O if o not in before]
ms = [o for o in new if o.type == 'MESH']
for o in ms:
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
for o in [o for o in new if o.type != 'MESH']: bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.object.select_all(action='DESELECT')
for o in ms: o.select_set(True)
bpy.context.view_layer.objects.active = ms[0]; bpy.ops.object.join(); SW = bpy.context.active_object; SW.name = "XR_SkullWhole"
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
SW.data.transform(__import__("mathutils").Matrix.Scale(0.0113, 4)); SW.location = XR.matrix_world.translation
for o in O:
    if o.type in ('MESH', 'CURVE', 'LIGHT'): o.hide_render = o.name not in keep
# x-ray material: emission by facing (rims bright), slightly bluish-white
m = bpy.data.materials.new("M_XrayLook"); m.use_nodes = True; nt = m.node_tree
for n in list(nt.nodes):
    if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 0.06; mr.inputs["To Max"].default_value = 0.75
em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.9, 0.95, 1.0, 1)
tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
nt.links.new(lw.outputs["Facing"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], mx.inputs["Fac"])
nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
for n in keep:
    o = O[n]; o.data.materials.clear(); o.data.materials.append(m)
# the lodged bullet: a solid white copy at the lodge point
bul = O["XR_Bullet"]; b2 = bul.copy(); b2.data = bul.data.copy(); sc.collection.objects.link(b2); b2.hide_render = False
mb = bpy.data.materials.new("M_XrayBullet"); mb.use_nodes = True; nt = mb.node_tree
for n in list(nt.nodes):
    if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
e2 = nt.nodes.new("ShaderNodeEmission"); e2.inputs["Strength"].default_value = 3.0; nt.links.new(e2.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
b2.data.materials.clear(); b2.data.materials.append(mb)
L = Vector(sc["XR_LODGE"]); b2.parent = None; b2.location = W0 + L + Vector((0, 0, -0.01)); b2.rotation_euler = (0.6, 0, 0.2); b2.scale = (1.1, 1.1, 1.1)
w = bpy.data.worlds.new("XW"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs["Color"].default_value = (0, 0, 0, 1)
cam = bpy.data.objects.new("XC", bpy.data.cameras.new("XC")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 0.25
cam.location = W0 + Vector((0, -1.0, 0.03)); cam.rotation_euler = (1.5708, 0, 0)
r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 560, 700, 100
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
r.engine = 'CYCLES'; sc.cycles.samples = 16; r.filepath = out; r.image_settings.file_format = 'PNG'
r.film_transparent = False
bpy.ops.render.render(write_still=True)
print("XRAY_FILM", out)
