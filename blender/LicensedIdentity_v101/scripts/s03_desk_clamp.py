"""Desk clamp, run on the saved film:  blender -b film.blend --python s03_desk_clamp.py
No fingertip may sink below the office desk top. The relaxed / flat hand poses droop the fingers 8-13 cm below the
wrist; a hand whose fingers are over the desk is lifted (its IK target) just enough.
Two-phase so new keys never make the frames between them sag: (1) measure every office frame untouched,
(2) key a smoothed lift on EVERY frame of each affected stretch (+-8 frame ramps). Repeated three times.
Separate pass on the saved file so it measures exactly what the renderer evaluates. Saves in place."""
import bpy
from mathutils import Matrix
S = bpy.context.scene
dk = bpy.data.objects["metal_office_desk.002"]
S.frame_set(400); bpy.context.view_layer.update()
vs = [dk.matrix_world @ v.co for v in dk.data.vertices]
DX0, DX1 = min(v.x for v in vs) - 0.03, max(v.x for v in vs) + 0.03
DY0, DY1 = min(v.y for v in vs) - 0.03, max(v.y for v in vs) + 0.03
DTOP = max(v.z for v in vs)
TIPS = ["finger%d-3" % i for i in range(1, 6)]
RIGS = [bpy.data.objects[n] for n in ("LEAD", "DBL", "EMP", "G1", "G2")]
FR = list(range(329, 713)) + list(range(2510, 5964))
RAMP = 8
for it in range(3):
    need = {}            # (rig, side) -> {frame: d}
    mats = {}            # (rig, side, frame) -> world matrix of the IK target (untouched)
    for f in FR:
        S.frame_set(f)
        for r in RIGS:
            M = r.matrix_world; pb = r.pose.bones
            for sd in "LR":
                ik = pb.get("IK_hand." + sd)
                if ik is None:
                    continue
                mats[(r.name, sd, f)] = M @ ik.matrix
                w = M @ pb["wrist." + sd].head
                if w.z < DTOP - 0.02:
                    continue
                pts = [M @ pb[t + "." + sd].tail for t in TIPS] + [M @ pb[t.replace("-3", "-1") + "." + sd].head for t in TIPS]
                tz = [q.z for q in pts if DX0 < q.x < DX1 and DY0 < q.y < DY1]
                if tz and DTOP + 0.016 - min(tz) > 0:
                    need.setdefault((r.name, sd), {})[f] = (DTOP + 0.016 - min(tz)) * 1.3
    n = 0
    fset = set(FR)
    for (rn, sd), dd in need.items():
        r = bpy.data.objects[rn]; M = r.matrix_world; ik = r.pose.bones["IK_hand." + sd]
        off = {}
        for g, d in dd.items():
            for k in range(-RAMP, RAMP + 1):
                f = g + k
                if f in fset:
                    off[f] = max(off.get(f, 0.0), d * (1.0 - abs(k) / (RAMP + 1.0)))
        for f in sorted(off):
            Wm = mats[(rn, sd, f)].copy(); Wm.translation.z += off[f]
            ik.matrix = M.inverted() @ Wm
            ik.keyframe_insert("location", frame=f); n += 1
    print("DESK_CLAMP pass", it, "lifted hand-frames", sum(len(v) for v in need.values()), "keys", n)
S.frame_set(1)
bpy.ops.wm.save_mainfile(compress=True)
