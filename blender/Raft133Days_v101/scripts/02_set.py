# C23 Raft133Days: build the set (sky, sea, raft, props, Leo) -> set.blend
# blender -b --factory-startup --python 02_set.py -- out.blend
import bpy, sys, math, os
from mathutils import Vector, Matrix, Euler
R = math.radians
OUT = sys.argv[sys.argv.index("--") + 1]
ROOT = "/home/user/Muhammed/blender/Raft133Days_v101"
MOD = ROOT + "/assets/models/"
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def hexcol(h, a=1.0):
    h = h.lstrip("#"); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*lin, a)

def coll(name):
    c = bpy.data.collections.new(name); sc.collection.children.link(c); return c

def import_glb(path, name, col, target_size=None, axis=None):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:   # an imported node may already carry the root's name (e.g. 'Knife'): keep the name for the root
        if o.name == name: o.name = name + '_gltf'
    root = bpy.data.objects.new(name, None); col.objects.link(root)
    for o in new:
        for c in o.users_collection: c.objects.unlink(o)
        col.objects.link(o)
        if o.parent is None: o.parent = root
    bpy.context.view_layer.update()
    for o in [o for o in new if o.name.startswith('Icosphere')]:
        new.remove(o); bpy.data.objects.remove(o)
    ms = [o for o in new if o.type == 'MESH']
    pts = [o.matrix_world @ Vector(c) for o in ms for c in o.bound_box]
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    if target_size:
        dim = (mx - mn)[axis] if axis is not None else max(mx - mn)
        s = target_size / dim; root.scale = (s, s, s)
        # recentre: bbox centre to origin, bottom at z=0
        for o in new:
            if o.parent is root: o.location -= Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))
    return root, new

# ---------------- render settings (final) ----------------
r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.frame_start = 1; sc.frame_end = 3450
r.engine = 'CYCLES'; sc.cycles.samples = 128; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 6; sc.cycles.transmission_bounces = 6; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - High Contrast'   # Punchy could not pass the style gate (no highlights); see SETTINGS.md
sc.view_settings.exposure = 0.15
# light S-curve grade (contrast; style gate) on top of AgX Punchy
sc.view_settings.use_curve_mapping = False   # a scene-linear S-curve only darkened the mids
_c = sc.view_settings.curve_mapping.curves[3]
_c.points.new(0.25, 0.20); _c.points.new(0.75, 0.80); sc.view_settings.curve_mapping.update()
r.use_motion_blur = True; r.motion_blur_shutter = 0.35
sc.render.film_transparent = False

# ---------------- sky: approved gradient, no clouds ----------------
w = bpy.data.worlds.new("SkyGradient"); sc.world = w; w.use_nodes = True
nt = w.node_tree; N = nt.nodes; L = nt.links; N.clear()
tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ")
L.new(tc.outputs["Generated"], sep.inputs[0])
mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = 0.0; mr.inputs[2].default_value = 0.75
L.new(sep.outputs["Z"], mr.inputs[0])
ramp = N.new("ShaderNodeValToRGB"); cr = ramp.color_ramp
# inputs calibrated through AgX Punchy (calib: #00B0FF x2.56 -> ~#83B9DB, #008BFF x1.21 -> ~#2684C4),
# the closest AgX can get to the approved #5CCFF5 -> #0E8FCF
cr.elements[0].position = 0.0; cr.elements[0].color = hexcol("#00B0FF")
cr.elements[1].position = 1.0; cr.elements[1].color = hexcol("#008BFF")
cr.interpolation = 'EASE'
L.new(mr.outputs[0], ramp.inputs[0])
bg = N.new("ShaderNodeBackground")
L.new(ramp.outputs[0], bg.inputs[0])
ms_ = N.new("ShaderNodeMapRange"); ms_.inputs[3].default_value = 2.56; ms_.inputs[4].default_value = 1.21
L.new(mr.outputs[0], ms_.inputs[0]); L.new(ms_.outputs[0], bg.inputs[1])
# lighting contribution: a softer, brighter fill so skin is not tinted deep blue
bg2 = N.new("ShaderNodeBackground"); bg2.inputs[0].default_value = hexcol("#BFE6F5"); bg2.inputs[1].default_value = 0.6
lp = N.new("ShaderNodeLightPath"); mix = N.new("ShaderNodeMixShader")
L.new(lp.outputs["Is Camera Ray"], mix.inputs[0]); L.new(bg2.outputs[0], mix.inputs[1]); L.new(bg.outputs[0], mix.inputs[2])
out = N.new("ShaderNodeOutputWorld"); L.new(mix.outputs[0], out.inputs[0])

