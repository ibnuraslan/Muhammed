"""PaperclipHouse_v004 hand re-stage on the packed v003 file (FINGER SCAN fixes). No timing changes.

blender -b in.blend --python 11_restage.py -- out.blend

The v003 finger scan found every handshake with fingertips 20-30 mm inside the partner's hand or sleeve, the Director's
fingers through the clapper and his own jacket in S22, and the S02 "resting" hands floating 14-16 mm above the counter.
Following LESSONS_LEARNED (fewest hand contacts; re-stage a hand action instead of iterating on it), this script:

1. Trades S01, S03, S05, S15, S21, S27: the handshake window becomes a no-contact deal. The hero looks at the new item
   and gives a thumbs-up close in front of his chest, with a nod; the partner nods back with the hand relaxed at his
   side (an open hand toward the hero read as a handshake from the film camera). Only the right-hand IK, elbow pole and finger
   keys inside the old handshake window (plus 15 frames either side) are replaced; the hang keys that bound the
   window stay, so the arms leave and return exactly as before.
2. S22: the Director no longer grips the clapper (hidden for this shot only). He cues "action" with a raised pointing
   hand, clear of his body.
3. S02: both hands come down onto the counter top; the IK targets are lowered per key so the rendered (subdivided)
   fingertips sit 1.5 mm above the top and the subdivision cage stays above it too (checked by finger_scan.py and
   pipeline/body_prop_cross.py).
"""
import bpy, sys, os, math
from mathutils import Vector, Quaternion
from mathutils.bvhtree import BVHTree
D = os.path.dirname(os.path.abspath(__file__)); PIPE = os.path.normpath(D + "/../../pipeline")
OUT = sys.argv[sys.argv.index("--") + 1]
R = math.radians
sc = bpy.context.scene; O = bpy.data.objects
exec(open(PIPE + "/anim_lib.py").read()); exec(open(PIPE + "/hand_poses.py").read()); exec(open(D + "/lib.py").read())

POSES["thumbs_up"] = dict(curl={2: (82, 88, 58), 3: (85, 88, 60), 4: (86, 88, 62), 5: (88, 88, 64)}, spread=0.0, thumb=("up", 0.0))
_tt0 = _thumb_target
def _thumb_target(kind, F, wr, d, n, a, s):
    if kind == "up":       # thumb straight out along the thumb side of the fist (up, for a palm-in fist)
        side = (F[_b(2, 1, s)][0] - F[_b(3, 1, s)][0]).normalized()
        return F[_b(2, 1, s)][0] + side * 0.062 - d * 0.012 - n * 0.004
    return _tt0(kind, F, wr, d, n, a, s)

class Person(Man):
    def __init__(self, n):
        super().__init__(n)
    def yaw_now(self):
        q = (self.o.matrix_world @ self.r.PB["root"].matrix).to_3x3() @ self.r.rest("root").to_3x3().inverted()
        f = q @ Vector((0, -1, 0)); return math.degrees(math.atan2(f.x, -f.y))
    def fwd(self):
        a = R(self.yaw_now()); return Vector((math.sin(a), -math.cos(a), 0))
    def right(self):
        a = R(self.yaw_now()); return Vector((-math.cos(a), -math.sin(a), 0))
    def shoulder(self, s): return self.o.matrix_world @ self.r.PB["upperarm01." + s].head
    def head_w(self): return self.o.matrix_world @ self.r.PB["head"].head
    def hang2(self, s, f, out=0.0, fwd=0.0, lift=0.0, pose="relaxed"):
        """v002c Person.hang (bent-elbow relaxed hang), with optional offsets"""
        sc.frame_set(f); sx = 1 if s == "L" else -1
        B = self.r.BN; sh = B["upperarm01." + s].head_local; root = self.r.PB["root"]
        M = self.o.matrix_world.inverted() @ (self.o.matrix_world @ root.matrix) @ self.r.rest("root").inverted()
        W = M @ Vector((sh.x + sx * (0.015 + out), sh.y - 0.17 - fwd, sh.z - 0.43 + lift))
        Rz = M.to_3x3()
        self.h.key_hand(s, f, W, Rz @ Vector((0.0, -0.45 - fwd, -1)), Rz @ Vector((-sx, 0.10, 0)),
                        pole=M @ Vector((sh.x + sx * 0.08, sh.y + 0.65, sh.z - 0.20)))
        apply_pose(self.o, s, pose, f)

