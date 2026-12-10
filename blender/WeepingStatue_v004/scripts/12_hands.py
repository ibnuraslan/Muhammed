"""WeepingStatue v004, step 3: fingertip contacts to 0-3 mm (FINGER SCAN fixes).
Input: the contact list from qa_finger_scan.py (events JSON); 12_hands_plan.py turns it into contacts.
For every contact the hand's IK target (IK_hand.L/R location only; finger poses, wrist angle and all other keys stay)
is first baked on every frame of the contact plus an easing margin (so no Bezier segment re-shapes), then offset per
frame along the surface normal (for a person's own clothes: straight out from the body axis) so the deepest fingertip skin of that hand sits at the target distance. The offsets
are smoothed over 5 frames and eased in/out over RAMP frames; then the hand is re-measured and the residual fixed
(up to 3 passes).
  blender -b stage.blend --python 12_hands.py -- events.json out.blend
"""
import bpy, sys, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index("--") + 1:]
EV, OUT = a[0], a[1]
sc = bpy.context.scene
exec(open(__file__.replace("12_hands.py", "lib_keys.py")).read())
TARGET = 0.0015; RAMP = 8; MAXGAP = 3
CUTS = sorted(b["frame"] for b in json.load(open(__file__.replace("scripts/12_hands.py", "beats.json"))))
# decal planes measure against the solid they sit on
SURF_ALIAS = {"S1_WetStreak": "S1_CrossBeam", "S1_WetPool": "S1_Plinth"}

