"""Romand Part 1 storyboard v2 (the redo): 33 stills, detailed real-asset sets, people acting every story line.
    SHOT=P1-01[,P1-02|all] OUT=<dir> SPP=16 blender -b --python sb_v2.py
Writes <OUT>/<ID>.png (960x540), <OUT>/clip/<ID>_clip.json (clip check of the still), <OUT>/<ID>.json (luma stats)."""
import os, sys, math, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import rk, rprops as PR, rassets as RA, sets_v2 as V
E = os.environ.get
OUT = E("OUT", "/tmp/sb_v2")
SPP = int(E("SPP", "16"))
CAR_AT = (0.0, -0.8)


def face(a, b):
    """Heading (deg) for a figure at a to face b (heading 0 faces -Y, 90 faces +X)."""
    d = Vector(b) - Vector(a)
    return math.degrees(math.atan2(d.x, -d.y))


def P(name, at, look_at=None, pose="stand", kind="man", heading=None, seed=0, extra=()):
    h = heading if heading is not None else face(at, look_at)
    return rk.person(name, (at[0], at[1], at[2] if len(at) > 2 else 0.0), h, pose, kind, extra=extra, seed=seed)


def car_people(car, driver=True, passenger=True, dpose="car_drive", ppose="car_sit", dextra=(), pextra=(), keep_drive=False):
    if dextra and not keep_drive:
        dpose = "car_sit"          # any gesture: start from hands-on-lap, never from the hands-on-wheel pose
    import ranim
    out = {}
    if driver:
        f = rk.person("romand", (0, 0, 0), 90, dpose, "man", extra=dextra, seed=1, hip_at=car["seats"]["driver"] + Vector((0, 0, 0.08)))
        ranim.seat_fit(f); out["romand"] = f
    if passenger:
        f = rk.person("chantal", (0, 0, 0), 90, ppose, "woman", extra=pextra, seed=2, hip_at=car["seats"]["passenger"] + Vector((0, 0, 0.08)))
        ranim.seat_fit(f); out["chantal"] = f
    return out


def W(local):
    """Car-local -> world (car at CAR_AT, rz 0: front +X, driver side +Y, passenger side -Y, boot at -X)."""
    return Vector((CAR_AT[0] + local[0], CAR_AT[1] + local[1], local[2] if len(local) > 2 else 0.0))


# ================================================================================================ FOREST (cold open)
def s01():   # Jean-Claude Romand stops his car
    A = V.forest(car_kw=dict(lights=True, dome=6.0))
    car_people(A["car"])
    V.lights(W((0, 0, 0)), 12, fill=1.4, pool=W((0.3, 0, 0.6)), pool_e=1.1, fig_target=W((0, 0.36, 1.1)))
    rk.orbit_cam(W((0.4, 0.6, 1.6)), -122, 21, 10.0, lens=30)


def s02():   # in a forest outside Paris
    A = V.forest(seed=4, car_kw=dict(lights=True, dome=4.0), density=190, under=90)
    car_people(A["car"])
    PR.pine("fg_a", (5.2, -6.6, 0), 9.0, seed=71); PR.bare_tree("fg_b", (9.5, -4.2, 0), 8.0, seed=72)
    V.lights(W((0, 0, 0)), 14, fill=1.2, pool=W((0, 0, 0.5)), pool_e=0.8, fig_target=W((0, 0, 1.1)), moon=1.4)
    rk.camera((8.6, -9.2, 0.9), W((-0.4, 0, 1.0)), lens=32)


Z_ = Vector((0, 0, 1)); X_ = Vector((1, 0, 0)); Y_ = Vector((0, 1, 0))


