"""PoolDrainTrap v005 stage E (after 05_retime, on the final frame grid): no finger inside a surface.
blender -b retimed.blend --python 06_contact_fix.py -- out.blend
For every final frame in the contact ranges, the deepest finger point of each hand is measured against the surfaces it
can touch (boy: pool floor + drain collar, the drain opening excepted, and the grate; medic: the stretcher). If it is
inside, the IK hand target moves out along the surface normal by the depth + a 2 mm contact gap, keyed on that frame
(so no interpolation between keys can dip back in). Iterated until clear.
Run it again on its own output until finger_scan.py reports 0 hits (v004: 3 passes: c4 -> c5 -> c6 -> c7)."""
import bpy, sys, math
from mathutils import Vector
OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene; O = bpy.data.objects
FZ = -1.45; GAP = 0.002
def fpts(rig, s):
    r = []
    for pb in rig.pose.bones:
        if pb.name.startswith("finger") and pb.name.endswith("." + s):
            r += [rig.matrix_world @ pb.head, rig.matrix_world @ pb.tail]
    return r
def signed(obj, p):
    if obj.hide_render or obj.hide_viewport: return 9.0, None      # hidden on this frame: nothing to touch
    inv = obj.matrix_world.inverted()
    try: ok, loc, nrm, idx = obj.closest_point_on_mesh(inv @ p)
    except RuntimeError: return 9.0, None
    if not ok: return 9.0, None
    w = obj.matrix_world @ loc; nw = (obj.matrix_world.to_3x3().inverted().transposed() @ nrm).normalized()
    d = p - w
    return (d.length if d.dot(nw) >= 0 else -d.length), nw
def floor_depth(p):
    r = math.hypot(p.x, p.y)
    if r < 0.175: return 9.0, None
    return p.z - (FZ + (0.001 if r <= 0.34 else 0.0)), Vector((0, 0, 1))
def deepest(rig, s, surfs):
    best = (9.0, None)
    for p in fpts(rig, s):
        for fn in surfs:
            d, n = fn(p)
            if d < best[0]: best = (d, n)
    return best
def move_ik(rig, s, f, dW):
    pb = rig.pose.bones["IK_hand." + s]
    d = rig.data.bones["IK_hand." + s].matrix_local.to_3x3().inverted() @ (rig.matrix_world.inverted().to_3x3() @ dW)
    pb.location = pb.location + d; pb.keyframe_insert("location", frame=f, group=pb.name)
BOY, MEDIC, GRATE, STR = O["Boy"], O["Medic"], O["Grate"], O["Stretcher"]
JOBS = [(BOY, range(380, 720), [floor_depth, lambda p: signed(GRATE, p)]),
        (MEDIC, range(1500, 1700), [lambda p: signed(STR, p)])]
from mathutils import Quaternion
def chains(rig, s):
    ch = {}
    for pb in rig.pose.bones:
        n_ = pb.name
        if n_.startswith("finger") and n_.endswith("." + s): ch.setdefault(n_.split("-")[0], []).append(pb)
    return ch.values()
def chain_depth(rig, chain, surfs):
    return min(fn(rig.matrix_world @ q)[0] for pb in chain for q in (pb.head, pb.tail) for fn in surfs)
for rig, frames, surfs in JOBS:
    n = 0; u = 0
    for f in frames:
        for it in range(8):
            sc.frame_set(f); moved = False
            for s in "LR":
                d, nrm = deepest(rig, s, surfs)
                if d < GAP * 0.5 and nrm is not None:
                    move_ik(rig, s, f, nrm * (GAP - d)); moved = True; n += 1
            if not moved: break
        for it in range(12):                 # the arm is at full reach: shift the whole body (root) out instead
            sc.frame_set(f); moved = False
            for s in "LR":
                d, nrm = deepest(rig, s, surfs)
                if d < GAP * 0.25 and nrm is not None:
                    pb = rig.pose.bones["root"]
                    dl = rig.data.bones["root"].matrix_local.to_3x3().inverted() @ (rig.matrix_world.inverted().to_3x3() @ (nrm * (GAP - d)))
                    pb.location = pb.location + dl; pb.keyframe_insert("location", frame=f, group=pb.name)
                    for s2 in "LR":          # keep the other hand where it was: its IK target moves with the root? (IK targets are not
                        pass                 # parented to the root, so only the body shifts)
                    moved = True; n += 1; break
            if not moved: break
        sc.frame_set(f)
        for s in "LR":                       # last resort: the arm cannot move further, so uncurl the finger that is still in
            for chain in chains(rig, s):
                for k in range(6):
                    if chain_depth(rig, chain, surfs) >= GAP * 0.25: break
                    for pb in chain:
                        pb.rotation_mode = 'QUATERNION'
                        pb.rotation_quaternion = pb.rotation_quaternion.slerp(Quaternion(), 0.3)
                        pb.keyframe_insert("rotation_quaternion", frame=f, group=pb.name)
                    u += 1; sc.frame_set(f)
        sc.frame_set(f)
        for s in "LR":                       # a thumb still inside: turn its base joint away until it clears
            th = [rig.pose.bones[n_] for n_ in ("finger1-1." + s, "finger1-2." + s, "finger1-3." + s) if n_ in rig.pose.bones]
            if not th or chain_depth(rig, th, surfs) >= GAP * 0.25: continue
            base = th[0]; base.rotation_mode = 'QUATERNION'; q0 = base.rotation_quaternion.copy(); best = (chain_depth(rig, th, surfs), q0)
            for ax in ("X", "Y", "Z"):
                for ang in (-40, -25, -12, 12, 25, 40):
                    base.rotation_quaternion = q0 @ Quaternion(Vector([1.0 if c == ax else 0.0 for c in "XYZ"]), math.radians(ang))
                    bpy.context.view_layer.update(); d_ = chain_depth(rig, th, surfs)
                    if d_ > best[0] + 1e-5: best = (d_, base.rotation_quaternion.copy())
            base.rotation_quaternion = best[1]; base.keyframe_insert("rotation_quaternion", frame=f, group=base.name); u += 1
    print("CONTACT_FIX", rig.name, "ik moves", n, "uncurls", u)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("CONTACT_OK", OUT)
