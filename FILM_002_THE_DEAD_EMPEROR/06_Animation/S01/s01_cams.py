"""Scene 01: one camera per shot (07_Shots/S01/shotlist.py), bound to timeline markers at the cuts.

Framing heights (metres of subject visible vertically): ECU .13, CU .32, MCU .55, MS 1.0, WS 3+.
Cameras are aimed at evaluated character positions (eyes / hands / spear) at the shot's frames, so they
follow the performance as built.  Moves: push (distance factor), dolly/track (per-frame follow), tilt.
"""
import math

import bpy
from mathutils import Matrix, Vector

import s01lib as S

G = {}
SENSOR = 36.0
_cache = {}


def ev(f):
    sc = G["sc"]
    if sc.frame_current != f:
        sc.frame_set(f)


def eyes(name, f):
    ev(f)
    rig = bpy.data.objects[name + "_rig"]
    mw = rig.matrix_world
    pb = rig.pose.bones
    if "eye.L" in pb:
        e = (mw @ pb["eye.L"].head + mw @ pb["eye.R"].head) / 2
    else:
        e = mw @ pb["head"].head + Vector((0, 0, 0.1))
    return e


def facing(name, f):
    ev(f)
    rig = bpy.data.objects[name + "_rig"]
    mw = rig.matrix_world
    pb = rig.pose.bones
    h = mw @ pb["head"].head
    e = eyes(name, f)
    d = e - h
    d.z = 0
    if d.length < 1e-4:
        d = mw.to_3x3() @ Vector((0, -1, 0))
        d.z = 0
    return d.normalized()


def bone(name, b, f, tail=False):
    ev(f)
    rig = bpy.data.objects[name + "_rig"]
    p = rig.pose.bones[b]
    return rig.matrix_world @ (p.tail if tail else p.head)


def obj(name, f):
    ev(f)
    return bpy.data.objects[name].matrix_world.translation.copy()


def dist_for(h, lens):
    vh = SENSOR * 9 / 16
    return (h / 2) / (vh / 2 / lens)


def look(cam, frm, to):
    cam.location = frm
    cam.rotation_euler = (Vector(to) - Vector(frm)).to_track_quat("-Z", "Y").to_euler()


def new_cam(sid, lens):
    cd = bpy.data.cameras.new("SH" + sid)
    cd.lens = lens
    cd.sensor_width = SENSOR
    cd.clip_start = 0.05
    cd.clip_end = 300
    c = bpy.data.objects.new("SH" + sid, cd)
    G["coll"].objects.link(c)
    c.rotation_mode = "XYZ"
    return c


def orbit(target, fwd, az, el, d):
    """Camera position around `target` given the subject facing `fwd` (horizontal), azimuth (deg, + toward
    the subject's left), elevation (deg)."""
    a = math.radians(az)
    f = Vector((fwd.x, fwd.y, 0)).normalized()
    # subject's left = rotate facing +90 deg
    left = Vector((-f.y, f.x, 0))
    hdir = f * math.cos(a) + left * math.sin(a)
    e = math.radians(el)
    return target + (hdir * math.cos(e) + Vector((0, 0, math.sin(e)))) * d


