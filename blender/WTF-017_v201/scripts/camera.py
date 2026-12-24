# exec'd last. ONE camera on a PCHIP path through the plan's framings, keyed every frame, level horizon (track '-Z' up 'Y').
camd = bpy.data.cameras.new('FilmCam'); CAM = bpy.data.objects.new('FilmCam', camd); sc.collection.objects.link(CAM); sc.camera = CAM
camd.clip_start = 0.01; camd.clip_end = 80; camd.sensor_width = 36
HOOK_P, HOOK_T = (0.88, -0.42, 1.30), (0.50, 0.45, 1.36)
WP = [
    # S1 hook: face + brush hand, then crane pull-back to the 3/4 high wide
    (1, HOOK_P, HOOK_T, 28),
    (40, (0.92, -0.47, 1.32), (0.50, 0.43, 1.34), 28),
    (70, (1.05, -0.80, 1.55), (0.45, 0.42, 1.20), 26),
    (130, (1.65, -1.70, 2.15), (0.30, 0.25, 0.95), 24),
    (185, (1.85, -2.55, 2.55), (0.20, 0.15, 0.85), 22),
    # S2 the massive jar: drop to jar-mid height, dolly in
    (240, (0.95, -2.55, 1.20), (0.25, 0.20, 0.80), 22),
    (300, (0.85, -2.25, 1.02), (0.30, 0.15, 0.85), 23),
    # S3 whip right to the broken sister jar (wine / oil), push, whip back
    (322, (1.25, -2.45, 1.25), (1.15, -0.35, 0.75), 24),
    (440, (1.30, -2.25, 1.20), (1.17, -0.30, 0.75), 26),
    (470, (1.75, -1.05, 2.05), (0.10, 0.15, 1.25), 24),
    # S4 lid push, crane up over the mouth, slow top-down rotation
    (530, (1.80, -1.15, 2.15), (0.05, 0.10, 1.20), 24),
    (585, (-0.20, -0.45, 2.60), (0.0, 0.0, 0.45), 38),
    (660, (-0.05, -0.50, 2.70), (0.0, 0.0, 0.35), 40),
    (750, (0.25, -0.45, 2.65), (0.0, 0.0, 0.40), 40),
    # S5 evidence orbit: wall (his left), glass, bones
    (805, (1.20, -2.30, 1.45), (0.70, 0.30, 0.95), 22),
    (870, (0.35, -1.75, 1.40), (1.45, 0.45, 0.85), 22),
    (930, (-0.35, -2.15, 1.15), (0.35, -0.55, 0.45), 22),
    (965, (-0.45, -2.25, 1.20), (0.20, -0.45, 0.50), 22),
    (1015, (0.05, -2.50, 1.45), (-0.75, 0.05, 0.50), 21),
    (1050, (0.10, -2.45, 1.50), (-0.70, 0.10, 0.55), 21),
    # S6 ash: high 3/4 over the mouth, push in; ash puff transition f1195-1240
    (1090, (-0.60, -1.00, 2.05), (0.25, 0.25, 0.95), 24),
    (1170, (-0.45, -0.80, 1.95), (0.18, 0.18, 0.85), 26),
    (1215, (-0.45, -0.70, 1.45), (-0.30, 0.20, 0.40), 26),
    # S7 the past: shin-height along the footprints, then a crane up to the lidded jar with the fire behind
    (1250, (-1.75, -1.30, 0.50), (-0.25, 0.45, 0.35), 22),
    (1320, (-1.70, -1.75, 0.95), (-0.15, 0.35, 0.55), 22),
    (1395, (-1.15, -2.30, 1.75), (0.0, 0.25, 1.05), 22),
    # S8 hiding: low behind the fallen block, rise and peek
    (1425, (-0.80, -2.55, 0.38), (0.0, 0.0, 0.85), 26),
    (1490, (-0.78, -2.50, 0.64), (0.0, 0.0, 0.95), 27),
    # S9 fire out, rebuild: high 3/4 wide crane with a -30 deg orbit
    (1560, (2.30, -3.00, 3.20), (0.0, 0.0, 0.60), 20),
    (1690, (1.20, -3.60, 3.90), (0.0, 0.20, 1.20), 20),
    # S10 section: crane down the cut face (front half dropped away)
    (1730, (0.25, -3.00, 2.40), (0.0, 0.20, 1.35), 22),
    (1830, (0.10, -2.40, 0.95), (0.0, 0.20, 0.70), 23),
    # S11 1,600 years: pull back to see the strata stack, push in to the body, whip up to MAIN (loop)
    (1880, (0.20, -3.60, 1.75), (0.0, 0.30, 1.35), 21),
    (1975, (0.25, -3.70, 1.90), (0.0, 0.30, 1.40), 21),
    (2060, (0.05, -1.45, 0.80), (0.0, 0.15, 0.48), 27),
    (2100, (0.0, -1.25, 0.82), (0.0, 0.15, 0.50), 28),
    (2112, (0.97, -0.52, 1.36), (0.50, 0.43, 1.34), 27),
    (FEND, (0.89, -0.43, 1.30), (0.50, 0.45, 1.36), 28),
]
fs = [w[0] for w in WP]
PP = [V(w[1]) for w in WP]; TT = [V(w[2]) for w in WP]
fpx = [pchip(fs, [p[i] for p in PP]) for i in range(3)]; ftx = [pchip(fs, [t[i] for t in TT]) for i in range(3)]
flen = pchip(fs, [w[3] for w in WP])
def cam_at(f): return V([g(f) for g in fpx]), V([g(f) for g in ftx])
for f in range(1, FEND + 1):
    p, t = cam_at(f)
    q = (t - p).to_track_quat('-Z', 'Y')
    CAM.location = p; CAM.rotation_mode = 'QUATERNION'; CAM.rotation_quaternion = q; camd.lens = flen(f)
    CAM.keyframe_insert('location', frame=f); CAM.keyframe_insert('rotation_quaternion', frame=f); camd.keyframe_insert('lens', frame=f)
