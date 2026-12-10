# WorldWalker v001: the ONE camera (exec'd at the end of 03_animate.py, shares its namespace).
# Keys are site-local (the site's tangent frame = Blender world while that site is current) or planet space.
# Positions are interpolated in spherical coordinates about the planet centre (lat, lon, radius) with monotone cubics,
# so a flight between sites arcs over the curve of the globe and never dips into it. Targets and up vectors use
# monotone cubics in planet space. The camera is a child of WORLD; one key per frame (matrix baked).
CK = []
def ck(f, site, pos, tgt, up=None):
    f = int(f)
    if site:
        Fm = FR[site]; P_ = Fm @ Vector(pos); T_ = Fm @ Vector(tgt)
    else:
        P_ = Vector(pos); T_ = Vector(tgt)
    CK.append((f, P_, T_, Vector(up) if up is not None else None))
def walker_at(n, f):
    fs(f); return Wh(O[n], "root").copy()
def chase(f0, f1, alt0, alt1, back=6.0, step=8):
    for f in range(int(f0), int(f1) + 1, step):
        u = smoothstep((f - f0) / max(1, f1 - f0))
        T_ = tip_point(f); d = (tip_point(f + 4) - tip_point(f - 4))
        up = T_.normalized()
        d = (d - up * d.dot(up)); d = d.normalized() if d.length > 1e-6 else up.orthogonal().normalized()
        alt = alt0 + (alt1 - alt0) * u
        CK.append((f, T_ + up * alt - d * back * (0.4 + 0.6 * alt / max(alt0, alt1)), T_ + d * 2.0, None))

