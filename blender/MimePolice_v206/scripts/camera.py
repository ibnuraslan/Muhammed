# exec'd from devices.py: the one camera. Per-shot key lists (frame, location, target, lens, f-stop), PCHIP inside a
# segment, a held key before every hard reframe (motion blur never mixes two set-ups), DOF on the target; then lights,
# render settings, the VO strip, save.
camd = bpy.data.cameras.new('FilmCam'); cam = OB.new('FilmCam', camd); sc.collection.objects.link(cam); sc.camera = cam
camd.sensor_fit = 'AUTO'; camd.sensor_width = 36; camd.clip_start = 0.03; camd.clip_end = 2000
camd.dof.use_dof = True
_cache = {}
def bonew(a, bn, f, tail=False):
    k = (a.key, bn, f, tail)
    if k not in _cache:
        sc.frame_set(f); pb = a.rig.pose.bones[AC.P + bn]; _cache[k] = a.rig.matrix_world @ (pb.tail if tail else pb.head)
    return _cache[k].copy()
def HP(a, f, up=0.07):            # mid-face point
    return bonew(a, 'Head', f) + V((0, 0, up))
def FWD(a, f):
    sc.frame_set(f); m = a.root.matrix_world
    d = (m.to_3x3() @ V((1, 0, 0))); d.z = 0
    if d.length < 1e-3: return V((1, 0, 0))
    return d.normalized()
def HAND(a, side, f):
    S = 'Right' if side == 'R' else 'Left'
    return (bonew(a, S + 'HandMiddle1', f) + bonew(a, S + 'Hand', f)) / 2
def TXW(f, l):
    sc.frame_set(f); return TAXI.matrix_world @ V(l)
def face_cam(a, f, dist, az=0.0, el=0.0, up=0.07, side=0.0):
    """camera in front of a's face: az rotates around the head (deg, + = toward his left), el raises (m)."""
    h = HP(a, f, up); fw = FWD(a, f); lf = V((-fw.y, fw.x, 0))
    d = (fw * math.cos(math.radians(az)) + lf * math.sin(math.radians(az)))
    return h + d * dist + V((0, 0, el)) + lf * side, h
CK = {s: [] for s in SH}
def ck(s, f, loc, tgt, lens, fs=2.8): CK[s].append((f, V(loc), V(tgt), lens, fs))
def ckf(s, f, a, dist, lens, az=0.0, el=0.0, fs=2.8, up=0.07, tdz=-0.05, side=0.0):
    loc, h = face_cam(a, f, dist, az, el, up, side); ck(s, f, loc, h + V((0, 0, tdz)), lens, fs)

