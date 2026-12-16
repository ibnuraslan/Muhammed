"""Clean facial shape keys for the auto-rigged Tripo heads (replaces the first, smeary set).
blender -b rig.blend --python face_keys.py -- NAME LANDMARKS_JSON [out.blend]
Landmarks (metres, rest pose) come from orthographic front/side renders. Each key is a smooth displacement field:
elliptical falloff regions, then Laplacian smoothing of the displacement over the mesh (no point pulls, no tearing)."""
import bpy, sys, json, math
import numpy as np
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:]
NAME = a[0]; LM = json.loads(open(a[1]).read()) if a[1].endswith(".json") else json.loads(a[1])
OUT = a[2] if len(a) > 2 else bpy.data.filepath
body = bpy.data.objects[NAME + "_Body"]
me = body.data
# drop old face keys
if me.shape_keys:
    for kb in list(me.shape_keys.key_blocks)[1:]:
        body.shape_key_remove(kb)
else:
    body.shape_key_add(name="Basis")
basis = me.shape_keys.key_blocks["Basis"]
N = len(me.vertices)
co = np.empty(N * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(N, 3)
# adjacency for smoothing (restricted to the head)
cx = LM["cx"]
head = (co[:, 2] > LM["neck_z"]) & (co[:, 1] < LM["face_back_y"])
ev = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get("vertices", ev); ev = ev.reshape(-1, 2)
hv = head[ev[:, 0]] & head[ev[:, 1]]
E = ev[hv]
deg = np.bincount(E.ravel(), minlength=N).astype(np.float32)

def smooth(D, it=6):
    for _ in range(it):
        acc = np.zeros_like(D)
        np.add.at(acc, E[:, 0], D[E[:, 1]]); np.add.at(acc, E[:, 1], D[E[:, 0]])
        m = deg > 0
        avg = np.zeros_like(D); avg[m] = acc[m] / deg[m, None]
        D = np.where(m[:, None], 0.5 * D + 0.5 * avg, D)
    return D

def ell(c, r):
    """Smooth elliptical weight around c with radii r (x, y, z)."""
    d = (co - np.array(c)) / np.array(r)
    q = np.sqrt((d ** 2).sum(1))
    w = np.clip(1.0 - q, 0, 1)
    return (w * w * (3 - 2 * w)) * head

GAIN = {"smile": 1.9, "frown": 2.0, "lip_press": 1.4, "mouth_open": 1.0, "brows_up": 1.7, "brows_down": 1.7,
        "inner_brow_up": 1.6, "eyes_wide": 1.5, "squint": 1.5, "eyes_squeeze": 1.4, "blink": 1.55, "cheek_raise": 1.6, "nose_wrinkle": 1.5}
def add(name, parts, it=6):
    D = np.zeros_like(co)
    for c, r, v in parts:
        D += ell(c, r)[:, None] * np.array(v, np.float32)[None, :]
    peak = np.linalg.norm(D, axis=1).max()
    D = smooth(D, it)
    ps = np.linalg.norm(D, axis=1).max()
    if ps > 1e-9:
        D *= peak / ps          # keep the smooth shape, restore the intended peak
    D *= GAIN.get(name, 1.0)
    kb = body.shape_key_add(name=name, from_mix=False)
    kb.data.foreach_set("co", (co + D).ravel())
    kb.slider_min = 0.0; kb.slider_max = 1.0
    return kb

mm = 0.001
ex, ez, ey = LM["eye_dx"], LM["eye_z"], LM["eye_y"]
bz, by = LM["brow_z"], LM["brow_y"]
mz, my, mdx = LM["mouth_z"], LM["mouth_y"], LM["mouth_dx"]
chz, chy, chdx = LM["cheek_z"], LM["cheek_y"], LM["cheek_dx"]
nz, ny = LM["nose_z"], LM["nose_y"]
cz = LM["chin_z"]
S = (1, -1)
def side(fn):
    out = []
    for s in S:
        out += fn(s)
    return out
add("smile", side(lambda s: [
    ((cx + s * mdx, my, mz), (0.018, 0.03, 0.014), (s * 2.5 * mm, 1.5 * mm, 3.5 * mm)),
    ((cx + s * chdx, chy, chz), (0.022, 0.03, 0.018), (0, -0.5 * mm, 2.5 * mm)),
    ((cx + s * ex, ey, ez - 0.008), (0.014, 0.02, 0.006), (0, 0, 1.0 * mm)),
]))
add("frown", side(lambda s: [
    ((cx + s * mdx, my, mz), (0.016, 0.03, 0.013), (s * 0.8 * mm, 0.5 * mm, -3.0 * mm)),
    ((cx + s * (mdx + 0.006), my + 0.005, mz - 0.012), (0.012, 0.03, 0.012), (0, 0, -1.0 * mm)),
]))
add("lip_press", [
    ((cx, my - 0.004, mz + 0.004), (0.034, 0.025, 0.007), (0, 1.0 * mm, -1.0 * mm)),
    ((cx, my - 0.002, mz - 0.006), (0.032, 0.025, 0.008), (0, 1.0 * mm, 1.3 * mm)),
], it=4)
add("mouth_open", [
    ((cx, my, mz - 0.03), (0.045, 0.06, 0.03), (0, 1.2 * mm, -8.0 * mm)),
    ((cx, my - 0.004, mz - 0.006), (0.026, 0.03, 0.007), (0, 0.5 * mm, -2.0 * mm)),
], it=8)
add("brows_up", side(lambda s: [
    ((cx + s * (ex + 0.002), by, bz), (0.03, 0.03, 0.016), (0, 0, 3.5 * mm)),
    ((cx, by, bz + 0.03), (0.06, 0.04, 0.025), (0, 0, 1.0 * mm)),
]))
add("brows_down", side(lambda s: [
    ((cx + s * 0.014, by, bz - 0.002), (0.02, 0.03, 0.014), (-s * 1.5 * mm, -0.5 * mm, -3.0 * mm)),
    ((cx + s * 0.04, by + 0.004, bz), (0.02, 0.03, 0.014), (0, 0, -1.2 * mm)),
]))
add("inner_brow_up", side(lambda s: [
    ((cx + s * 0.013, by, bz), (0.016, 0.03, 0.014), (s * 0.5 * mm, 0, 3.5 * mm)),
]))
add("eyes_wide", side(lambda s: [
    ((cx + s * ex, ey, ez + 0.007), (0.015, 0.02, 0.007), (0, 0, 1.6 * mm)),
    ((cx + s * ex, ey, ez - 0.008), (0.014, 0.02, 0.005), (0, 0, -0.8 * mm)),
]), it=3)
add("squint", side(lambda s: [
    ((cx + s * ex, ey, ez + 0.007), (0.015, 0.02, 0.006), (0, 0, -1.6 * mm)),
    ((cx + s * ex, ey, ez - 0.009), (0.014, 0.02, 0.006), (0, 0, 1.4 * mm)),
    ((cx + s * chdx, chy, chz + 0.01), (0.02, 0.03, 0.014), (0, 0, 1.0 * mm)),
]), it=3)
add("eyes_squeeze", side(lambda s: [
    ((cx + s * ex, ey, ez + 0.007), (0.017, 0.02, 0.008), (0, 0, -3.0 * mm)),
    ((cx + s * ex, ey, ez - 0.009), (0.016, 0.02, 0.007), (0, 0, 2.0 * mm)),
    ((cx + s * (ex + 0.012), ey + 0.004, ez), (0.01, 0.02, 0.012), (-s * 0.8 * mm, 0, 0)),
    ((cx + s * chdx, chy, chz + 0.01), (0.022, 0.03, 0.016), (0, 0, 1.8 * mm)),
]), it=3)
add("blink", side(lambda s: [
    ((cx + s * ex, ey - 0.002, ez + 0.006), (0.016, 0.02, 0.008), (0, -0.4 * mm, -4.5 * mm)),
    ((cx + s * ex, ey, ez - 0.008), (0.014, 0.02, 0.005), (0, 0, 0.8 * mm)),
]), it=2)
add("cheek_raise", side(lambda s: [
    ((cx + s * chdx, chy, chz), (0.022, 0.03, 0.02), (0, -0.6 * mm, 2.5 * mm)),
]))
add("nose_wrinkle", side(lambda s: [
    ((cx + s * 0.012, ny + 0.012, nz + 0.012), (0.01, 0.02, 0.012), (0, 0, 1.6 * mm)),
]) + [((cx, by, bz - 0.01), (0.012, 0.03, 0.01), (0, 0, -1.0 * mm))])
body.data.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("FACE_KEYS_DONE", [k.name for k in me.shape_keys.key_blocks])
