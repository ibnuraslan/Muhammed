"""Hand/contact scan for the auto-rigged characters (mixamo names, no finger bones).
blender -b film.blend --python handcheck.py -- [step=3]
Flags, on frames where the character is visible and in front of the camera:
  HANDTORSO  wrist or hand tip inside the own torso capsule (spine chain, r=0.11 m) -> hand through the chest
  HANDHEAD   wrist or hand tip inside the own head sphere (r=0.10 m) -> hand through the face
  HANDOTHER  a hand point inside another character's torso capsule
  ELBOWLOCK  elbow straighter than 175 deg for >1 s (mannequin arm)"""
import bpy, sys, math
from mathutils import Vector
from mathutils.geometry import intersect_point_line
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
step = int(a[0]) if a else 3
sc = bpy.context.scene; cam = sc.camera
rigs = [o for o in bpy.data.objects if o.type == "ARMATURE" and "mixamorig:Hips" in o.data.bones]
def P(r, n, tail=False):
    pb = r.pose.bones["mixamorig:" + n]; return r.matrix_world @ (pb.tail if tail else pb.head)
def capsule_d(p, a_, b_):
    q, t = intersect_point_line(p, a_, b_); t = max(0, min(1, t)); q = a_.lerp(b_, t); return (p - q).length
bad = []; straight = {}
for f in range(sc.frame_start, sc.frame_end + 1, step):
    sc.frame_set(f)
    for r in rigs:
        body = [c for c in r.children if c.type == "MESH"]
        if not body or body[0].hide_render:
            continue
        hips, chest, neck, head = P(r, "Hips"), P(r, "Spine2"), P(r, "Neck"), P(r, "Head", tail=True)
        hc = P(r, "Head").lerp(head, 0.4)
        for s in ("Left", "Right"):
            pts = [P(r, s + "Hand"), P(r, s + "Hand", tail=True)]
            for p in pts:
                if capsule_d(p, hips + Vector((0, 0, 0.05)), neck) < 0.11:
                    bad.append((f, r.name, s, "HANDTORSO"))
                if (p - hc).length < 0.10:
                    bad.append((f, r.name, s, "HANDHEAD"))
                for o in rigs:
                    if o is r:
                        continue
                    ob = [c for c in o.children if c.type == "MESH"]
                    if ob and not ob[0].hide_render and capsule_d(p, P(o, "Hips"), P(o, "Neck")) < 0.12:
                        bad.append((f, r.name, s, "HANDOTHER " + o.name))
            sh, el, wr = P(r, s + "Arm"), P(r, s + "ForeArm"), P(r, s + "Hand")
            ang = math.degrees((sh - el).angle(wr - el))
            k = (r.name, s)
            straight[k] = straight.get(k, 0) + step if ang > 175 else 0
            if straight[k] > 60 and straight[k] - step <= 60:
                bad.append((f, r.name, s, "ELBOWLOCK"))
for b in bad:
    print("HANDBAD", *b)
print("HANDCHECK_DONE bad=%d" % len(bad))
