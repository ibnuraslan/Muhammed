"""PaperclipHouse_v004: one continuous camera, no hard cuts. blender -b in.blend --python 13_transitions.py -- timing.json out.blend

The v003 camera hard-cut at every shot boundary. Every boundary now gets an in-camera transition of at most 0.25 s:
- Same set (S01>S02, S08>S09, S10>S11, S11>S13, S21>S22, S26>S27, S27>S28): a WHIP PAN. Over the 5 frames before the
  boundary the camera yaws away (4, 12, 26, 44, 62 deg) and the new framing arrives from the other side, still turning
  the same way (-62 ... -4 deg), so the change of set-up happens while the lens points away. Max 20 deg per frame
  inside each half (rule: at most 60 deg per frame).
- New set: a WHITE FLASH. A camera-locked white emission card ramps up over 4 frames, is fully white for 2 frames
  around the boundary and fades out over 4 frames (10 frames = 0.17 s). It is hidden (render and viewport keyed
  together) whenever it is not in use, so it never blocks rays.
Keys outside these 10-frame windows are untouched; nothing is retimed.
"""
import bpy, sys, json, math
from mathutils import Matrix, Vector
a = sys.argv[sys.argv.index("--") + 1:]
T = json.load(open(a[0])); OUT = a[1]
sc = bpy.context.scene; cam = sc.camera; O = bpy.data.objects
SAME_SET = {"S02", "S09", "S11", "S13", "S22", "S27", "S28"}          # shots that start in the set of the shot before
bounds = sorted((v[0], k) for k, v in T.items() if v[0] > 1)

def fcs(idb):
    ad = idb.animation_data; act = ad.action
    if hasattr(act, "fcurves"): return list(act.fcurves)
    return [fc for l in act.layers for s in l.strips for b in s.channelbags for fc in b.fcurves]

def cam_matrix(f):
    sc.frame_set(f); return cam.matrix_world.copy()

def key_cam(f, M):
    cam.matrix_world = M
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)

# ---- whip pans
WHIP_OUT = [4, 12, 26, 44, 62]
for b, k in bounds:
    if k not in SAME_SET: continue
    base = {f: cam_matrix(f) for f in range(b - 5, b + 5)}
    for i, f in enumerate(range(b - 5, b)):
        ang = math.radians(WHIP_OUT[i]); M = base[f]
        R = Matrix.Translation(M.translation) @ Matrix.Rotation(-ang, 4, 'Z') @ Matrix.Translation(-M.translation)
        key_cam(f, R @ M)
    for i, f in enumerate(range(b, b + 5)):
        ang = math.radians(-WHIP_OUT[::-1][i]); M = base[f]
        R = Matrix.Translation(M.translation) @ Matrix.Rotation(-ang, 4, 'Z') @ Matrix.Translation(-M.translation)
        key_cam(f, R @ M)
    print("WHIP", k, b - 5, b + 4)
for fc in fcs(cam):
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

# ---- white flash card (camera-locked)
me = bpy.data.meshes.new("FlashCard"); s = 0.2
me.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)])
card = O.new("FlashCard", me) if False else bpy.data.objects.new("FlashCard", me)
sc.collection.objects.link(card); card.parent = cam; card.location = (0, 0, -0.013)
card.visible_shadow = False; card.visible_diffuse = False; card.visible_glossy = False
card.visible_transmission = False; card.visible_volume_scatter = False
m = bpy.data.materials.new("FlashWhite"); m.use_nodes = True; nt = m.node_tree
for n in list(nt.nodes): nt.nodes.remove(n)
o = nt.nodes.new("ShaderNodeOutputMaterial"); mx = nt.nodes.new("ShaderNodeMixShader")
tr = nt.nodes.new("ShaderNodeBsdfTransparent"); em = nt.nodes.new("ShaderNodeEmission")
em.inputs["Color"].default_value = (1, 1, 1, 1); em.inputs["Strength"].default_value = 6.0
nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
me.materials.append(m)
fac = mx.inputs["Fac"]
def key_flash(f, v):
    fac.default_value = v; fac.keyframe_insert("default_value", frame=f)
    hide = v <= 0.0
    card.hide_render = hide; card.hide_viewport = hide
    card.keyframe_insert("hide_render", frame=f); card.keyframe_insert("hide_viewport", frame=f)
key_flash(1, 0.0)
RAMP = [(-5, 0.0), (-4, 0.30), (-3, 0.55), (-2, 0.80), (-1, 1.0), (0, 1.0), (1, 0.75), (2, 0.50), (3, 0.28), (4, 0.10), (5, 0.0)]
for b, k in bounds:
    if k in SAME_SET: continue
    for d, v in RAMP: key_flash(b + d, v)
    print("FLASH", k, b - 4, b + 4)
for fc in list(fcs(card)) + (fcs(m.node_tree) if m.node_tree.animation_data else []):
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("TRANSITIONS saved", OUT)