# ---------------- lights ----------------
LC = coll("Lights")
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN')); LC.objects.link(sun)
sun.data.energy = 8.0; sun.data.specular_factor = 1.0; sun.data.angle = R(1.5); sun.data.color = hexcol("#FFF2DE")[:3]
sun.rotation_euler = (R(38), 0, R(125))   # key from Leo's front-left (he faces +X)

# ---------------- sea ----------------
SEA = coll("Sea")
bpy.ops.mesh.primitive_plane_add(size=1)
sea = bpy.context.object; sea.name = "SeaSurface"
for c in sea.users_collection: c.objects.unlink(sea)
SEA.objects.link(sea)
# a deep slab of water: top surface + walls + floor, so refraction/absorption read as real water
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.extrude_region_move(TRANSFORM_OT_translate={"value": (0, 0, -1)})
bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.object.mode_set(mode='OBJECT')
sea.scale = (3000, 3000, 8); sea.location = (0, 0, 0)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
sub = sea.modifiers.new("sub", 'SUBSURF'); sub.levels = sub.render_levels = 0
m = bpy.data.materials.new("Water"); m.use_nodes = True; sea.data.materials.append(m)
nt = m.node_tree; N = nt.nodes; L = nt.links
P = N["Principled BSDF"]
P.inputs["Base Color"].default_value = hexcol("#14B8C8")
P.inputs["Roughness"].default_value = 0.04
P.inputs["IOR"].default_value = 1.333
P.inputs["Transmission Weight"].default_value = 0.9
# ripples: two noise layers -> bump (animated with W from keyed value, retime-safe)
tco = N.new("ShaderNodeTexCoord")
mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.9, 1.3, 1.0)
L.new(tco.outputs["Object"], mp.inputs[0])
n1 = N.new("ShaderNodeTexNoise"); n1.noise_dimensions = '4D'; n1.inputs["Scale"].default_value = 4.0; n1.inputs["Detail"].default_value = 6
n1.inputs["Roughness"].default_value = 0.55
L.new(mp.outputs[0], n1.inputs["Vector"])
wv = N.new("ShaderNodeValue"); wv.name = "WaveTime"; wv.label = "WaveTime"
L.new(wv.outputs[0], n1.inputs["W"])
bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.15; bump.inputs["Distance"].default_value = 0.05
L.new(n1.outputs["Fac"], bump.inputs["Height"]); L.new(bump.outputs[0], P.inputs["Normal"])
vol = N.new("ShaderNodeVolumeAbsorption"); vol.inputs["Color"].default_value = hexcol("#3FE0E8"); vol.inputs["Density"].default_value = 0.22
vsc = N.new("ShaderNodeVolumeScatter"); vsc.inputs["Color"].default_value = hexcol("#22C8D8"); vsc.inputs["Density"].default_value = 0.0
vsc.inputs["Anisotropy"].default_value = 0.4
va = N.new("ShaderNodeAddShader"); L.new(vol.outputs[0], va.inputs[0]); L.new(vsc.outputs[0], va.inputs[1])
L.new(va.outputs[0], N["Material Output"].inputs["Volume"])
wv.outputs[0].default_value = 0.0
wv.outputs[0].keyframe_insert("default_value", frame=1)
wv.outputs[0].default_value = 3450 / 60 * 0.12
wv.outputs[0].keyframe_insert("default_value", frame=3450)
for fc in m.node_tree.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
    for k in fc.keyframe_points: k.interpolation = 'LINEAR'
