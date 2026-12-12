"""Grip fix (render-check round): no finger or palm passes through a roller pole.

blender -b cam.blend --python 05_grip_fix.py -- out.blend [f0 f1]

body_prop_cross on the v1 package found the painters' fingers and palms crossing the roller poles:
wrap_grip closes the fist tighter than the pole and pole_through_palms ran the pole axis through flesh.
1. Open the painters' finger curl (each finger quaternion slerped 40 % back toward rest).
2. Thin the pole to 1.3 cm radius (2.6 cm, a real extension pole).
3. Every frame where a hand holds the pole, re-aim it clear of the whole body and work suit (the v1 pole also ran
   through the right forearm, upper arm and suit): tilt about the sleeve centre and slide it level
   (sleeve height unchanged, so it still rolls on the road) to the nearest line that clears both hands.
   The search is coarse-to-fine over 4 small parameters, then smoothed in time and re-checked.
"""
import bpy, sys, math
import numpy as np
from mathutils import Vector, Matrix, Quaternion

a = sys.argv[sys.argv.index("--") + 1:]
OUT = a[0]
sc = bpy.context.scene
F0, F1 = (int(a[1]), int(a[2])) if len(a) > 2 else (sc.frame_start, sc.frame_end)
O = bpy.data.objects
SLEEVE = Vector((0, 1.45, 0.10))
POLE_END = 1.20          # local y where the sleeve frame starts
POLE_R = 0.013
CLEAR = POLE_R + 0.0025  # skin must stay this far from the axis
OPEN_K = 0.6

MOD_OFF = []          # keep evaluated vertex order = original (masks hide MPFB helpers); restored before saving
for o in O:
    for m in getattr(o, "modifiers", []):
        if m.type in ("SUBSURF", "MULTIRES", "MASK") and m.show_viewport: m.show_viewport = False; MOD_OFF.append(m)

def fcurves(obj):
    out = []
    ad = obj.animation_data
    if not (ad and ad.action): return out
    for l in ad.action.layers:
        for s in l.strips:
            for cb in s.channelbags: out += list(cb.fcurves)
    return out

# 1. open the finger curl -------------------------------------------------------------
def open_fingers(rig, k):
    g = {}
    for fc in fcurves(rig):
        if "finger" in fc.data_path and fc.data_path.endswith("rotation_quaternion"):
            g.setdefault(fc.data_path, {})[fc.array_index] = fc
    for d in g.values():
        if len(d) < 4: continue
        n = min(len(d[i].keyframe_points) for i in range(4))
        for j in range(n):
            q = Quaternion([d[i].keyframe_points[j].co.y for i in range(4)])
            q2 = Quaternion().slerp(q, k)
            for i in range(4):
                kp = d[i].keyframe_points[j]; dy = q2[i] - kp.co.y
                kp.co.y = q2[i]; kp.handle_left.y += dy; kp.handle_right.y += dy
        for i in range(4): d[i].update()
for rn in ("W1", "W2"): open_fingers(O[rn], OPEN_K)

# 2. thin the pole ----------------------------------------------------------------------
for rn in ("Roller1", "Roller2"):
    me = O[rn].data
    if not O[rn].get("pole_thinned"):
        for v in me.vertices:
            if v.co.y < POLE_END + 0.02:
                r = math.hypot(v.co.x, v.co.z)
                if r > 1e-6 and r > POLE_R * 0.6:
                    s = min(1.0, POLE_R / r) if r > POLE_R else POLE_R / 0.0175
                    v.co.x *= s; v.co.z *= s
        me.update(); O[rn]["pole_thinned"] = 1

# hand / forearm vertices of each painter ---------------------------------------------
HANDY = ("wrist", "finger", "metacarpal")
def wear(rig):
    out = []
    bones = {b.name for b in rig.data.bones}
    for c in rig.children_recursive:
        if c.type != 'MESH' or c.hide_render: continue
        gi = {g.index: g.name for g in c.vertex_groups}
        idx = []; side = []
        for v in c.data.vertices:          # every body / garment vertex is an obstacle; hands also carry their side
            gs = [g for g in v.groups if gi.get(g.group) in bones]
            b = gi[max(gs, key=lambda g: g.weight).group] if gs else ""
            idx.append(v.index)
            side.append("L" if (b.startswith(HANDY) and b.endswith(".L")) else "R" if (b.startswith(HANDY) and b.endswith(".R")) else "N")
        if idx: out.append((c, np.array(idx), np.array(side)))
    return out
OWN = {"Roller1": "W1", "Roller2": "W2"}
WEAR = {r: wear(O[r]) for r in ("W1", "W2")}

def hand_pts(rig, dg):
    P = []; SL = []
    for c, idx, side in WEAR[rig]:
        e = c.evaluated_get(dg); m = e.to_mesh()
        co = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get("co", co); e.to_mesh_clear()
        co = co.reshape(-1, 3)
        if len(co) <= idx.max(): continue
        co = co[idx]
        Mw = np.array(c.matrix_world)
        P.append(co @ Mw[:3, :3].T + Mw[:3, 3]); SL.append(side)
    return (np.concatenate(P), np.concatenate(SL)) if P else (np.zeros((0, 3)), np.zeros(0, "<U1"))

def near_pole(PS, M, pad=0.25):
    """only the points within pad of the pole segment matter for the search"""
    P, SL = PS; base = np.array(M.translation); d = np.array(M.to_3x3())[:, 1]
    v = P - base; t = v @ d; r = np.linalg.norm(v - np.outer(t, d), axis=1)
    k = (t > -pad) & (t < POLE_END + pad) & (r < pad)
    return P[k], SL[k]

