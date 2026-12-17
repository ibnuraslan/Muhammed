"""Stage 1: cast neutral-face blend -> one light, real-scale mesh with a full facial shape-key set.

blender -b <name>_expressions.blend --python build_base.py -- --landmarks <name>_landmarks.json --out <name>_base.blend
        [--head-ratio 0.18] [--body-ratio 0.07] [--hand-ratio 0.25]

Input is the output of cast/expressions/make_expressions.py (true-neutral head with neutral texture copy).
1. Head shape keys are dropped (the Basis is already the true neutral), head + body are joined and the neck seam welded.
2. Decimated per region (face kept denser, hands denser so fingers keep their shape).
3. New shape keys, all built as deltas from the neutral with the make_expressions Builder:
   BLINK_L, BLINK_R, BROWS_UP, BROWS_DOWN, BROWS_ANGRY, EYES_WIDE, SMILE, FROWN, JAW_OPEN,
   V_A, V_E, V_O, V_M  (L/R = the character's left/right)
4. Moved to real scale (1 unit = 1 m, from the 63 mm pupil distance), feet on z=0, facing -Y (Blender front).
"""
import argparse
import json
import math
import os
import sys

import bpy
import bmesh
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_expressions as mx  # noqa: E402

a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--landmarks", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--name", default="leo")
ap.add_argument("--head-ratio", type=float, default=0.5)
ap.add_argument("--body-ratio", type=float, default=0.07)
ap.add_argument("--hand-ratio", type=float, default=0.25)
args = ap.parse_args(a)
log = mx.log

lmj = json.load(open(args.landmarks))
mm = 1.0 / lmj["mm_per_model_unit"]
fwd = np.array(lmj["forward"], float)
neck_z = lmj["neck_z"]
P_world = np.array(lmj["landmarks_world_neutral"], float)

# ------------------------------------------------------------------ 1. join + weld
for o in list(bpy.data.objects):
    if o.type in ("CAMERA", "LIGHT", "EMPTY"):
        bpy.data.objects.remove(o)
body = next(o for o in bpy.data.objects if o.name.endswith("_BODY"))
head = next(o for o in bpy.data.objects if o.name.endswith("_HEAD"))
mw = head.matrix_world.copy()
head.parent = None
head.matrix_world = mw
if head.data.shape_keys:
    head.shape_key_clear()          # Basis = true neutral stays as the mesh
bpy.ops.object.select_all(action="DESELECT")
for o in (head, body):
    o.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
obj = body
obj.name = f"{args.name}_mesh"
obj.data.name = f"{args.name}_mesh"
log("joined verts", len(obj.data.vertices))

bm = bmesh.new()
bm.from_mesh(obj.data)
seam_z = min(v.co.z for v in bm.verts if v.co.z > neck_z - 0.06 and v.is_boundary) if any(v.is_boundary for v in bm.verts) else None
band = [v for v in bm.verts if v.is_boundary]
log("boundary verts before weld", len(band))
bmesh.ops.remove_doubles(bm, verts=band, dist=1e-6)
log("boundary verts after weld", sum(1 for v in bm.verts if v.is_boundary))
bm.to_mesh(obj.data)
bm.free()

# ------------------------------------------------------------------ 2. decimate per region
co = mx.get_co(obj)
zmax = co[:, 2].max()
H = zmax - co[:, 2].min()
# hands: the far ends of the arms (A-pose): lowest 'outer' points beside the hips
right_axis = np.cross(fwd, [0, 0, 1.0])            # character's right in model space
lat = co @ right_axis
cx = np.median(lat)
hand_z_top = co[:, 2].min() + 0.52 * H
is_hand = (np.abs(lat - cx) > 0.105 * H) & (co[:, 2] < hand_z_top) & (co[:, 2] > co[:, 2].min() + 0.33 * H)
is_head = co[:, 2] > neck_z - 0.01 * H
log("hand verts", is_hand.sum(), "head verts", is_head.sum())


def decimate(sel, ratio):
    bpy.ops.object.mode_set(mode="OBJECT")
    me = obj.data
    sel = sel.astype(bool)
    me.vertices.foreach_set("select", sel)
    ev = np.empty(len(me.edges) * 2, np.int64); me.edges.foreach_get("vertices", ev)
    me.edges.foreach_set("select", sel[ev.reshape(-1, 2)].all(1))
    ls = np.empty(len(me.polygons), np.int64); me.polygons.foreach_get("loop_start", ls)
    lt = np.empty(len(me.polygons), np.int64); me.polygons.foreach_get("loop_total", lt)
    lv = np.empty(len(me.loops), np.int64); me.loops.foreach_get("vertex_index", lv)
    fsel = np.minimum.reduceat(sel[lv].astype(np.int8), ls).astype(bool)
    me.polygons.foreach_set("select", fsel)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_mode(type="VERT")
    bpy.ops.mesh.decimate(ratio=ratio)
    bpy.ops.object.mode_set(mode="OBJECT")