set_interp(CAM, 'LINEAR'); set_interp(camd, 'LINEAR')
for o in FACING:
    c = o.constraints.new('DAMPED_TRACK'); c.target = CAM; c.track_axis = 'TRACK_Z'
# ash puff: camera-facing soft cards along the path (never more than ~60% of the frame), f1180-1245
M_PUFF = M_SMOKE.copy(); M_PUFF.name = 'AshPuff'
for n in M_PUFF.node_tree.nodes:
    if n.type == 'BSDF_DIFFUSE': n.inputs['Color'].default_value = (*srgb('#B9B5B0'), 1)
for i, (fa, d, s_) in enumerate([(1195, 0.55, 0.30), (1208, 0.65, 0.42), (1222, 0.60, 0.38)]):
    p, t = cam_at(fa + 8); fwd = (t - p).normalized()
    bpy.ops.mesh.primitive_plane_add(size=1, location=p + fwd * d + V((0.08 * (i - 1), 0, 0)))
    pf = bpy.context.object; pf.name = f'AshPuff_{i}'; link_to(pf, C_DEV); pf.data.materials.append(M_PUFF); pf.visible_shadow = False
    c = pf.constraints.new('DAMPED_TRACK'); c.target = CAM; c.track_axis = 'TRACK_Z'
    for f, sc_ in ((fa - 15, 0.2), (fa, 0.8), (fa + 25, 1.2)):
        pf.scale = (s_ * sc_, s_ * sc_, 1); pf.keyframe_insert('scale', frame=f)
    show_ranges(pf, [(fa - 15, fa + 25)])
sc.render.use_motion_blur = False
sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = '//render/WTF017_####.png'
print('CAMERA_DONE')
