"""Per-frame arm self-intersection check (client rule, Dec 16 2026: "arms and hands passing through each other").
Capsules on the bone axes of the cast rigs (rig_cast.py names):
  ARMARM    left forearm/hand capsule overlaps the right forearm/hand capsule of the same character
  ARMTORSO  a forearm/hand axis point is inside the character's own torso capsule
  ARMOTHER  a hand/glove axis point is inside another character's torso or head (intended contacts are listed)
Only frames where the character is in the camera frustum are reported.
blender -b film.blend --python arm_cross_check.py -- out.json [step=2]"""
import bpy, sys, json
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
a = sys.argv[sys.argv.index('--') + 1:]
OUT = a[0]; STEP = int(a[1]) if len(a) > 1 else 2
sc = bpy.context.scene; cam = sc.camera
for o in bpy.data.objects:
    if o.type == 'MESH': o.hide_viewport = True   # bones only: fast
RIGS = [o for o in bpy.data.objects if o.type == 'ARMATURE' and 'forearm.L' in o.pose.bones]
TORSO_R = {'frank': 0.20, 'harold': 0.12, 'mia': 0.12}
GLOVED = {'leo': (1, 1440), 'cole': (1, 2060)}
INTENDED = [  # (frame range, hand owner, other) contacts that are the story
    ((13, 97), 'cole', 'leo'), ((175, 228), 'cole', 'leo'), ((530, 566), 'cole', 'leo'),
    ((965, 1285), 'harold', 'cole'), ((965, 1285), 'cole', 'harold')]   # frames on the VO timeline
def seg_dist(p1, q1, p2, q2):
    best = 1e9
    for i in range(9):
        a_ = p1.lerp(q1, i / 8)
        d = q2 - p2; t = max(0, min(1, (a_ - p2).dot(d) / max(1e-9, d.length_squared)))
        best = min(best, (a_ - (p2 + d * t)).length)
    return best
def pt_seg(p, a_, b_):
    d = b_ - a_; t = max(0, min(1, (p - a_).dot(d) / max(1e-9, d.length_squared)))
    return (p - (a_ + d * t)).length
def W(r, b, tail=False):
    pb = r.pose.bones[b]; return r.matrix_world @ (pb.tail if tail else pb.head)
flags = {}
def flag(f, k, msg): flags.setdefault(str(f), []).append(k + ': ' + msg)
for f in range(sc.frame_start, sc.frame_end + 1, STEP):
    sc.frame_set(f)
    live = []
    for r in RIGS:
        body = bpy.data.objects.get(r.name + '_body')
        if body is not None and body.hide_render: continue
        hp = W(r, 'head')
        c = world_to_camera_view(sc, cam, hp)
        if not (-0.1 < c.x < 1.1 and -0.1 < c.y < 1.1 and c.z > 0): 
            # also accept if any hand is in view
            vis_ = False
            for s in 'LR':
                c2 = world_to_camera_view(sc, cam, W(r, 'hand.' + s, True))
                if -0.05 < c2.x < 1.05 and -0.05 < c2.y < 1.05 and c2.z > 0: vis_ = True
            if not vis_: continue
        live.append(r)
    for r in live:
        n = r.name; tr = TORSO_R.get(n, 0.13)
        gl = GLOVED.get(n); hr = 0.075 if gl and gl[0] <= f <= gl[1] else 0.045
        segs = {}
        for s in 'LR':
            segs['fa' + s] = (W(r, 'forearm.' + s), W(r, 'forearm.' + s, True), 0.04)
            segs['ha' + s] = (W(r, 'hand.' + s), W(r, 'hand.' + s, True), hr)
        for x in ('faL', 'haL'):
            for y in ('faR', 'haR'):
                p1, q1, r1 = segs[x]; p2, q2, r2 = segs[y]
                d = seg_dist(p1, q1, p2, q2)
                if d < r1 + r2 - 0.015: flag(f, 'ARMARM', f'{n} {x}-{y} overlap {100 * (r1 + r2 - d):.1f} cm')
        t0, t1 = W(r, 'spine'), W(r, 'neck')
        for x in ('faL', 'faR', 'haL', 'haR'):
            p, q, rr = segs[x]
            for i in range(1, 6):
                pt = p.lerp(q, i / 5)
                if pt_seg(pt, t0, t1) < tr - 0.03:
                    flag(f, 'ARMTORSO', f'{n} {x} inside own torso'); break
        for o in live:
            if o is r: continue
            intended = any(rg[0] <= f <= rg[1] and ow == n and ot == o.name for (rg, ow, ot) in INTENDED)
            ot0, ot1 = W(o, 'spine'), W(o, 'neck'); otr = TORSO_R.get(o.name, 0.13)
            oh = W(o, 'head').lerp(W(o, 'head', True), 0.4)
            for x in ('haL', 'haR', 'faL', 'faR'):
                p, q, rr = segs[x]
                for i in range(0, 6):
                    pt = p.lerp(q, i / 5)
                    if pt_seg(pt, ot0, ot1) < otr - 0.02 or (pt - oh).length < 0.10:
                        flag(f, 'ARMOTHER' + ('(intended)' if intended else ''), f'{n} {x} inside {o.name}'); break
summary = {}
for f, l in flags.items():
    for m in l:
        k = m.split(':')[0]; summary[k] = summary.get(k, 0) + 1
json.dump({'summary': summary, 'flags': flags}, open(OUT, 'w'), indent=1)
print('ARMCHECK', summary)