bpy.context.view_layer.objects.active = obj
decimate(is_head, args.head_ratio)
co = mx.get_co(obj)
lat = co @ right_axis
is_hand = (np.abs(lat - cx) > 0.105 * H) & (co[:, 2] < hand_z_top) & (co[:, 2] > co[:, 2].min() + 0.33 * H)
decimate(is_hand, args.hand_ratio)
co = mx.get_co(obj)
lat = co @ right_axis
is_hand = (np.abs(lat - cx) > 0.10 * H) & (co[:, 2] < hand_z_top + 0.01 * H) & (co[:, 2] > co[:, 2].min() + 0.32 * H)
is_head = co[:, 2] > neck_z - 0.012 * H
decimate(~is_hand & ~is_head, args.body_ratio)
log("decimated verts", len(obj.data.vertices), "faces", len(obj.data.polygons))

# ------------------------------------------------------------------ 3. facial shape keys
co = mx.get_co(obj)
fr = mx.Frame(np.zeros(3), fwd)
origin = 0.5 * (P_world[mx.R_IRIS] + P_world[mx.L_IRIS])
fr2 = mx.Frame(origin, fwd)
P = fr2.to_local(P_world)
hidx = np.nonzero(co[:, 2] > neck_z - 0.03)[0]
L = fr2.to_local(co[hidx])
chin_v = P[mx.CHIN][1]
z_neck_local = (np.array([0, 0, neck_z]) - fr2.o)[2]
mask = mx.smoothstep(z_neck_local + 2 * mm, max(chin_v - 4 * mm, z_neck_local + 8 * mm), L[:, 1])
mask *= 1 - mx.smoothstep(120 * mm, 140 * mm, np.linalg.norm(L - [0, -30 * mm, -40 * mm], axis=1))


def vertex_value_sub(o, idx):
    v = mx.vertex_value(o)
    sat = mx.vertex_value.saturation
    mx.vertex_value.saturation = sat[idx]
    return v[idx]


val = vertex_value_sub(obj, hidx)
hf = mx.HeightField(L[L[:, 2] > -60 * mm], 0.5 * mm)
B = mx.Builder(L, P, mm, hf, mask, val)
mx.MAX_MM = 14.0

blink_R = B.eyelids("R")
blink_L = B.eyelids("L")
widen = B.eyelids("R", upper=-0.22, lower=-0.1) + B.eyelids("L", upper=-0.22, lower=-0.1)
squint = B.eyelids("R", upper=0.12, lower=0.45) + B.eyelids("L", upper=0.12, lower=0.45)
jaw10, gap = B.jaw_open(10.0)
jaw4, _ = B.jaw_open(4.0)
jaw7, _ = B.jaw_open(7.0)

D = {
    "BLINK_L": blink_L,
    "BLINK_R": blink_R,
    "BROWS_UP": B.brows(inner=6.5, mid=6.5, outer=5.0),
    "BROWS_DOWN": B.brows(inner=-4.0, mid=-3.0, outer=-1.0, inward_mm=0.6),
    "BROWS_ANGRY": B.brows(inner=-6.5, mid=-3.0, outer=0.5, inward_mm=1.4),
    "EYES_WIDE": widen,
    "SMILE": (B.corners((-3.5, 6.5, -1.5), (3.5, 6.5, -1.5), r=22.0)
              + B.handle(P[mx.R_CHEEK], (0, 3.5, 1.0), 18.0) + B.handle(P[mx.L_CHEEK], (0, 3.5, 1.0), 18.0)
              + 0.6 * squint),
    "FROWN": (B.corners((1.2, -6.0, -0.8), (-1.2, -6.0, -0.8), r=22.0)
              + B.handle(P[mx.LOWER_LIP_BOT], (0, 1.2, 0.8), 10.0)),
    "JAW_OPEN": jaw10,
    "V_A": jaw7 + B.corners((1.0, 0, 0), (-1.0, 0, 0)),
    "V_E": jaw4 + B.corners((-3.5, 0.8, -0.5), (3.5, 0.8, -0.5)),
    "V_O": jaw7 + B.corners((5.0, 0, 2.0), (-5.0, 0, 2.0), r=18.0)
           + B.handle(P[13], (0, 0, 2.5), 9.0) + B.handle(P[14], (0, 0, 2.5), 9.0),
    "V_M": B.lips_press(1.6),
}
obj.shape_key_add(name="Basis", from_mix=False)
for k, d in D.items():
    d = B.finish(d)
    n = np.linalg.norm(d, axis=1)
    log(f"{k:11s} max {n.max() / mm:.2f} mm, moved {(n > 0.05 * mm).sum()}")
    kb = obj.shape_key_add(name=k, from_mix=False)
    new = co.copy()
    new[hidx] += fr2.to_world_vec(d)
    kb.data.foreach_set("co", new.astype(np.float32).ravel())
    kb.slider_min, kb.slider_max = 0.0, 1.0
    kb.value = 0.0