ZUP = Vector((0, 0, 1))
# ---- B1 Chile: the boot stomp, the back view (logo), the rocket crane up to the whole planet
ck(1, "CHILE", (0.42, -0.98, 0.15), (0.06, -0.12, 0.11))
ck(26, "CHILE", (0.52, -0.92, 0.24), (0.05, 0.10, 0.22))
ck(72, "CHILE", (0.72, -0.55, 0.95), (0.0, 1.4, 0.95))
ck(115, "CHILE", (0.42, 0.25, 1.32), (0.0, 2.7, 1.0))
ck(160, "CHILE", (0.32, 1.05, 1.42), (0.0, 3.6, 1.0))
ck(185, "CHILE", (0.30, 1.30, 2.3), (0.0, 3.9, 0.8))
# r3: stay on him longer, then a short fast globe beat (<= ~1 s without him) and straight down to the jungle
ck(214, "CHILE", (0.35, 2.3, 3.4), (0.0, 5.2, 0.9))
ck(238, "CHILE", (0.0, 0.5, 14.0), (0.0, 5.0, 0.0))
ck(258, None, nvec(-38, -73) * (R * 2.3), nvec(-45, -71) * (R * 0.4), ZUP)
ck(274, None, nvec(2, -90) * (R * 3.0), Vector((0, 0, 0)), ZUP)
ck(296, "JUNGLE", (3.2, -8.0, 9.0), (0.0, -4.2, 0.8))
ck(312, "JUNGLE", (2.4, -6.2, 2.3), (0.0, -4.0, 1.1))
# ---- B2 jungle: tracking beside him in the cleared lane, push in on the chops, crane up and away north
ck(J0 + 22, "JUNGLE", (2.3, -5.4, 1.9), (0.0, -3.5, 1.2))
ck(CHOP1 - 22, "JUNGLE", (2.1, -3.7, 1.55), (0.0, -1.8, 1.35))
ck(CHOP1 - 4, "JUNGLE", (1.7, -0.2, 1.5), (0.0, -1.9, 1.35))
ck(CHOP1 + 14, "JUNGLE", (1.75, -0.5, 1.5), (0.0, -1.7, 1.3))
ck(CHOP2 - 30, "JUNGLE", (2.0, 1.4, 1.6), (0.0, 0.2, 1.3))
ck(CHOP2 - 4, "JUNGLE", (1.65, 2.3, 1.5), (0.0, 0.5, 1.35))
ck(CHOP2 + 14, "JUNGLE", (1.7, 2.6, 1.55), (0.0, 0.8, 1.3))
ck(J1 - 20, "JUNGLE", (1.6, 4.4, 2.0), (0.0, 1.3, 1.1))     # r3: he walks out of the jungle toward us
ck(J1 - 2, "JUNGLE", (1.2, 5.4, 3.2), (0.2, 12.0, 0.5))    # r4: lift away along the ground ahead (no empty-sky frames)
chase(J1 + 8, BER0 - 6, 22.0, 3.0, back=8.0)
# ---- B3/B4 Bering: low on the ice beside the run, around the jump, round to his face for the arrest
ck(BER0 + 22, "BERING", (2.6, -10.6, 1.35), (0.0, -8.0, 1.0))
ck(TAKEOFF - 20, "BERING", (2.25, -6.6, 0.85), (0.0, -4.6, 1.1))
ck(TAKEOFF + 13, "BERING", (2.0, -4.3, 0.75), (0.0, -3.2, 1.35))
ck(LAND + 12, "BERING", (2.35, -3.0, 1.2), (0.0, -2.0, 1.15))
ck(GRAB - 30, "BERING", (-1.7, 2.5, 1.6), (0.0, 0.1, 1.3))
ck(GRAB + 20, "BERING", (-1.25, 2.7, 1.55), (0.0, 0.4, 1.35))
ck(LEAD0, "BERING", (-1.0, 2.9, 1.55), (0.3, 0.6, 1.2))
# ---- B5 the stop: down onto the glowing footprint, the hourglass lands, the time-lapse
# r3: they lead him off along the route; we stay behind the glowing print and watch them go, then swing round
# to the hourglass rising and the time-lapse, and years later he walks back in from the far side
ck(LEAD0 + 30, "BERING", (-2.4, 0.6, 1.45), (0.1, 1.0, 1.1))
ck(LEAD0 + 90, "BERING", (0.9, -0.5, 1.6), (0.25, 2.6, 1.0))
ck(LEAD0 + 145, "BERING", (0.8, -0.3, 1.55), (0.45, 3.8, 0.9))
ck(HG_FALL[0] + 10, "BERING", (2.0, 0.7, 1.35), (-0.4, 0.65, 0.55))
ck(HG_FALL[1] + 25, "BERING", (-1.6, 1.9, 1.15), (1.2, -0.4, 0.55))
ck(TL1, "BERING", (-1.3, 1.75, 1.2), (1.8, -0.5, 0.8))
# ---- B6 the return: he walks in, looks down, the boot into the print (macro), then strides off; crane up, fly to the Caspian
ck(C_IN1 + 70, "BERING", (0.4, 1.7, 1.3), (2.3, -0.45, 1.15))
ck(C_STEP - 50, "BERING", (0.85, 1.55, 1.35), (0.9, 0.15, 1.2))
ck(C_STEP - 6, "BERING", (0.55, 1.08, 0.46), (0.10, 0.45, 0.10))
ck(C_STEP + 26, "BERING", (1.0, 1.6, 1.35), (0.0, 0.3, 1.5))
ck(C_OFF + 40, "BERING", (1.6, 1.0, 1.5), (0.0, 2.2, 1.2))
# r4: stay on him as he walks off, a short (~0.5 s) high chase over the route, then straight down onto the swimmer
ck(B[7][0] - 30, "BERING", (1.3, 0.6, 1.7), (0.0, 3.2, 1.1))
ck(B[7][0] + 2, "BERING", (0.8, 1.4, 3.0), (0.0, 4.4, 0.6))
chase(B[7][0] + 12, B[7][0] + 30, 24.0, 20.0, back=8.0)
ck(S0 - 11, "CASPIAN", (1.6, sy(S0 - 11) - 5.0, 16.0), (0.0, sy(S0 - 11), 0.0))   # high over the sea, then straight down
ck(S0 - 1, "CASPIAN", (1.2, sy(S0 - 1) + 2.6, 3.2), (0.0, sy(S0 - 1) - 0.3, 0.0))
# ---- B7 the swim: beside him, then THROUGH the water surface, under him, and back up between him and the boat
def swim_y(f): return sy(f)
ck(S0 + 40, "CASPIAN", (1.6, swim_y(S0 + 40) + 1.7, 0.9), (0.0, swim_y(S0 + 40) - 0.2, 0.0))
D0 = S0 + 150
ck(D0 - 50, "CASPIAN", (1.35, swim_y(D0 - 50) + 0.9, 0.95), (0.0, swim_y(D0 - 50) - 0.1, 0.0))
ck(D0, "CASPIAN", (1.25, swim_y(D0) + 1.25, 0.15), (0.0, swim_y(D0) + 0.5, -0.1))
ck(D0 + 24, "CASPIAN", (0.25, swim_y(D0 + 24) + 2.1, -0.75), (0.0, swim_y(D0 + 24) + 0.7, -0.12))
ck(D0 + 62, "CASPIAN", (-0.45, swim_y(D0 + 62) + 2.3, -0.75), (0.0, swim_y(D0 + 62) + 0.6, -0.2))
ck(D0 + 92, "CASPIAN", (-1.1, swim_y(D0 + 92) + 1.9, 0.4), (0.0, swim_y(D0 + 92) + 0.5, 0.0))
ck(D0 + 135, "CASPIAN", (-1.1, swim_y(D0 + 135) + 0.6, 1.05), (1.2, swim_y(D0 + 135) + 1.2, 0.0))
ck(B[8][0] - 20, "CASPIAN", (-1.2, swim_y(B[8][0] - 20) - 0.3, 1.15), (1.4, swim_y(B[8][0] - 20) + 1.0, 0.1))
ck(B[8][0] + 30, "CASPIAN", (-1.0, swim_y(B[8][0] + 30) - 1.8, 1.2), (0.6, swim_y(B[8][0] + 30) + 0.8, 0.0))
# ---- B8 the huge pull back to the whole planet and the one unbroken line, then the dive to Europe
# r3: a faster pull-back (he stays in view up to ~26 m), a short globe beat, then down to Europe where he walks the line
ck(B[8][0] + 75, "CASPIAN", (0.4, swim_y(B[8][0] + 75) - 5.0, 8.0), (0.0, swim_y(B[8][0] + 75) + 1.5, 0.0))
ck(B[8][0] + 100, "CASPIAN", (0.3, swim_y(B[8][0] + 100) - 9.0, 22.0), (0.0, swim_y(B[8][0] + 100) + 2.0, 0.0))
ck(B[8][0] + 128, None, nvec(52, 52) * (R * 2.4), Vector((0, 0, 0)), ZUP)
ck(E_LAND - 50, None, nvec(46, 22) * (R * 1.6), nvec(45, 16) * R, ZUP)
chase(E_LAND - 38, E_LAND - 4, 10.0, 2.5, back=6.0)
ck(E_LAND + 20, "EUROPE", (1.2, -6.3, 1.75), (0.0, -3.9, 1.25))
ck(E_LAND + 100, "EUROPE", (1.7, -3.4, 1.6), (0.0, -2.0, 1.3))
# ---- B9 Europe: he at the line tip, the house on the horizon; he breathes, looks, steps forward
ck(E0 + 12, "EUROPE", (-1.1, -2.4, 1.85), (0.4, 6.0, 1.2))
ck(E0 + 42, "EUROPE", (1.5, -2.4, 1.75), (0.0, -0.5, 1.5))
ck(E0 + 75, "EUROPE", (1.6, 0.9, 1.65), (0.0, -0.5, 1.5))
ck(E_STEP - 10, "EUROPE", (1.15, 1.25, 1.62), (0.0, -0.4, 1.58))
# two-shot from behind him toward her (both inside the 37 deg hFOV), then swing round to close on his smile
ck(E_STEP + 6, "EUROPE", (1.75, -0.95, 1.72), (0.0, -0.2, 1.45))   # arc round his right side, he stays in frame
ck(END - 40, "EUROPE", (0.9, -1.6, 1.75), (0.15, 1.2, 1.25))
ck(END - 20, "EUROPE", (1.55, 0.9, 1.68), (0.05, 0.65, 1.5))
ck(END, "EUROPE", (1.05, 2.05, 1.63), (0.05, 0.75, 1.56))