DIRS6 = [Vector(v) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
def enclosed(tr, p, reach=0.6):
    """a point is inside a (possibly open) shell only when rays in at least 4 of the 6 axis directions hit it
    (a hand below a jacket hem is NOT inside the jacket even though the hem's normal says so)"""
    return sum(1 for d in DIRS6 if tr.ray_cast(p, d, reach)[0] is not None) >= 4

_tipidx, _sbvh = {}, {}
ARMKEYS = ("clavicle", "shoulder", "upperarm", "lowerarm", "wrist", "finger", "metacarpal", "hand")
_trunkpolys = {}
def trunk_bvh(body, dg):
    """the person's own skin without the arms and hands (same definition as qa_finger_scan.py)"""
    be = body.evaluated_get(dg); me = be.to_mesh(); mw = be.matrix_world
    if body.name not in _trunkpolys:
        names = {g.index: g.name for g in body.vertex_groups}
        keep = []
        for v in me.vertices:
            gs = [(g.weight, names.get(g.group, "")) for g in v.groups if names.get(g.group, "") in body.parent.pose.bones]
            dom = max(gs)[1] if gs else ""
            keep.append(not any(k in dom for k in ARMKEYS))
        _trunkpolys[body.name] = [tuple(p.vertices) for p in me.polygons if all(keep[i] for i in p.vertices)]
    tr = BVHTree.FromPolygons([mw @ v.co for v in me.vertices], _trunkpolys[body.name]); be.to_mesh_clear(); return tr

def surf_bvh(name, dg):
    if name.endswith("#trunk"): return trunk_bvh(bpy.data.objects[name[:-6]], dg)
    if name in _sbvh: return _sbvh[name]
    so = bpy.data.objects[name].evaluated_get(dg); sm = so.to_mesh(); smw = so.matrix_world
    tr = BVHTree.FromPolygons([smw @ v.co for v in sm.vertices], [tuple(p.vertices) for p in sm.polygons]); so.to_mesh_clear()
    if name.startswith(("S1_", "S2_")): _sbvh[name] = tr          # set pieces do not move
    return tr

def measure(rig, side, surf_name, dg):
    """deepest signed skin distance (m) of the hand's distal finger segments to the surface, and the normal there"""
    body = next(c for c in rig.children if c.type == 'MESH' and c.name.endswith(".body"))
    tr = surf_bvh(surf_name, dg)
    be = body.evaluated_get(dg); me = be.to_mesh(); mw = be.matrix_world
    key = (rig.name, side)
    if key not in _tipidx:
        gi = {g.name: g.index for g in body.vertex_groups}
        ks = {gi["finger%d-3.%s" % (i, side)] for i in range(1, 6)}
        _tipidx[key] = [v.index for v in me.vertices if any(g.group in ks and g.weight > 0.5 for g in v.groups)]
    best = None
    for i in _tipidx[key]:
        p = mw @ me.vertices[i].co
        loc, nrm, idx, d = tr.find_nearest(p, 0.12)
        if loc is None: continue
        sd = d if ((p - loc).dot(nrm) >= 0 or (d > 0.004 and not enclosed(tr, p))) else -d
        if best is None or sd < best[0]: best = (sd, nrm.copy(), p.copy())
    be.to_mesh_clear(); return best

def ik_fcs(rig, side):
    path = 'pose.bones["IK_hand.%s"].location' % side
    return sorted([fc for fc in chans(rig) if fc.data_path == path], key=lambda c: c.array_index)

def local_delta(rig, pb, dworld):
    """world-space move of the bone -> change of its location channels at the current frame"""
    M = pb.matrix.copy(); M2 = M.copy(); M2.translation += rig.matrix_world.inverted().to_3x3() @ dworld
    B1 = rig.convert_space(pose_bone=pb, matrix=M, from_space='POSE', to_space='LOCAL')
    B2 = rig.convert_space(pose_bone=pb, matrix=M2, from_space='POSE', to_space='LOCAL')
    return B2.translation - B1.translation

def add_at(fcs, f, dl):
    for i in range(3):
        k = min(fcs[i].keyframe_points, key=lambda x: abs(x.co.x - f))
        assert abs(k.co.x - f) < 1e-3
        k.co.y += dl[i]; k.handle_left.y += dl[i]; k.handle_right.y += dl[i]
    for fc in fcs: fc.update()

def smooth(d, w=2):
    ks = sorted(d); out = {}
    for f in ks:
        nb = [d[g] for g in range(f - w, f + w + 1) if g in d]
        out[f] = sum(nb, Vector()) / len(nb)
    return out

def fix_contact(rig_name, side, surf, frames, target=TARGET):
    rig = bpy.data.objects[rig_name]; pb = rig.pose.bones["IK_hand." + side]
    surf = SURF_ALIAS.get(surf, surf)
    f0, f1 = min(frames), max(frames)
    s0 = max([c for c in CUTS if c <= f0], default=sc.frame_start)          # the easing never crosses a hard cut
    s1 = min([c - 1 for c in CUTS if c > f1], default=sc.frame_end)
    r0, r1 = max(s0, f0 - RAMP), min(s1, f1 + RAMP)
    fcs = ik_fcs(rig, side)
    for fc in fcs:                                   # freeze the curve: one linear key per frame over the contact + ramps
        rekey(fc, r0, r1, {f: fc.evaluate(f) for f in range(r0, r1 + 1)}, interp='LINEAR', cut=False)
    wr = rig.pose.bones["wrist." + side]
    for f in range(r0, r1 + 1):                      # an out-of-reach IK target is first put where the hand already is
        sc.frame_set(f)                              # (no visible change: the arm is already stretched towards it)
        gap = (rig.matrix_world @ wr.head) - (rig.matrix_world @ pb.head)
        if gap.length > 0.01: add_at(fcs, f, local_delta(rig, pb, gap))
    own = surf in [c.name for c in rig.children_recursive]          # own clothes (own skin '#trunk' uses its normal)
    sp = rig.pose.bones["spine03"]
    hist = []
    for p in range(8 if own else 4):
        corr = {}
        for f in range(f0, f1 + 1):
            sc.frame_set(f); m = measure(rig, side, surf, bpy.context.evaluated_depsgraph_get())
            if m is None: continue
            sd, n, tip = m
            if own:      # own clothes: push straight out from the body axis (the cloth normal flips at hems/pockets)
                ax = rig.matrix_world @ sp.head; rd = tip - ax; rd.z = 0
                if rd.length > 1e-4: n = rd.normalized()
            if p > 0 and 0.0 <= sd - (target - 0.0015) <= 0.003: continue     # already inside the 0-3 mm band
            if sd > 0.03: continue                                               # not near this surface on this frame
            corr[f] = n * (target - sd)
        if not corr: break
        if p == 0: corr = smooth(corr)
        ks = sorted(corr)
        if p == 0:                                    # ease in / out with the first / last correction
            for i in range(1, RAMP + 1):
                w = 1 - i / (RAMP + 1)
                if ks[0] - i >= r0: corr[ks[0] - i] = corr[ks[0]] * w
                if ks[-1] + i <= r1: corr[ks[-1] + i] = corr[ks[-1]] * w
        for f in sorted(corr):
            sc.frame_set(f); add_at(fcs, f, local_delta(rig, pb, corr[f]))
        hist.append(len(corr))
    for p in range(3):                               # safety: nothing inside anywhere in the eased range
        corr = {}
        for f in range(r0, r1 + 1):
            sc.frame_set(f); m = measure(rig, side, surf, bpy.context.evaluated_depsgraph_get())
            if m and m[0] < 0: corr[f] = (m[2] - (rig.matrix_world @ sp.head)).normalized() * (target - m[0]) if own else m[1] * (target - m[0])
        for f in sorted(corr):
            sc.frame_set(f); v = corr[f]
            if own: v.z = 0
            add_at(fcs, f, local_delta(rig, pb, v))
        if not corr: break
        hist.append("s%d" % len(corr))
    res = []
    for f in sorted(set(frames)):
        sc.frame_set(f); m = measure(rig, side, surf, bpy.context.evaluated_depsgraph_get())
        if m and m[0] < 0.03: res.append(m[0] * 1000)
    lo, hi = (min(res), max(res)) if res else (float('nan'), float('nan'))
    print("HANDFIX %-12s hand.%s on %-32s %4d-%4d passes %s  contact frames after: %.1f..%.1f mm" % (
        rig_name, side, surf, f0, f1, hist, lo, hi))
    return lo, hi

events = json.load(open(EV))
exec(open(__file__.replace("12_hands.py", "12_hands_plan.py")).read())
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("HANDS saved", OUT)