def ease(u): return smooth(max(0.0, min(1.0, u)))

def clear_keys(rig, bones, f0, f1):
    """remove keys of these pose bones with f0 <= frame <= f1"""
    pre = ['pose.bones["%s"]' % b for b in bones]
    for fc in all_fcurves(rig):
        if not any(fc.data_path.startswith(p) for p in pre): continue
        for k in sorted([k for k in fc.keyframe_points if f0 - 1e-3 <= k.co.x <= f1 + 1e-3], key=lambda k: -k.co.x):
            fc.keyframe_points.remove(k)
        fc.update()

def hold_to_cut(rig, bones, f_last):
    """the cut-hold key at the shot's last frame takes the new pose of the frame before it (CONSTANT into the cut)"""
    pre = ['pose.bones["%s"]' % b for b in bones]
    for fc in all_fcurves(rig):
        if not any(fc.data_path.startswith(p) for p in pre): continue
        v = fc.evaluate(f_last - 1)
        kp = fc.keyframe_points.insert(f_last, v, options={'REPLACE'}); kp.interpolation = 'CONSTANT'
        fc.update()

def finger_bones(s): return [f"finger{k}-{j}.{s}" for k in range(1, 6) for j in (1, 2, 3)]

def nod(m, f0, n, deg=9.0, dips=2):
    """head nods (pitch about the head bone's X) over n frames, layered on the existing look keys"""
    pb = m.r.PB["head"]; path = 'pose.bones["head"].rotation_quaternion'
    fcs = [fc for fc in all_fcurves(m.o) if fc.data_path == path]
    if len(fcs) != 4: return
    base = {f: Quaternion([fc.evaluate(f) for fc in sorted(fcs, key=lambda c: c.array_index)]) for f in range(f0, f0 + n + 1, 2)}
    for f, q in base.items():
        u = (f - f0) / n
        a = deg * math.sin(math.pi * u * dips) ** 2 * (1 if u <= 1 else 0)
        pb.rotation_quaternion = q @ Quaternion((1, 0, 0), R(a))
        pb.keyframe_insert("rotation_quaternion", frame=f, group="head")

M = {n: Person(n) for n in ("Hero", "PenLady", "KnobMan", "Camper", "Landlady", "Director", "Mayor")}
hero = M["Hero"]

# ---------------------------------------------------------------- 1. handshakes -> point + nod / open-hand "it's yours"
TRADES = [  # shot, t, n, partner, new item
    ("S01", 1, 121, "PenLady", "P_FishPen"), ("S03", 252, 163, "KnobMan", "P_Doorknob"),
    ("S05", 415, 115, "Camper", "P_CampStove"), ("S15", 1101, 149, "Landlady", "P_CondoKeys"),
    ("S21", 1250, 96, "Director", "P_Clapper"), ("S27", 1788, 120, "Mayor", "P_HouseKeys")]