# ---------------- S1 hook: macro on the note sliding out of the window (decal below), arc out to the 3/4 medium
NOTE_P = lambda f: (sc.frame_set(f), NOTE.matrix_world.translation.copy())[1]
DEC_P = TXW(1, (0.42, 0.905, 0.72))
ck(1, 1, TXW(1, (1.30, 1.75, 1.02)), (NOTE_P(1) + DEC_P) / 2 + V((0, 0, 0.08)), 50, 8)
ck(1, 30, TXW(30, (1.15, 1.62, 1.04)), (NOTE_P(30) + DEC_P) / 2 + V((0, 0, 0.1)), 50, 8)
ck(1, 58, TXW(58, (1.05, 1.55, 1.06)), NOTE_P(58) + V((0, 0, -0.05)), 52, 8)
ck(1, 62, TXW(62, (1.6, 2.3, 1.45)), (TX0 + 0.2, -0.8, 1.2), 40, 5.6)
ck(1, 90, TXW(90, (2.9, 3.4, 1.85)), (TX0 + 0.1, -0.9, 1.25), 34, 5.6)
ck(1, 119, TXW(119, (3.2, 3.7, 1.95)), (TX0 + 0.1, -0.9, 1.25), 34, 5.6)
# ---------------- S2 the palm closes on the note; greedy face; the fist tucks it into the pocket
HP2 = HAND(SECOND, 'R', 140)
ck(2, 120, HP2 + V((0.50, 0.50, 0.58)), HP2 + V((0, -0.08, 0)), 45, 8)
ck(2, 150, HP2 + V((0.46, 0.46, 0.52)), HP2 + V((0, -0.08, 0.02)), 50, 8)
ck(2, 157, HP2 + V((0.46, 0.48, 0.60)), HP2 + V((0, 0.0, 0.1)), 48, 8)
ck(2, 166, (TX0 + 1.45, -0.95, 1.58), HP(SECOND, 166) + V((0, 0, -0.05)), 50, 2.8)
ck(2, 204, (TX0 + 1.30, -0.85, 1.58), HP(SECOND, 204) + V((0, 0, -0.05)), 54, 2.8)
PK = HAND(SECOND, 'R', 228)
ck(2, 206, (TX0 + 2.3, -0.7, 1.45), HP(SECOND, 220) + V((0, 0, -0.45)), 38, 5.6)
ck(2, 246, (TX0 + 2.0, -0.6, 1.45), HP(SECOND, 240) + V((0, 0, -0.42)), 40, 5.6)
# ---------------- S3 YOUNG smug through the window (SECOND waves BG), whip across to MAIN's shock, push in
YH = lambda f: HP(YOUNG, f)
ck(3, 247, TXW(247, (0.95, 1.55, 1.35)), YH(247), 50, 2.8)
ck(3, 297, TXW(297, (0.85, 1.45, 1.33)), YH(297), 54, 2.8)
# v205 STORY ORDER: "avoid punishment" stays on the cop and the taxi pulling away (no mime before the VO names mimes)
ck(3, 305, (-3.3, 1.95, 1.65), (-6.0, -0.6, 1.25), 32, 5.6)   # quick pan onto the cop, then hold
ck(3, 373, (-3.2, 1.9, 1.65), (-6.0, -0.6, 1.25), 32, 5.6)
# ---------------- S4 OTS behind MAIN at the second bribe; crane over the roofs to the red pins; mayor; pad; disgust
SEC4 = HP(SECOND, 400, up=-0.35)
m4 = HP(MAIN, 400); dirm = (SEC4 - m4); dirm.z = 0; dirm.normalize(); lm = V((-dirm.y, dirm.x, 0))
ck(4, 374, m4 - dirm * 0.60 - lm * 0.16 + V((0, 0, 0.04)), SEC4 + V((0, 0, 0.05)), 190, 5.6)
ck(4, 438, m4 - dirm * 0.55 - lm * 0.14 + V((0, 0, 0.05)), SEC4 + V((0, 0, 0.08)), 210, 5.6)
ck(4, 440, (8.2, -0.6, 2.4), (2.0, 12.0, 4.0), 30, 6)
ck(4, 462, (7.5, -2.5, 9.5), (2.0, 16.0, 4.0), 28, 8)
ck(4, 475, (7.8, -9.0, 15.0), (1.0, 15.0, 4.0), 27, 8)
MY = lambda f: HP(OLDER, f)
ckf(4, 477, OLDER, 3.0, 30, az=-14, el=-0.05, fs=5.6)   # v206: opens wide on the office (desk, window, flags), pushes in   # v205: the mayor on 'that the mayor decided'
ckf(4, 550, OLDER, 1.25, 50, az=-8, el=-0.08, fs=4)
PADB = PAD_BONNET.location
ck(4, 552, m4 - dirm * 0.60 - lm * 0.16 + V((0, 0, 0.04)), SEC4 + V((0, 0, 0.0)), 150, 5.6)   # v205: 'normal enforcement' = the cop pocketing the bribe
ck(4, 607, m4 - dirm * 0.50 - lm * 0.14 + V((0, 0, 0.05)), SEC4 + V((0, 0, 0.03)), 170, 5.6)
ckf(4, 609, OLDER, 1.05, 50, az=-14, el=-0.06, fs=2.8)
ckf(4, 692, OLDER, 0.82, 55, az=-6, el=-0.05, fs=2.8)
# ---------------- S5 mayor points ("fired"); whip to SECOND's shock + cap fling; caps rain (counter); MAIN looks up
ckf(5, 693, OLDER, 1.45, 45, az=-28, el=-0.25, fs=4)
ckf(5, 725, OLDER, 1.30, 48, az=-22, el=-0.22, fs=4)
ckf(5, 729, SECOND, 1.25, 45, az=20, el=-0.05, fs=2.8, tdz=0.0)
ckf(5, 770, SECOND, 1.05, 45, az=12, el=-0.10, fs=2.8, tdz=0.05)
ckf(5, 789, SECOND, 1.10, 40, az=8, el=-0.25, fs=4, tdz=0.35)
ck(5, 791, (2.9, -3.6, 1.35), (-2.5, -1.5, 1.0), 30, 5.6)      # v206: the officers walk off past the crate of caps
ck(5, 918, (2.4, -3.4, 1.3), (-3.8, -1.7, 1.0), 34, 5.6)
# counter faces the rain camera
cnt.location = (0.2, 1.0, 5.6); _z = (V((0.9, -6.6, 1.1)) - V(cnt.location)).normalized(); _x = _z.cross(V((0, 0, 1))) * -1
cnt.rotation_euler = (V((0, 0, 0)) - _z).to_track_quat('-Z', 'Y').to_euler(); cnt.rotation_euler = (_z).to_track_quat('Z', 'Y').to_euler()
# ---------------- S6 mayor arc, idea macro, whip down to MAIN's invisible box
ckf(6, 919, OLDER, 2.8, 30, az=-16, el=-0.05, fs=5.6)   # v206: wide on the office again, pushing in
ckf(6, 966, OLDER, 1.15, 48, az=-10, el=-0.06, fs=4)
ckf(6, 969, OLDER, 0.95, 50, az=-18, el=-0.10, fs=2.8, tdz=0.0)
ckf(6, 1019, OLDER, 0.90, 52, az=-12, el=-0.10, fs=2.8, tdz=0.0)
mb = HP(MAIN, 1050)
ckf(6, 1092, OLDER, 0.84, 54, az=-8, el=-0.10, fs=2.8, tdz=0.0)   # v205 STORY ORDER: the idea close-up holds until "he hired mimes"
# ---------------- S7 OTS behind the mayor pointing down; low wide tracking the leap; push to the ta-da
o7 = HP(OLDER, 1100)
ckf(7, 1093, OLDER, 1.9, 36, az=-78, el=0.15, fs=4, tdz=-0.25)
ckf(7, 1115, OLDER, 1.75, 38, az=-70, el=0.15, fs=4, tdz=-0.25)
ck(7, 1117, (5.8, -1.4, 0.45), (3.6, 4.2, 1.2), 30, 5.6)
ck(7, 1140, (4.6, -2.3, 0.5), (2.9, 2.2, 1.4), 30, 5.6)
ck(7, 1160, (3.6, -2.9, 0.55), (2.6, 0.9, 1.0), 30, 5.6)
ckf(7, 1162, MAIN, 2.6, 30, az=8, el=-0.4, fs=4, tdz=-0.35)
ckf(7, 1195, MAIN, 2.0, 32, az=14, el=-0.4, fs=4, tdz=-0.3)
# ---------------- S8 pad in the caps + red X; arc on MAIN's bow; low wide: the taxi brakes at his stop palm
PP = PAD_PILE.location
ckf(8, 1196, MAIN, 1.5, 40, az=-34, el=-0.2, fs=4, tdz=-0.25)   # v205: 'instead of giving tickets' on the mime (no flat pad insert)
ckf(8, 1290, MAIN, 1.9, 38, az=-10, el=-0.2, fs=4, tdz=-0.35)
ckf(8, 1315, MAIN, 2.2, 36, az=8, el=-0.25, fs=4, tdz=-0.45)
ck(8, 1317, (-1.3, -6.2, 2.3), (-0.8, -1.9, 1.0), 24, 5.6)
ck(8, 1352, (-1.2, -6.1, 2.2), (-0.7, -1.9, 1.05), 25, 5.6)
ck(8, 1380, (-1.1, -6.0, 2.1), (-0.6, -1.9, 1.1), 26, 5.6)
# ---------------- S9 YOUNG on the horn at the window; MAIN mirrors (taxi bonnet FG); whip to the jaywalker, tiptoe track
ck(9, 1381, TXW(1381, (0.95, 1.55, 1.30)), YH(1381), 48, 2.8)
ck(9, 1443, TXW(1443, (0.80, 1.45, 1.30)), YH(1443), 52, 2.8)
ck(9, 1446, TXW(1446, (2.05, 0.85, 1.30)), HP(MAIN, 1460) + V((0, 0, -0.25)), 40, 4)
ck(9, 1498, TXW(1498, (2.10, 0.65, 1.28)), HP(MAIN, 1490) + V((0, 0, -0.25)), 44, 4)
ck(9, 1501, (-6.85, -5.6, 1.25), (-8.8, -4.6, 0.95), 22, 5.6)
ck(9, 1530, (-6.85, -3.5, 1.2), (-8.9, -3.0, 0.95), 22, 5.6)
ck(9, 1561, (-6.85, -1.0, 1.15), (-8.8, -1.0, 0.95), 22, 5.6)
# ---------------- S10 she weaves in front of the braking beetle; whip to MAIN's scheme
ck(10, 1562, (-12.2, -0.6, 1.25), (-8.2, 0.2, 1.0), 32, 5.6)
ck(10, 1622, (-11.8, 0.2, 1.3), (-7.8, 3.8, 1.1), 32, 5.6)
ckf(10, 1624, MAIN, 0.95, 50, az=6, el=0.04, tdz=0.02)
ckf(10, 1681, MAIN, 0.72, 55, az=-6, el=0.04, tdz=0.02)
# ---------------- S11 side-on track of the exaggerated walk; matched pose; her face; blush; pull back to the laughing street
for f in range(1682, 1752, 23):                               # v205: pushed in, the mime copying her fills the frame
    xm = MAIN.stance_at(f)[0] + 1.2
    ck(11, f, (xm, 2.9, 1.2), (xm - 0.6, 5.6, 1.0), 40, 4)
