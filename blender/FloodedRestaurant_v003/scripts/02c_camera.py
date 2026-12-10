# The ONE camera (exec'd by 02_animate.py): three continuous runs joined by two plunges through brown water
# (A -> memory B at b5, B -> A at b6). Keys: (frame, position, look-at). PCHIP per axis, keyed every 2 frames.
b = BF
S1 = [  # A: the dining room filling with clean water, out through the open east window, the river, the sign, the dive
    (1, (2.6, 0.35, 0.82), (-0.6, 2.9, 0.95)), (60, (1.9, 0.75, 0.95), (-0.4, 2.9, 1.1)), (130, (1.15, 1.2, 1.3), (0.1, 2.9, 1.4)),
    (210, (0.55, 1.55, 1.5), (0.25, 2.9, 1.52)), (290, (-0.35, 1.45, 1.4), (-0.15, 2.8, 1.25)), (b["b2"], (0.0, 1.0, 1.4), (-0.4, 2.8, 1.2)),
    (440, (-0.45, 0.0, 1.45), (-0.75, 2.85, 1.1)), (490, (-0.75, 0.15, 1.4), (-1.05, 2.85, 1.0)), (525, (-0.6, 0.9, 1.5), (0.6, 2.6, 1.6)),
    (562, (1.6, 0.9, 1.85), (0.3, 2.9, 1.45)), (600, (2.6, -0.15, 2.05), (0.4, 2.8, 1.4)),
    (630, (2.9, -3.0, 2.0), (1.2, 2.5, 2.0)), (670, (2.9, -5.4, 2.4), (2.4, 0.0, 3.4)), (720, (2.85, -5.7, 2.4), (2.4, 0.0, 3.45)),
    (780, (2.85, -5.95, 2.4), (2.4, 0.0, 3.5)), (805, (2.8, -6.2, 1.85), (2.6, -2.0, 1.2)),
    (b["b5"] - 1, (2.8, -6.3, 1.15), (2.7, -3.0, 1.0))]
S2 = [  # B (v003): in the street facing him in his open front door; the river runs in, the mud, the debris, the wave carries us in with it
    (b["b5"], (100.5, -3.2, 1.7), (100.05, 0.4, 1.3)), (885, (100.45, -2.75, 1.65), (100.05, 0.45, 1.25)),
    (935, (100.45, -2.3, 1.5), (100.0, 0.7, 1.0)), (985, (100.45, -2.2, 1.55), (100.1, 0.9, 1.15)),
    (1005, (100.6, -2.6, 1.55), (100.35, 0.4, 1.0)), (1030, (100.45, -2.1, 1.65), (100.0, 1.0, 1.35)),
    (1060, (100.3, -0.6, 1.75), (100.0, 1.9, 1.35)), (1100, (100.25, 0.2, 1.7), (100.0, 2.4, 1.3)),
    (b["b6"] - 22, (100.2, 0.4, 1.55), (100.0, 2.6, 1.2)), (b["b6"] - 1, (100.2, 0.4, 1.0), (100.0, 2.6, 0.9))]
