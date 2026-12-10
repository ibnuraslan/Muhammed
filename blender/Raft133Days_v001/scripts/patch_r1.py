p='scripts/03b_anim.py'; s=open(p).read()
def R(a,b):
    global s
    assert a in s, a[:80]; s=s.replace(a,b)
R(" (1,    ('rel', (0.20, -0.30, 0.07)), 'PL', 50, 6.0),"," (1,    ('rel', (0.17, -0.30, -0.09)), 'PL', 45, 6.0),")
R(" (90,   ('rel', (0.15, -0.31, 0.09)), 'PL', 52, 6.0),"," (90,   ('rel', (0.13, -0.32, -0.08)), 'PL', 45, 6.0),")
R(" (160,  ('rel', (0.10, -0.36, 0.14)), 'PLR', 45, 5.0),"," (160,  ('rel', (0.08, -0.40, -0.05)), 'PLR', 42, 5.0),")
R(" (250,  ('rel', (-0.05, -0.32, 0.07)), 'PLR', 58, 6.0),"," (250,  ('rel', (-0.05, -0.32, -0.07)), 'PLR', 50, 6.0),")
R(" (310,  ('rel', (0.12, -0.31, 0.05)), 'PLR', 58, 6.0),"," (310,  ('rel', (0.11, -0.31, -0.07)), 'PLR', 50, 6.0),")
a=s.index("\n (440,  (0.35, -1.62"); b=s.index("\n (760, ")
s=s[:a]+"""
 (440,  (0.35, -1.62, 0.95), 'HOOK', 28, 5.6),
 (458,  (-0.05, -1.85, 0.28), 'HOOK', 30, 5.6),
 (466,  (-0.10, -1.92, 0.03), 'HOOK', 30, 5.6),
 (472,  (-0.12, -1.95, -0.16), 'HOOK', 30, 5.6),
 (505,  ('rel', (-0.30, 0.50, 0.15)), 'HOOK', 35, 4.0),
 (534,  ('rel', (-0.22, 0.45, 0.05)), 'HOOK', 40, 4.0),
 (556,  ('rel', (-0.30, 0.50, -0.35)), 'HOOK', 32, 4.0),
 (580,  (-0.35, -1.60, -0.60), (-0.10, -1.75, 0.10), 28, 4.0),
 (605,  ('rel', (-0.35, 0.45, 0.0)), 'HOOK', 32, 4.0),
 (680,  ('rel', (0.30, 0.55, -0.10)), 'HOOK', 32, 4.0),"""+s[b:]
R(" (1215, (-0.70, -1.55, 0.75), (-1.20, -8.00, 5.50), 24, 8.0),"," (1215, ('rel', (1.6, 2.6, -1.2)), 'GULLF', 40, 8.0),")
R(" (1260, (-0.70, -1.60, 0.78), (3.20, -6.00, 4.00), 24, 8.0),"," (1260, ('rel', (-1.5, 2.2, -1.0)), 'GULLF', 40, 8.0),")
R(" (1295, (-1.00, -1.80, 0.85), (1.80, -2.60, 1.90), 26, 5.6),"," (1295, (-1.00, -1.80, 0.85), 'GULLF', 30, 5.6),")
R("GF = [(1194, (-7, -10, 7.5)), (1230, (-1, -9, 6)), (1260, (3.5, -6, 4.2)), (1290, (2.2, -2.8, 2.2)),","GF = [(1194, (-3, -5.5, 3.6)), (1230, (0.5, -4.6, 3.0)), (1260, (2.2, -3.4, 2.4)), (1290, (1.8, -2.4, 1.7)),")
R(" (1504, (0.25, -1.85, 0.30), (0.20, -2.20, -0.40), 28, 5.6),"," (1500, (0.25, -1.85, 0.22), 'BAIT', 28, 5.6),")
R(" (1516, (0.30, -2.00, -0.35), (0.40, -2.60, -1.40), 28, 5.6),"," (1508, (0.28, -1.95, -0.20), 'BAIT', 28, 5.6),")
R(" (2044, (1.30, -0.95, 1.00), (0.45, -0.20, 0.70), 30, 4.0),"," (2018, (0.20, -1.95, 1.65), (0.30, -0.40, 0.90), 28, 4.0),\n (2044, (1.30, -0.95, 1.00), (0.40, -0.40, 0.70), 30, 4.0),")
R(" (2560, (-0.70, 2.30, 2.20), (20.0, -80.0, 6.00), 24, 8.0),"," (2560, (-1.60, 1.40, 1.25), (20.0, -80.0, 6.00), 24, 8.0),")
R("    f = 2694 + i * 30; ang = R_(-50 + a * 0.95); r = 3.0 - i * 0.08\n    CAM.append((f, (r * math.sin(ang), -0.4 - r * math.cos(ang), 1.6 - 0.04 * i), (0, -0.4, 0.75), 24, 5.6))",
  "    f = 2694 + i * 30; ang = R_(-70 + a * 0.5); r = 2.4 - i * 0.05\n    CAM.append((f, (r * math.sin(ang), -0.4 - r * math.cos(ang), 1.5 - 0.03 * i), (0, -0.35, 0.95), 26, 5.6))")