ck(11, 1751, (-3.9, 3.0, 1.2), (-4.6, 5.6, 1.0), 42, 4)
ck(11, 1753, (-2.6, 3.4, 1.3), (-4.4, 5.6, 1.05), 45, 4)
ck(11, 1800, (-2.8, 3.3, 1.3), (-4.3, 5.6, 1.05), 45, 4)
ckf(11, 1803, WOMAN, 0.95, 50, az=10, el=0.0)
ckf(11, 1852, WOMAN, 0.82, 52, az=4, el=0.0)
ckf(11, 1855, WOMAN, 0.78, 55, az=-8, el=0.02, tdz=0.02)
ckf(11, 1895, WOMAN, 0.70, 58, az=-4, el=0.02, tdz=0.02)
ck(11, 1897, TXW(1897, (1.45, 2.1, 1.38)), HP(YOUNG, 1910), 55, 2.8)          # "everyone nearby": the driver laughs, slaps the door
ck(11, 1948, TXW(1948, (1.3, 2.0, 1.36)), HP(YOUNG, 1940), 58, 2.8)
ck(11, 1951, (-1.9, 1.3, 1.6), (-3.3, 5.3, 1.15), 24, 4)                       # she walks back to the zebra, MAIN presents it
ck(11, 2015, (-0.5, 1.0, 1.7), (-1.9, 5.0, 1.1), 24, 4)
# ---------------- S12 mayor at the table; macro: her hand lifts a card; the line; the taxi speeds in; cards snap up; YOUNG mortified
ckf(12, 2016, OLDER, 1.9, 36, az=-25, el=-0.25, fs=4, tdz=-0.3)
ckf(12, 2064, OLDER, 1.6, 38, az=-5, el=-0.25, fs=4, tdz=-0.3)
ck(12, 2066, CRATE_P + V((-0.75, -1.25, 0.75)), CRATE_P + V((0.15, 0, 0.40)), 40, 8)
ck(12, 2128, CRATE_P + V((-0.80, -1.30, 0.95)), CRATE_P + V((0.30, -0.1, 0.62)), 38, 8)
ck(12, 2131, (-2.8, 2.0, 1.65), (-1.0, 4.85, 1.3), 30, 4)     # v205: reframed on her and MAIN (no white plank across the bottom)
ck(12, 2196, (-1.6, 1.9, 1.65), (-0.07, 4.7, 1.3), 30, 4)
ck(12, 2199, (-5.5, 5.6, 1.55), TXW(2215, (0, 0, 0.75)), 60, 5.6)
ck(12, 2256, (-5.2, 5.4, 1.5), TXW(2256, (0, 0, 0.75)), 34, 5.6)
ck(12, 2259, (3.8, 0.25, 1.55), (-0.1, 4.8, 1.3), 45, 4)
ck(12, 2300, (3.5, 0.3, 1.55), (-0.1, 4.8, 1.35), 50, 4)
ck(12, 2326, (3.3, 0.35, 1.55), (-0.1, 4.8, 1.4), 52, 4)
for _f in list(range(2329, 2370, 6)) + [2376]:      # dense keys: the taxi decelerates, the camera rides with it
    _t = (_f - 2329) / 47.0
    ck(12, _f, TXW(_f, (1.2 - 0.3 * _t, 1.9 - 0.3 * _t, 1.35)), HP(YOUNG, _f), 45 + 7 * _t, 2.8)