sea.visible_shadow = False   # let the sun light the fish under water (no caustics)
# opaque teal sea floor inside the slab: rays never leave through the slab bottom (that showed as a bright blob)
bpy.ops.mesh.primitive_plane_add(size=6000, location=(0, 0, -6.0)); flo = bpy.context.object; flo.name = "SeaFloor"
for c in flo.users_collection: c.objects.unlink(flo)
SEA.objects.link(flo)
fm_ = bpy.data.materials.new("SeaFloor"); fm_.use_nodes = True; pf = fm_.node_tree.nodes["Principled BSDF"]
pf.inputs["Base Color"].default_value = (0.0, 0.0, 0.0, 1); pf.inputs["Roughness"].default_value = 1.0
pf.inputs["Emission Color"].default_value = (0.02, 0.30, 0.36, 1); pf.inputs["Emission Strength"].default_value = 0.8   # unlit: no raft shadow on the floor
flo.data.materials.append(fm_)

# ---------------- raft ----------------
RAFT = coll("Raft")
raft, rnew = import_glb(MOD + "raft.glb", "Raft", RAFT, target_size=3.0, axis=1)
raft.location = (0, 0, -0.07)   # logs float, tops ~0.07 above water
bpy.context.view_layer.update()
# deck height probe: highest raft vertex near centre
top = -9
for o in rnew:
    if o.type != 'MESH': continue
    for v in o.data.vertices:
        p = o.matrix_world @ v.co
        if abs(p.x) < 0.6 and abs(p.y) < 0.6: top = max(top, p.z)
print("DECK_TOP", top)
sc["deck"] = top

