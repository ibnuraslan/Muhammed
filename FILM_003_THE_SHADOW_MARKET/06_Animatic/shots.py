"""The 55 shots of shotlist_v2 as greybox layout. SHOT_FN[id](F) builds the scene for F frames (12 fps)."""
import math, random
import bpy
from mathutils import Vector
from common import *
import characters as C
import build_sets as S

SHOT_FN = {}


def shot(i):
    def deco(f):
        SHOT_FN["%03d" % i] = f
        return f
    return deco


# ----------------------------------------------------------------------------- helpers
def H(arm):
    return arm["H"]


def ch(name, loc, rot=0.0, p="stand"):
    arm = C.add_char(name, tuple(loc), rot, p)
    if isinstance(p, str):
        arm.location.z = loc[2] - C.DROP.get(p, 0) * H(arm)
    return arm


def hip_h(arm):
    return (C.CHARS[arm.name.split("_rig")[0].split(".")[0]][3]["hip"] + 0.5) * H(arm)


def sit_on(arm, seat, p="sit"):
    """place a seated pose with the hips on seat (x,y,z) - the char's facing is kept."""
    C.pose(arm, p)
    arm.location = (seat[0], seat[1], seat[2] + 0.06 - hip_h(arm))


def bpt(arm, bone="head", t=0.45):
    """world point along a posed bone (head bone t=0.45 ~ eyes)."""
    bpy.context.view_layer.update()
    pb = arm.pose.bones[bone]
    p = pb.head.lerp(pb.tail, t)
    return arm.matrix_world @ p


def set_interp(kind):
    bpy.context.preferences.edit.keyframe_new_interpolation_type = kind


def keyposes(arm, keys, interp="LINEAR", drops=True):
    """keys: [(frame, pose)]; drops -> key the z drop for kneel/sit poses too."""
    set_interp(interp)
    base_z = arm.location.z + C.DROP.get(keys[0][1], 0) * H(arm) if isinstance(keys[0][1], str) else arm.location.z
    for f, p in keys:
        C.pose(arm, p, key=f)
        if drops and isinstance(p, str):
            arm.location.z = base_z - C.DROP.get(p, 0) * H(arm)
            arm.keyframe_insert("location", index=2, frame=f)
    set_interp("LINEAR")


WALK_SPEED = {"elias": 0.95, "mara": 1.15, "officer": 1.25, "merchant": 1.0}   # m/s, unhurried


def walk(arm, a, b, F, run=False, step=None, f0=1, f1=None, speed=None, phase=0):
    """Real walk cycle: contact / passing / contact / passing, stride matched to the distance so feet don't
    slide, gentle body bob. The travel is clamped to a natural pace (a -> towards b)."""
    f1 = f1 or F
    nm = arm.name.split("_rig")[0].split(".")[0]
    Hh = H(arm)
    a, b = Vector(a), Vector(b)
    d = (b - a).length
    sp = speed or (2.6 if run else WALK_SPEED.get(nm, 1.1)) * (Hh / 1.65) ** 0.5
    secs = (f1 - f0) / FPS
    if d > sp * secs:
        b = a + (b - a).normalized() * sp * secs
        d = sp * secs
    step_len = Hh * (0.55 if run else 0.36)
    nsteps = max(1.0, d / step_len)
    fps_step = (f1 - f0) / nsteps          # frames per step
    seq = ("runA", "stand", "runB", "stand") if run else ("walkA", "passR", "walkB", "passL")
    set_interp("LINEAR")
    arm.location = a; arm.keyframe_insert("location", frame=f0)
    arm.location = b; arm.keyframe_insert("location", frame=f1)
    set_interp("BEZIER")
    k = phase
    f = float(f0)
    while f <= f1 + 0.01:
        fr = int(round(f))
        C.pose(arm, seq[k % 4], key=fr)
        bob = (-0.018 if k % 2 == 0 else 0.008) * Hh
        arm.delta_location = (0, 0, bob - (C.DROP.get(seq[k % 4], 0) * Hh if run else 0))
        arm.keyframe_insert("delta_location", index=2, frame=fr)
        k += 1
        f += fps_step / 2
    set_interp("LINEAR")
    return b


_CYCLE = {}