# ---------------- S13 crane up over the orderly plaza; dip to the zebra: bars rise; MAIN presses the last bar; bow to the lens
ck(13, 2377, (5.6, -5.4, 2.2), (1.2, -0.6, 0.9), 26, 8)
ck(13, 2420, (6.0, -5.5, 3.6), (0.9, -0.4, 0.7), 24, 8)
ck(13, 2478, (6.4, -5.6, 4.8), (0.6, -0.2, 0.5), 24, 8)
ck(13, 2481, (4.4, -7.0, 1.6), (-0.3, -1.4, 1.1), 24, 8)    # v205: MAIN in shot beside the bars
ck(13, 2510, (4.2, -7.1, 1.6), (-0.3, -1.6, 1.1), 24, 8)
ck(13, 2546, (4.0, -7.2, 1.6), (-0.3, -1.9, 1.1), 25, 8)
ck(13, 2548, (2.7, -6.1, 1.75), (-0.4, -3.1, 1.2), 30, 8)
ck(13, 2600, (2.45, -5.95, 1.7), (-0.45, -3.1, 1.15), 32, 8)
ck(13, 2639, (2.2, -5.8, 1.65), (-0.5, -3.1, 1.15), 34, 8)
ckf(13, 2641, MAIN, 2.2, 35, az=0, el=-0.25, fs=4, tdz=-0.35)
ckf(13, 2700, MAIN, 1.55, 40, az=0, el=-0.25, fs=4, tdz=-0.3)