for k, t, n, pn, item in TRADES:
    fa, fb = t + int(0.40 * n), t + int(0.86 * n)
    w0, w1 = fa - 15, min(t + n - 2, fb + 17)            # keys at fa-16, fb+18 (the hangs) and the cut-hold key at t+n-1 stay
    B = M[pn]
    for m in (hero, B):
        clear_keys(m.o, ["IK_hand.R", "Pole_elbow.R"] + finger_bones("R"), w0, w1)
    sc.frame_set(fa); it = O[item].matrix_world.translation.copy()
    # hero: right hand comes up to chest height in front of him, toward the partner, and gives a thumbs-up
    up, hold, down = fa - 2, fa + 12, fb - 4
    for f in range(up, min(down + 14, w1) + 1, 3):
        a = ease((f - up) / (hold - up)) * (1 - ease((f - down) / 16))
        sc.frame_set(f); sh = hero.shoulder("R"); rgt = hero.right(); fw = hero.fwd()
        to_p = B.shoulder("L") - sh; to_p.z = 0; to_p.normalize()
        dd_up = (fw + to_p).normalized()
        pump = 0.018 * math.sin(math.pi * ease((f - hold) / 10)) if f >= hold else 0.0
        Wp = sh + fw * 0.27 - rgt * 0.11 + Vector((0, 0, -0.21 + pump))   # in front of his chest, elbow clear of the body
        hang_w = sh + rgt * 0.015 + fw * 0.17 + Vector((0, 0, -0.43))
        W = hang_w.lerp(Wp, a)
        dd = (Vector((0, 0, -1)) + fw * 0.45).normalized().lerp((fw * 0.8 + to_p * 0.2).normalized(), a).normalized()
        nn = (rgt * 0.10).lerp(-rgt, a) if a > 0.5 else rgt.copy()
        hero.h.key_hand("R", f, W, dd, nn, pole=sh + rgt * 0.38 - fw * 0.30 + Vector((0, 0, -0.40)))
    apply_pose(hero.o, "R", "relaxed", w0 + 1); apply_pose(hero.o, "R", "thumbs_up", hold); apply_pose(hero.o, "R", "thumbs_up", down)
    apply_pose(hero.o, "R", "relaxed", min(down + 14, w1))
    nod(hero, hold + 4, 36, deg=8.0, dips=2)
    # partner: the old shaking hand stays in a relaxed bent hang (no hand in the gap between them); he nods back
    for f in list(range(fa - 2, w1, 6)) + [w1]:
        kk = (f - fa) / max(1, fb - fa)
        B.hang2("R", f, fwd=0.03 + 0.02 * math.sin(kk * 5), lift=0.02 + 0.02 * math.sin(kk * 4), pose="relaxed")
    nod(B, fa + 20, 30, deg=6.0, dips=1)
    if fb + 18 > t + n - 2:                               # the old hang key fell past the cut: hang again before it
        for m in (hero, B):
            m.hang2("R", t + n - 2)
    for m in (hero, B):
        hold_to_cut(m.o, ["IK_hand.R", "Pole_elbow.R"] + finger_bones("R"), t + n - 1)
    print("RESTAGE", k, "deal gesture", fa, fb)

# ---------------------------------------------------------------- 2. S22: Director cues with a raised pointing hand
t, n = 1346, 75
d = M["Director"]; clap = O["P_Clapper"]
for ob in [clap] + list(clap.children_recursive):
    ob.hide_render = True; ob.hide_viewport = True
    ob.keyframe_insert("hide_render", frame=t); ob.keyframe_insert("hide_viewport", frame=t)
clear_keys(d.o, ["IK_hand.R", "Pole_elbow.R", "wrist.R"] + finger_bones("R"), t, t + n - 2)
for f in list(range(t, t + n - 2, 3)) + [t + n - 2]:
    u = (f - t) / n; sc.frame_set(f)
    sh = d.shoulder("R"); rgt = d.right(); fw = d.fwd()
    hd = hero.head_w(); dirh = (hd - sh); dirh.z = 0; dirh.normalize()
    raise_ = ease(u / 0.22)                                   # arm comes up to cue
    chop = 0.07 * math.sin(math.pi * ease((u - 0.30) / 0.16)) # the "action!" downbeat
    Wp = sh + (dirh * 0.36 + fw * 0.10).normalized() * 0.40 + Vector((0, 0, 0.10 - chop)) + rgt * 0.06
    hang_w = sh + rgt * 0.015 + fw * 0.17 + Vector((0, 0, -0.43))
    W = hang_w.lerp(Wp, raise_)
    dd = (Vector((0, 0, -1)) + fw * 0.45).normalized().lerp((dirh + Vector((0, 0, 0.12))).normalized(), raise_).normalized()
    nn = dd.cross(rgt).normalized()
    if nn.z > 0: nn = -nn
    d.h.key_hand("R", f, W, dd, nn, pole=sh + rgt * 0.35 - fw * 0.30 + Vector((0, 0, -0.35)))