S3 = [  # A again: he fills it first; the cross-section; the river drops; the pump; the room dries; open again
    (b["b6"], (-2.0, 0.8, 1.05), (0.3, 2.9, 1.2)), (b["b6"] + 66, (-1.3, 1.1, 1.3), (0.2, 2.9, 1.42)),
    (b["b6"] + 146, (-0.4, 1.4, 1.55), (0.3, 2.9, 1.55)), (b["b6"] + 226, (0.75, 1.5, 1.6), (0.2, 2.8, 1.45)),
    (1484, (0.65, 0.9, 1.6), (0.1, 2.6, 1.1)), (b["b7"], (0.3, 1.25, 1.6), (0.3, 2.9, 1.4)),
    (b["b7"] + 42, (0.3, -0.6, 2.3), (0.3, 2.9, 1.2)), (b["b7"] + 100, (0.8, -5.5, 1.45), (0.6, 3.0, 1.1)),
    (b["b7"] + 150, (0.9, 0.6, 1.75), (0.6, 2.9, 1.45)), (b["b7"] + 215, (1.0, 1.4, 1.7), (0.6, 2.9, 1.5)),
    (b["b7"] + 240, (1.05, 1.35, 1.7), (0.6, 2.9, 1.5)),
    (b["b7"] + 274, (4.2, -3.6, 1.05), (5.15, 0.5, 0.55)), (b["b7"] + 316, (6.6, -3.4, 1.05), (5.3, 0.5, 0.55)),
    (b["b7"] + 344, (3.2, -1.2, 2.35), (1.2, 2.9, 1.5)), (b["b7"] + 378, (1.0, 1.3, 1.75), (0.5, 2.9, 1.55)), (b["b7"] + 520, (0.9, 1.1, 1.7), (0.4, 2.9, 1.5)),
    (b["b8"] + 40, (1.5, 1.25, 1.72), (0.45, 2.9, 1.5)), (b["b8"] + 60, (3.4, 3.1, 2.25), (6.4, 3.9, 1.1)), (b["b8"] + 78, (5.7, 3.55, 2.25), (6.6, 3.9, 0.2)),
    (b["b8"] + 100, (6.8, 2.5, 1.9), (6.5, 4.0, 0.05)), (b["b8"] + 124, (6.7, 2.65, 1.85), (6.45, 4.0, 0.05)),
    (b["b8"] + 140, (5.7, 3.5, 2.25), (4.0, 3.4, 1.6)), (b["b8"] + 156, (3.5, 3.1, 2.15), (0.8, 3.0, 1.45)), (b["b8"] + 178, (1.4, 1.3, 1.7), (0.4, 2.9, 1.45)),
    (b["b9"] - 2, (0.5, 0.1, 1.6), (0.3, 2.9, 1.3)), (b["b9"] + 10, (0.3, 0.45, 1.6), (0.3, 2.9, 1.35)),
    (b["b9"] + 40, (-0.8, 1.55, 1.7), (0.3, 2.9, 1.6)), (b["b10"], (0.6, 1.2, 1.6), (0.3, 2.9, 1.55)),
    (b["b10"] + 35, (0.3, 1.55, 1.55), (0.3, 2.9, 1.38)), (b["b10"] + 70, (0.25, 1.45, 1.58), (0.3, 2.9, 1.4)),
    (b["b10"] + 105, (0.3, -0.5, 1.72), (0.3, 2.9, 1.5)), (b["b10"] + 150, (0.4, -4.0, 1.9), (0.3, 2.9, 1.5)),
    (b["b10"] + 178, (0.45, -4.6, 1.95), (0.3, 2.9, 1.5)),
    (b["b10"] + 214, (8.2, -9.8, 7.3), (5.9, 6.0, -0.6)), (F_END, (8.5, -10.3, 7.7), (5.9, 6.0, -0.6))]
def run(keys):
    fr = [k[0] for k in keys]
    P = [pchip([(k[0], k[1][i]) for k in keys]) for i in range(3)]
    T = [pchip([(k[0], k[2][i]) for k in keys]) for i in range(3)]
    for f in list(range(fr[0], fr[-1], 2)) + [fr[-1]]:
        cam.location = [P[i](f) for i in range(3)]; tgt.location = [T[i](f) for i in range(3)]
        cam.keyframe_insert("location", frame=f); tgt.keyframe_insert("location", frame=f)