# ---------------- FACELESS DRIVER fallback (YOUNG rig not READY): the driver's face never appears on screen.
FACELESS = not getattr(YOUNG, 'real', False)
def _drop(sh, f0, f1):
    CK[sh] = [k for k in CK[sh] if not (f0 <= k[0] <= f1)]
if FACELESS:
    # S1 hook macro: note + decal only, the window top (his face) out of frame
    # v202 HOOK (client rule): the first 2 s are one push-in, from the cop leaning into the taxi window to the note
    _drop(1, 1, 119)
    ck(1, 1, TXW(1, (3.5, 3.9, 1.95)), (TX0 + 0.3, -0.95, 1.20), 30, 5.6)
    ck(1, 60, TXW(60, (2.5, 3.0, 1.65)), (TX0 + 0.3, -1.0, 1.18), 36, 5.6)
    ck(1, 119, TXW(119, (1.55, 2.15, 1.38)), NOTE_P(119) + V((0, 0, 0.0)), 46, 5.6)
    # S2 hand-over macro: aimed lower (hands + note + door), his face above the frame
    _drop(2, 120, 157)
    ck(2, 120, HP2 + V((0.30, 0.55, 0.62)), HP2 + V((0, 0.02, 0)), 45, 8)
    ck(2, 150, HP2 + V((0.26, 0.50, 0.58)), HP2 + V((0, 0.02, 0.02)), 50, 8)
    ck(2, 157, HP2 + V((0.26, 0.50, 0.62)), HP2 + V((0, 0.05, 0.12)), 48, 8)
    # S3a: the cop waves the taxi on, it pulls away (instead of the driver's smug face)
    _drop(3, 247, 297)
    ck(3, 247, (TX0 + 2.6, 1.6, 1.55), (TX0 - 0.2, -0.6, 1.2), 32, 4)
    ck(3, 297, (TX0 + 2.9, 1.3, 1.55), (TX0 + 0.8, -1.0, 1.1), 34, 4)
    # S9a: his palm pounding the horn, from the passenger side (face above the frame)
    _drop(9, 1381, 1443)
    ck(9, 1381, TXW(1381, (3.4, 0.6, 0.70)), TXW(1381, (1.2, 0.2, 0.80)), 32, 5.6)
    ck(9, 1443, TXW(1443, (3.0, 0.5, 0.70)), TXW(1443, (1.2, 0.2, 0.84)), 36, 5.6)
    # S11: his hand slapping the door sill (laughing), face above the frame
    _drop(11, 1897, 1948)
    ck(11, 1897, TXW(1897, (0.75, 1.50, 1.62)), TXW(1897, (0.40, 0.95, 1.0)), 45, 5.6)
    ck(11, 1948, TXW(1948, (0.70, 1.45, 1.60)), TXW(1948, (0.40, 0.95, 1.02)), 50, 5.6)
    # S12: the taxi brakes behind the cards (brake lights) instead of the mortified face
    _drop(12, 2329, 2376)
    ck(12, 2329, TXW(2329, (-3.6, -0.9, 1.15)), TXW(2329, (-1.5, 0.0, 0.95)), 30, 4)
    ck(12, 2376, TXW(2376, (-3.2, -1.0, 1.15)), TXW(2376, (-1.5, 0.0, 0.95)), 30, 4)   # v202: stays on the braking taxi (no swing over the empty road)