apply_pose(d.o, "R", "relaxed", t); apply_pose(d.o, "R", "point", t + 14); apply_pose(d.o, "R", "point", t + n - 1)
hold_to_cut(d.o, ["IK_hand.R", "Pole_elbow.R", "wrist.R"] + finger_bones("R"), t + n - 1)
print("RESTAGE S22 director cue")

# ---------------------------------------------------------------- 3. S02: hands down onto the counter (1.5 mm)
def hand_pts(m, s, levels):
    """world points of the hand (vertices whose dominant bone group is the wrist or a finger bone) and of the distal
    finger segments, with the body's subdivision at `levels` (0 = cage, as body_prop_cross sees it; render level =
    what the camera sees)"""
    body = next(c for c in m.o.children if c.type == 'MESH' and c.vertex_groups.get("finger1-3.L") and len(c.data.vertices) > 10000)
    ss = [md for md in body.modifiers if md.type == 'SUBSURF']; old = [md.levels for md in ss]
    for md in ss: md.levels = levels
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    bones = {g.index for g in body.vertex_groups if g.name in m.o.data.bones}
    gt = {body.vertex_groups[f"finger{k}-3.{s}"].index for k in range(1, 6)}
    gh = {body.vertex_groups[nm].index for nm in finger_bones(s) + ["wrist." + s] if body.vertex_groups.get(nm)}
    be = body.evaluated_get(dg); me = be.to_mesh(); mw = be.matrix_world
    tips, hand = [], []
    for v in me.vertices:
        gs = [g for g in v.groups if g.group in bones]
        if not gs: continue
        d = max(gs, key=lambda g: g.weight).group
        if d in gh: hand.append(mw @ v.co)
        if d in gt: tips.append(mw @ v.co)
    be.to_mesh_clear()
    for md, l in zip(ss, old): md.levels = l
    bpy.context.evaluated_depsgraph_get().update()
    return tips, hand
ct = O["HOME_CounterTop"]
body_h = next(c for c in hero.o.children if c.type == 'MESH' and c.vertex_groups.get("finger1-3.L") and len(c.data.vertices) > 10000)
RL = max([md.render_levels for md in body_h.modifiers if md.type == 'SUBSURF'] or [0])
for it_pass in range(4):
  for f in sorted({int(k.co.x) for fc in all_fcurves(hero.o) if fc.data_path.startswith('pose.bones["IK_hand.')
                 for k in fc.keyframe_points if 122 <= k.co.x <= 251}):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    ce = ct.evaluated_get(dg); cm = ce.to_mesh(); w = ce.matrix_world
    tree = BVHTree.FromPolygons([w @ v.co for v in cm.vertices], [tuple(p.vertices) for p in cm.polygons]); ce.to_mesh_clear()
    def sd(p):
        loc, nrm, _, dist = tree.find_nearest(p); return dist if (p - loc).dot(nrm) >= 0 else -dist
    for s in "LR":
        _, cage = hand_pts(hero, s, 0)
        tips_r, hand_r = hand_pts(hero, s, RL)
        # rendered fingertips 1.5 mm above the top; the cage never below +0.4 mm; no rendered hand point below 1.5 mm
        drop = min(min(sd(p) for p in tips_r) - 0.0015, min(sd(p) for p in hand_r) - 0.0015, min(sd(p) for p in cage) - 0.0004)
        pb = hero.r.PB["IK_hand." + s]
        Mw = hero.o.matrix_world @ pb.matrix
        Mw.translation.z -= drop
        pb.matrix = hero.o.matrix_world.inverted() @ Mw
        pb.keyframe_insert("location", frame=f, group="IK_hand." + s)
print("RESTAGE S02 counter hands")

bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("RESTAGE saved", OUT)
