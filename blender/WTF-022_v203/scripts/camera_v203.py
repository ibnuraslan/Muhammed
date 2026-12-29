# exec'd from build.py: the one camera. Per-shot key lists (frame, location, target, lens, f-stop), PCHIP inside a shot.
# Set-up changes (lab <-> macro) happen on lens dives (port / hologram / eyepiece) and whips.
camd = bpy.data.cameras.new('FilmCam'); cam = OB.new('FilmCam', camd); sc.collection.objects.link(cam); sc.camera = cam
camd.sensor_fit = 'AUTO'; camd.sensor_width = 36; camd.clip_start = 0.02; camd.clip_end = 300
camd.dof.use_dof = True
cam.rotation_mode = 'QUATERNION'
SH = {1: (1, 122), 2: (123, 236), 3: (237, 357), 4: (358, 593), 5: (594, 742), 6: (743, 924), 7: (925, 1068),
      8: (1069, 1303), 9: (1304, 1605), 10: (1606, 1824), 11: (1825, 1990), 12: (1991, FEND)}
CK = {s: [] for s in SH}
def ck(s, f, loc, tgt, lens, fs=8):
    CK[s].append((f, V(loc), V(tgt), lens, fs))
FACE = (0.10, -0.02, 1.62)
# S1 hook: close 3/4 on MAIN slamming the button, arc past his right shoulder to the slot, push into the magnifier
ck(1, 1, (1.15, -1.00, 1.70), (0.18, -0.15, 1.35), 30, 8)
ck(1, 28, (0.92, -0.92, 1.58), (0.25, -0.2, 1.25), 35, 8)
# v203 (director audit): no floating magnifier ring. Push in on the real gold bead riding the tray into the slot
# (BEAD = its world position per frame, measured by v203_fixes.py), its own outline glowing on "a magnetic ball".
ck(1, 62, tuple(BEAD[62] + V((-0.27, -0.64, 0.25))), tuple(BEAD[62]), 35, 8)
ck(1, 95, tuple(BEAD[95] + V((-0.15, -0.30, 0.10))), tuple(BEAD[95]), 45, 8)
ck(1, 122, tuple(BEAD[122] + V((-0.12, -0.07, 0.05))), tuple(BEAD[122]), 55, 8)
# S2 hair stage: low lateral dolly along the hair to the sphere, same width
ck(2, 123, MH + V((-0.30, -0.22, 0.95)), MH + V((-0.30, -0.04, 0.31)), 50)
ck(2, 175, MH + V((-0.05, -0.32, 1.10)), MH + V((-0.20, -0.03, 0.31)), 50)
ck(2, 236, MH + V((-0.55, -0.38, 1.20)), MH + V((-0.25, -0.03, 0.31)), 50)
# S3 low wide: chamber seals, logo plate reads, MAIN nods
ck(3, 237, (0.75, -2.55, 0.55), (0.65, 0.1, 0.95), 24)
ck(3, 300, (0.85, -2.60, 0.68), (0.65, 0.1, 1.10), 24)
ck(3, 357, (1.05, -2.35, 0.95), (0.80, 0.0, 1.30), 26)
# S4 frost macro -> crane to the -269 number -> MAIN reacts -> dive into the viewport
ck(4, 358, (1.30, -1.45, 0.62), (1.18, 0.1, 0.78), 35)          # frost + vapour at the chamber base (no porthole)
ck(4, 392, (1.40, -1.70, 0.95), (1.05, 0.1, 1.05), 32)
ck(4, 430, (1.55, -1.80, 1.45), (0.62, -0.05, 1.78), 30)        # v202: MAIN shivering + the -269 counter above the frosted dome
ck(4, 500, (1.75, -1.95, 1.58), (0.65, -0.05, 1.85), 28)
ck(4, 560, (1.55, -1.75, 1.65), (0.55, -0.1, 1.80), 30)
ck(4, 576, (1.35, -1.45, 1.35), (1.20, -0.3, 1.18), 32)
ck(4, 593, (1.20, -0.85, 1.16), (1.20, 0.1, 1.16), 35)          # v203: stop with the porthole rim still framed (no blank glass frame)
# S5 macro: out of the frost onto the trap; the sphere lifts off the disc
ck(5, 594, M + V((0.0, -0.40, 0.62)), M + V((0, 0, 0.45)), 45)
ck(5, 660, M + V((0.15, -0.98, 0.72)), M + V((0, 0, 0.40)), 45)
ck(5, 742, M + V((0.25, -1.20, 0.80)), M + V((0, 0, 0.42)), 42)
# S6 orbit (high where the coils would cross the line)
ck(6, 743, M + V((0.25, -1.20, 0.80)), M + V((0, 0, 0.42)), 42)
ck(6, 830, M + V((-0.10, -1.25, 1.00)), M + V((0, 0, 0.45)), 40)
ck(6, 924, M + V((-0.40, -1.20, 1.05)), M + V((0, 0, 0.45)), 40)
# S7 disc level, long lens: the lit gap, nothing touches
ck(7, 925, M + V((-0.15, -1.95, 0.35)), M + V((0, 0, 0.41)), 85)
ck(7, 1068, M + V((0.45, -1.90, 0.35)), M + V((0, 0, 0.41)), 85)
# S8 back out through the port to MAIN + the RPM counter
ck(8, 1069, (1.22, -0.66, 1.18), (1.20, 0.1, 1.16), 35)
ck(8, 1110, (1.60, -1.95, 1.50), (0.70, 0.0, 1.82), 28)
ck(8, 1200, (1.85, -2.15, 1.55), (0.72, 0.0, 1.86), 26)
ck(8, 1303, (1.70, -1.75, 1.48), (0.62, 0.0, 1.80), 26)
# S9 low hero on MAIN, whip up to the sweep ring + number, drift back down
ck(9, 1304, (0.95, -0.95, 0.95), (0.10, 0.0, 1.62), 24)
ck(9, 1365, (0.50, -1.20, 1.15), (0.12, 0.0, 1.62), 26)
ck(9, 1440, (1.00, -0.62, 1.05), (0.18, 0.0, 1.66), 24)
ck(9, 1495, (1.30, -1.45, 1.50), (1.15, -0.3, 1.62), 28)
ck(9, 1560, (1.50, -1.65, 1.50), (0.90, -0.2, 1.62), 26)
ck(9, 1605, (1.45, -1.55, 1.40), (0.55, 0.0, 1.60), 26)
# S10 microscope bench (MAIN at P2 facing +Y): side 3/4, then over the shoulder into the eyepiece
ck(10, 1606, (-0.80, 0.45, 1.62), (0.20, 1.00, 1.45), 35)
ck(10, 1700, (-0.70, 1.02, 1.42), (0.22, 1.13, 1.44), 35)          # v202: eye level, face in profile (no over-the-head view)
ck(10, 1765, (-0.45, 1.10, 1.47), (0.20, 1.13, 1.48), 45)
ck(10, 1824, (-0.22, 1.12, 1.53), (0.22, 1.14, 1.50), 55)
# S11 macro: top-down eyepiece view -> along the equator -> wide with the sound rings + 343 m/s
ck(11, 1825, M + V((0.0, -0.06, 1.30)), M + V((0, 0, 0.47)), 50)
ck(11, 1870, M + V((0.35, -0.45, 0.62)), M + V((0, 0, 0.47)), 50)
ck(11, 1943, M + V((0.35, -1.25, 0.90)), M + V((0, 0, 0.62)), 35)
ck(11, 1990, M + V((0.45, -1.45, 0.88)), M + V((0, 0, 0.66)), 35)
# S12 back in the lab: ends on the frame-1 composition, still drifting
ck(12, 1991, (1.30, -1.05, 1.76), FACE, 32, 5.6)
ck(12, FEND, (0.98, -0.78, 1.74), FACE, 35, 5.6)