def walker(name, a, b, F, m=None, phase=0, rot=None, speed=None, scale=1.0, shadow=True):
    """crowd walker = flipbook of 4 baked walk-cycle meshes moving a->b (cheap, no sliding)."""
    a, b = Vector((*a[:2], 0)), Vector((*b[:2], 0))
    key = (name, m.name if m else None)
    if key not in _CYCLE:
        arm = C.add_char(name, (0, 0, 0), 0, "stand")
        mes = []
        for p in ("walkA", "passR", "walkB", "passL"):
            C.pose(arm, p)
            st = C.bake_static(arm, "cyc_%s_%s" % (name, p), m)
            mes.append(st.data); bpy.data.objects.remove(st)
        arm.location = (0, 0, -300)
        for o in [arm] + list(arm.children):
            o.hide_render = True
        _CYCLE[key] = (mes, arm["H"])
    mes, Hh = _CYCLE[key]
    Hh *= scale
    root = bpy.data.objects.new("walker", None); bpy.context.scene.collection.objects.link(root)
    dirv = (b - a)
    ang = math.atan2(dirv.y, dirv.x) if rot is None else math.radians(rot)
    root.rotation_euler = (0, 0, ang)
    sp = (speed or WALK_SPEED.get(name, 1.1)) * (Hh / 1.65) ** 0.5
    secs = F / FPS
    if dirv.length > sp * secs:
        b = a + dirv.normalized() * sp * secs
    set_interp("LINEAR")
    root.location = a; root.keyframe_insert("location", frame=1)
    root.location = b; root.keyframe_insert("location", frame=F)
    step_len = Hh * 0.36
    fpp = max(1, int(round((F * step_len / max((b - a).length, 0.01)) / 2)))   # frames per pose
    fpp = min(fpp, 6)
    obs = []
    for i, me in enumerate(mes):
        o = bpy.data.objects.new("walker_p", me); bpy.context.scene.collection.objects.link(o)
        o.parent = root; o.scale = (scale,) * 3; o.visible_shadow = shadow
        rngs = []
        for f in range(1, F + 1):
            if ((f - 1) // fpp + phase) % 4 == i:
                if rngs and rngs[-1][1] == f - 1:
                    rngs[-1] = (rngs[-1][0], f)
                else:
                    rngs.append((f, f))
        hide_keys(o, rngs or [(F + 5, F + 5)], F)
        obs.append(o)
    return root


def jitter(ob, F, amp=0.006, step=1, seed=2):
    rnd = random.Random(seed)
    set_interp("CONSTANT")
    for f in range(1, F + 1, step):
        ob.delta_location = (rnd.uniform(-amp, amp), rnd.uniform(-amp, amp), rnd.uniform(-amp, amp) * 0.5)
        ob.keyframe_insert("delta_location", frame=f)
    set_interp("LINEAR")


_BAKED = {}


def extra(name, loc, rot=0.0, p="stand", m=None, move=None, F=None, shadow=True, scale=1.0):
    """crowd extra = static baked mesh (shared per char/pose/material), optional linear move."""
    key = (name, p, m.name if m else None)
    if key not in _BAKED:
        arm = C.add_char(name, (0, 0, 0), 0, p)
        st = C.bake_static(arm, "proto_%s_%s" % (name, p), m)
        st.hide_render = st.hide_viewport = True
        arm.hide_render = True
        for o in arm.children:
            o.hide_render = True
        arm.location = (0, 0, -200)
        _BAKED[key] = (st.data, C.DROP.get(p, 0) * H(arm))
    me, drop = _BAKED[key]
    ob = bpy.data.objects.new("extra", me); bpy.context.scene.collection.objects.link(ob)
    ob.location = (loc[0], loc[1], loc[2] - drop if len(loc) > 2 else -drop)
    ob.rotation_euler = (0, 0, math.radians(rot))
    ob.scale = (scale,) * 3
    ob.visible_shadow = shadow
    if move is not None and F:
        set_interp("LINEAR")
        ob.keyframe_insert("location", frame=1)
        ob.location = (ob.location[0] + move[0], ob.location[1] + move[1], ob.location[2])
        ob.keyframe_insert("location", frame=F)
    return ob


def grey(name="worker", c=(0.16, 0.17, 0.2)):
    return mat(name, c, rough=0.9)


def toy(arm, side="R"):
    """the scrap bird toy, parented to the hand bone tail."""
    can = cyl((0, 0, 0), 0.03, 0.06, mat("tin", (0.5, 0.5, 0.52), metal=0.7, rough=0.4, emit=0.2), verts=10, name="toy")
    for s in (1, -1):
        w = box((0, s * 0.045, 0.01), (0.04, 0.05, 0.004), mat("wire", (0.6, 0.45, 0.2), metal=0.6, emit=0.3))
        w.parent = can
    bone = "farm." + side
    can.parent = arm; can.parent_type = "BONE"; can.parent_bone = bone
    can.location = (0, 0.02, 0.02)  # in bone space (tail)
    return can


def hide_after(ob, f, F):
    hide_keys(ob, [(1, f - 1)], F)


def show_after(ob, f, F):
    hide_keys(ob, [(f, F)], F)


def wall_shadows(arm, poses_frames, F, wall_point, normal, light_dir=None, stretch=(1, 1), edge=None, offset=(0, 0, 0)):
    """flat 2D shadows of arm for several poses, each visible on its frame range. poses_frames: [(pose,(a,b))]."""
    obs = []
    for p, rng in poses_frames:
        if p is not None:
            C.pose(arm, p)
        sh = flat_shadow(C.mesh_of(arm), wall_point, normal, light_dir, stretch, edge=edge, offset=offset)
        hide_keys(sh, [rng], F)
        if "edge" in sh:
            hide_keys(bpy.data.objects[sh["edge"]], [rng], F)
        obs.append(sh)
    return obs


def lantern_shadow(center, poses_frames, F, h=0.42, r=0.225, rot=-90, normal=(0, -1, 0), char="mara", lift=0.0):
    """black figure trapped in a lantern: a scaled char flattened onto the lantern's camera-side face."""
    arm = C.add_char(char, (0, 0, 0), rot, "stand", scale=h / C.CHARS[char][1])
    arm.location = (center[0], center[1], center[2] - h / 2 + lift)
    n = Vector(normal)
    wp = Vector(center) + n * (r + 0.004)
    obs = wall_shadows(arm, poses_frames, F, wp, n)
    for o in arm.children:
        o.hide_render = True
    return obs


def char_light(target, frm, color=(1, 0.85, 0.7), e=40, size=1.0):
    return light("AREA", frm, color, e, target=target, size=size, shadow=False)


def fg_bar(p, size, m=None):
    return box(p, size, m or mat("fg_dark", (0.01, 0.01, 0.012)), name="fg")


# ============================================================================= SCENE 1
@shot(10)
def s010(F):
    P = S.upper()
    hc = Vector(P["hero"])
    lantern_shadow(hc, [("pound", (1, 4)), ("pound_b", (5, 8)), ("pound", (9, 14)), ("pound_b", (15, 22)),
                        ("slump", (23, F))], F)
    rain((hc.x, hc.y - 2, 0), (6, 3), n=150, h=4)
    for i in range(14):  # rain beads on the glass
        a = random.uniform(-0.9, 0.9); z = random.uniform(-0.25, 0.25)
        sphere((hc.x + 0.226 * math.sin(a), hc.y - 0.226 * math.cos(a), hc.z + z), 0.008,
               mat("bead", (0.9, 0.8, 0.6), emit=1.5, alpha=0.6))
    camera((hc.x + 0.15, hc.y - 2.0, hc.z + 0.05), (hc.x, hc.y, hc.z), 100,
           end_loc=(hc.x + 1.0, hc.y - 10.0, hc.z - 0.5), end_target=(hc.x + 0.75, hc.y, hc.z - 0.35), frames=F)


@shot(20)
def s020(F):
    S.matte_city()
    car = box((-60, 21.8, 0.4), (1.0, 0.5, 0.6), emit_mat("carriage", (1, 0.8, 0.4), 6))
    key_loc(car, [(1, (-30, 21.8, 0.4)), (F, (-10, 21.8, 0.4))])
    g = mat("gargoyle", (0.005, 0.005, 0.006))
    for o in (box((-41.5, -59.5, 40.2), (1.6, 1.2, 0.8), g), sphere((-41.0, -59.2, 41.0), 0.45, g),
              box((-42.2, -59.8, 39.4), (1.4, 1.0, 1.6), g)):
        pass
    rain((-35, -55, 34), (14, 10), n=250, h=8)
    camera((-40.5, -62, 42.5), (0, 15, 0), 24, end_loc=(-40.5, -62, 41.2), end_target=(0, 15, -6), frames=F)


@shot(30)
def s030(F):
    S.lower(("gate",))
    gm = grey()
    rnd = random.Random(3)
    for i in range(16):
        x = rnd.uniform(-4, 6); y = rnd.uniform(-2.5, 2.5)
        if abs(x - 1.5) < 0.8 and abs(y - 0.5) < 0.8:
            continue
        extra(rnd.choice(["officer", "mara"]), (x, y), rnd.uniform(-20, 20), rnd.choice(["walkA", "walkB"]), gm,
              move=(3.0, 0), F=F)
    m = ch("mara", (1.5, 0.5, 0), 160, "stand")
    keyposes(m, [(1, "stand"), (F, {"head": (0.3, -0.3, 1)})])
    char_light(bpt(m), (-1, 2, 3), (0.6, 0.7, 1.0), 60)
    rain((-2, 0, 0), (12, 10), n=400, h=6)
    camera((-7.0, -0.4, 3.0), (2.5, 0.2, 0.6), 28, frames=F)


@shot(40)
def s040(F):
    P = S.lower(("shelter",))
    e = ch("elias", (6.0, -3.35, 0), 90, "crouch")
    t = toy(e); t.scale = (1.3, 1.3, 1.3)
    hp = bpt(e, "farm.R", 1.0)
    char_light(hp, (hp.x - 0.6, hp.y + 0.8, hp.z + 0.9), (1, 0.65, 0.3), 25, 0.5)
    keyposes(e, [(1, "crouch"), (F, {**C.POSES["crouch"], "farm.R": (0.8, 0.3, 0.1), "farm.L": (0.8, -0.3, 0.1)})])
    camera((hp.x - 0.05, hp.y + 0.12, hp.z + 0.55), (hp.x, hp.y + 0.06, hp.z), 50, frames=F)


@shot(50)
def s050(F):
    S.lower(("shelter",))
    e = ch("elias", (6.0, -3.25, 0), 140, "crouch_up")
    keyposes(e, [(1, "crouch_up"), (int(F * 0.45), "crouch_up"), (int(F * 0.6), {"head": (-0.3, 0, 1)}),
                 (F, {"uarm.L": (1, 0.3, 0.45), "farm.L": (0.8, 0.05, 0.6), "uarm.R": (1, -0.3, 0.45),
                      "farm.R": (0.8, -0.05, 0.6), "head": (-0.25, 0, 1), "spine": (0.15, 0, 1)})])
    m = ch("mara", (2.6, 0.8, 0), -40, "stand")
    hd = bpt(e)
    char_light(hd, (hd.x - 1.0, hd.y - 0.8, hd.z + 0.6), (1, 0.7, 0.4), 30)
    rain((5, -2, 0), (8, 6), n=200, h=4)
    fg_bar((5.35, -2.0, 0.9), (0.06, 0.06, 1.8))
    tg = Vector((hd.x, hd.y, hd.z - 0.14))
    camera((hd.x - 1.25, hd.y + 1.0, hd.z + 0.4), tg, 85, end_loc=(hd.x - 1.05, hd.y + 0.85, hd.z + 0.33), frames=F)


# ============================================================================= SCENE 2
def dog(loc, rot=0):
    dm = mat("dog", (0.12, 0.09, 0.06))
    b = box(loc, (0.6, 0.22, 0.25), dm, name="dog")
    hd = box((0.38, 0, 0.12), (0.25, 0.18, 0.18), dm); hd.parent = b
    for dx in (-0.22, 0.22):
        for dy in (-0.08, 0.08):
            l = box((dx, dy, -0.22), (0.06, 0.06, 0.3), dm); l.parent = b
    b.rotation_euler = (0, 0, math.radians(rot))
    b.location.z = 0.37
    return b


@shot(60)
def s060(F):
    S.lower(("market",))
    m = ch("mara", (-2.5, 0.3, 0), 0)
    e = ch("elias", (-2.5, -0.35, 0), 0)
    walk(m, (-2.5, 0.3, 0), (2.0, 0.3, 0), F, step=4)
    walk(e, (-2.5, -0.35, 0), (2.0, -0.35, 0), F, step=3)
    gm = grey("crowd", (0.14, 0.15, 0.18))
    rnd = random.Random(6)
    for i in range(14):
        x = rnd.uniform(-6, 8); y = rnd.choice([-1.8, -1.2, 1.4, 2.0]) + rnd.uniform(-0.3, 0.3)
        extra(rnd.choice(["officer", "mara"]), (x, y), rnd.choice([0, 180, 90, -90]), rnd.choice(["walkA", "stand", "walkB"]),
              gm)
    d = dog((3, -1.2, 0), 180)
    key_loc(d, [(1, (4, -1.2, 0.37)), (F, (0.5, -1.0, 0.37))])
    blk = mat("fg_dark", (0.01, 0.01, 0.012))   # hanging carcass silhouette
    cyl((-4.75, -2.35, 2.6), 0.01, 1.0, blk, verts=4)
    sphere((-4.75, -2.35, 1.9), 0.2, blk, scale=(0.8, 0.6, 1.8))
    camera((-5.5, -3.4, 1.6), (-2.0, 0, 1.1), 24, end_target=(2.5, 0, 1.1), frames=F)


@shot(70)
def s070(F):
    S.lower(("bakery",))
    e = ch("elias", (0.3, 3.2, 0), 90, "look_up")
    keyposes(e, [(1, {"head": (0.05, 0.25, 0.97)}), (int(F * 0.55), {"head": (0.1, 0.3, 0.95)}),
                 (F, {"head": (0.25, -0.1, 0.9), "uarm.L": (0.6, 0.3, -0.8), "farm.L": (0.6, -0.8, 0.1)})])
    hd = bpt(e)
    fg_bar((-0.55, 3.85, 1.2), (0.1, 0.1, 2.4), mat("frame_wood", (0.03, 0.02, 0.01)))
    plane((-0.4, 3.75, 1.2), (0.5, 2.4), mat("condens", (0.8, 0.7, 0.6), emit=0.3, alpha=0.06), rot=(90, 0, 60))
    camera((hd.x - 0.9, hd.y + 1.05, hd.z + 0.45), hd, 85, frames=F)


@shot(80)
def s080(F):
    S.lower(("bakery",))
    m = ch("mara", (0.15, 3.45, 0), 90, "reach_low")
    gold = mat("coin", (0.9, 0.65, 0.2), metal=0.9, rough=0.3, emit=0.4)
    slot = mat("slot", (0.03, 0.02, 0.01))
    for i in range(4):
        x = -0.45 + i * 0.16
        cyl((x, 4.15, 0.665), 0.05, 0.005, slot, verts=16)
        if i < 3:
            c = cyl((x, 4.15, 0.672), 0.045, 0.012, gold, verts=16)
            show_after(c, 1 + i * int(F / 3.5), F)
    hd = Vector((-0.2, 4.15, 0.67))
    char_light(hd, (0.2, 3.4, 1.8), (1, 0.7, 0.35), 40, 0.8)
    camera((hd.x + 0.05, hd.y - 0.45, hd.z + 0.85), hd, 50, frames=F)


@shot(90)
def s090(F):
    world((0.02, 0.012, 0.008), 1, fog=0.05, fog_color=(1.0, 0.75, 0.5))
    plane((0, 0, 0), (12, 12), mat("bfloor", (0.2, 0.12, 0.06)))
    box((0, 2.5, 2), (8, 0.2, 4), mat("bwall", (0.5, 0.32, 0.16)))
    wood = mat("rack", (0.15, 0.08, 0.04))
    bread = mat("bread", (0.75, 0.45, 0.18), emit=0.2)
    for z in (0.8, 1.4, 2.0):
        box((0, 2.2, z), (4, 0.4, 0.05), wood)
        for x in [i * 0.4 - 1.6 for i in range(9)]:
            sphere((x, 2.2, z + 0.1), 0.12, bread, scale=(1.5, 1, 0.7))
    box((0, 0.6, 0.5), (3, 0.7, 1.0), wood, name="counter")
    oven = box((-2.8, 2.0, 1), (1.2, 1, 2), mat("oven", (0.1, 0.07, 0.05)))
    box((-2.8, 1.48, 0.8), (0.6, 0.02, 0.4), emit_mat("ovenglow", (1, 0.4, 0.1), 6))
    baker = ch("officer", (0, 1.4, 0), -90, "give")
    for o in baker.children:  # apron colours: baker, not the Officer
        o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(mat("baker", (0.36, 0.27, 0.19)))
    keyposes(baker, [(1, {**C.POSES["give"], "head": (-0.25, -0.1, 1)}), (int(F * 0.3), {**C.POSES["give"], "head": (0.25, -0.1, 1)}),
                     (int(F * 0.55), {"head": (-0.2, -0.1, 1)}), (int(F * 0.8), {"head": (0.2, -0.1, 1)}), (F, {"head": (0, -0.1, 1)})])
    loaf = sphere((0, 0.5, 1.12), 0.13, bread, scale=(1.6, 1, 0.7))
    key_loc(loaf, [(1, (0, 0.3, 1.12)), (F, (0, 0.85, 1.12))])
    light("AREA", (-2, -1, 3), (1, 0.6, 0.3), 60, target=(0, 1.4, 1.5), size=2)
    light("AREA", (2.5, 2, 2.5), (1, 0.75, 0.45), 40, target=(0, 1.4, 1.5), size=1)
    for x in (-0.8, 0.2, 0.9):   # bread rack foreground
        sphere((x, -1.6, 0.52), 0.12, bread, scale=(1.5, 1, 0.7))
    box((0, -1.6, 0.44), (2.4, 0.4, 0.04), wood)
    camera((0.3, -3.2, 0.75), (0, 1.4, 1.45), 35, frames=F)


@shot(100)
def s100(F):
    S.lower(("bakery",))
    m = ch("mara", (0.5, 3.3, 0), -100, "stand")
    e = ch("elias", (0.35, 2.55, 0), 85, "stand")
    keyposes(m, [(1, {"head": (0.1, 0, 1)}), (F, {"head": (-0.05, 0.05, 1), "uarm.R": (0.3, -0.1, -1), "farm.R": (0.6, 0.2, -0.8)})])
    hd = bpt(m)
    char_light(hd, (hd.x + 0.5, hd.y - 2, hd.z + 0.3), (0.5, 0.65, 1.0), 40)
    camera((hd.x - 0.25, hd.y - 1.45, hd.z - 0.4), hd, 85, frames=F)


@shot(110)
def s110(F):
    S.lower(())
    gold = mat("gilt", (0.85, 0.6, 0.15), metal=0.9, rough=0.25)
    car = box((0, 2.0, 1.3), (3.0, 1.6, 1.6), gold, name="carriage")
    for dx in (-1.1, 1.1):
        for dy in (-0.85, 0.85):
            w = cyl((dx, dy, -0.8), 0.45, 0.08, mat("wheelg", (0.2, 0.12, 0.05)), rot=(90, 0, 0), verts=14); w.parent = car
    for dx in (-1.55, 1.55):
        l = sphere((dx, -0.85, 0.5), 0.1, emit_mat("clamp", (1, 0.8, 0.4), 10)); l.parent = car
    key_loc(car, [(1, (-7, 2.0, 1.3)), (F, (6, 2.0, 1.3))])
    light("POINT", (0, 0, 1.5), (1, 0.75, 0.4), 150, size=0.3).parent = car
    bread = sphere((0, -0.4, 0.08), 0.1, mat("bread", (0.75, 0.45, 0.18), emit=0.2), scale=(1.6, 1, 0.7))
    show_after(bread, int(F * 0.35), F)
    d = dog((2, -2, 0), 160)
    key_loc(d, [(1, (2.5, -2.6, 0.37)), (int(F * 0.5), (2.5, -2.6, 0.37)), (F, (0.3, -0.5, 0.37))])
    e = ch("elias", (-1.2, -2.4, 0), 60, "stand")
    keyposes(e, [(1, {"head": (0.2, 0.5, 0.9)}), (F, {"head": (0.6, 0.0, 0.8)})])
    ch("mara", (-1.9, -2.6, 0), 40, "stand")
    plane((0, -3.9, 0.01), (2.5, 0.8), mat("puddle", (0.02, 0.025, 0.035), rough=0.02, metal=0.6))
    char_light(bpt(e), (-3, -4, 2), (0.6, 0.7, 1.0), 40)
    camera((0.2, -4.7, 0.3), (0.0, 0.5, 1.0), 24, frames=F)


@shot(120)
def s120(F):
    S.lower(("sign",))
    gm = grey("hollow", (0.18, 0.2, 0.24))
    for i in range(6):
        extra(["officer", "mara"][i % 2], (7 + i * 0.75, 2.8 - i * 0.05), 90, "slump", gm, shadow=False)
    rain((8, 0, 0), (8, 8), n=200, h=4)
    camera((5.6, -2.6, 1.55), (10, 3.2, 1.9), 35, end_loc=(6.8, -1.3, 1.55), frames=F)


# ============================================================================= SCENE 3
@shot(130)
def s130(F):
    S.market()
    box((-15.75, -3, 1.6), (0.05, 2.0, 3.2), emit_mat("door_light", (0.5, 0.6, 0.9), 2.5))
    light("SPOT", (-15.5, -3, 3), (0.6, 0.7, 1), 300, target=(-13, -3, 0), spot=60)
    ch("mara", (-14.2, -2.8, 0), 0); ch("elias", (-14.2, -3.4, 0), 0)
    camera((9, -10.5, 6.5), (-12, -2.5, 1.2), 24, end_loc=(11, -11.2, 7.3), frames=F)


@shot(140)
def s140(F):
    S.market()
    w = ch("mara", (-1.5, -4.0, 0), 0, "stagger")
    for o in w.children:
        o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(grey("hollow", (0.25, 0.25, 0.3)))
        o.visible_shadow = False
    set_interp("LINEAR")
    w.keyframe_insert("location", frame=1); w.location.x = 1.2; w.keyframe_insert("location", frame=F)
    light("SPOT", (0, -4, 5), (0.9, 0.85, 1.0), 800, target=(0, -4, 0), spot=40)
    fg_bar((0, -6.3, 1.0), (8, 0.06, 0.06)); fg_bar((-1, -6.3, 0.5), (0.06, 0.06, 1.0)); fg_bar((1.5, -6.3, 0.5), (0.06, 0.06, 1.0))
    camera((-1.0, -7.8, 1.35), (-1.0, -4, 1.0), 35, end_target=(1.2, -4, 1.0), frames=F)


@shot(150)
def s150(F):
    S.market()
    mc = ch("merchant", (1.05, 0, 0), 180, "stand")
    keyposes(mc, [(1, "stand"), (F, "lean_down")])
    e = ch("elias", (-0.35, 0.05, 0), 0, "give")
    eye = bpt(e, "head", 0.4)
    for o in e.children:
        pass
    light("POINT", (0.7, 0, 0.3), (0.3, 0.9, 0.8), 30, size=0.2)
    light("POINT", (0.6, 0.3, 0.5), (1, 0.6, 0.3), 15, size=0.2)
    camera((eye.x + 0.12, eye.y, eye.z), (1.0, 0, 1.85), 18, frames=F)
    # hide Elias's head from the POV camera (keep hands)
    hidebox = None


@shot(160)
def s160(F):
    S.market()
    m = ch("mara", (0, 0, 0), 0)
    mc = ch("merchant", (1.3, 0.35, 0), 190)
    keyposes(m, [(1, {"head": (0, 0, 1)}), (int(F * 0.5), {"head": (0.45, 0, 1)}), (F, {"head": (0.05, 0, 1)})])
    hd = bpt(m)
    char_light(hd, (1.0, -1.0, 2.0), (0.5, 0.9, 0.9), 50)
    sh = bpt(mc, "spine", 1.0)
    camera((sh.x + 0.95, sh.y + 0.85, sh.z - 0.12), hd, 50, frames=F)


@shot(170)
def s170(F):
    S.market()
    mc = ch("merchant", (1.3, 0.35, 0), 190)
    keyposes(mc, [(1, {"head": (0, 0.05, 1)}), (F, {"head": (0.12, -0.1, 1)})])
    hd = bpt(mc)
    light("POINT", (hd.x - 0.4, hd.y, hd.z - 0.8), (0.3, 0.9, 0.8), 25, size=0.2)
    cyl((hd.x - 1.1, hd.y - 0.75, hd.z + 0.3), 0.012, 1.2, mat("chain", (0.15, 0.12, 0.05), metal=0.8))
    camera((hd.x - 1.6, hd.y - 0.75, hd.z - 0.35), hd, 85, frames=F)


@shot(180)
def s180(F):
    S.market()
    m = ch("mara", (0, 0, 0), 0)
    keyposes(m, [(1, {"head": (0, 0, 1)}), (int(F * 0.5), {"head": (0, 0, 1)}), (F, {"head": (0.22, 0, 1)})])
    eye = bpt(m, "head", 0.32)
    eye = Vector((eye.x + 0.08, eye.y, eye.z))
    char_light(eye, (1.2, -0.8, 1.8), (0.6, 0.95, 0.95), 25, 0.5)
    camera((eye.x + 0.85, eye.y + 0.05, eye.z + 0.02), eye, 100, frames=F)


@shot(190)
def s190(F):
    S.market()
    m = ch("mara", (0, 0, 0), 0)
    sit_on(m, (0.0, 0, 0.49), "sit")
    set_interp("LINEAR")
    C.pose(m, {**C.SIT_LEGS, "uarm.R": (0.3, -0.35, -1), "farm.R": (1, -0.1, -0.15)}, key=1)
    C.pose(m, {**C.SIT_LEGS, "uarm.R": (0.2, -0.4, -1), "farm.R": (1, -0.15, -0.3)}, key=F)
    shawl = box((0.4, -0.55, 0.9), (0.3, 0.2, 0.03), mat("shawl", (0.12, 0.12, 0.13)), rot=(20, 10, 0))
    key_loc(shawl, [(1, (0.25, -0.25, 1.1)), (F, (0.55, -0.75, 0.6))])
    hp = Vector((0.12, -0.3, 0.7))
    char_light(hp, (0.8, -0.6, 1.8), (0.7, 0.95, 1.0), 20, 0.5)
    camera((hp.x + 0.25, hp.y - 0.35, hp.z + 0.75), hp, 50, frames=F)


@shot(200)
def s200(F):
    S.market()
    m = ch("mara", (0, 0, 0), 0)
    sit_on(m, (0, 0, 0.49), "sit")
    mo = C.mesh_of(m)
    wp = Vector((0, 5.98, 0)); n = Vector((0, -1, 0))
    a = int(F * 0.3); b = int(F * 0.6); c = int(F * 0.8)
    wall_shadows(m, [(None, (1, a))], F, wp, n, stretch=(2.4, 2.8), edge=(1, 0.45, 0.1))
    wall_shadows(m, [(None, (a + 1, b))], F, wp, n, stretch=(1.9, 3.8), edge=(1, 0.45, 0.1), offset=(0.4, 0, 0.1))
    wall_shadows(m, [("arms_up", (b + 1, c))], F, wp, n, stretch=(1.2, 4.0), edge=(1, 0.45, 0.1), offset=(1.4, 0, 0.6))
    wall_shadows(m, [("arms_up", (c + 1, F))], F, wp, n, stretch=(0.4, 1.4), offset=(2.6, 0, 2.0))
    C.pose(m, "sit")
    jar = cyl((2.9, 5.6, 2.9), 0.35, 0.8, mat("bigjar", (0.3, 0.7, 0.7), emit=0.8, alpha=0.45), verts=16)
    g = mat("gear_fg", (0.02, 0.02, 0.02))
    cyl((4.2, -5.2, 0.35), 0.6, 0.15, g, rot=(90, 0, 0), verts=12)
    cyl((-0.4, -5.4, 0.1), 0.4, 0.15, g, rot=(90, 0, 0), verts=10)
    light("SPOT", (0.3, -4, 1.0), (0.8, 0.9, 1.0), 1500, target=(0.5, 6, 2.5), spot=70)
    camera((2.7, -3.2, 0.45), (0.6, 6, 2.9), 24, end_loc=(2.5, -2.3, 0.5), frames=F)


@shot(210)
def s210(F):
    S.market()
    m = ch("mara", (3.6, -2.6, 0), 0, "give")
    mc = ch("merchant", (5.35, -2.65, 0), 180, "reach")
    coin = mat("coin", (0.9, 0.65, 0.2), metal=0.9, rough=0.3, emit=0.5)
    palm = bpt(m, "farm.R", 1.0)
    for i in range(4):
        c = cyl((palm.x + 0.08 + i * 0.01, palm.y + 0.06 - i * 0.03, palm.z + 0.03), 0.02, 0.006, coin, verts=12)
        f0 = 1 + i * int(F / 5)
        key_loc(c, [(1, (palm.x + 0.25, palm.y, palm.z + 0.5)), (f0, (palm.x + 0.25, palm.y, palm.z + 0.4)),
                    (f0 + 3, tuple(c.location) if False else (palm.x + 0.08 + i * 0.01, palm.y + 0.06 - i * 0.03, palm.z + 0.03))])
    char_light(palm, (palm.x, palm.y - 0.6, palm.z + 1.2), (1, 0.8, 0.5), 25, 0.5)
    camera((palm.x + 0.25, palm.y - 0.35, palm.z + 0.9), palm, 50, frames=F)


@shot(220)
def s220(F):
    S.market()
    mc = ch("merchant", (5.2, -3.0, 0), 180, "stand")
    set_interp("LINEAR")
    key_rot(mc, [(1, (0, 0, 180)), (int(F * 0.5), (0, 0, 180)), (F, (0, 0, 60))])
    hd = bpt(mc)
    light("POINT", (hd.x - 0.6, hd.y, hd.z - 1), (0.3, 0.9, 0.8), 30, size=0.2)
    camera((2.6, -3.8, 0.9), (5.2, -3.0, 1.45), 35, frames=F)


@shot(230)
def s230(F):
    S.market()
    w = extra("officer", (6.4, 2.6, 0), 10, "give", grey("worker2", (0.2, 0.19, 0.18)))
    text("UPPER CITY", (7.0, 2.64, 0.4), 0.12, mat("stamp", (0.05, 0.02, 0.01)), rot=(90, 0, 0))
    jar = cyl((7.05, 3.0, 1.3), 0.12, 0.3, mat("jarglass", (0.3, 0.7, 0.7), emit=0.8, alpha=0.5), verts=12)
    sphere((7.05, 3.0, 1.3), 0.06, black(), scale=(0.6, 0.6, 1.3)).parent = jar
    key_loc(jar, [(1, (7.0, 2.95, 1.25)), (F, (7.0, 3.0, 0.82))])
    for k in range(4):
        fg_bar((5.75 + k * 0.1, 1.55, 1.4), (0.05, 0.02, 1.6), mat("slat", (0.04, 0.025, 0.01)))
    char_light((7, 3, 1), (6, 1, 3), (1, 0.8, 0.5), 60)
    camera((6.1, 1.0, 2.5), (7.0, 2.8, 0.75), 35, frames=F)


@shot(240)
def s240(F):
    S.market()
    for o in list(bpy.context.scene.objects):
        if o.type == "LIGHT":
            o.data.use_shadow = False
            o.data.energy *= 0.25
    light("SUN", (0, 0, 10), (1, 0.95, 0.85), 6.0, rot=(62, 0, -60))
    m = ch("mara", (-2.5, -5.2, 0), 0)
    e = ch("elias", (-2.5, -5.9, 0), 0)
    for o in m.children:
        o.visible_shadow = False
    walk(m, (-2.0, -5.2, 0), (0.8, -5.2, 0), F, step=4, f1=F - 8)
    walk(e, (-2.0, -5.9, 0), (0.8, -5.9, 0), F, step=3, f1=F - 8)
    keyposes(e, [(F - 6, "look_down")])
    camera((-0.4, -6.0, 5.3), (-0.4, -5.99, 0), 28, frames=F)


# ============================================================================= SCENE 4
def seat_pair():
    e = ch("elias", (0, 0, 0), 0); m = ch("mara", (0, 0, 0), 180)
    sit_on(e, (-0.95, 0.3, 0.45), "sit_eat")
    sit_on(m, (0.95, 0.3, 0.45), "sit")
    return e, m


@shot(250)
def s250(F):
    P = S.apartment()
    e, m = seat_pair()
    for o in m.children:
        o.visible_shadow = False
    for o in e.children:
        o.visible_shadow = False
    wp = Vector((0, 1.99, 0)); n = Vector((0, -1, 0))
    ld = Vector((-0.3, 1, 0.0)).normalized()
    rngs0 = [(f, min(f + 3, F)) for f in range(1, F + 1, 8)]
    rngs1 = [(f + 4, min(f + 7, F)) for f in range(1, F + 1, 8) if f + 4 <= F]
    for p, rngs in (("sit_eat", rngs0), ("sit", rngs1)):
        C.pose(e, p)
        sh = flat_shadow(C.mesh_of(e), wp, n, ld, stretch=(1.0, 1.1), edge=(1, 0.45, 0.1), offset=(0.75, 0, 0.25))
        hide_keys(sh, rngs, F)
        hide_keys(bpy.data.objects[sh["edge"]], rngs, F)
    light("SPOT", (0.6, -0.6, 1.1), (1, 0.6, 0.28), 120, target=(-1.2, 2, 1.2), spot=60, shadow=False)
    camera((0.6, -0.6, 1.05), (-0.75, 2.0, 1.15), 35, end_loc=(0.45, -0.2, 1.08), frames=F)


@shot(260)
def s260(F):
    S.apartment()
    e, m = seat_pair()
    C.pose(m, "sit_slice")
    keyposes(e, [(1, "sit_eat"), (int(F / 2), "sit"), (F, "sit_eat")], interp="CONSTANT", drops=False)
    knife = box(tuple(bpt(m, "farm.R", 1.0)), (0.2, 0.02, 0.01), mat("knife", (0.7, 0.7, 0.75), metal=0.9))
    fr = mat("doorframe", (0.02, 0.012, 0.008))
    fg_bar((2.1, -1.2, 1.4), (0.08, 0.08, 2.8), fr)
    camera((2.3, -1.85, 2.2), (0, 0.4, 0.7), 24, frames=F)


@shot(270)
def s270(F):
    S.apartment()
    m = ch("mara", (0, 0, 0), 0)
    sit_on(m, (-1.85, -1.2, 0.6), "sit_shiver")
    hd = bpt(m)
    bl = mat("blanket2", (0.35, 0.22, 0.14))
    sphere((hd.x - 0.05, hd.y, hd.z - 0.42), 0.32, bl, scale=(0.9, 1.15, 1.1))
    sphere((hd.x + 0.05, hd.y, hd.z - 0.58), 0.34, mat("blanket3", (0.25, 0.15, 0.1)), scale=(0.9, 1.2, 0.9))
    jitter(m, F, 0.004)
    keyposes(m, [(1, "sit_shiver"), (int(F * 0.6), {**C.POSES["sit_shiver"], "head": (0.25, 0, 1)}),
                 (F, {**C.POSES["sit_shiver"], "head": (0.4, 0.3, 0.9)})], drops=False)
    char_light(hd, (hd.x + 1.2, hd.y - 0.5, hd.z + 0.5), (1, 0.65, 0.35), 25)
    fg_bar((hd.x + 0.6, hd.y - 0.35, hd.z - 0.45), (0.1, 0.7, 0.12), bl)
    camera((hd.x + 1.35, hd.y - 0.45, hd.z + 0.45), hd, 85, frames=F)


@shot(280)
def s280(F):
    S.apartment()
    e = ch("elias", (0, 0, 0), 0); m = ch("mara", (0, 0, 0), 0)
    sit_on(e, (-1.75, -1.4, 0.6), "sit")
    sit_on(m, (-1.95, -0.85, 0.6), "sit")
    hd = bpt(e, "head", 0.8)
    A = {**C.SIT_LEGS, "uarm.R": (0.5, -0.6, 0.35), "farm.R": (0.6, -0.8, 0.1)}
    B = {**C.SIT_LEGS, "uarm.R": (0.4, -0.65, 0.45), "farm.R": (0.2, -0.95, 0.0)}
    keyposes(m, [(1, A), (int(F / 3), B), (int(2 * F / 3), A), (F, B)], drops=False)
    char_light(hd, (hd.x + 0.8, hd.y - 0.2, hd.z + 0.8), (1, 0.65, 0.35), 25, 0.6)
    camera((hd.x + 0.95, hd.y + 0.05, hd.z + 0.05), (hd.x, hd.y + 0.1, hd.z), 50, frames=F)


@shot(290)
def s290(F):
    S.apartment()
    e, m = seat_pair()
    e.rotation_euler.z = math.radians(75)
    C.pose(e, {**C.SIT_LEGS, "head": (0.05, 0, 1)})
    hd = bpt(e)
    char_light(hd, (0.3, 1.0, 1.3), (1, 0.6, 0.3), 20, 0.6)
    sh = bpt(m, "spine", 1.0)
    camera((sh.x + 0.25, sh.y - 0.45, sh.z + 0.08), hd, 85,
           end_loc=(sh.x + 0.05, sh.y - 0.4, sh.z + 0.06), frames=F)


# ============================================================================= SCENE 5
@shot(300)
def s300(F):
    P = S.bridge()
    cart = P["cart"]
    e = ch("elias", (0, 0, 0), -90, "crouch_up")
    e.location = (0.3, -0.1, 0.9 - C.DROP["crouch_up"] * 1.1)
    e.parent = cart; e.matrix_parent_inverse = cart.matrix_world.inverted()
    key_loc(cart, [(1, (-7, 0, 0.75)), (F, (5, 0, 0.75))])
    horse = box((0, 0, 0), (0.9, 0.35, 0.8), mat("horse", (0.04, 0.03, 0.02)))
    horse.parent = cart; horse.location = (1.8, 0, 0.3)
    k = mat("fg_dark", (0.01, 0.01, 0.012))
    for x in (-4.6, -3.9, 2.9, 3.6):
        fg_bar((x, -6.5, 0.6), (0.1, 0.1, 1.6), k)
    fg_bar((0, -6.5, 1.35), (12, 0.08, 0.08), k)
    camera((-0.5, -9.5, 2.2), (-0.5, 0, 1.6), 24, frames=F)


@shot(310)
def s310(F):
    S.upper()
    ch("elias", (0, -1.0, 0), 30, "look_up")
    camera((-12, -4.5, 16), (2, 0, 1), 24, end_loc=(-9, -3.5, 5.0), end_target=(1, 0, 1.2), frames=F)


@shot(320)
def s320(F):
    S.upper()
    e = ch("elias", (0, -1.0, 0), 0)
    keyposes(e, [(1, "stand"), (int(F * 0.5), "stand"), (int(F * 0.7), "stagger"), (F, "stagger")])
    p = ch("officer", (0, 0, 0), 180)
    for o in p.children:
        o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(mat("gent", (0.12, 0.09, 0.04), emit=0.05))
    walk(p, (3.5, -0.6, 0), (-1.5, -0.65, 0), F, step=3)
    hd = bpt(e)
    char_light(hd, (2, -3, 2.5), (1, 0.75, 0.4), 40)
    camera((-0.75, -1.35, 0.95), (1.5, -0.7, 1.25), 50, end_loc=(-0.55, -1.3, 0.95), frames=F)


@shot(330)
def s330(F):
    P = S.upper()
    hc = Vector(P["hero"])
    lantern_shadow(hc, [("palms_glass", (1, F))], F)
    camera((hc.x + 0.25, hc.y - 2.1, hc.z - 0.45), hc, 100, end_loc=(hc.x + 0.2, hc.y - 1.6, hc.z - 0.35), frames=F)
    fg_bar((hc.x - 0.12, hc.y - 1.1, hc.z), (0.05, 0.05, 1.0), mat("lglass", (0.9, 0.7, 0.3), emit=2))


@shot(340)
def s340(F):
    P = S.upper()
    e = ch("elias", (-0.2, 3.9, 0), 100, "look_up")
    hd = bpt(e)
    light("POINT", (-0.4, 4.9, 2.0), (1, 0.72, 0.3), 30, size=0.2)
    camera((hd.x - 0.2, hd.y + 1.35, hd.z + 0.45), hd, 85, frames=F)


@shot(350)
def s350(F):
    P = S.upper()
    c1, c2 = P["crates"]
    e = ch("elias", (0, 0, 0), 180, "drag")
    a = int(F * 0.45)
    key_loc(c2, [(1, (-0.1, 4.6, 0.35)), (a, (-1.25, 4.62, 0.35)), (a + 1, (-1.25, 4.62, 1.05))])
    set_interp("LINEAR")
    key_loc(e, [(1, (0.45, 4.6, 0)), (a, (-0.7, 4.6, 0))])
    set_interp("CONSTANT")
    C.pose(e, "drag", key=1)
    C.pose(e, "climb", key=a + 1)
    e.location = (-0.85, 4.5, 0.55); e.keyframe_insert("location", frame=a + 1)
    e.location = (-1.2, 4.6, 1.4); e.keyframe_insert("location", frame=F - 4)
    C.pose(e, "stand", key=F - 4)
    set_interp("LINEAR")
    e.rotation_euler.z = math.radians(180); e.keyframe_insert("rotation_euler", index=2, frame=a)
    e.rotation_euler.z = math.radians(90); e.keyframe_insert("rotation_euler", index=2, frame=a + 1)
    char_light((-1, 4.6, 1), (1.5, 2.5, 2.5), (1, 0.75, 0.4), 60)
    camera((1.6, 2.0, 0.35), (-0.8, 4.6, 1.0), 35, frames=F)


@shot(360)
def s360(F):
    S.upper()
    o = ch("officer", (0.8, 3.0, 0), 160, "point_up")
    keyposes(o, [(1, {**C.POSES["point_up"], "uarm.R": (0.6, -0.3, 0.6)}), (F, "point_up")])
    hd = bpt(o)
    char_light(hd, (hd.x + 1.2, hd.y + 1.0, 0.4), (1, 0.7, 0.35), 50)
    fg_bar((0.2, 4.4, 2.0), (0.6, 0.06, 0.06), mat("bracket_fg", (0.02, 0.015, 0.01)))
    camera((0.0, 4.6, 0.75), hd, 50, frames=F)


def elias_on_crates(P, p="stand"):
    e = ch("elias", (-1.25, 4.55, 1.4), 90, p)
    e.location.z = 1.4
    return e


@shot(370)
def s370(F):
    P = S.upper()
    e = elias_on_crates(P)
    t = toy(e)
    A = {"uarm.R": (0.0, -0.3, -1), "farm.R": (0.3, 0.2, -1)}
    keyposes(e, [(1, A), (F, "give")], drops=False)
    hp = bpt(e, "farm.R", 1.0)
    char_light(hp, (hp.x + 0.8, hp.y - 0.8, hp.z - 0.6), (1, 0.75, 0.4), 30, 0.5)
    camera((hp.x + 0.5, hp.y - 0.9, hp.z - 0.55), hp, 50, frames=F)


@shot(380)
def s380(F):
    P = S.upper()
    hc = Vector(P["hero"])
    e = ch("elias", (hc.x, hc.y - 0.75, 1.4), 90, "palms_glass")
    e.location.z = 1.4
    t = toy(e)
    C.pose(e, {**C.POSES["toy_up"], "uarm.L": (0.3, 0.3, 0.9), "farm.L": (0.1, 0.1, 1)})
    lantern_shadow(hc, [({**C.POSES["stand"], "uarm.L": (0.1, 0.4, 0.7), "farm.L": (0, 0.2, 1)}, (1, F))], F)
    camera((hc.x + 0.9, hc.y - 1.7, hc.z - 0.5), (hc.x - 0.05, hc.y - 0.4, hc.z), 85, frames=F)


# ============================================================================= SCENE 6  heist
@shot(390)
def s390(F):
    P = S.upper()
    hc = Vector(P["hero"])
    lantern_shadow(hc, [("palms_glass", (1, F))], F)
    tc = Vector((hc.x + 0.05, hc.y - 0.3, hc.z + 0.05))
    can = cyl(tc, 0.05, 0.1, mat("tin", (0.5, 0.5, 0.52), metal=0.7, emit=0.3), verts=10)
    key_loc(can, [(1, (tc.x, tc.y - 0.15, tc.z + 0.1)), (F, (tc.x, tc.y + 0.05, tc.z))])
    camera((hc.x + 0.2, hc.y - 1.1, hc.z - 0.6), (hc.x, hc.y - 0.2, hc.z), 100, frames=F)


def shards(c, n=40, spread=1.5, F=None, seed=4):
    rnd = random.Random(seed)
    gm = mat("shard", (1, 0.85, 0.5), emit=3, alpha=0.7)
    for i in range(n):
        s = box(c, (0.04, 0.003, 0.06), gm, rot=(rnd.uniform(0, 180), rnd.uniform(0, 180), 0))
        if F:
            d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 0.3), rnd.uniform(-0.6, 1))) * spread
            key_loc(s, [(1, c), (F, Vector(c) + d)])