def key_cam(cam, frames, posfn, aimfn, lensfn=None):
    locs, rots = [], []
    prev = None
    for f in frames:
        p, t = posfn(f), aimfn(f)
        e = (Vector(t) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
        if prev is not None:
            e.make_compatible(prev)
        prev = e
        locs.append(p)
        rots.append(e)
    for i in range(3):
        S.write_curve(cam, "location", i, frames, [v[i] for v in locs], interp="BEZIER")
        S.write_curve(cam, "rotation_euler", i, frames, [r[i] for r in rots], interp="BEZIER")
    if lensfn:
        S.write_curve(cam.data, "lens", 0, frames, [lensfn(f) for f in frames], interp="BEZIER")


def face_shot(sid, who, h, lens, az=0.0, el=0.0, push=1.0, at=0.5, up=0.0, side=0.0, aim_off=None, frame=None):
    """Static (or pushing) close framing on a character's eyes."""
    s = G["SHOT"][sid]
    f0, f1 = s["start"], s["end"]
    fm = frame or int(f0 + at * (f1 - f0))
    cam = new_cam(sid, lens)
    tgt = eyes(who, fm) + Vector((0, 0, -h * 0.12 + up))
    if aim_off is not None:
        tgt += Vector(aim_off)
    fwd = facing(who, fm)
    d = dist_for(h, lens)
    p0 = orbit(tgt, fwd, az, el, d)
    if side:
        left = Vector((-fwd.y, fwd.x, 0))
        p0 += left * side
    if push != 1.0:
        p1 = tgt + (p0 - tgt) * push
        key_cam(cam, [f0, f1], lambda f: p0 if f == f0 else p1, lambda f: tgt)
    else:
        look(cam, p0, tgt)
    return cam


def static(sid, lens, pos, aim):
    cam = new_cam(sid, lens)
    look(cam, Vector(pos), Vector(aim))
    return cam


def run(sc, R, C, ctx_):
    G.update(ctx_)
    G["sc"] = sc
    G["coll"] = S.collection("S01_Cameras")
    sh = G["sh"]
    SH = G["SHOT"]
    cams = {}

    def span(sid):
        return SH[sid]["start"], SH[sid]["end"]

    # ---------------- ENTRANCE
    cams["01"] = static("01", 24, (0.0, 59.3, 9.6), (0.0, 0.0, 3.2))
    cams["02"] = static("02", 85, (-1.0, 3.4, 7.9), (-2.85, 0.25, 8.6))
    f0, f1 = span("03")
    c = new_cam("03", 18)
    key_cam(c, [f0, f1], lambda f: Vector((0.35, 6.2 - 1.2 * (f - f0) / (f1 - f0), 0.32)), lambda f: Vector((0.0, -1.0, 2.6)))
    cams["03"] = c
    f0, f1 = span("04")
    fm = (f0 + f1) // 2
    pf = bone("aldric", "foot.R", fm)
    pf2 = bone("aldric", "foot.L", fm)
    p = pf if pf.z < pf2.z else pf2
    cams["04"] = static("04", 50, (p.x + 1.1, p.y + 0.9, 0.1), (p.x, p.y, 0.12))
    f0, f1 = span("05")
    c = new_cam("05", 24)
    key_cam(c, list(range(f0, f1 + 1, 4)) + [f1], lambda f: Vector((0.0, bone("aldric", "root", f, True).y + 7.0, 1.55)),
            lambda f: Vector((0.0, bone("aldric", "root", f, True).y - 2.0, 1.9)))
    cams["05"] = c
    cams["06"] = face_shot("06", "guard03", 0.36, 85, az=-80, el=0, at=0.5)
    cams["07"] = face_shot("07", "guard06", 0.36, 85, az=80, el=0, at=0.5)
    f0, f1 = span("08")
    c = new_cam("08", 70)
    key_cam(c, list(range(f0, f1 + 1, 3)) + [f1],
            lambda f: Vector((6.4, bone("aldric", "root", f, True).y - 0.4, 1.75)),
            lambda f: bone("aldric", "spine01", f) + Vector((0, 0.15, 0.05)))
    cams["08"] = c
    f0, f1 = span("09")
    c = new_cam("09", 50)
    key_cam(c, list(range(f0, f1 + 1, 4)) + [f1],
            lambda f: eyes("aldric", f) + Vector((0.42, -1.35, 0.12)),
            lambda f: Vector((-0.6, 57.4, 2.9)))
    cams["09"] = c
    cams["10"] = face_shot("10", "kaelen", 0.55, 50, az=28, el=4, push=0.9)
    f0, f1 = span("11")
    fm = (f0 + f1) // 2
    hw = (bone("adrian", "wrist.R", fm) + bone("adrian", "wrist.L", fm)) / 2
    fwd = facing("adrian", fm)
    cams["11"] = static("11", 85, orbit(hw, fwd, 165, 8, dist_for(0.34, 85)), hw)
    cams["12"] = face_shot("12", "adrian", 0.55, 85, az=-25, el=2)
    f0, f1 = span("13")
    pa = bone("aldric", "root", f1, True)
    cams["13"] = static("13", 21, (pa.x + 0.55, pa.y - 3.3, 0.42), (pa.x * 0.3, pa.y + 6.0, 2.7))
    # ---------------- THE SUMMONS
    cams["15"] = face_shot("15", "aldric", 0.6, 50, az=6, el=14)
    cams["16"] = face_shot("16", "kaelen", 0.14, 85, az=8, el=2, at=0.6)
    f0, f1 = span("17")
    c = new_cam("17", 50)
    ke = eyes("kaelen", f0)
    key_cam(c, list(range(f0, f1 + 1, 3)) + [f1], lambda f: ke + Vector((0, -0.25, 0)),
            lambda f: eyes("aldric", f).lerp(bone("aldric", "foot.L", f) + Vector((0, 0, 0.1)), S.smooth((f - f0) / (f1 - f0))))
    cams["17"] = c
    cams["18"] = face_shot("18", "kaelen", 0.55, 50, az=22, el=2)
    cams["19"] = face_shot("19", "aldric", 0.55, 50, az=-4, el=10)
    cams["20"] = face_shot("20", "kaelen", 0.55, 50, az=22, el=2)
    cams["21"] = face_shot("21", "adrian", 0.34, 85, az=-18, el=0)
    cams["22"] = face_shot("22", "aldric", 0.55, 50, az=-4, el=8)
    f0, f1 = span("23")
    ke = eyes("kaelen", f0)
    cams["23"] = static("23", 85, (ke.x + 2.3, ke.y - 3.0, ke.z - 0.3), (ke.x, ke.y, ke.z - 0.35))
    cams["24"] = face_shot("24", "kaelen", 0.36, 50, az=12, el=-10)
    cams["25"] = face_shot("25", "aldric", 0.16, 85, az=0, el=2)
    f0, f1 = span("26")
    pa = bone("aldric", "root", f0, True)
    cams["26"] = static("26", 35, (pa.x - 4.2, pa.y + 0.4, 0.7), (pa.x, pa.y + 0.2, 1.0))
    cams["28"] = face_shot("28", "adrian", 0.55, 85, az=-20, el=0)
    f0, f1 = span("29")
    ke = eyes("kaelen", f0)
    ae = eyes("aldric", (f0 + f1) // 2)
    cams["29"] = static("29", 40, ke + Vector((-0.75, -0.45, 0.35)), ae + Vector((0, 0, -0.35)))
    cams["30"] = face_shot("30", "kaelen", 0.34, 50, az=15, el=0)
    # ---------------- ADRIAN'S BARB
    f0, f1 = span("31")
    fm = (f0 + f1) // 2
    mid = (eyes("kaelen", fm) + eyes("adrian", fm)) / 2
    cams["31"] = static("31", 28, (mid.x + 0.2, mid.y - 4.6, mid.z - 0.7), mid + Vector((0, 0, -0.4)))
    f0, f1 = span("32")
    c = new_cam("32", 40)
    key_cam(c, list(range(f0, f1 + 1, 3)) + [f1],
            lambda f: Vector((bone("adrian", "root", f, True).x * 0.55, 55.0, 2.75)),
            lambda f: bone("adrian", "spine01", f))
    cams["32"] = c
    cams["33"] = face_shot("33", "adrian", 0.55, 50, az=18, el=2)
    cams["34"] = face_shot("34", "aldric", 0.34, 85, az=0, el=28)
    cams["35"] = face_shot("35", "kaelen", 0.55, 50, az=20, el=2)
    cams["36"] = face_shot("36", "kaelen", 0.55, 50, az=10, el=14)
    pa = bone("aldric", "root", sh("37"), True)
    cams["37"] = static("37", 24, (pa.x + 0.05, pa.y + 0.6, 9.0), (pa.x, pa.y + 0.9, 0.0))
    cams["38"] = face_shot("38", "kaelen", 0.34, 50, az=18, el=0)
    cams["39"] = face_shot("39", "aldric", 0.22, 85, az=8, el=-12, up=-0.02)
    # ---------------- THE ACCUSATION
    f0, f1 = span("40")
    fm = (f0 + f1) // 2
    dp = (bone("adrian", "wrist.R", fm) + bone("adrian", "wrist.L", fm)) / 2
    fwd = facing("adrian", fm)
    cams["40"] = static("40", 85, orbit(dp, fwd, 15, 20, dist_for(0.5, 85)), dp)
    cams["41"] = face_shot("41", "adrian", 0.55, 50, az=15, el=0)
    cams["42"] = face_shot("42", "aldric", 0.36, 85, az=0, el=18, push=0.72)
    cams["43"] = face_shot("43", "aldric", 0.36, 50, az=-6, el=2, frame=sh("43", 1.0))
    cams["44"] = face_shot("44", "aldric", 0.62, 35, az=-35, el=4)
    cams["45"] = static("45", 24, (-1.7, 1.8, 1.75), (0.35, 60.0, 7.4))
    cams["46"] = face_shot("46", "guard02", 0.36, 85, az=-60, el=0)
    cams["47"] = face_shot("47", "adrian", 0.34, 85, az=10, el=0)
    cams["48"] = face_shot("48", "kaelen", 0.55, 50, az=18, el=2)
    cams["49"] = face_shot("49", "kaelen", 0.14, 85, az=6, el=0)
    cams["50"] = face_shot("50", "kaelen", 0.36, 50, az=14, el=-3)
    cams["51"] = static("51", 21, (1.5, 46.5, 0.5), (0.0, 57.4, 6.4))
    f0, f1 = span("52")
    c = new_cam("52", 35)
    key_cam(c, list(range(f0, f1 + 1, 4)) + [f1],
            lambda f: bone("kaelen", "root", f, True) + Vector((0.9, -3.1, -0.65)),
            lambda f: bone("kaelen", "spine01", f) + Vector((0, 0, 0.2)))
    cams["52"] = c
    # ---------------- THE SPEAR
    cams["53"] = static("53", 35, (3.3, 45.0, 1.5), (0.0, 49.2, 1.4))
    f0, f1 = span("55")
    kh = bone("kaelen", "root", f1, True)
    cams["55"] = static("55", 40, (kh.x + 0.25, kh.y + 3.4, kh.z + 1.35), (kh.x, kh.y - 0.6, kh.z + 0.15))
    cams["56"] = face_shot("56", "guard09", 0.36, 85, az=25, el=0)
    f0, f1 = span("57")
    fm = (f0 + f1) // 2
    hp = bone("guard09", "wrist.R", fm)
    cams["57"] = static("57", 85, hp + Vector((-1.6, -0.6, 0.25)), hp)
    cams["58"] = face_shot("58", "adrian", 0.34, 85, az=10, el=0)
    cams["59"] = face_shot("59", "adrian", 0.55, 50, az=16, el=0)
    f0, f1 = span("60")
    fm = (f0 + f1) // 2
    gp = bone("guard09", "spine02", fm)
    cams["60"] = static("60", 50, gp + Vector((-1.3, -1.0, 0.0)), gp + Vector((0, 0, -0.15)))
    f0, f1 = span("61")
    fm = (f0 + f1) // 2
    kp = bone("kaelen", "wrist.R", fm)
    cams["61"] = static("61", 85, kp + Vector((-1.5, -0.3, 0.3)), kp)
    f0, f1 = span("62")
    a = bone("aldric", "head", f1)
    k = bone("kaelen", "head", f1)
    mid = (a + k) / 2
    cams["62"] = static("62", 35, (mid.x + 3.0, mid.y - 0.2, 0.75), (mid.x, mid.y, 1.05))
    f0, f1 = span("63")
    fm = (f0 + f1) // 2
    spm = bpy.data.objects["Spear_guard09"]
    ev(fm)
    M = spm.matrix_world.copy()
    tip = M @ Vector((0, 0, 2.2))
    cpos = M @ Vector((0.13, 0.10, 1.85))
    cams["63"] = static("63", 35, cpos + Vector((0, 0, 0.06)), eyes("aldric", fm) + Vector((0, 0, -0.05)))
    cams["64"] = face_shot("64", "kaelen", 0.38, 50, az=-22, el=-14)
    f0, f1 = span("65")
    ev(f1)
    tip = spm.matrix_world @ Vector((0, 0, 2.2))
    ae = eyes("aldric", f1)
    c65 = (tip + ae) / 2
    cams["65"] = static("65", 85, c65 + Vector((-1.7, 1.2, 0.15)), c65)
    cams["66"] = face_shot("66", "kaelen", 0.36, 50, az=-18, el=-22, push=0.88)
    f0, f1 = span("67")
    mid = (eyes("aldric", f1) + eyes("kaelen", f1)) / 2
    cams["67"] = static("67", 85, (mid.x + 6.8, mid.y, mid.z - 0.05), mid + Vector((0, 0, -0.1)))
    cams["68"] = face_shot("68", "kaelen", 0.3, 50, az=-16, el=-24)
    cams["69"] = face_shot("69", "aldric", 0.2, 85, az=-40, el=8, frame=sh("69", 1.0))
    cams["70"] = face_shot("70", "kaelen", 0.34, 50, az=-12, el=-22, push=0.5)

    # ---------------- markers
    for m in list(sc.timeline_markers):
        sc.timeline_markers.remove(m)
    for s in G["TL"]:
        m = sc.timeline_markers.new(s["id"], frame=s["start"])
        m.camera = cams[s["id"]]
    sc.camera = cams["01"]
    G["log"]("cameras", len(cams))
    return cams