gap_full = np.zeros(len(co))
gap_full[hidx] = gap * mask
at = obj.data.attributes.get("mouth_gap") or obj.data.attributes.new("mouth_gap", "FLOAT", "POINT")
at.data.foreach_set("value", gap_full.astype(np.float32))

# mouth-gap shading driven by every jaw key
mat = obj.data.materials[0]
nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
for n in list(nt.nodes):
    if n.name == "MouthGap" and n.inputs[6].links:
        keep_src = n.inputs[6].links[0].from_socket
        nt.links.new(keep_src, bsdf.inputs["Base Color"])
    if n.name in ("MouthGap", "MouthOpen") or (n.type == "ATTRIBUTE" and n.attribute_name == "mouth_gap"):
        nt.nodes.remove(n)
if bsdf.inputs["Base Color"].links:
    src = bsdf.inputs["Base Color"].links[0].from_socket
else:
    tex = next(n for n in nt.nodes if n.type == "TEX_IMAGE" and n.image and "basecolor" in n.image.name)
    src = tex.outputs["Color"]
attr = nt.nodes.new("ShaderNodeAttribute"); attr.attribute_name = "mouth_gap"; attr.attribute_type = "GEOMETRY"
val_n = nt.nodes.new("ShaderNodeValue"); val_n.name = val_n.label = "MouthOpen"
mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
mix = nt.nodes.new("ShaderNodeMix"); mix.name = "MouthGap"; mix.data_type = "RGBA"
mix.inputs[7].default_value = (0.05, 0.015, 0.015, 1)
nt.links.new(attr.outputs["Fac"], mul.inputs[0]); nt.links.new(val_n.outputs[0], mul.inputs[1])
nt.links.new(mul.outputs[0], mix.inputs[0]); nt.links.new(src, mix.inputs[6])
nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
drv = val_n.outputs[0].driver_add("default_value").driver
drv.type = "SCRIPTED"
for nm, key in (("j", "JAW_OPEN"), ("a", "V_A"), ("e", "V_E"), ("o", "V_O")):
    v = drv.variables.new(); v.name = nm
    v.targets[0].id_type = "KEY"; v.targets[0].id = obj.data.shape_keys
    v.targets[0].data_path = f'key_blocks["{key}"].value'
drv.expression = "min(0.95, j + 0.75*a + 0.45*e + 0.7*o)"

# ------------------------------------------------------------------ 4. real scale, -Y forward, feet at 0
s = 1.0 / (1000.0 * mm)                  # model units -> metres
yaw = math.atan2(fwd[1], fwd[0])
rot = -math.pi / 2 - yaw                 # forward -> -Y
c, sn = math.cos(rot), math.sin(rot)
R = np.array([[c, -sn, 0], [sn, c, 0], [0, 0, 1.0]])
base = mx.get_co(obj)
ctr = np.array([np.median(base[:, 0]), np.median(base[:, 1]), base[:, 2].min()])


def xf(p):
    return ((p - ctr) @ R.T) * s


for kb in obj.data.shape_keys.key_blocks:
    n = len(kb.data)
    arr = np.empty(n * 3, np.float32)
    kb.data.foreach_get("co", arr)
    kb.data.foreach_set("co", xf(arr.reshape(-1, 3).astype(np.float64)).astype(np.float32).ravel())
obj.data.vertices.foreach_set("co", xf(base).astype(np.float32).ravel())
obj.data.update()
# custom normals from the GLB do not survive decimation well: drop them, shade smooth
try:
    with bpy.context.temp_override(object=obj, active_object=obj, selected_editable_objects=[obj]):
        bpy.ops.mesh.customdata_custom_splitnormals_clear()
except Exception as e:
    log("normals clear:", e)
obj.data.polygons.foreach_set("use_smooth", np.ones(len(obj.data.polygons), bool))
P_new = xf(P_world)
json.dump({"landmarks_world": P_new.tolist(), "scale": s, "neck_z": float((neck_z - ctr[2]) * s),
           "height_m": float(H * s)}, open(os.path.splitext(args.out)[0] + "_landmarks.json", "w"))
log("height m", H * s)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=args.out, compress=True)
log("saved", args.out)