@shot(400)
def s400(F):
    P = S.upper()
    hc = Vector(P["hero"])
    e = ch("elias", (hc.x + 0.35, hc.y - 0.7, 1.4), 70, "broad")
    e.location.z = 1.4
    toy(e)
    for o in bpy.data.objects:
        if o.name.startswith("hero_lantern"):
            o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(emit_mat("broken", (0.2, 0.12, 0.05), 0.2))
    shd = lantern_shadow(hc, [("arms_up", (1, F))], F, h=1.3, lift=0.2)
    for s in shd:
        key_loc(s, [(1, (0, 0, 0)), (F, (0.6, -0.3, 1.2))])
    shards(hc, 50, 1.6, F)
    shards((hc.x + 0.6, hc.y - 3.0, 0.4), 15, 0.2, None, seed=9)
    camera((hc.x + 1.1, hc.y - 2.7, 0.55), (hc.x + 0.25, hc.y - 0.6, 2.05), 24, frames=F, shake=0.04)


@shot(410)
def s410(F):
    P = S.upper()
    for o in bpy.data.objects:
        if o.name.startswith("lantern") and o.location.y > 0 and o.location.x > 0:
            key_rot(o, [(1, (0, 0, 0)), (2, (6, 0, 0)), (3, (-6, 0, 0)), (4, (5, 3, 0)), (F, (-4, -3, 0))])
    camera((9, -0.5, 2.0), (4, 5.3, 2.7), 35, end_target=(15, 5.3, 2.7), frames=F, ease=False)