CK.sort(key=lambda k: k[0])
# drop keys closer than 4 frames to the previous one (chase/ck overlaps)
ck2 = []
for k in CK:
    if ck2 and k[0] - ck2[-1][0] < 4: continue
    ck2.append(k)
CK = ck2
def sph(v):
    la, lo = latlon(v); return la, lo, Vector(v).length
lat_k, lon_k, rad_k = [], [], []
prev_lo = None
for f, P_, T_, up in CK:
    la, lo, rr = sph(P_)
    if prev_lo is not None:
        while lo - prev_lo > 180: lo -= 360
        while lo - prev_lo < -180: lo += 360
    prev_lo = lo
    lat_k.append((f, la)); lon_k.append((f, lo)); rad_k.append((f, rr))
F_lat, F_lon, F_rad = pchip(lat_k), pchip(lon_k), pchip(rad_k)
F_t = [pchip([(f, T_[i]) for f, P_, T_, up in CK]) for i in range(3)]
UPK = []
for f, P_, T_, up in CK:
    UPK.append((f, up if up is not None else P_.normalized()))
F_u = [pchip([(f, u[i]) for f, u in UPK]) for i in range(3)]
CAM.parent = WORLD; CAM.matrix_parent_inverse = Matrix.Identity(4)
CAM.rotation_mode = 'QUATERNION'
CAMLOG = []
prevq = None
for f in range(1, END + 1):
    P_ = nvec(F_lat(f), F_lon(f)) * F_rad(f)
    T_ = Vector([F_t[i](f) for i in range(3)])
    U_ = Vector([F_u[i](f) for i in range(3)]).normalized()
    if F_rad(f) - R < 30.0: U_ = P_.normalized()     # near the surface: up is always the planet's up (no roll)
    z = (P_ - T_).normalized(); x = U_.cross(z)
    if x.length < 1e-6: x = Vector((1, 0, 0))
    x.normalize(); y = z.cross(x)
    M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = P_
    loc, q, s_ = M.decompose()
    if prevq is not None and prevq.dot(q) < 0: q = -q
    prevq = q
    CAM.location = loc; CAM.rotation_quaternion = q
    CAM.keyframe_insert("location", frame=f); CAM.keyframe_insert("rotation_quaternion", frame=f)
    CAMLOG.append((f, round(F_rad(f) - R, 2)))
set_interp(CAM, 'LINEAR')
CAM.data.lens = 30
log("camera keys", len(CK), "min altitude", min(a for f, a in CAMLOG), "at", min(CAMLOG, key=lambda t: t[1])[0])
