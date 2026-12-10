p='scripts/03b_anim.py'; s=open(p).read()
def R(a,b):
    global s
    assert a in s, a[:80]; s=s.replace(a,b)
a=s.index("LIFT = [(2090"); b=s.index("POST.append(post_lift)\n")+len("POST.append(post_lift)\n")
s=s[:a]+'''HIT = Vector((SHEAD.x + 0.04, SHEAD.y + 0.03, SHEAD.z))
CANPATH = [(2090, (0.28, -0.55, DECK + 0.30)), (2125, (0.02, -0.78, DECK + 0.62)), (2144, tuple(HIT)), (2170, (-0.05, -0.8, DECK + 0.60)),
           (2194, tuple(HIT)), (2207, (-0.08, -0.82, DECK + 0.55)), (2219, tuple(HIT)), (2236, (0.1, -0.62, DECK + 0.35)),
           (2256, (0.45, -0.32, DECK + 0.04)), (2262, (0.45, -0.32, DECK))]
key_obj(can, 2044, loc=CANP, rot=(0, 0, -20))
for f, p in CANPATH:
    tilt = 8 if Vector(p) == HIT else 0
    key_obj(can, f, loc=Vector(p), rot=(tilt, 0, -20))
for fc in all_fcurves(can):
    for k in fc.keyframe_points:
        if int(k.co[0]) in (2144, 2194, 2219): k.interpolation = 'LINEAR'
def post_drive_can():
    pb = rig.pose.bones["IK_hand.L"]; sc.frame_set(2044); l0, q0 = pb.location.copy(), pb.rotation_quaternion.copy()
    w0 = rig.matrix_world @ rig.pose.bones["wrist.L"].head
    off = w0 - can.matrix_world.translation
    for f in list(range(2046, 2263, 3)) + [2144, 2194, 2219, 2262]:
        pb.location = l0; pb.rotation_quaternion = q0
        pb.keyframe_insert("location", frame=f, group=pb.name); pb.keyframe_insert("rotation_quaternion", frame=f, group=pb.name)
        for _ in range(3):
            sc.frame_set(f); e = (can.matrix_world.translation + off) - (rig.matrix_world @ rig.pose.bones["wrist.L"].head)
            if e.length < 0.004: break
            ikh_move("L", f, e)
POST.append(post_drive_can)
'''+s[b:]
R('''    bake_attach(can, "L", 2044, 2258)
    sc.frame_set(2258); M = can.matrix_world.copy(); loc_r = RAFT.matrix_world.inverted() @ M.translation
    key_obj(can, 2264, loc=Vector((loc_r.x, loc_r.y, DECK)), rot=(0, 0, -30))
''','')
R('kneel(2256, h=0.5, lean=34, side=-6, twist=-10, head=(26, 20))','kneel(2256, h=0.5, lean=30, side=-8, twist=-12, head=(26, 20))')
R("for f in (2144, 2194, 2219): spray(f, SHEAD + Vector((0, 0, 0.02)))","for f in (2144, 2194, 2219): spray(f, SHEAD + Vector((0, 0, 0.04)))")
# small fish on the hook at the bite
R("SF = [(470, (-1.7, -2.8, -1.6), 90), (500, (-1.0, -2.55, -1.4), 80), (526, (-0.42, -2.36, -1.3), 95)]",
  "SF = [(470, (-1.6, -2.7, -1.55), 90), (500, (-0.95, -2.45, -1.4), 80), (526, (-0.42, -2.26, -1.3), 92), (533, (-0.36, -2.25, -1.28), 92)]")
R(" (505,  ('rel', (-0.30, 0.50, 0.15)), 'HOOK', 35, 4.0),"," (505,  ('rel', (0.40, 0.60, 0.10)), 'HOOK', 32, 4.0),")
R(" (534,  ('rel', (-0.22, 0.45, 0.05)), 'HOOK', 40, 4.0),"," (534,  ('rel', (0.30, 0.45, 0.02)), 'HOOK', 38, 4.0),")
R(" (556,  ('rel', (-0.30, 0.50, -0.35)), 'HOOK', 32, 4.0),"," (556,  (-0.45, -1.85, -0.85), (-0.05, -1.75, -0.10), 26, 4.0),")
R(" (605,  ('rel', (-0.35, 0.45, 0.0)), 'HOOK', 32, 4.0),"," (605,  ('rel', (-0.35, 0.45, -0.35)), 'HOOK', 32, 4.0),")
R(" (2560, (-1.60, 1.40, 1.25), (20.0, -80.0, 6.00), 24, 8.0),"," (2560, (-1.60, 1.40, 1.25), (20.0, -80.0, 6.00), 24, 8.0),\n (2592, (-1.40, -1.20, 1.35), (0.00, -0.30, 1.35), 30, 5.6),")
open(p,'w').write(s); print("PATCHED")