R(" (2995, ('rel', (0.1, -0.32, 0.2)), 'PL', 40, 6.0),"," (2972, (0.70, -1.70, 1.00), (0.20, -0.85, 0.40), 30, 6.0),\n (2995, ('rel', (0.1, -0.32, 0.2)), 'PL', 40, 6.0),")
R(" (3110, (0.90, -0.40, 0.70), (0.30, -9.00, 1.80), 24, 8.0),"," (3085, (0.90, -1.00, 0.95), (0.30, -4.00, 1.20), 28, 8.0),\n (3110, (0.90, -0.40, 0.70), (0.30, -9.00, 1.80), 24, 8.0),")
R("        elif tgt == 'FACE': t = face_pt()","        elif tgt == 'FACE': t = face_pt()\n        elif tgt == 'HOOK': t = wire.matrix_world.translation.copy()\n        elif tgt == 'BAIT': t = bait.matrix_world.translation.copy()\n        elif tgt == 'GULLF': t = gullf.matrix_world.translation.copy()")
R("""for f in (1942, 1985):
    hand("L", f, Vector((0.2, SY - 0.38, DECK + 0.78)), (0.1, -0.2, 1), (0, -1, 0.1)); hand("R", f, Vector((-0.2, SY - 0.38, DECK + 0.78)), (-0.1, -0.2, 1), (0, -1, 0.1))""",
"""for f in (1942, 1985):
    hand("L", f, Vector((0.15, SY - 0.3, DECK + 0.95)), (0.0, -0.3, 1), (0, -1, 0.2), pole=Vector((0.6, SY - 0.1, DECK + 0.55))); hand("R", f, Vector((-0.15, SY - 0.3, DECK + 0.95)), (0.0, -0.3, 1), (0, -1, 0.2), pole=Vector((-0.6, SY - 0.1, DECK + 0.55)))""")
R("""for f, p in LIFT:
    hand("L", f, Vector(p), (0.15, -0.3, -0.9), (0, 0.6, -0.8), pole=Vector((1.2, 0.2, 1.0)))""",
"""def post_lift():
    pb = rig.pose.bones["IK_hand.L"]; sc.frame_set(2044); l0, q0 = pb.location.copy(), pb.rotation_quaternion.copy()
    w0 = rig.matrix_world @ rig.pose.bones["wrist.L"].head
    for f, p in LIFT:
        pb.location = l0; pb.rotation_quaternion = q0
        pb.keyframe_insert("location", frame=f, group=pb.name); pb.keyframe_insert("rotation_quaternion", frame=f, group=pb.name)
        ikh_move("L", f, Vector(p) - w0)""")