TOUCH = CLEAR + 0.006    # a holding hand's nearest skin must be this close to the axis (no gap)
def line_cost(PS, base, d, hands=("L", "R")):
    """skin points within CLEAR of the pole segment (handle end base, unit direction d, length POLE_END)
    + 1000 per holding hand that no longer touches the pole"""
    P, SL = PS
    v = P - base; t = v @ d
    on = (t > -0.01) & (t < POLE_END)
    r = np.linalg.norm(v - np.outer(t, d), axis=1)
    c = int(np.count_nonzero(on & (r < CLEAR)))
    for h in hands:
        m = on & (SL == h)
        if not m.any() or r[m].min() > TOUCH: c += 1000
    return c

def rot(ax, ang):
    return np.array(Matrix.Rotation(ang, 3, Vector(ax)))

def candidate(M, p):
    """pole matrix after tilting (p0, p1 rad) about the sleeve centre and sliding (p2, p3 m) level"""
    R0 = np.array(M.to_3x3()); h = np.array(M.translation)
    d = R0[:, 1]; S = h + R0 @ np.array(SLEEVE)
    e1 = np.cross(d, (0, 0, 1)); e1 /= np.linalg.norm(e1); e2 = np.cross(e1, d)
    Rt = rot(e2, p[1]) @ rot(e1, p[0])
    R1 = Rt @ R0
    h1 = S + Rt @ (h - S) + np.array((p[2], p[3], 0.0))
    return R1, h1

def search(M, P, hands):
    best = (line_cost(P, np.array(M.translation), np.array(M.to_3x3())[:, 1], hands), 0.0, (0, 0, 0, 0))
    if best[0] == 0: return best
    p = np.zeros(4)
    for step_a, step_t in ((0.03, 0.015), (0.012, 0.008), (0.006, 0.005), (0.002, 0.002)):
        grid = [(i, j, k, l) for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2) for k in (-2, -1, 0, 1, 2) for l in (-2, -1, 0, 1, 2)]
        cands = []
        for g in grid:
            q = p + np.array((g[0] * step_a, g[1] * step_a, g[2] * step_t, g[3] * step_t))
            if abs(q[0]) > 0.10 or abs(q[1]) > 0.10 or abs(q[2]) > 0.045 or abs(q[3]) > 0.045: continue
            R1, h1 = candidate(M, q)
            c = line_cost(P, h1, R1[:, 1], hands)
            cands.append((c, float(np.abs(q[:2]).sum() * 0.5 + np.abs(q[2:]).sum()), tuple(q)))
        cands.sort(); p = np.array(cands[0][2])
        best = cands[0]
    return best

def held(rig, M):
    d = Vector(M.to_3x3().col[1]); h = M.translation
    n = []
    for s in "LR":
        w = (O[rig].matrix_world @ O[rig].pose.bones["wrist." + s].matrix).translation
        t = (w - h).dot(d)
        if -0.05 < t < POLE_END and ((w - h) - d * t).length < 0.10: n.append(s)
    return tuple(n)

# 3. per-frame re-aim -----------------------------------------------------------------
REC = {rn: {} for rn in OWN}
for f in range(F0, F1 + 1):
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    for rn, rig in OWN.items():
        M = O[rn].matrix_world.copy()
        hands = held(rig, M)
        if not hands:
            REC[rn][f] = (M, None, 0, 0); continue
        P = near_pole(hand_pts(rig, dg), M)
        c0 = line_cost(P, np.array(M.translation), np.array(M.to_3x3())[:, 1], hands)
        c, _, q = search(M, P, hands)
        REC[rn][f] = (M, np.array(q), c0, c, P, hands)
    if f % 50 == 0: print("GRIP f", f, {rn: REC[rn][f][2:4] for rn in OWN}, flush=True)

def smooth(rn):
    fs = sorted(REC[rn]); Q = np.array([REC[rn][f][1] if REC[rn][f][1] is not None else np.zeros(4) for f in fs])
    hold = np.array([REC[rn][f][1] is not None for f in fs])
    k = np.exp(-0.5 * (np.arange(-4, 5) / 2.0) ** 2)
    S = Q.copy()
    for i in range(len(fs)):
        if not hold[i]: continue
        lo, hi = max(0, i - 4), min(len(fs), i + 5)
        w = k[lo - i + 4: hi - i + 4] * hold[lo:hi]
        S[i] = (Q[lo:hi] * w[:, None]).sum(0) / w.sum()
    return fs, S, hold

LOG = []
for rn in OWN:
    fs, S, hold = smooth(rn)
    o = O[rn]
    for i, f in enumerate(fs):
        rec = REC[rn][f]; M = rec[0]
        if hold[i]:
            P = rec[4]
            R1, h1 = candidate(M, S[i]); cs = line_cost(P, h1, R1[:, 1], rec[5])
            if cs > rec[3]:
                R1, h1 = candidate(M, rec[1]); cs = rec[3]
            Mn = Matrix(R1.tolist()).to_4x4(); Mn.translation = Vector(h1.tolist())
            LOG.append((rn, f, rec[2], cs))
        else:
            Mn = M
        o.matrix_world = Mn
        o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f)
    for fc in fcurves(o):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

bad = [(rn, f, c0, c) for rn, f, c0, c in LOG if c > 0]
print("GRIP_SUMMARY held frames", len(LOG), "before>0", sum(1 for x in LOG if x[2] > 0), "after>0", len(bad))
print("GRIP_BAD", bad[:60])
for m in MOD_OFF: m.show_viewport = True
bpy.ops.wm.save_as_mainfile(filepath=OUT)
