"""NeverBathed v004, step 3: fingertips onto surfaces, never inside (FINGER SCAN fix pass).

blender -b in.blend --python 03_fix_fingers.py -- out.blend

Uses finger_scan.scan_frame on every frame. Wherever a fingertip is inside a surface (own trousers on a walk swing,
a hand on the thigh while seated, hands in the pit floor, the villager's hanging hand), the hand's IK control is
moved along the surface normal so the deepest fingertip ends 1.5 mm above the surface. The intended grip of the
villager's hand on the hermit's shoulder in the tub (10b) is pulled onto the cloth the same way (it hovered 5-6 mm).
Moves are keyed per frame and faded in and out over 4 frames inside the same shot. Up to 4 passes, each re-scanning
the frames it changed.
"""
import bpy, sys, os, math
from mathutils import Vector as V

out = sys.argv[sys.argv.index("--") + 1]
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.path.dirname(sys.argv[sys.argv.index("--python") + 1])
FINGER_LIB = True
SCAN_RADIUS = 0.05
exec(compile(open(os.path.join(HERE, "finger_scan.py")).read().split("# ---- MAIN")[0], "finger_scan.py", "exec"))

sc = bpy.context.scene
OB = bpy.data.objects
TARGET = 0.0015
starts = sorted(m.frame for m in sc.timeline_markers)


def shot_of(f):
    s = starts[0]
    for x in starts:
        if f >= x:
            s = x
    return s


def wants_contact(n, side, f, obj):
    """near-touches that are meant to be contacts: the villager's hands on the hermit's shoulders in the tub"""
    return n == "V1" and 1547 <= f <= 1621 and obj.startswith("AmouO")


def needed_moves(frames):
    moves = {}
    for f in frames:
        per = {}
        for n, fn, d, obj, nor in scan_frame(f):
            side = fn.split(".")[1]
            if d < 0 or (TARGET * 2 < d <= 0.008 and wants_contact(n, side, f, obj)):
                k = (n, side)
                if k not in per or d < per[k][0]:
                    per[k] = (d, nor)
        for k, (d, nor) in per.items():
            step = TARGET - d
            step = max(-0.008, min(step, 0.05))
            moves.setdefault(k, {})[f] = nor.normalized() * step
    return moves


def apply(moves):
    touched = set()
    for (n, side), fm in moves.items():
        rig = OB[n]; pb = rig.pose.bones["IK_hand." + side]
        frames = set(fm)
        full = {}
        for f, mv in fm.items():
            full[f] = mv
        # fade in/out over 4 frames, same shot only
        fade = {}
        for f, mv in fm.items():
            for dd in range(1, 5):
                for g in (f - dd, f + dd):
                    if g in frames or shot_of(g) != shot_of(f) or g < sc.frame_start or g > sc.frame_end:
                        continue
                    w = 1.0 - dd / 5.0
                    if g not in fade or fade[g].length < (mv * w).length:
                        fade[g] = mv * w
        allm = dict(fade); allm.update(full)
        base = {}
        for f in sorted(allm):
            sc.frame_set(f)
            base[f] = pb.matrix.copy()
        Rinv = rig.matrix_world.inverted().to_3x3()
        for f in sorted(allm):
            sc.frame_set(f)
            M = base[f].copy()
            M.translation = M.translation + Rinv @ allm[f]
            pb.matrix = M
            pb.keyframe_insert("location", frame=f, group=pb.name)
            touched.add(f)
    return touched


frames = list(range(sc.frame_start, sc.frame_end + 1))
total = 0
for p in range(4):
    mv = needed_moves(frames)
    nk = sum(len(v) for v in mv.values())
    print("PASS", p, "hand-frames to move", nk, {k: len(v) for k, v in mv.items()}, flush=True)
    if nk == 0:
        break
    total += nk
    touched = apply(mv)
    frames = sorted(touched)
print("FIX_TOTAL", total)
for m, v in VIS_RESTORE:
    m.show_viewport = v
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("FIX_OK", out)