R("POST.append(post_grip_can)","POST.append(post_grip_can); POST.append(post_lift)")
R("key_obj(torch, 220, loc=Vector((-0.34, SY - 0.48, DECK)), rot=(0, 0, 22)); key_obj(torch, 228, loc=Vector((-0.36, SY - 0.49, DECK)), rot=(0, 0, 18))",
  "key_obj(torch, 220, loc=Vector((-0.55, SY - 0.15, DECK)), rot=(0, 0, 62)); key_obj(torch, 228, loc=Vector((-0.6, SY - 0.12, DECK)), rot=(0, 0, 70))")
R("catch.visible_diffuse = False; catch.visible_volume_scatter = False","catch.visible_diffuse = False; catch.visible_volume_scatter = False\nfor l_ in (rim, fill, firel): l_.visible_glossy = False")
R('kv(MOON, "energy", 2368, 0.0); kv(MOON, "energy", 2398, 0.35); kv(MOON, "energy", 2694, 0.35)','kv(MOON, "energy", 2368, 0.0); kv(MOON, "energy", 2398, 1.1); kv(MOON, "energy", 2694, 1.1)')
R("em.inputs[1].default_value = 2.2; Ln.new","em.inputs[1].default_value = 1.1; Ln.new")
R("cr.color_ramp.elements[0].color = (1.0, 0.18, 0.02, 1); cr.color_ramp.elements[1].color = (1.0, 0.85, 0.35, 1)","cr.color_ramp.elements[0].color = (0.9, 0.12, 0.01, 1); cr.color_ramp.elements[1].color = (1.0, 0.55, 0.08, 1)")
R('col = blob("WaterColumn", mat("Spray", (0.85, 0.92, 1.0), rough=0.4, emit=(0.5, 0.6, 0.8), es=0.3)','col = blob("WaterColumn", mat("Spray", (0.85, 0.92, 1.0), rough=0.4)')
R('kv(FIRE, "energy", 2443, 0); kv(FIRE, "energy", 2446, 4e5); kv(FIRE, "energy", 2470, 1.6e5); kv(FIRE, "energy", 2690, 1.0e5)','kv(FIRE, "energy", 2443, 0); kv(FIRE, "energy", 2446, 1.5e5); kv(FIRE, "energy", 2470, 6e4); kv(FIRE, "energy", 2690, 4e4)')
R("lb.location = (hl.x, hl.y - 0.03, hl.z); lb.rotation_euler = (R_(90), 0, 0); lb.scale = (2.4, 2.4, 2.4)",
  """lb.location = (hl.x, hl.y - 0.03, hl.z); lb.rotation_euler = (R_(90), 0, 0); lb.scale = (2.4, 2.4, 2.4)
lbm = lb.data.materials[0].copy(); lb.data.materials[0] = lbm
next(n for n in lbm.node_tree.nodes if n.type == 'TEX_IMAGE').image = bpy.data.images.load("/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_dark.png", check_existing=True)""")
R("print(\"SHEAD\", SHEAD","wm_ = bpy.data.materials['Water']; Nw = wm_.node_tree.nodes; Lw = wm_.node_tree.links\nemw = next(n for n in Nw if n.type == 'EMISSION'); emw.inputs[0].default_value = (0.10, 0.42, 0.72, 1); emw.inputs[1].default_value = 1.0\nnzw = Nw.new('ShaderNodeTexVoronoi'); nzw.inputs['Scale'].default_value = 3.0; rmp = Nw.new('ShaderNodeMapRange'); rmp.inputs[3].default_value = 0.55; rmp.inputs[4].default_value = 1.6\nLw.new(nzw.outputs['Distance'], rmp.inputs[0]); Lw.new(rmp.outputs[0], emw.inputs[1])\nprint(\"SHEAD\", SHEAD")
open(p,'w').write(s); print("PATCHED")