key_camera_faceless = FACELESS
def key_camera():
    prev = None; cuts = set()
    for s, (a, b) in SH.items():
        ks = sorted(CK[s], key=lambda k: k[0])
        if not ks: continue
        segs = [[ks[0]]]
        for k in ks[1:]:
            if k[0] - segs[-1][-1][0] <= 4: segs.append([k])
            else: segs[-1].append(k)
        for si, seg in enumerate(segs):
            f0 = a if si == 0 else seg[0][0]
            f1 = (segs[si + 1][0][0] - 1) if si + 1 < len(segs) else b
            if si + 1 < len(segs): cuts.add(f1)
            fr = [k[0] for k in seg]
            if len(fr) == 1: fr, seg = [fr[0], fr[0] + 1], [seg[0], seg[0]]
            ch = [pchip(fr, [k[1][i] for k in seg]) for i in range(3)]
            ct = [pchip(fr, [k[2][i] for k in seg]) for i in range(3)]
            cl = pchip(fr, [k[3] for k in seg]); cf = pchip(fr, [k[4] for k in seg])
            for f in range(f0, f1 + 1):
                loc = V([c(f) for c in ch]); tgt = V([c(f) for c in ct])
                e = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
                if prev is not None: e.make_compatible(prev)
                prev = e
                cam.location = loc; cam.rotation_euler = e; camd.lens = cl(f)
                camd.dof.focus_distance = max(0.1, (tgt - loc).length); camd.dof.aperture_fstop = max(2.0, cf(f))
                cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
                camd.keyframe_insert('lens', frame=f); camd.dof.keyframe_insert('focus_distance', frame=f); camd.dof.keyframe_insert('aperture_fstop', frame=f)
        cuts.add(b)
    for idb in (cam, camd):
        for fc in iter_fcurves(idb.animation_data.action):
            for k in fc.keyframe_points:
                k.interpolation = 'CONSTANT' if int(round(k.co.x)) in cuts else 'LINEAR'
    return cuts
CUTS = key_camera()
sc['cuts'] = sorted(CUTS)
# camera-mounted soft face fill (keeps faces modelled in shade), low energy
fill = OB.new('CamFill', bpy.data.lights.new('CamFill', 'AREA')); C_FX.objects.link(fill); fill.parent = cam
fill.location = (0.6, 0.5, 0.2); fill.data.size = 1.5; fill.data.energy = 45; fill.data.color = srgb('#FFE9D2')
fill.rotation_euler = (0, math.radians(25), math.radians(0))
fill.visible_camera = False
# ---------------- render settings (final) + motion blur
r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.frame_start = 1; sc.frame_end = FEND
sc.cycles.samples = 96; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transparent_max_bounces = 12
r.use_motion_blur = True; r.motion_blur_shutter = 0.5; r.motion_blur_position = 'START'
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'
r.filepath = '//render/MimePolice_####.png'
vl.layer_collection.children['LIB'].exclude = True
if not sc.sequence_editor: sc.sequence_editor_create()
vo_path = os.path.join(AS, 'C31_VO.mp3')
if os.path.exists(vo_path):
    try: sc.sequence_editor.strips.new_sound('VO', vo_path, 1, 1)
    except Exception: sc.sequence_editor.sequences.new_sound('VO', vo_path, 1, 1)
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('FILM_SAVED', OUT)