for seg in (S1, S2, S3): run(seg)
for o in (cam, tgt):
    for fc in iter_fcurves(o.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
# the two jumps happen between consecutive frames inside brown water: make them hard (CONSTANT on the last key of a run)
for o in (cam, tgt):
    for fc in iter_fcurves(o.animation_data.action):
        for kp in fc.keyframe_points:
            if int(round(kp.co.x)) in (b["b5"] - 1, b["b6"] - 1): kp.interpolation = 'CONSTANT'
# lens: 24 mm, a little longer on the sign and on the faces
for f, l in ((1, 22), (130, 26), (300, 24), (b["b2"], 24), (440, 18), (500, 18), (b["b3"], 22), (562, 26), (600, 22), (670, 24), (780, 24), (b["b5"] - 1, 22), (b["b5"], 24), (885, 26), (935, 26), (1005, 24), (1030, 28), (1100, 28),
             (b["b6"], 24), (b["b6"] + 146, 28), (b["b7"] + 40, 24), (b["b7"] + 100, 26), (b["b7"] + 150, 30), (b["b7"] + 215, 34), (b["b7"] + 240, 34), (b["b7"] + 274, 30), (b["b7"] + 316, 30),
             (b["b7"] + 378, 34), (b["b7"] + 520, 34), (b["b8"] + 40, 34), (b["b8"] + 78, 24), (b["b8"] + 124, 24), (b["b8"] + 178, 32), (b["b8"] + 222, 28), (b["b9"] + 40, 26), (b["b10"] + 35, 32), (b["b10"] + 70, 32), (b["b10"] + 105, 50), (b["b10"] + 150, 80), (b["b10"] + 178, 85), (b["b10"] + 214, 18), (F_END, 16)):
    cd.lens = l; cd.keyframe_insert("lens", frame=f)


# quality bar: depth of field on the close-ups (focus on the look-at point), sharp wides; motion blur with the shutter opening ON the frame
cd.dof.use_dof = True; cd.dof.focus_object = tgt
for f in range(1, F_END + 1, 4):
    fs(f); dist = (cam.matrix_world.translation - tgt.matrix_world.translation).length
    cd.dof.aperture_fstop = max(2.8, min(16.0, 1.6 * dist)); cd.dof.keyframe_insert("aperture_fstop", frame=f)
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.1
try: sc.render.motion_blur_position = 'START'
except Exception: sc.cycles.motion_blur_position = 'START'
for o in O:
    if o.name.startswith(("FX_Drop", "FX_SurgeDrop", "B_Log", "B_Branch", "OUT_Log", "OUT_Branch")): o.cycles.use_motion_blur = False

# the two hand-offs inside muddy water: an opaque, swirling mud veil just in front of the lens (<= 0.2 s each)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -0.12)); veil = bpy.context.active_object; veil.name = "FX_MudVeil"
veil.parent = cam; veil.matrix_parent_inverse = Matrix.Identity(4); veil.location = (0, 0, -0.12); veil.scale = (0.4, 0.4, 1)
mv = bpy.data.materials.new("M_MudVeil"); mv.use_nodes = True; _n = mv.node_tree.nodes; _p = _n["Principled BSDF"]
_t = _n.new("ShaderNodeTexNoise"); _t.inputs["Scale"].default_value = 3.0; _t.inputs["Distortion"].default_value = 4.0; _r = _n.new("ShaderNodeValToRGB")
_r.color_ramp.elements[0].color = (0.035, 0.016, 0.005, 1); _r.color_ramp.elements[1].color = (0.24, 0.13, 0.05, 1)
mv.node_tree.links.new(_t.outputs["Fac"], _r.inputs["Fac"]); _e = _n.new("ShaderNodeEmission"); _e.inputs["Strength"].default_value = 1.0; mv.node_tree.links.new(_r.outputs["Color"], _e.inputs["Color"]); mv.node_tree.links.new(_e.outputs["Emission"], _n["Material Output"].inputs["Surface"])
_p.inputs["Emission Color"].default_value = (0.3, 0.15, 0.05, 1); _p.inputs["Emission Strength"].default_value = 0.15
veil.data.materials.append(mv); veil.cycles.use_motion_blur = False
for f0, f1 in ((b["b5"] - 10, b["b5"] + 3), (b["b6"] - 8, b["b6"] + 2)):
    vis(veil, 1, False); vis(veil, f0, True); vis(veil, f1, False)
    veil.rotation_euler = (0, 0, 0); veil.keyframe_insert("rotation_euler", frame=f0); veil.rotation_euler = (0, 0, 1.2); veil.keyframe_insert("rotation_euler", frame=f1)

# the pull-back through the front window: hide that pane while the lens crosses it (glass refraction ring otherwise)
_g = bpy.data.objects.get("A_WinF2_Glass")
if _g: vis(_g, 1, True); vis(_g, 588, False); vis(_g, 616, True)