@shot(420)
def s420(F):
    P = S.upper()
    w = ch("officer", (5.2, 4.6, 0), 90, "reach_up")
    for o in w.children:
        o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(mat("waiter", (0.03, 0.03, 0.03), emit=0.02))
    sphere(tuple(bpt(w, "spine", 0.9) + Vector((0.12, 0, 0))), 0.1, mat("shirt", (0.9, 0.9, 0.85), emit=0.3), scale=(0.5, 1.2, 1.4))
    lantern_shadow((6, 5.3, 2.75), [("arms_up", (1, F))], F, h=0.26, r=0.135)
    char_light(bpt(w), (4, 3, 1.0), (1, 0.75, 0.4), 50)
    camera((3.2, 2.3, 0.8), (5.6, 5.0, 2.0), 35, frames=F, shake=0.04)


@shot(430)
def s430(F):
    P = S.upper()
    c = Vector((12, -5.3, 2.75))
    lantern_shadow(c, [("arms_up", (1, F))], F, h=0.5, r=0.14, rot=90, normal=(0, 1, 0), lift=0.15)
    shards(c, 40, 1.2, F)
    camera((11.5, -2.8, 2.5), c, 50, end_loc=(11.3, -3.2, 2.6), frames=F, ease=False)


@shot(440)
def s440(F):
    S.upper()
    o = ch("officer", (0, 0, 0), 30, "stagger")
    keyposes(o, [(1, "stagger"), (F, "fall")])
    cap = cyl((0.1, 0, 1.83), 0.12, 0.08, mat("cap", (0.05, 0.05, 0.1)), verts=12)
    key_loc(cap, [(1, (0.1, 0, 1.85)), (F, (-0.5, -0.3, 2.3))])
    gm = mat("swarm", (0.005, 0.005, 0.005))
    rnd = random.Random(5)
    for i in range(9):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0.7, 1.6)
        extra(rnd.choice(["mara", "officer", "elias"]), (r * math.cos(a), r * math.sin(a)), rnd.uniform(0, 360),
              rnd.choice(["runA", "runB", "arms_up"]), gm, move=(rnd.uniform(-1, 1), rnd.uniform(-1, 1)), F=F)
    char_light(bpt(o), (2, -2, 2), (1, 0.75, 0.4), 60)
    camera((2.4, -2.6, 0.8), (0, 0, 1.4), 35, frames=F, shake=0.05)


