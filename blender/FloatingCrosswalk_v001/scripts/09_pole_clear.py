"""Pole clearance while a roller is carried (render-check round 2).

blender -b in.blend --python 09_pole_clear.py -- out.blend

While a painter carries the roller on the shoulder (sleeve lifted above 1 m), the animated pole runs through the
shoulder, upper arm and overalls. For every carried frame the painter's body and clothes are evaluated (hands
excluded; 07_tube_grip puts the hand on the pole afterwards), and the roller is shifted sideways off the body
until every vertex is at least CLEAR from the pole surface. Offsets are smoothed over the film (no pops) and keyed
every carried frame. All original roller locations are read BEFORE any key is written.
Run before 07_tube_grip.py.
"""
import bpy, sys
import numpy as np
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:]
OUT = a[0]
sc = bpy.context.scene; O = bpy.data.objects
POLE_END = 1.20; POLE_R = 0.013; SLEEVE_Y = 1.45
CLEAR = 0.010              # gap between pole surface and skin / cloth
SMOOTH = 6                 # gaussian sigma in frames
PAIRS = [("W1", "Roller1"), ("W2", "Roller2")]
HANDS = ("finger", "metacarpal", "wrist")

def wear(rn):
    out = []
    for c in O[rn].children_recursive:
        if c.type != 'MESH' or c.hide_render or not any(m.type == 'ARMATURE' for m in c.modifiers): continue
        bad = {g.index for g in c.vertex_groups if g.name.startswith(HANDS)}
        idx = np.array([v.index for v in c.data.vertices if not any(g.group in bad and g.weight > 0.2 for g in v.groups)])
        out.append((c, idx))
    return out

MODS = []
for o in O:
    for m in getattr(o, "modifiers", []):
        if m.type in ("SUBSURF", "MULTIRES", "MASK"): MODS.append((m, m.show_viewport)); m.show_viewport = False
W = {rn: wear(rn) for rn, _ in PAIRS}
F = list(range(sc.frame_start, sc.frame_end + 1))
ORIG = {on: {} for _, on in PAIRS}; OFF = {on: {} for _, on in PAIRS}
for f in F:
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    for rn, on in PAIRS:
        ob = O[on]; M = ob.matrix_world.copy(); ORIG[on][f] = ob.location.copy()
        if (M @ Vector((0, SLEEVE_Y, 0))).z < 1.0: continue        # on the ground: 07 aims it
        P = []
        for c, idx in W[rn]:
            e = c.evaluated_get(dg); me = e.to_mesh(); mw = np.array(e.matrix_world)
            co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); e.to_mesh_clear()
            co = co.reshape(-1, 3)[idx]; P.append(co @ mw[:3, :3].T + mw[:3, 3])
        P = np.concatenate(P); Mi = np.array(M.inverted()); L = P @ Mi[:3, :3].T + Mi[:3, 3]
        L = L[(L[:, 1] > -0.03) & (L[:, 1] < POLE_END + 0.03)]
        off = np.zeros(2)                                           # pole shift in local x,z
        need = POLE_R + CLEAR
        for _ in range(6):
            xz = L[:, [0, 2]] - off; r = np.hypot(xz[:, 0], xz[:, 1]); m = r < need
            if not m.any(): break
            dirs = -xz[m] / np.maximum(r[m], 1e-6)[:, None]; w = need - r[m]
            d = (dirs * w[:, None]).sum(0); d /= max(np.linalg.norm(d), 1e-9)
            off = off + d * w.max()
        if np.linalg.norm(off) > 0:
            OFF[on][f] = M.to_3x3() @ Vector((off[0], 0.0, off[1]))
for rn, on in PAIRS:
    ob = O[on]
    raw = np.array([list(OFF[on].get(f, Vector())) for f in F])
    if not np.abs(raw).any(): print("CLEAR", on, "no carried crossings"); continue
    # keep the largest push near each frame (dilate), then smooth, so the eased offset never falls short
    n = len(F); dil = np.zeros_like(raw)
    for i in range(n):
        seg = raw[max(0, i - 2 * SMOOTH):i + 2 * SMOOTH + 1]; dil[i] = seg[np.argmax(np.linalg.norm(seg, axis=1))]
    k = np.exp(-0.5 * (np.arange(-3 * SMOOTH, 3 * SMOOTH + 1) / SMOOTH) ** 2); k /= k.sum()
    sm = np.stack([np.convolve(np.pad(dil[:, j], 3 * SMOOTH, mode="edge"), k, mode="valid") for j in range(3)], 1)
    keyed = 0
    for i, f in enumerate(F):
        if np.linalg.norm(sm[i]) < 1e-4: continue
        ob.location = ORIG[on][f] + Vector(sm[i]); ob.keyframe_insert("location", frame=f); keyed += 1
    print("CLEAR", on, "pushed frames", int((np.linalg.norm(raw, axis=1) > 0).sum()), "max push mm",
          round(float(np.linalg.norm(raw, axis=1).max()) * 1000, 1), "keyed", keyed, flush=True)
for m, v in MODS: m.show_viewport = v
bpy.ops.wm.save_as_mainfile(filepath=OUT)
