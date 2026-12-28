# exec'd from anim.py: the one film camera. Per shot: keys (frame, location, target, lens). Inside a shot the moves are
# auto-clamped Bezier (no overshoot); between shots a hard cut (CONSTANT on the shot's last key). Track To with world up = level horizon.
cam = sc.camera
cam.animation_data_clear(); cam.data.animation_data_clear()
for cn in list(cam.constraints): cam.constraints.remove(cn)
tgt = OB.get('CamTarget') or OB.new('CamTarget', None)
if tgt.name not in sc.collection.objects: sc.collection.objects.link(tgt)
tgt.animation_data_clear()
tt = cam.constraints.new('TRACK_TO'); tt.target = tgt; tt.track_axis = 'TRACK_NEGATIVE_Z'; tt.up_axis = 'UP_Y'
cam.data.dof.use_dof = False; cam.data.sensor_fit = 'AUTO'; cam.data.clip_start = 0.01
BC = V(BOOM.matrix_world.translation); BN = V((-0.956, -0.274, 0.105)).normalized()
def mon(d, side=0.0, up=0.0):
    s = BN.cross(V((0, 0, 1))).normalized()
    return BC + BN * d + s * side + V((0, 0, up))
MH = lambda x, y: V((x + 0.02, y + 0.01, 1.63))         # MAIN's face (standing)
LAPV = V(sc['LAP']); CUSH = cush; NT = V(sc['NEEDLE_TRAY']); ABW = SC0 + AB
SHOTS = [
    # v3 HOOK (client: no flat CT graphic up front). S1a f1-90: MAIN snaps his head to the monitor, shocked; fast push-in from the monitor side
    [(1, V((0.55, 0.68, 1.66)), MH(-0.72, 0.55), 50), (90, V((0.0, 0.62, 1.64)), MH(-0.72, 0.55), 50)],
    # S1b f91-150: 1 s insert over MAIN's shoulder: the 4 cm needle on the boom monitor across the room (camera moving)
    [(91, V((-1.10, -0.78, 1.58)), BC + V((0, 0, -0.16)), 44), (150, V((-1.02, -0.48, 1.58)), BC + V((0, 0, -0.13)), 50)],
    # S1c f151-254: "inside her abdomen": push from her abdomen up to her worried face on the CT table
    [(151, V((0.62, -0.38, 1.78)), V((0.0, 0.12, 1.03)), 35), (254, V((0.36, 0.40, 1.55)), V((0.0, 0.74, 1.07)), 40)],
    # S2: high 3/4 from her right side, truck with the gantry
    [(255, V((-2.75, -2.05, 2.45)), V((0.0, 0.50, 1.00)), 34), (400, V((-2.55, -1.65, 2.30)), V((0.0, 0.45, 1.00)), 34)],
    # v3 S3a f401-460: day 1 / day 2 on the boom monitor over MAIN's shoulder, camera moving (arrow on "moved" f439)
    [(401, V((-1.08, -0.74, 1.58)), BC + V((0, 0, -0.16)), 48), (460, V((-0.98, -0.44, 1.58)), BC + V((0, 0, -0.13)), 56)],
    # v7 S3b f461-566: low 3/4 from his left-front; he leans toward the monitor (audit #1: varied reaction angles)
    [(461, V((-0.02, 1.32, 1.48)), MH(-0.72, 0.55) + V((0.06, 0, -0.06)), 42), (566, V((-0.12, 1.20, 1.50)), MH(-0.72, 0.55) + V((0.06, 0, -0.05)), 46)],
    # S4a: needle in the hoop (macro) -> pull back to the seated woman
    [(567, LAPV + V((0.06, -0.24, 0.10)), LAPV + V((0.03, -0.01, 0.01)), 60), (600, LAPV + V((0.10, -0.50, 0.20)), LAPV + V((0, 0, 0.08)), 50),
     (650, V((H0.x + 0.45, H0.y - 1.05, 1.02)), V((H0.x + 0.08, H0.y + 0.42, 0.78)), 38), (712, V((H0.x + 0.38, H0.y - 0.98, 1.00)), V((H0.x + 0.06, H0.y + 0.42, 0.78)), 38)],
    # v7 S4b: over the coffee table: she lies on her back asleep, ROLLS onto the hoop + needle (f770-835), winces (f848); push to her face
    [(713, V((H0.x - 0.40, H0.y - 0.95, 1.15)), V((H0.x - 0.36, H0.y + 0.40, 0.52)), 32), (820, V((H0.x - 0.36, H0.y - 0.80, 1.05)), V((H0.x - 0.30, H0.y + 0.38, 0.50)), 34),
     (881, V((H0.x - 0.42, H0.y - 0.55, 0.86)), V((H0.x - 0.45, H0.y + 0.42, 0.56)), 40)],
    # S5: the skin section, push + small orbit, pull back at the end
    [(882, SC0 + V((0.12, -0.62, 0.97)), SC0 + V((0.03, 0.0, 0.87)), 50), (1015, SC0 + V((-0.05, -0.62, 1.00)), SC0 + V((0.06, 0.0, 0.88)), 50),
     (1045, SC0 + V((-0.06, -0.72, 1.00)), SC0 + V((0.05, 0.0, 0.88)), 50)],
    # v7 S6a f1046-1110: the scope slides into the port on her draped abdomen, MAIN behind it (audit #3)
    [(1046, V((0.48, -0.42, 1.30)), V((-0.32, -0.06, 1.30)), 33), (1110, V((0.40, -0.34, 1.32)), V((-0.33, -0.05, 1.32)), 36)],
    # v7 S6m f1111-1180: the room monitor lights up with the scope view (f1125), MAIN in the left foreground
    [(1111, V((-1.10, -0.78, 1.58)), BC + V((0, 0, -0.18)), 40), (1180, V((-1.00, -0.60, 1.58)), BC + V((0, 0, -0.15)), 46)],
    # v7 S6b f1181-1240: the scope view sweeps, closer, still in the room ("couldn't find the needle")
    [(1181, V((-0.98, -0.62, 1.60)), BC + V((0, 0, -0.10)), 50), (1240, V((-0.90, -0.50, 1.60)), BC + V((0, 0, -0.08)), 56)],
    # v7 S6c f1241-1332: low angle, MAIN frowns and shakes his head
    [(1241, V((0.12, 0.70, 1.36)), MH(-0.66, 0.02) + V((0, 0, -0.02)), 55), (1332, V((0.02, 0.62, 1.38)), MH(-0.66, 0.02), 55)],
    # S7a: the only wide, high 3/4 from the foot-right; drift down
    [(1333, V((1.85, -2.45, 2.35)), V((0.0, 0.25, 0.95)), 26), (1499, V((1.65, -2.20, 2.05)), V((0.0, 0.35, 0.98)), 26)],
    # S7b: monitor, X-rays at 3 angles, push
    [(1500, V((-1.10, -0.78, 1.58)), BC + V((0, 0, -0.16)), 46), (1560, V((-1.00, -0.62, 1.58)), BC + V((0, 0, -0.14)), 52)],   # v4: X-rays on the monitor in the room (1 s)
    [(1561, V((0.05, 1.28, 1.60)), V((-0.52, 0.48, 1.50)), 32), (1600, V((0.0, 1.20, 1.60)), V((-0.50, 0.48, 1.50)), 34)],   # v7: MAIN points at the X-ray (profile)
    [(1601, V((-1.02, -0.70, 1.58)), BC + V((0, 0, -0.15)), 50), (1640, V((-0.92, -0.56, 1.58)), BC + V((0, 0, -0.12)), 58)],   # v4: FOUND, in the room
    # v7 S8a f1641-1700: the abdomen section, the needle buried in the fat
    [(1641, ABW + V((0.06, -1.05, 0.86)), ABW + V((0.0, 0.0, 0.80)), 40), (1700, ABW + V((0.02, -0.80, 0.90)), ABW + V((-0.03, 0.0, 0.84)), 40)],
    # v7 S8m f1701-1750: cutaway, high angle: MAIN leans to the screen, wide-eyed (audit #4: a character every <=2 s)
    [(1701, V((0.10, 0.08, 1.60)), MH(-0.72, 0.55) + V((0.06, 0, -0.05)), 46), (1750, V((0.0, 0.16, 1.61)), MH(-0.72, 0.55) + V((0.06, 0, -0.05)), 50)],
    # v7 S8b f1751-1870: back in the section: "fatty tissue", then the colon (rim glow on "colon")
    [(1751, ABW + V((-0.02, -0.66, 0.92)), ABW + V((-0.04, 0.0, 0.86)), 40), (1831, ABW + V((0.04, -0.58, 0.78)), ABW + V((0.0, 0.0, 0.74)), 40),
     (1870, ABW + V((0.06, -0.60, 0.80)), ABW + V((0.0, 0.0, 0.76)), 40)],
    # v7 S9m1 f1871-1915: MAIN at her draped abdomen with the instrument ("They removed")
    [(1871, V((0.35, -0.65, 1.45)), V((-0.40, -0.05, 1.38)), 36), (1915, V((0.30, -0.58, 1.46)), V((-0.40, -0.04, 1.39)), 38)],
    # v7 S9 f1916-2010: macro: the jaws grip the needle and draw it up the 5 mm port; the tissue stays in frame (audit #4b)
    [(1916, ABW + V((0.04, -0.50, 1.06)), ABW + V((-0.07, 0.0, 1.02)), 45), (2010, ABW + V((0.06, -0.56, 1.12)), ABW + V((-0.07, 0.0, 1.06)), 45)],
    # v7 S9m2 f2011-2047: MAIN draws the instrument up, relieved
    [(2011, V((0.52, -0.12, 1.50)), V((-0.45, 0.0, 1.42)), 38), (2047, V((0.48, -0.05, 1.52)), V((-0.45, 0.0, 1.44)), 40)],
    # S10a: glide along the intact colon and loops (lime rim)
    [(2048, ABW + V((-0.22, -0.55, 0.66)), ABW + V((-0.10, 0.0, 0.62)), 40), (2170, ABW + V((0.26, -0.50, 0.62)), ABW + V((0.18, 0.0, 0.60)), 40)],   # v6: runs to the word 'intestines'
    # v7 ENDING f2171-2300: she wakes with a relieved smile, MAIN beside her leaning in, camera orbit (audit #6; credit over the last 2 s)
    [(2171, V((0.62, 0.30, 1.46)), V((-0.32, 0.78, 1.33)), 30), (FEND, V((0.58, 0.80, 1.46)), V((-0.28, 0.82, 1.30)), 32)],
]
for shot in SHOTS:
    for f, loc, t, lens in shot:
        cam.location = loc; tgt.location = t; cam.data.lens = lens
        cam.keyframe_insert('location', frame=f); tgt.keyframe_insert('location', frame=f); cam.data.keyframe_insert('lens', frame=f)
last = {shot[-1][0] for shot in SHOTS}
for idb in (cam, tgt, cam.data):
    for fc in iter_fcurves(idb.animation_data.action):
        for k in fc.keyframe_points:
            k.interpolation = 'CONSTANT' if int(round(k.co.x)) in last else 'BEZIER'
            k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
        fc.update()
sc['CUTS'] = sorted(last)