# ---------------- props ----------------
PC = coll("Props")
def prop(fn, name, size, axis=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    o, new = import_glb(MOD + fn, name, PC, target_size=size, axis=axis)
    o.location = loc; o.rotation_euler = rot
    return o, new
torch, _ = prop("flashlight.glb", "Torch", 0.19, 1, (0.3, -0.8, top + 0.03))
tin, _ = prop("watertin.glb", "WaterTin", 0.34, 2, (-0.45, -0.75, top))
knife, _ = prop("knife.glb", "Knife", 0.22, 0, (0.30, -0.36, top + 0.005), (0, 0, 0.3))
fish_s, _ = prop("smallfish.glb", "SmallFish", 0.16, 1, (0, 0, -3))
tuna, _ = prop("tuna.glb", "Tuna", 0.95, 1, (6, 0, -2.5))
gull, gnew = prop("gull_fly.glb", "Gull", 1.0, 1, (8, 8, 8))
gstand, _ = prop("gull_stand.glb", "GullStand", 0.42, 2, (9, 9, 9))
shark, snew = prop("shark.glb", "Shark", 1.8, 1, (8, -6, -0.5))
ship, _ = prop("cargoship.glb", "CargoShip", 125, 0, (-60, 420, 0))
boat, bnew = prop("fishingboat.glb", "RescueBoat", 9.0, 0, (30, 30, 0))
fisher = None

# ---------------- Leo ----------------
with bpy.data.libraries.load(ROOT + "/assets/leo_rig.blend") as (src, dst):
    dst.objects = [n for n in src.objects if n in ("LeoRig", "Leo.body")]
LEO = coll("Leo")
for o in dst.objects: LEO.objects.link(o)
body = bpy.data.objects["Leo.body"]; rig = bpy.data.objects["LeoRig"]
# warm the tee: shift the navy tee to a strong orange-red (texture hue mask, face/skin untouched)
mat = body.data.materials[0]; nt = mat.node_tree; N = nt.nodes; L = nt.links
P = [n for n in N if n.type == 'BSDF_PRINCIPLED'][0]
src_link = P.inputs["Base Color"].links[0]; tex_out = src_link.from_socket
hsv = N.new("ShaderNodeSeparateColor"); hsv.mode = 'HSV'; L.new(tex_out, hsv.inputs[0])
# mask: hue in blue range (0.55-0.72) and value low-ish (the navy tee)
def mr_(a, b, c, d):
    n = N.new("ShaderNodeMapRange"); n.inputs[1].default_value = a; n.inputs[2].default_value = b
    n.inputs[3].default_value = c; n.inputs[4].default_value = d; n.clamp = True; return n
# tee region from the rest-pose geometry (torso + sleeves), minus skin-coloured texels
import numpy as np
me = body.data; co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
ax = np.abs(co[:, 0]); z = co[:, 2]
reg = ((z > 0.97) & (z < 1.585) & ((ax < 0.17) | (z > 1.255))).astype(np.float32)
at = me.attributes.new("TeeMask", 'FLOAT', 'POINT'); at.data.foreach_set("value", reg)
an = N.new("ShaderNodeAttribute"); an.attribute_name = "TeeMask"
sk1 = mr_(0.10, 0.16, 1, 0); L.new(hsv.outputs[0], sk1.inputs[0])        # hue <0.13 (skin/orange)
sk2 = mr_(0.18, 0.30, 0, 1); L.new(hsv.outputs[1], sk2.inputs[0])        # saturated
skin = N.new("ShaderNodeMath"); skin.operation = 'MULTIPLY'; L.new(sk1.outputs[0], skin.inputs[0]); L.new(sk2.outputs[0], skin.inputs[1])
nsk = N.new("ShaderNodeMath"); nsk.operation = 'SUBTRACT'; nsk.inputs[0].default_value = 1.0; L.new(skin.outputs[0], nsk.inputs[1])
mu2 = N.new("ShaderNodeMath"); mu2.operation = 'MULTIPLY'; L.new(an.outputs["Fac"], mu2.inputs[0]); L.new(nsk.outputs[0], mu2.inputs[1])
# new colour keeps the fabric shading: value * orange-red
vm = mr_(0.0, 0.8, 0.55, 0.85); L.new(hsv.outputs[2], vm.inputs[0])
tint = N.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'; tint.inputs[0].default_value = 1.0
tint.inputs[6].default_value = (0.0, 0.0, 0.0, 1); tint.inputs[7].default_value = hexcol("#E8501E")
cv = N.new("ShaderNodeCombineColor"); L.new(vm.outputs[0], cv.inputs[0]); L.new(vm.outputs[0], cv.inputs[1]); L.new(vm.outputs[0], cv.inputs[2])
L.new(cv.outputs[0], tint.inputs[6])
fin = N.new("ShaderNodeMix"); fin.data_type = 'RGBA'
L.new(mu2.outputs[0], fin.inputs[0]); L.new(tex_out, fin.inputs[6]); L.new(tint.outputs[2], fin.inputs[7])
L.new(fin.outputs[2], P.inputs["Base Color"])
P.inputs["Specular IOR Level"].default_value = 0.5
# matte cotton on the tee (mask) while skin keeps the texture roughness
rl = P.inputs["Roughness"].links[0].from_socket if P.inputs["Roughness"].links else None
rmx = N.new("ShaderNodeMix"); rmx.data_type = 'FLOAT'; L.new(mu2.outputs[0], rmx.inputs[0])
if rl: L.new(rl, rmx.inputs[2])
else: rmx.inputs[2].default_value = P.inputs["Roughness"].default_value
rmx.inputs[3].default_value = 0.85; L.new(rmx.outputs[0], P.inputs["Roughness"])
P.inputs["Coat Weight"].default_value = 0.0
sc["leo_mask_note"] = "tee recoloured navy->orange-red via hue mask"

# Adam Shah: the fisherman on the rescue boat (base outfit: grey tee, jeans)
with bpy.data.libraries.load(ROOT + "/assets/adam_rig.blend") as (src, dst):
    dst.objects = [n for n in src.objects if n in ("AdamRig", "Adam.body")]
ADAM = coll("Adam")
for o in dst.objects: ADAM.objects.link(o)
bpy.data.objects["AdamRig"].location = (40, 40, 0)

bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT)