def key_camera():
    prev = None; cuts = set()
    for s, (a, b) in SH.items():
        ks = sorted(CK[s], key=lambda k: k[0]); fr = [k[0] for k in ks]
        if len(fr) == 1: fr, ks = [a, b], [ks[0], ks[0]]
        ch = [pchip(fr, [k[1][i] for k in ks]) for i in range(3)]
        ct = [pchip(fr, [k[2][i] for k in ks]) for i in range(3)]
        cl = pchip(fr, [k[3] for k in ks]); cf = pchip(fr, [k[4] for k in ks])
        for f in range(a, b + 1):
            loc = V([c(f) for c in ch]); tgt = V([c(f) for c in ct])
            q = (tgt - loc).to_track_quat('-Z', 'Y')
            if prev is not None and q.dot(prev) < 0: q.negate()
            prev = q
            cam.location = loc; cam.rotation_quaternion = q; camd.lens = cl(f)
            camd.dof.focus_distance = max(0.1, (tgt - loc).length); camd.dof.aperture_fstop = max(5.6, cf(f))
            cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_quaternion', frame=f)
            camd.keyframe_insert('lens', frame=f); camd.dof.keyframe_insert('focus_distance', frame=f); camd.dof.keyframe_insert('aperture_fstop', frame=f)
        cuts.add(b)
    for idb in (cam, camd):
        for fc in iter_fcurves(idb.animation_data.action):
            for k in fc.keyframe_points:
                k.interpolation = 'CONSTANT' if int(round(k.co.x)) in cuts else 'LINEAR'
    return cuts
sc['cuts'] = sorted(key_camera())