@shot(450)
def s450(F):
    S.upper()
    sw = extra("officer", (-6.6, -4.6, 0), -90, "sweep", grey("cleaner", (0.15, 0.12, 0.08)))
    broom = cyl((-6.3, -4.9, 2.4), 0.02, 1.6, mat("broomw", (0.3, 0.2, 0.08)), rot=(35, 0, 0))
    key_rot(broom, [(1, (40, 0, 0)), (F, (-10, 0, 0))])
    c = Vector((-6, -5.3, 2.75))
    shards(c, 30, 1.0, F)
    char_light((-6.5, -4.7, 1.5), (-5, -2, 2), (1, 0.75, 0.4), 50)
    camera((-4.2, -1.8, 1.3), (-6.4, -4.8, 1.75), 35, frames=F, shake=0.03)


@shot(460)
def s460(F):
    S.upper(dark=True, lanterns=False)
    bpy.data.objects["rest_window"].data.materials[0].node_tree.nodes["Emission"].inputs[1].default_value = 0.6
    proto = []
    for k, (nm, p) in enumerate((("mara", "runA"), ("officer", "runB"), ("elias", "runA"), ("mara", "runB"), ("officer", "runA"))):
        a = C.add_char(nm, (0, 4.8, 0), 0, p, scale=1.5)
        sh = flat_shadow(C.mesh_of(a), (0, 5.82, 0), (0, -1, 0), edge=(1, 0.45, 0.1))
        for o in a.children:
            o.hide_render = True
        x0 = -6 - k * 2.0
        for o in (sh, bpy.data.objects[sh["edge"]]):
            key_loc(o, [(1, (x0, 0, 0.4 + 0.2 * (k % 2))), (F, (x0 + 9, 0, 0.4 + 0.2 * (k % 2)))])
    gm = mat("patron", (0.06, 0.04, 0.03))
    for x in (-1.5, 0.5, 2.5):
        figure((x, 4.3, 0), 1.7, gm)
    light("AREA", (1, 2, 4), (1, 0.7, 0.35), 200, target=(1, 5.8, 1.8), size=6)
    fr = mat("rail_fg", (0.01, 0.008, 0.005))
    fg_bar((1, 1.2, 2.4), (8, 0.06, 0.06), fr)
    for x in range(-3, 6):
        fg_bar((x, 1.2, 2.1), (0.05, 0.05, 0.6), fr)
    camera((1, -1.0, 1.1), (-1, 5.8, 2.2), 24, end_target=(3, 5.8, 2.2), frames=F)


