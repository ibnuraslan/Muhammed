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
ck(212, "CHILE", (0.0, -1.0, 16.0), (0.0, 4.2, 0.0))
ck(Fb(1, 3.7), None, nvec(-38, -73) * (R * 2.5), nvec(-50, -70) * (R * 0.35), ZUP)
ck(Fb(1, 4.6), None, nvec(-2, -92) * (R * 4.1), Vector((0, 0, 0)), ZUP)
ck(B[1][1] - 70, None, nvec(12, -98) * (R * 3.7), Vector((0, 0, 0)), ZUP)
chase(B[1][1] - 60, J0 + 4, 30.0, 3.0, back=7.0)
# ---- B2 jungle: tracking beside him in the cleared lane, push in on the chops, crane up and away north
ck(J0 + 22, "JUNGLE", (2.4, -5.0, 2.0), (0.0, -3.0, 1.2))
ck(CHOP1 - 22, "JUNGLE", (2.1, -3.7, 1.55), (0.0, -1.8, 1.35))
ck(CHOP1 - 4, "JUNGLE", (1.7, -0.2, 1.5), (0.0, -1.9, 1.35))
ck(CHOP1 + 14, "JUNGLE", (1.75, -0.5, 1.5), (0.0, -1.7, 1.3))
ck(CHOP2 - 30, "JUNGLE", (2.0, 1.4, 1.6), (0.0, 0.2, 1.3))
ck(CHOP2 - 4, "JUNGLE", (1.65, 2.3, 1.5), (0.0, 0.5, 1.35))
ck(CHOP2 + 14, "JUNGLE", (1.7, 2.6, 1.55), (0.0, 0.8, 1.3))
ck(J1 - 24, "JUNGLE", (1.9, 1.3, 1.9), (0.0, 3.0, 1.1))
ck(J1 - 4, "JUNGLE", (0.9, 5.6, 2.3), (0.0, 10.0, 1.0))
chase(J1 + 14, BER0 + 2, 26.0, 3.0, back=8.0)
# ---- B3/B4 Bering: low on the ice beside the run, around the jump, round to his face for the arrest
ck(BER0 + 22, "BERING", (2.6, -10.6, 1.35), (0.0, -8.0, 1.0))
ck(TAKEOFF - 20, "BERING", (2.25, -6.6, 0.85), (0.0, -4.6, 1.1))
ck(TAKEOFF + 13, "BERING", (2.0, -4.3, 0.75), (0.0, -3.2, 1.35))
ck(LAND + 12, "BERING", (2.35, -3.0, 1.2), (0.0, -2.0, 1.15))
ck(GRAB - 30, "BERING", (-1.7, 2.5, 1.6), (0.0, 0.1, 1.3))
ck(GRAB + 20, "BERING", (-1.25, 2.7, 1.55), (0.0, 0.4, 1.35))
ck(LEAD0, "BERING", (-1.0, 2.9, 1.55), (0.3, 0.6, 1.2))
# ---- B5 the stop: down onto the glowing footprint, the hourglass lands, the time-lapse
ck(LEAD0 + 60, "BERING", (-0.9, 2.7, 1.4), (0.2, 0.6, 0.4))
ck(LEAD1 - 10, "BERING", (-0.6, 2.4, 1.15), (0.0, 0.6, 0.4))
ck(HG_FALL[1] + 20, "BERING", (-0.2, 2.3, 1.0), (-0.35, 0.6, 0.45))
ck(TL0 + 100, "BERING", (1.2, 2.0, 0.95), (-0.2, 0.6, 0.35))
ck(TL1, "BERING", (1.5, 1.2, 1.0), (0.4, 0.3, 0.5))
# ---- B6 the return: he walks in, looks down, the boot into the print (macro), then strides off; crane up, fly to the Caspian
ck(C_IN0 + 20, "BERING", (0.9, 1.6, 1.2), (3.9, -0.9, 1.1))
ck(C_IN0 + 70, "BERING", (0.4, 1.7, 1.3), (2.3, -0.45, 1.15))
ck(C_STEP - 50, "BERING", (0.85, 1.55, 1.35), (0.9, 0.15, 1.2))
ck(C_STEP - 6, "BERING", (0.55, 1.08, 0.46), (0.10, 0.45, 0.10))
ck(C_STEP + 26, "BERING", (1.0, 1.6, 1.35), (0.0, 0.3, 1.5))
ck(C_OFF + 40, "BERING", (1.6, 1.0, 1.5), (0.0, 2.2, 1.2))
ck(B[7][0] - 30, "BERING", (1.8, 2.4, 1.8), (0.0, 4.6, 1.0))
chase(B[7][0] + 6, S0 + 26, 30.0, 2.5, back=8.0)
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
ck(B[8][0] + 150, "CASPIAN", (0.5, swim_y(B[8][0] + 150) - 14.0, 28.0), (0.0, swim_y(B[8][0] + 150) + 3.0, 0.0))
ck(B[8][0] + 230, None, nvec(56, 62) * (R * 3.6), Vector((0, 0, 0)), ZUP)
ck(B[8][0] + 300, None, nvec(64, 0) * (R * 3.8), Vector((0, 0, 0)), ZUP)
ck(E0 - 70, None, nvec(44, 20) * (R * 1.6), nvec(45, 16) * R, ZUP)
chase(E0 - 50, E0 - 6, 10.0, 2.5, back=6.0)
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