def cord_between(name, a, b, sag=0.08, thick=0.009, n=24):
    """The red nylon cord held taut-ish between two hands (a, b world points), a slight sag."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = thick; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(n)
    for i in range(n + 1):
        t = i / n; p = a.lerp(b, t) + Vector((0, 0, -sag * 4 * t * (1 - t)))
        sp.points[i].co = (*p, 1)
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(rk.M()["red"])
    return o


def hands(f):
    return rk.bone_world(f, "hand_l_026"), rk.bone_world(f, "hand_r_051")


def in_car(dome=40.0, **kw):
    """The forest set with both of them in the 405, dome light on, interior lit to read."""
    kw.setdefault("lights", True)
    A = V.forest(car_kw=dict(dome=dome, **kw))
    _LAST["car"] = A["car"]
    return A


def car_key(target_local=(0, 0, 1.0), side=-1, e=1.0):
    """Soft interior fill so the cabin reads: a small warm area light just outside the open side window."""
    t = W(target_local)
    rk.area("cabin_fill", t + Vector((0.2, side * 1.6, 0.35)), t, 0.8, 90 * e, (1.0, 0.8, 0.55))


TURN_D = [("neck_06", Z_, -24), ("spine_02_04", Z_, -8)]          # driver turns toward her
TURN_P = [("neck_06", Z_, 20), ("spine_02_04", Z_, 6)]            # passenger turns toward him


def ease_apart(f_move, f_other, steps, max_iter=40):
    """Back the moving figure's reach/lean off in small steps (the inverse of the given (bone, axis, deg) list) until
    it no longer intersects the other figure: contact is suggested, never passed through."""
    import ranim
    pa = ranim.fig_parts(f_move["pivot"])
    pb = f_other if isinstance(f_other, list) else ranim.fig_parts(f_other["pivot"])
    for it in range(max_iter):
        bpy.context.view_layer.update()
        n = ranim.overlaps(pa, pb)
        if n == 0:
            print("EASE apart ok after", it); return True
        R = f_move["pivot"].matrix_world.to_3x3().normalized()
        for (b, ax, d) in steps:
            rk._rot(f_move["arm"], b, R @ ax, -d)
    print("EASE apart unresolved"); return False


def s03():   # and tells the woman with him
    in_car(door_r=0.0)
    car_people(V_car(), dextra=TURN_D, pextra=TURN_P)
    V.lights(W((0, 0, 0.9)), 6, fill=0.6, fig_target=W((0, 0, 1.15)), key=1.5, rim=1.4, key_from=(1.4, -2.2, 1.0), rim_from=(-1.2, 1.6, 1.4))
    car_key(e=1.3)
    rk.camera(W((1.35, -2.2, 1.5)), W((-0.1, 0.1, 1.05)), lens=30)


def s04():   # that he has a present for her
    in_car()
    car_people(V_car(), dextra=TURN_D + [("lowerarm_r_050", X_, -20), ("lowerarm_r_050", Z_, -25)], pextra=TURN_P)
    V.lights(W((0.3, 0, 1.0)), 6, fill=0.7, fig_target=W((0, 0, 1.15)), key=1.4, rim=1.2, key_from=(2.4, -0.8, 1.4), rim_from=(-1.5, 1.0, 1.6))
    rk.area("hood_fill", W((2.6, 0, 1.6)), W((0, 0, 1.0)), 1.2, 140, (1.0, 0.8, 0.55))
    rk.camera(W((3.3, -1.15, 1.55)), W((0.0, 0.0, 1.0)), lens=30)


def s05():   # They are supposed to be going to dinner
    in_car(dome=25.0)
    car_people(V_car())
    V.lights(W((0.5, 0, 0.9)), 7, fill=0.6, fig_target=W((0, 0, 1.15)), key=1.1, rim=1.4, key_from=(-1.6, 0.0, 0.9), rim_from=(1.5, 0.8, 0.8))
    rk.point("rear_fill", W((-1.0, 0, 1.15)), 25, (1.0, 0.8, 0.55), soft=0.2)
    rk.camera(W((-1.35, -0.05, 1.28)), W((1.6, 0.0, 0.95)), lens=24)


def s06():   # at the country home of an important politician.
    in_car(dome=50.0)
    car_people(V_car(), pextra=[("neck_06", Z_, 10)])
    V.lights(W((0, 0, 0.8)), 8, fill=0.9, pool=W((0, 0, 0.5)), pool_e=0.6, fig_target=W((0, 0, 1.15)), key=1.2, rim=1.3,
             key_from=(0.3, -2.4, 2.0))
    car_key(e=1.3)
    rk.orbit_cam(W((0.0, 0, 1.0)), -78, 34, 4.6, lens=32)


def s07():   # Now he says he wants to give her a necklace.
    in_car()
    f = car_people(V_car(), dpose="car_drive", keep_drive=True,
                   dextra=TURN_D + [("upperarm_r_049", Z_, -28), ("upperarm_r_049", X_, 18), ("lowerarm_r_050", X_, 30), ("hand_r_051", Y_, 40)],
                   pextra=TURN_P + [("neck_06", X_, 10)])
    ease_apart(f["romand"], f["chantal"], [("upperarm_r_049", Z_, -2.0), ("lowerarm_r_050", X_, -2.0)])
    V.lights(W((0, 0, 1.0)), 6, fill=0.6, fig_target=W((0, 0, 1.15)), key=1.4, rim=1.3, key_from=(0.4, 2.6, 1.0), rim_from=(1.4, -1.6, 1.4))
    rk.area("hood_fill", W((2.6, 0.4, 1.6)), W((0, 0.2, 1.0)), 1.2, 140, (1.0, 0.8, 0.55))
    rk.camera(W((3.1, 1.35, 1.5)), W((0.0, 0.05, 1.0)), lens=32)


def lap_cord(f):
    """The red cord in his hands: a loose coil on his lap, a strand running up into his right hand."""
    arm = f["arm"]
    hip = arm.matrix_world @ arm.pose.bones["hip_02"].head
    fwd = (f["pivot"].matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
    c = hip + fwd * 0.3 + Vector((0, 0, 0.1))
    PR.cord_coil("cord", c, 0.075, turns=4, thick=0.008)
    h = rk.bone_world(f, "hand_r_051")
    cord_between("cord_strand", c + Vector((0, 0, 0.05)), h + Vector((0, 0, -0.02)), sag=0.05, thick=0.008)
    return c


def s08():   # But the object he has brought
    in_car()
    f = car_people(V_car(), dextra=[("neck_06", X_, 26)], pextra=TURN_P)
    c = lap_cord(f["romand"])
    V.lights(W((0, 0.2, 1.0)), 5, fill=0.5, fig_target=W((0, 0.3, 1.0)), key=1.3, rim=1.3, key_from=(0.5, 2.4, 1.2), rim_from=(1.2, -1.6, 1.2))
    car_key(target_local=(0, 0.3, 0.9), side=1, e=1.2)
    rk.accent(c, energy=50, size_deg=14, offset=(0.3, 1.0, 0.9))
    rk.camera(W((0.75, 1.95, 1.85)), c + Vector((-0.1, 0, 0.15)), lens=30)


def s09():   # is a nylon cord.
    in_car()
    f = car_people(V_car(), dextra=[("neck_06", X_, 26)], pextra=TURN_P)
    c = lap_cord(f["romand"])
    V.lights(W((0.2, 0.3, 0.9)), 4, fill=0.4, moon=0.4, fig_target=c, key=1.2, rim=1.5, key_from=(0.6, 1.4, 1.0))
    car_key(target_local=(0.1, 0.3, 0.85), side=1, e=1.0)
    rk.accent(c, energy=70, size_deg=12, offset=(0.4, 0.8, 0.8))
    rk.camera(c + Vector((0.45, 0.75, 0.75)), c, lens=40, fstop=4.0)


def s10():   # The woman turns, and the encounter becomes an attack.
    in_car(dome=45.0)
    f = car_people(V_car(), dextra=[("spine_02_04", Z_, -30), ("spine_01_03", Y_, -12), ("upperarm_l_024", X_, -45), ("upperarm_r_049", X_, -40),
                                    ("upperarm_l_024", Z_, -18), ("upperarm_r_049", Z_, -18), ("lowerarm_l_025", X_, -10), ("lowerarm_r_050", X_, -10),
                                    ("neck_06", Z_, -25)],
                   pextra=[("spine_02_04", Z_, -22), ("neck_06", Z_, -40), ("upperarm_l_024", X_, -55), ("upperarm_l_024", Z_, 30),
                           ("lowerarm_l_025", X_, -20), ("upperarm_r_049", X_, -20)])
    ease_apart(f["romand"], f["chantal"], [("spine_02_04", Z_, -2.0), ("spine_01_03", Y_, -1.0), ("upperarm_l_024", Z_, -1.5),
                                          ("upperarm_r_049", Z_, -1.5)])
    ease_apart(f["chantal"], f["romand"], [("upperarm_l_024", Z_, 3.0), ("upperarm_l_024", X_, -2.0)])
    import ranim
    ranim.seat_fit(f["romand"]); ranim.seat_fit(f["chantal"])          # resolve against the cabin (wheel, dash, doors)
    ease_apart(f["romand"], f["chantal"], [("spine_02_04", Z_, -2.0), ("upperarm_l_024", Z_, -1.5), ("upperarm_r_049", Z_, -1.5)])
    a, b = hands(f["romand"])
    cord_between("cord", a, b, sag=0.008)
    V.lights(W((0, 0, 1.0)), 6, fill=0.6, fig_target=W((0, 0, 1.15)), key=1.5, rim=1.5, key_from=(2.4, -0.6, 1.4), rim_from=(-1.6, 1.2, 1.6))
    rk.area("cab_top", W((0.0, 0.0, 1.9)), W((0.0, 0.0, 1.0)), 1.2, 60, (1.0, 0.8, 0.55))
    rk.area("hood_fill", W((2.6, -0.3, 1.6)), W((0, 0, 1.0)), 1.2, 160, (1.0, 0.8, 0.55))
    rk.camera(W((2.35, -1.25, 1.42)), W((0.0, 0.0, 1.0)), lens=34)


def s11():   # Romand sprays her with tear gas.
    A = V.forest(car_kw=dict(lights=True, door_r=1.0, dome=20.0), clear=[(1.0, -3.2, 2.0)])
    ch = P("chantal", W((0.9, -2.75)), W((-0.6, -1.95)), pose="recoil", kind="woman", seed=6)
    ro = P("romand", W((-0.6, -1.95)), W((0.9, -2.75)), pose="spray", seed=5)
    hand = rk.bone_world(ro, "hand_r_051")
    fwd = (rk.bone_world(ch, "head_07") - hand).normalized()
    can = PR.canister("canister", hand + fwd * 0.22 + Vector((0, 0, -0.12)), lying=False)
    PR.beam("mist", hand + fwd * 0.26 + Vector((0, 0, 0.1)), fwd, 1.1, 0.5, (1.0, 0.92, 0.8), 0.14)
    V.lights(W((0.2, -2.4, 1.0)), 6, fill=0.6, moon=0.7, fig_target=W((0.2, -2.4, 1.2)), key=1.2, rim=1.6,
             key_from=(0.5, -3.0, 2.0), rim_from=(1.5, 2.5, 1.5))
    rk.accent(can, energy=40, size_deg=12, offset=(-0.3, -0.8, 1.0))
    rk.camera(W((0.6, -6.6, 1.1)), W((0.15, -2.3, 1.2)), lens=38)


def s12():   # She pleads with him to stop. / Her name is Chantal. (P1-13 cut: this scene runs on)
    A = V.forest(car_kw=dict(lights=True, door_r=1.0, dome=10.0), clear=[(4.5, -2.5, 2.5)])
    ch = P("chantal", W((4.4, -2.2)), W((2.7, -1.3)), pose="plead", kind="woman", seed=6)
    ro = P("romand", W((2.7, -1.3)), W((4.4, -2.2)), pose="hold_out", seed=5,
           extra=[("lowerarm_l_025", X_, 25), ("lowerarm_r_050", X_, 25)])
    a, b = hands(ro)
    cord_between("cord", a, b, sag=0.16)
    V.lights(W((3.5, -1.8, 0.8)), 7, fill=0.8, pool=W((3.5, -1.8, 0)), pool_e=0.9, fig_target=W((3.5, -1.8, 1.1)),
             key_from=(-1.0, -3.5, 3.0), rim_from=(2.5, 2.0, 2.0))
    rk.accent(W((2.9, -1.4, 1.0)), energy=40, size_deg=12, offset=(-0.4, -1.0, 1.2))
    rk.camera(W((5.6, -6.8, 0.9)), W((3.55, -1.75, 1.15)), lens=36)


_LAST = {}


def V_car():
    return _LAST["car"]


def s16():   # She also believes he is a doctor.
    in_car(dome=40.0)
    car_people(V_car(), driver=False, pextra=[("neck_06", Z_, 30)])
    ro = P("romand", W((0.1, 2.35)), W((0.3, 4.6)), pose="stand", seed=1, extra=[("neck_06", Z_, 40)])
    h = rk.bone_world(ro, "hand_r_051")
    right = (ro["pivot"].matrix_world.to_3x3() @ Vector((-1, 0, 0))).normalized()
    fwd = (ro["pivot"].matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
    at = ro["pivot"].matrix_world.translation + right * 0.62 + fwd * 0.15
    bag = RA.sf("9cb08f68851e4edb9d0e0c5604f0eba6", (at.x, at.y, 0.0), 20, height=0.34, name="doctor_bag",
                keep=lambda o: "spike" in o.name)      # set down on the road at his side
    V.lights(W((0.1, 1.5, 0.9)), 6, fill=0.8, pool=W((0.1, 1.6, 0)), pool_e=0.9, fig_target=W((0.1, 1.75, 1.1)),
             key_from=(1.5, 3.0, 2.5), rim_from=(-1.5, -1.0, 2.0))
    rk.spot("bag_spot", h + Vector((0.6, 1.0, 1.2)), h + Vector((0, 0, -0.25)), 90, (1.0, 0.85, 0.6), size_deg=18, blend=0.6)
    rk.camera(W((2.8, 5.6, 1.5)), W((0.0, 1.8, 0.85)), lens=35)


def s17():   # Before this night is over
    A = V.forest(seed=9, car_kw=dict(lights=True, dome=6.0))
    car_people(A["car"])
    V.lights(W((0, 0, 0)), 12, fill=1.1, pool=W((1, 0, 0)), pool_e=0.8, fig_target=W((0, 0, 1.1)))
    rk.orbit_cam(W((1.5, 0, 0.6)), 20, 34, 11.0, lens=35)


def s24():   # (title slot, no VO): the road from high above, the car alone in its own light
    A = V.forest(seed=11, car_kw=dict(lights=True, dome=6.0), density=220)
    car_people(A["car"])
    V.lights(W((0, 0, 0)), 16, fill=1.3, pool=W((0, 0, 0)), pool_e=1.0)
    rk.orbit_cam(W((1.0, 0, 0)), -60, 62, 20.0, lens=35)


SHOTS = {f"P1-{k[1:]}": v for k, v in dict(globals()).items() if k.startswith("s") and k[1:].isdigit()}


def stats(path):
    import numpy as np
    im = bpy.data.images.load(path, check_existing=False)
    a = np.array(im.pixels[:], dtype=np.float32).reshape(-1, 4)[:, :3]; bpy.data.images.remove(im)
    y = (0.2126 * a[:, 0] + 0.7152 * a[:, 1] + 0.0722 * a[:, 2]) * 255
    return dict(mean=round(float(y.mean()), 1), p90=round(float(np.percentile(y, 90)), 1), p99=round(float(np.percentile(y, 99)), 1),
                lit=round(float((y > 28).mean()), 3))


CLEARABLE = ("pine", "btree", "fern", "shrub", "log", "stump", "_tree", "_pine", "_shrub")


def clear_view(r_tree=3.6, r_small=1.0, near=4.0):
    """Remove scattered trees / undergrowth that would block the camera: anything near the camera, or close to the
    line of sight between the camera and its target (the first 85 % of it). Framing trees are named fg* and stay."""
    bpy.context.view_layer.update()
    cam = bpy.context.scene.camera
    c = cam.matrix_world.translation.copy()
    d = (cam.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
    tgt = cam.get("target_dist", None)
    # distance to the ground / subject along view: approximate with where the ray meets z = 0.9 (or 30 m)
    t_end = (c.z - 0.9) / max(-d.z, 1e-3) if d.z < -0.02 else 30.0
    t_end = min(t_end, 40.0) * 0.85
    gone = 0; kill = set()
    for o in list(bpy.context.scene.objects):
        if o.name.startswith("fg") or not any(k in o.name for k in CLEARABLE) or o.parent is not None:
            continue
        p = o.matrix_world.translation
        v = p - c; t = max(0.0, min(t_end, v.dot(d)))
        q = c + d * t
        dist = Vector((p.x - q.x, p.y - q.y)).length
        big = o.instance_type == 'COLLECTION' or "log" in o.name
        r = r_tree if big else r_small
        near_fig = any(Vector((p.x - f.matrix_world.translation.x, p.y - f.matrix_world.translation.y)).length < (1.6 if big else 1.1)
                       for f in rk.STATE["figs"])
        if dist < r or Vector((p.x - c.x, p.y - c.y)).length < near or near_fig:
            kill.add(o); kill.update(o.children_recursive); gone += 1
    bpy.data.batch_remove(list(kill))
    print("CLEARVIEW removed", gone)


def run(sid):
    import ranim
    rk.setup(res=(480, 270) if E("PREVIEW") else (960, 540), spp=4 if E("PREVIEW") else SPP)
    V._TEX.clear(); RA.SRC.clear(); PR._TREES.clear() if hasattr(PR, "_TREES") else None
    import time; t0 = time.time()
    SHOTS[sid]()
    clear_view()
    print("TIME build", round(time.time() - t0, 1))
    rk.grade(expo=-2.6)
    path = os.path.join(OUT, sid + ".png")
    rk.render_to_luma(path, target=float(E("LUMA", "17")), lo=15.0, hi=20.0, max_ev=6.0)
    print("TIME render", round(time.time() - t0, 1))
    bad = ranim.clip_check(sid, 1, 1, os.path.join(OUT, "clip"))
    st = stats(path); st["clipping"] = len(bad)
    json.dump(st, open(os.path.join(OUT, sid + ".json"), "w"))
    print("STILL", sid, st)


if __name__ == "__main__":
    import shots_rest as SR
    SHOTS.update({f"P1-{k[1:]}": getattr(SR, k) for k in dir(SR) if k.startswith("s") and k[1:].isdigit()})
    sid = E("SHOT", "P1-01")
    for s in (sorted(SHOTS) if sid == "all" else sid.split(",")):
        run(s)