@shot(470)
def s470(F):
    S.matte_city()
    nodes = []
    for m in bpy.data.materials:
        if m.name.startswith("gold_city"):
            mul = [n for n in m.node_tree.nodes if n.bl_idname == "ShaderNodeMath"][0]
    # waves: split gold buildings into 4 bands with their own material copies, keyed dark in turn
    bands = {}
    for o in bpy.context.scene.objects:
        if o.name.startswith("city") and o.data.materials and o.data.materials[0].name.startswith("gold_city"):
            b = int((o.location.x + 72) // 36)
            if b not in bands:
                bands[b] = o.data.materials[0].copy()
            o.data = o.data.copy(); o.data.materials[0] = bands[b]
    for b, m in bands.items():
        mul = [n for n in m.node_tree.nodes if n.bl_idname == "ShaderNodeMath"][0]
        f = 1 + int((3 - b) * F / 4.5)
        set_interp("CONSTANT")
        mul.inputs[1].default_value = 4; mul.inputs[1].keyframe_insert("default_value", frame=1)
        mul.inputs[1].default_value = 0.05; mul.inputs[1].keyframe_insert("default_value", frame=max(2, f + 2))
    set_interp("LINEAR")
    camera((0, 10, 70), (0, 11, 0), 24, end_loc=(0, 10, 95), frames=F)


@shot(480)
def s480(F):
    S.matte_city(dark_upper=1.0)
    blk = mat("river_shadows", (0, 0, 0))
    for i, gy in enumerate(range(-63, -8, 12)):
        s = plane((-70, gy + 3, 0.3), (1, 2.6), blk)
        set_interp("LINEAR")
        s.scale = (0.1, 2.6, 1); s.location.x = -70; s.keyframe_insert("scale", frame=1); s.keyframe_insert("location", frame=1)
        s.scale = (140, 2.6, 1); s.location.x = 0; s.keyframe_insert("scale", frame=int(F * 0.8) + 4 * i)
        s.keyframe_insert("location", frame=int(F * 0.8) + 4 * i)
    for gx in range(-60, 61, 12):
        s = plane((gx + 3, -40, 0.3), (2.6, 60), blk)
    plane((0, -38, 0.01), (150, 58), mat("low_streets", (0.12, 0.14, 0.2), emit=0.6, emit_color=(0.25, 0.3, 0.45)))
    k = mat("fg_dark", (0.01, 0.01, 0.012))
    box((-8, -78, 14), (30, 4, 1.5), k); box((10, -80, 12), (8, 3, 6), k)
    camera((0, -62, 55), (0, -30, 0), 24, end_loc=(0, -55, 45), frames=F)


@shot(490)
def s490(F):
    S.lower(())
    gm = grey("joy", (0.2, 0.2, 0.24))
    pts = [(-2.5, 3.2, "officer", "arms_up"), (-0.8, 3.4, "mara", "look_down"), (0.8, 3.0, "elias", "runA"),
           (1.8, 3.3, "elias", "arms_up"), (3.2, 3.1, "mara", "arms_up"), (-4, 2.8, "officer", "shrug")]
    for x, y, nm, p in pts:
        a = C.add_char(nm, (x, y, 0), -90, p)
        a.location.z = -C.DROP.get(p, 0) * H(a)
        for o in a.children:
            o.data = o.data.copy() if False else o.data
        flat_shadow(C.mesh_of(a), (0, 4.98, 0), (0, -1, 0), light_dir=(0.25, 1, -0.15), edge=(1, 0.45, 0.1))
    light("AREA", (0, -1, 4), (1, 0.75, 0.45), 300, target=(0, 4.5, 1.5), size=6)
    k = mat("fg_dark", (0.01, 0.01, 0.012))
    fg_bar((-2.3, -3.9, 1.6), (0.12, 0.12, 3.2), k); fg_bar((2.3, -3.9, 1.6), (0.12, 0.12, 3.2), k)
    fg_bar((0, -3.9, 2.85), (5, 0.12, 0.12), k); fg_bar((0, -3.9, 0.45), (5, 0.12, 0.12), k)
    camera((0, -4.75, 1.6), (0, 3.5, 1.5), 24, frames=F)


@shot(500)
def s500(F):
    S.apartment()
    m = ch("mara", (0.8, -0.6, 0), 0, "stand")
    C.pose(m, {"head": (0.4, -0.2, 1)})
    sh = flat_shadow(C.mesh_of(m), (0, 0, 0.003), (0, 0, 1), light_dir=(-0.9, 0.6, -0.5))
    for o in m.children:
        o.visible_shadow = True
    a = int(F * 0.75)
    key_loc(sh, [(1, (2.6, -0.8, 0)), (a, (0, 0, 0))])
    cyl((-1.2, -0.9, 0.06), 0.25, 0.1, emit_mat("embers_fg", (1, 0.3, 0.05), 4), verts=10)
    char_light(bpt(m), (-0.6, -1.6, 2.0), (1, 0.6, 0.3), 30)
    camera((-2.2, -1.75, 1.5), (1.0, -0.4, 0.75), 35, end_loc=(-1.8, -1.6, 1.4), frames=F)


def door_open(F, f0=1, f1=None, ang=-100):
    d = bpy.data.objects["door"]
    piv = bpy.data.objects.new("hinge", None); bpy.context.scene.collection.objects.link(piv)
    piv.location = (2.58, -1.6, 0)
    d.parent = piv; d.matrix_parent_inverse = piv.matrix_world.inverted()
    key_rot(piv, [(f0, (0, 0, 0)), (f1 or F, (0, 0, ang))])
    box((4.5, -1.2, 1.4), (0.1, 3, 2.8), emit_mat("corridor", (0.25, 0.32, 0.5), 0.8))
    plane((3.5, -1.2, 0.001), (2, 2), mat("corr_floor", (0.05, 0.05, 0.07)))
    return piv


@shot(510)
def s510(F):
    S.apartment()
    door_open(F, 1, int(F * 0.4))
    m = ch("mara", (0.4, -0.4, 0), -10, "stand")
    e = ch("elias", (3.2, -1.2, 0), 180, "stand")
    keyposes(e, [(1, "stand"), (F, {"head": (0.2, 0, 1), "spine": (0.15, 0, 1)})])
    light("AREA", (4.2, -1.2, 2.0), (0.5, 0.6, 0.9), 50, target=(3.2, -1.2, 0.7), size=1)
    sh = bpt(m, "spine", 1.0)
    camera((sh.x - 0.7, sh.y + 0.35, sh.z + 0.2), (3.2, -1.2, 0.85), 35, frames=F)


@shot(520)
def s520(F):
    S.apartment()
    door_open(F, 1, 2)
    e = ch("elias", (2.95, -1.2, 0), 180, "stand")
    keyposes(e, [(1, {"head": (0, 0, 1)}), (F, {"head": (0.5, 0, 1)})])
    hd = bpt(e)
    light("AREA", (1.6, -0.8, 1.5), (1, 0.6, 0.3), 25, target=hd, size=0.6)
    fg_bar((2.4, -0.55, 1.2), (0.08, 0.06, 2.4), mat("dooredge", (0.02, 0.012, 0.008)))
    camera((hd.x - 1.5, hd.y + 0.35, hd.z + 0.05), hd, 85, end_loc=(hd.x - 1.25, hd.y + 0.3, hd.z + 0.05), frames=F)


@shot(530)
def s530(F):
    S.apartment()
    m = ch("mara", (1.0, -1.0, 0), 0, "stand")
    a, b = int(F * 0.3), int(F * 0.75)
    keyposes(m, [(1, "stand"), (a, "stand"), (b, "kneel"), (F, "kneel")])
    bpy.context.scene.frame_set(1); h1 = bpt(m)
    bpy.context.scene.frame_set(F); h2 = bpt(m)
    bpy.context.scene.frame_set(1)
    char_light(h2, (h2.x + 1.0, h2.y - 0.8, h2.z + 0.6), (1, 0.6, 0.3), 30)
    cam = camera((h1.x + 1.35, h1.y - 0.35, h1.z), h1, 85, frames=F)
    tgt = bpy.data.objects["cam_tgt"]
    set_interp("BEZIER")
    for f, h in ((1, h1), (a, h1), (b, h2), (F, h2)):
        tgt.location = h; tgt.keyframe_insert("location", frame=f)
        cam.location = (h.x + 1.35, h.y - 0.35, h.z); cam.keyframe_insert("location", frame=f)
    set_interp("LINEAR")


@shot(540)
def s540(F):
    S.apartment()
    m = ch("mara", (1.55, -1.2, 0), 0, "kneel_give")
    e = ch("elias", (2.35, -1.2, 0), 180, "give")
    t = toy(e)
    keyposes(e, [(1, "give"), (F, {**C.POSES["give"], "farm.R": (1, 0.2, -0.1)})])
    hp = (bpt(m, "farm.R", 1.0) + bpt(e, "farm.R", 1.0)) / 2
    char_light(hp, (hp.x, hp.y - 0.8, hp.z + 0.8), (1, 0.6, 0.3), 25, 0.5)
    camera((hp.x - 0.1, hp.y - 0.95, hp.z + 0.12), hp, 50, frames=F)


@shot(550)
def s550(F):
    P = S.apartment()
    m = ch("mara", (-1.45, 1.2, 0), 0, "kneel_hug")
    e = ch("elias", (-0.95, 1.2, 0), 180, "hug_up")
    cnd = Vector(P["candle"])
    for a in (m, e):
        flat_shadow(C.mesh_of(a), (0, 1.99, 0), (0, -1, 0), light_dir=(0.12, 1, -0.05), stretch=(1.05, 1.05),
                    edge=(1, 0.45, 0.1), offset=(1.0, 0, 0.4))
    for o in list(m.children) + list(e.children):
        o.visible_shadow = False
    char_light(bpt(m), (0.5, -0.5, 1.8), (1, 0.6, 0.3), 25)
    light("SPOT", (0.2, -0.6, 0.9), (1, 0.6, 0.28), 150, target=(-1.0, 2, 1.5), spot=70, shadow=False)
    camera((0.9, -1.6, 1.15), (-1.2, 1.2, 0.9), 50, end_loc=(0.55, -0.5, 1.5), end_target=(-0.2, 2.0, 1.5), frames=F)
