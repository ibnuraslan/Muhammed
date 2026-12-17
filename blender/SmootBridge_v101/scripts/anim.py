"""C29 SmootBridge v101: characters, animation, camera, overlays. Run on set.blend:
blender -b set.blend --python anim.py -- RIGDIR OUT.blend
60 fps, frames 1-3690. Timing in ../TIMING.md (2.5 words/s + 0.5 s per sentence break)."""
import bpy, sys, os, math, json, random
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from poselib import apply, stand, V, DOWN, UP
a = sys.argv[sys.argv.index("--") + 1:]
RIGDIR, OUT = a[0], a[1]
sc = bpy.context.scene
INFO = json.load(open(os.path.join(os.path.dirname(bpy.data.filepath), "set_info.json")))
PINP = Vector(INFO["PINP"]); X0 = INFO["X0"]; MAPW = INFO["MAPW"]; END = INFO["END"]
SM = 1.70
random.seed(2929)
R = math.radians
def coll(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in sc.collection.children: sc.collection.children.link(c)
    return c
C_CH = coll("CHARS"); C_PR = coll("PROPS"); C_CAR = coll("CARS"); C_OV = coll("OVERLAY"); C_TW = bpy.data.collections["SET_tower"]

# ---------------- keyframe helpers ----------------
def key(o, path, f, val, idx=-1, interp=None, ease=None):
    if idx >= 0:
        getattr(o, path)[idx] = val
    else:
        setattr(o, path, val)
    o.keyframe_insert(path, index=idx, frame=f)
    if interp:
        ad = o.animation_data if hasattr(o, "animation_data") else None
        act = ad.action if ad else None
        if act:
            for fc in fcurves(act):
                if fc.data_path == path and (idx < 0 or fc.array_index == idx):
                    for kp in fc.keyframe_points:
                        if abs(kp.co[0] - f) < 0.01:
                            kp.interpolation = interp
                            if ease: kp.easing = ease
def fcurves(act):
    try:
        return list(act.fcurves)
    except Exception:
        out = []
        for lay in act.layers:
            for st in lay.strips:
                for cb in st.channelbags: out += list(cb.fcurves)
        return out
def vis(o, f_on, f_off=None):
    """visible from f_on (inclusive) to f_off (exclusive); constant keys"""
    for prop in ("hide_render", "hide_viewport"):
        setattr(o, prop, True); o.keyframe_insert(prop, frame=1 if f_on > 1 else 0)
        setattr(o, prop, False); o.keyframe_insert(prop, frame=f_on)
        if f_off is not None:
            setattr(o, prop, True); o.keyframe_insert(prop, frame=f_off)
def vis_ranges(o, ranges):
    for prop in ("hide_render", "hide_viewport"):
        setattr(o, prop, True); o.keyframe_insert(prop, frame=0)
        for f0, f1 in ranges:
            setattr(o, prop, False); o.keyframe_insert(prop, frame=f0)
            setattr(o, prop, True); o.keyframe_insert(prop, frame=f1)
def constant_all(o):
    if o.animation_data and o.animation_data.action:
        for fc in fcurves(o.animation_data.action):
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

# ---------------- characters ----------------
def load_char(name):
    p = os.path.join(RIGDIR, name + "_rig.blend")
    with bpy.data.libraries.load(p, link=False) as (src, dst):
        dst.objects = [n for n in src.objects]
    for o in dst.objects: C_CH.objects.link(o)
    r = bpy.data.objects[name + "_rig"]; body = bpy.data.objects[name + ".body"]
    for m in body.data.materials:
        if m and m.use_nodes:
            b = m.node_tree.nodes.get("Principled BSDF")
            if b:
                b.inputs["Specular IOR Level"].default_value = 0.55
                try: b.inputs["Coat Weight"].default_value = 0.0
                except Exception: pass
    return r, body
ADAM, ADAM_B = load_char("adam"); BENNY, BENNY_B = load_char("benny"); LEO, LEO_B = load_char("leo")
RIGS = [ADAM, BENNY, LEO]; BODIES = [ADAM_B, BENNY_B, LEO_B]
for b in BODIES:
    for m in b.modifiers:
        if m.type == 'ARMATURE': m.show_viewport = False   # fast posing; re-enabled before saving
for r in RIGS:
    r.rotation_mode = 'XYZ'
    for pb in r.pose.bones: pb.rotation_mode = 'QUATERNION'

def rigM(r, f):
    sc.frame_set(f); return r.matrix_world.copy()
def to_arm(r, p_world):
    return r.matrix_world.inverted() @ Vector(p_world)
def joint_w(r, bone, tail=False):
    pb = r.pose.bones[bone]; return r.matrix_world @ (pb.tail if tail else pb.head)
def ground_fit(r, base_z=0.0, kneel=False):
    """lowest contact (knees when kneeling, heels/toes otherwise) -> z offset to add"""
    pts = []
    for s in "LR":
        pts.append((joint_w(r, "foot." + s).z - 0.075, "ankle"))
        pts.append((joint_w(r, "foot." + s, True).z - 0.03, "toe"))
        if kneel: pts.append((joint_w(r, "lowerleg01." + s).z - 0.065, "knee"))
    return base_z - min(p for p, _ in pts)

def place(r, f, x, y, rz, z=0.0):
    r.location = (x, y, z); r.rotation_euler = (0, 0, R(rz))
    r.keyframe_insert("location", frame=f); r.keyframe_insert("rotation_euler", frame=f)
def pose(r, f, P, x, y, rz, reach_w=None, kneel=False, fit=True, zbase=0.0):
    """key a full pose: transform + bones; reach_w {side: (world wrist target, world pole dir, arm-space hand dir)}"""
    r.location = (x, y, 0.0); r.rotation_euler = (0, 0, R(rz)); bpy.context.view_layer.update()
    reach = None
    if reach_w:
        Mi = r.matrix_world.inverted(); R3 = Mi.to_3x3()
        reach = {s: (Mi @ Vector(t), R3 @ Vector(p), h) for s, (t, p, h) in reach_w.items()}
    apply(r, P, None, reach)
    z = ground_fit(r, zbase, kneel) if fit else zbase
    r.location.z = z; bpy.context.view_layer.update()
    r.keyframe_insert("location", frame=f); r.keyframe_insert("rotation_euler", frame=f)
    for pb in r.pose.bones: pb.keyframe_insert("rotation_quaternion", frame=f, group=pb.name)

# pose library (armature space)
def plank(pointed=False, arms_out=0.04, hands_fwd=0.0):
    return {"upperarm.L": V((hands_fwd, arms_out, -1)), "lowerarm.L": V((hands_fwd, arms_out * 0.5, -1)),
            "upperarm.R": V((hands_fwd, -arms_out, -1)), "lowerarm.R": V((hands_fwd, -arms_out * 0.5, -1)),
            "upperleg.L": V((0, 0.01, -1)), "lowerleg.L": DOWN, "upperleg.R": V((0, -0.01, -1)), "lowerleg.R": DOWN,
            "foot.L": V((0.35, 0, -1)) if pointed else V((1, 0, -0.35)), "foot.R": V((0.35, 0, -1)) if pointed else V((1, 0, -0.35))}
def walkpose(ph, arms=0.10):
    s = math.sin(ph)
    return {"upperleg.L": V((0.42 * s, 0.03, -1)), "lowerleg.L": V((0.42 * s - 0.25 * max(0, -s) + 0.05, 0.02, -1)),
            "upperleg.R": V((-0.42 * s, -0.03, -1)), "lowerleg.R": V((-0.42 * s - 0.25 * max(0, s) + 0.05, -0.02, -1)),
            "foot.L": V((1, 0, -0.35)), "foot.R": V((1, 0, -0.35)),
            "upperarm.L": V((-0.32 * s, arms, -1)), "lowerarm.L": V((-0.2 * s + 0.2, arms * 0.6, -1)),
            "upperarm.R": V((0.32 * s, -arms, -1)), "lowerarm.R": V((0.2 * s + 0.2, -arms * 0.6, -1)),
            "spine": V((0.04, 0, 1))}
CHEER = dict(stand(), **{"upperarm.L": V((0.15, 0.5, 1)), "lowerarm.L": V((0.25, 0.25, 1)),
                         "upperarm.R": V((0.15, -0.5, 1)), "lowerarm.R": V((0.25, -0.25, 1)), "head": V((0.15, 0, 1))})
CHEER2 = dict(stand(), **{"upperarm.L": V((0.2, 0.7, 0.8)), "lowerarm.L": V((0.3, 0.4, 1)),
                          "upperarm.R": V((0.2, -0.7, 0.8)), "lowerarm.R": V((0.3, -0.4, 1)), "head": V((0.2, 0, 1))})
def kneel2(lean=0.9):
    """both knees on the ground, sitting back a little, torso leaning forward"""
    return {"spine": V((lean, 0, 1)), "neck01": V((lean + 0.4, 0, 1)), "head": V((lean + 0.9, 0, 0.6)),
            "upperleg.L": V((0.55, 0.12, -1)), "lowerleg.L": V((-1, 0.05, -0.12)), "foot.L": V((-1, 0, -0.25)),
            "upperleg.R": V((0.55, -0.12, -1)), "lowerleg.R": V((-1, -0.05, -0.12)), "foot.R": V((-1, 0, -0.25)),
            "upperarm.L": V((0.5, 0.35, -1)), "lowerarm.L": V((0.8, 0.1, -0.6))}
def crouch_r(lean=0.8):
    """one knee down (right), left foot planted"""
    return {"spine": V((lean, 0, 1)), "neck01": V((lean + 0.4, 0, 1)), "head": V((lean + 0.9, 0, 0.5)),
            "upperleg.L": V((1, 0.12, -0.25)), "lowerleg.L": V((0.05, 0.05, -1)), "foot.L": V((1, 0, -0.35)),
            "upperleg.R": V((0.15, -0.1, -1)), "lowerleg.R": V((-1, -0.03, -0.1)), "foot.R": V((-0.6, 0, -1)),
            "upperarm.L": V((0.6, 0.3, -1)), "lowerarm.L": V((1, 0.15, -0.2))}

# ---------------- ADAM: the human ruler ----------------
ctrl = bpy.data.objects.new("adam_ctrl", None); C_CH.objects.link(ctrl); ctrl.rotation_mode = 'XYZ'
ADAM.parent = ctrl; ADAM.location = (0, 0, 0); ADAM.rotation_euler = (0, 0, R(90))
co = np.array([v.co[:] for v in ADAM_B.data.vertices]); TOE = co[:, 0].max()
ADAM.location = (0, -TOE, 0)
AX = 1.15   # Adam lies along x = AX
def adam_key(f, y, th, P, z=0.0, interp=None, ease=None):
    ctrl.location = (AX, y, z); ctrl.rotation_euler = (R(th), 0, 0)
    for i in range(3):
        key(ctrl, "location", f, ctrl.location[i], i, interp, ease)
    key(ctrl, "rotation_euler", f, R(th), 0, interp, ease)
    apply(ADAM, P, f)
# lying height: evaluate the mesh once (modifier on)
def lying_dz(P):
    ctrl.location = (AX, 0, 0); ctrl.rotation_euler = (R(-90), 0, 0); apply(ADAM, P, None)
    for m in ADAM_B.modifiers:
        if m.type == 'ARMATURE': m.show_viewport = True
    dg = bpy.context.evaluated_depsgraph_get(); ev = ADAM_B.evaluated_get(dg)
    zs = [(ADAM_B.matrix_world @ v.co).z for v in ev.data.vertices]
    for m in ADAM_B.modifiers:
        if m.type == 'ARMATURE': m.show_viewport = False
    return -min(zs) + 0.004
LIE = plank(True, 0.05, 0.10); LIE_RELAX = plank(True, 0.32, 0.12); PLANK = plank(False, 0.04, 0.0)
DZ = lying_dz(LIE); print("LYING dz", DZ, "TOE", TOE, flush=True)
STAND_A = stand(0.1)

# timeline (60 fps) ------------------------------------------------
# S1 1-582 | S2 583-972 | S3 973-1482 | S4 1483-1848 | S5 1849-2286 | S6 2287-2652 | S7 2653-2946 | S8 2947-3690
# S1/S2: the first flop, the first mark
adam_key(1, 0, -38, PLANK)
adam_key(28, 0, -90, LIE, DZ, 'QUAD', 'EASE_IN')
adam_key(34, 0, -87, LIE, DZ)
adam_key(40, 0, -90, LIE, DZ)
adam_key(560, 0, -90, LIE_RELAX, DZ)
adam_key(598, 0, -90, LIE_RELAX, DZ)
adam_key(612, 0, -90, LIE, DZ)          # stiffens as the name tag pops
adam_key(975, 0, -90, LIE, DZ)
# S3: one real-time cycle, then the fast-forward
def pushup_P():
    return dict(LIE, **{"upperarm.L": V((0.9, 0.25, -0.5)), "lowerarm.L": V((1, 0.1, 0.2)),
                        "upperarm.R": V((0.9, -0.25, -0.5)), "lowerarm.R": V((1, -0.1, 0.2))})
def straight_arms_down(th):
    # arms reaching the ground at angle th (deg, body pitch); world down in armature space
    d = V((math.sin(R(-th)), 0, -math.cos(R(-th))))
    return dict(LIE, **{"upperarm.L": d + V((0, 0.15, 0)), "lowerarm.L": d + V((0, 0.08, 0)),
                        "upperarm.R": d + V((0, -0.15, 0)), "lowerarm.R": d + V((0, -0.08, 0))})
def cycle(f0, L, k, last=False, walk=True):
    """lying with toes at y=k*SM at f0 -> lying with toes at (k+1)*SM at f0+L"""
    y0, y1 = k * SM, (k + 1) * SM
    adam_key(f0, y0, -90, LIE, DZ)
    adam_key(f0 + round(L * 0.16), y0, -88, straight_arms_down(-88), DZ)
    adam_key(f0 + round(L * 0.30), y0, -55, straight_arms_down(-55), DZ * 0.5)
    adam_key(f0 + round(L * 0.45), y0 + 0.25, 0, STAND_A, 0.0)
    if walk and L >= 40:
        n = 4
        for i in range(1, n):
            fi = f0 + round(L * (0.45 + 0.27 * i / n))
            adam_key(fi, y0 + 0.25 + (y1 - y0 - 0.25) * i / n, 0, walkpose(math.pi / 2 * (1 if i % 2 else -1)), 0.0)
    else:
        adam_key(f0 + round(L * 0.58), (y0 + y1) / 2, 0, walkpose(math.pi / 2), 0.0)
    adam_key(f0 + round(L * 0.72), y1, 0, PLANK, 0.0)
    adam_key(f0 + round(L * 0.75), y1, -4, PLANK, 0.0)
    adam_key(f0 + L, y1, -90, LIE, DZ, 'QUAD', 'EASE_IN')
CYC = []          # (frame Adam lands lying at index k)
f = 990; k = 0
cycle(f, 130, 0); CYC.append((f + 130, 1)); f += 130 + 14; k = 1
Ls = [44, 34, 26, 20, 16, 13, 11, 10, 9, 8, 8, 8, 8, 8]
for L in Ls:
    if L == 9 and k == 10:
        # the hiccup (S3 fix): one crooked landing, Benny straightens his feet (real-time beat)
        pass
    cycle(f, L, k); k += 1; CYC.append((f + L, k)); f += L + 2
F_WHOOSH0 = f + 4
KFAST = k
print("FAST end frame", f, "k", k, flush=True)
# whoosh to the far end (camera streaks, Adam lying, carried with the time-lapse)
KEND = 363
adam_key(F_WHOOSH0, k * SM, -90, LIE, DZ)
adam_key(F_WHOOSH0 + 30, (KEND - 1) * SM, -90, LIE, DZ)
F_LAND = F_WHOOSH0 + 30
# final flop at the far end
cycle(F_LAND + 4, 36, KEND - 1); F_FINAL = F_LAND + 4 + 36
adam_key(1482, KEND * SM, -90, LIE, DZ)
for fc in fcurves(ctrl.animation_data.action):
    for kp in fc.keyframe_points:
        if abs(kp.co[0] - (F_WHOOSH0 + 30)) < 0.5 or abs(kp.co[0] - F_WHOOSH0) < 0.5: kp.interpolation = 'LINEAR'
# whoosh frames: ease the carry
print("F_WHOOSH0", F_WHOOSH0, "F_LAND", F_LAND, "F_FINAL", F_FINAL, flush=True)
# after S3 Adam stays lying at the far end until S4 starts, then he is out of the story on the bridge (hidden from S5)
vis(ADAM, 1, 1849); vis(ADAM_B, 1, 1849)

# chalk ticks: tick k (at y=k*SM) appears when the head reaches it (Adam lying with toes at (k-1)*SM)
landing = {0: 40}
for fl, kk in CYC: landing[kk] = fl
for kk in range(0, 366):
    o = bpy.data.objects.get("chalk_%03d" % kk)
    if o is None: continue
    if kk == 0: f_on = 470
    elif kk == 1: f_on = 800
    elif kk - 1 in landing and kk - 1 > 0: f_on = landing[kk - 1] + 3
    elif kk <= k + 1: f_on = landing.get(kk - 1, 999) + 3
    else:
        t = (kk - k) / (KEND - k); f_on = int(F_WHOOSH0 + 30 * t)
        if kk > KEND: f_on = F_FINAL + 4
    vis(o, max(2, f_on))
# curb paint marks appear in S4 (painted after the walk), marks hidden before
for o in bpy.data.collections["SET_marks"].objects:
    o.rotation_euler = (0, 0, R(180))      # read from the far end looking back (-Y)
    vis(o, 1483)

# ---------------- BENNY: marks the head end with chalk ----------------
BX = 2.05     # Benny kneels beside Adam's head, facing -X
chalk_tip_w = lambda y: (1.72, y, 0.035)
def benny_chalk(f, y, stroke=0.0, side_reach=0.0):
    t = Vector(chalk_tip_w(y)) + Vector((stroke - 0.15, side_reach, 0.06))
    pose(BENNY, f, kneel2(0.95), BX, y - 0.2, 180, {"R": (t, (0.6, 0, 1), V((-0.3, 0, -1)))}, kneel=True)
def benny_chalk_feet(f, stroke=0.0):
    t = Vector((0.95 + stroke, -0.06, 0.10))
    pose(BENNY, f, kneel2(0.95), 0.22, 0.25, 0, {"R": (t, (-0.6, 0, 1), V((0.3, 0, -1)))}, kneel=True)
def benny_up(f, y, P=None):
    pose(BENNY, f, P or stand(0.12), BX + 0.2, y - 0.2, 180)
HEAD_Y = SM - 0.05
# S1: Benny kneels at Adam's feet (start line), draws it at f430-460
benny_chalk_feet(1, -0.3); benny_chalk_feet(400, -0.3); benny_chalk_feet(425, -0.3); benny_chalk_feet(445, 0.0); benny_chalk_feet(465, 0.35)
benny_chalk_feet(480, 0.2)
pose(BENNY, 520, dict(kneel2(0.4), **{"upperarm.R": V((0.3, -0.6, 0.8)), "lowerarm.R": V((0.3, -0.3, 1)), "upperarm.L": V((0.3, 0.6, 0.8)), "lowerarm.L": V((0.3, 0.3, 1))}), 0.22, 0.25, 0, kneel=True)
# S2: walks round Adam's feet to the head end and marks it (f750-815)
pose(BENNY, 560, stand(0.12), 0.35, 0.0, -60)
pose(BENNY, 590, walkpose(math.pi / 2, 0.3), 0.9, -0.75, 0)
pose(BENNY, 620, walkpose(-math.pi / 2, 0.3), 1.7, -0.6, 45)
pose(BENNY, 650, walkpose(math.pi / 2, 0.3), 2.35, 0.2, 90)
pose(BENNY, 680, walkpose(-math.pi / 2, 0.3), 2.35, 1.1, 120)
benny_chalk(700, HEAD_Y, 0.3); benny_chalk(750, HEAD_Y, 0.3); benny_chalk(782, HEAD_Y, -0.05); benny_chalk(815, HEAD_Y, -0.35); benny_chalk(840, HEAD_Y, 0.0)
benny_chalk(975, HEAD_Y, 0.0)
# S3: real-time cycle -> he marks the new head end after each landing
for fl, kk in CYC:
    yh = (kk + 1) * SM - 0.05
    benny_chalk(max(fl - 6, 1000), yh, 0.25)
    benny_chalk(fl + 3, yh, -0.3)
# whoosh: carried along, then marks the final head end
benny_chalk(F_WHOOSH0, (k + 1) * SM - 0.05, 0.0)
benny_chalk(F_WHOOSH0 + 30, KEND * SM - 0.05, 0.0)
benny_chalk(F_FINAL - 4, (KEND + 1) * SM - 0.05, 0.25); benny_chalk(F_FINAL + 4, (KEND + 1) * SM - 0.05, -0.3)
pose(BENNY, F_FINAL + 16, dict(kneel2(0.3), **{"upperarm.R": V((0.3, -0.6, 0.8)), "lowerarm.R": V((0.3, -0.3, 1)), "upperarm.L": V((0.3, 0.6, 0.8)), "lowerarm.L": V((0.3, 0.3, 1))}), BX, (KEND + 1) * SM - 0.25, 180, kneel=True)
# S4: Benny paints SMOOTS on the end mark (brush), crouched, facing -Y (toward the camera side)
EY = END + 0.25          # end mark text row (rotated 180, reads looking -Y)
def benny_paint(f, xx):
    t = (xx, EY - 0.08, 0.12)
    pose(BENNY, f, kneel2(1.0), xx + 0.12, EY - 0.62, 90, {"R": (t, (0.5, 0, 1), None)}, kneel=True)
pose(BENNY, 1483, dict(kneel2(0.3), **{"upperarm.R": V((0.3, -0.6, 0.8)), "lowerarm.R": V((0.3, -0.3, 1)), "upperarm.L": V((0.3, 0.6, 0.8)), "lowerarm.L": V((0.3, 0.3, 1))}), BX, (KEND + 1) * SM - 0.25, 180, kneel=True)
PAINT_X0, PAINT_X1 = 2.1, 1.0      # text runs +x->-x on screen when read from the far end
benny_paint(1500, PAINT_X0 + 0.05)
for i, ff in enumerate(range(1530, 1690, 16)):
    benny_paint(ff, PAINT_X0 + (PAINT_X1 - PAINT_X0) * i / 9)
benny_paint(1700, PAINT_X1 - 0.05)
benny_paint(1760, PAINT_X1 - 0.05)
benny_paint(1848, PAINT_X1 - 0.05)
vis(BENNY, 1, 1849); vis(BENNY_B, 1, 1849)

# ---------------- LEO ----------------
LX = 2.9
LEO1 = (0.35, 2.75, -40)
# S1: stands beyond Adam's head, pulls a tape measure, looks down the bridge, tosses it (f276)
def lw(lx, ly, rz, fwd, side, up):
    a = R(rz); return Vector((lx + fwd * math.cos(a) - side * math.sin(a), ly + fwd * math.sin(a) + side * math.cos(a), up))
def leo_tape(f, ext=0.0, look=0.0):
    x, y, rz = LEO1
    P = dict(stand(0.12), **{"head": V((0.5, 0.6 * look, 1)), "neck01": V((0.1, 0.25 * look, 1))})
    pose(LEO, f, P, x, y, rz, {"R": (lw(x, y, rz, 0.32, -0.12, 1.15), (0, -1, -0.5), None),
                               "L": (lw(x, y, rz, 0.32, 0.02 + ext, 1.17), (0, 1, -0.5), None)})
pose(LEO, 1, stand(0.12), *LEO1)
pose(LEO, 70, stand(0.12), *LEO1)
leo_tape(100, 0.0); leo_tape(130, 0.3); leo_tape(180, 0.3, 0.8); leo_tape(230, 0.3, 0.9); leo_tape(255, 0.0, 0.2)
TOSS_F = 276
pose(LEO, TOSS_F, dict(stand(0.12), **{"upperarm.R": V((-0.3, -0.4, 1)), "lowerarm.R": V((-0.6, -0.2, 1)), "head": V((0.3, 0, 1))}), *LEO1)
pose(LEO, 300, stand(0.12), *LEO1)
pose(LEO, 470, stand(0.12), *LEO1)
pose(LEO, 486, CHEER, *LEO1); pose(LEO, 500, CHEER2, *LEO1); pose(LEO, 516, CHEER, *LEO1)
pose(LEO, 545, stand(0.12), *LEO1)
pose(LEO, 640, walkpose(math.pi / 2), 1.6, 3.0, 0)
pose(LEO, 700, walkpose(-math.pi / 2), 2.9, 3.2, -45)
pose(LEO, 740, stand(0.12), LX, 3.2, -90)
pose(LEO, 975, stand(0.12), LX, 3.2, -90)
# S3: walks along ahead, cheering at the landings
for fl, kk in CYC:
    yy = (kk + 1) * SM + 1.0
    pose(LEO, fl - 4, walkpose(math.pi / 2 * (1 if kk % 2 else -1)), LX, yy - 0.6, 90)
    pose(LEO, fl + 4, CHEER if kk % 2 else CHEER2, LX, yy, -90)
pose(LEO, F_WHOOSH0, stand(0.12), LX, (k + 1) * SM + 1.0, -90)
pose(LEO, F_WHOOSH0 + 30, stand(0.12), LX, KEND * SM + 1.0, -90)
pose(LEO, F_FINAL + 2, stand(0.12), LX, (KEND + 1) * SM + 1.2, -90)
pose(LEO, F_FINAL + 8, CHEER2, LX, (KEND + 1) * SM + 1.2, -90)
pose(LEO, F_FINAL + 16, CHEER, LX, (KEND + 1) * SM + 1.2, -90)
pose(LEO, 1482, CHEER2, LX, (KEND + 1) * SM + 1.2, -90)
# S5: the years. Leo rolls a fresh coat on a mark each "year" (time-lapse: a different mark each year)
YEARS = ["1958", "1965", "1978", "1991", "2004", "2017", "TODAY"]
Y_F0 = 1849; Y_LEN = 62
S5_MARKS = [340, 320, 300, 280, 260, 240, 220]
ROLL = []
for i, mk in enumerate(S5_MARKS):
    f0 = Y_F0 + i * Y_LEN; ym = mk * SM
    # crouched beside the mark, facing -X (curb side), roller handle in both hands pushing across the mark
    for j, (ff, xx) in enumerate(((f0, 1.3), (f0 + 20, 1.0), (f0 + 40, 0.65), (f0 + Y_LEN - 1, 0.55))):
        t = Vector((xx, ym + 0.02, 0.12))
        pose(LEO, ff, kneel2(1.0), xx + 0.72, ym + 0.12, 180, {"R": (t, (0.5, 0.3, 1), None)}, kneel=True)
# S6: standing at mark 200 with the phone (right hand), over-the-shoulder
PHY = 200 * SM - 1.0
PHONE_W = Vector((1.55 - 0.34, PHY + 0.11, 1.30))
def leo_phone(f, tilt=0.0):
    P = dict(stand(0.12), **{"head": V((1, 0, -0.55)), "neck01": V((0.35, 0, 1)), "spine": V((0.05, 0, 1))})
    pose(LEO, f, P, 1.55, PHY, 180, {"R": (PHONE_W + Vector((0.0, 0.0, -0.05)), (0.3, 0.8, -1), None)})
pose(LEO, 2287, stand(0.12), 1.55, PHY, 180)
leo_phone(2330); leo_phone(2652)
vis(LEO, 1, 2653); vis(LEO_B, 1, 2653)

# ---------------- props ----------------
def prop(proto, name, c=C_PR):
    o = bpy.data.objects[proto].copy(); o.name = name; c.objects.link(o)
    for ch in bpy.data.objects[proto].children:
        cc = ch.copy(); c.objects.link(cc); cc.parent = o
    return o
def attach(o, r, side, f_ref, offset=Vector((0, 0, 0)), rot=Euler((0, 0, 0)), along=0.0):
    """put o in the palm of r at frame f_ref and keep it there (child of the wrist bone)"""
    sc.frame_set(f_ref); bpy.context.view_layer.update()
    pb = r.pose.bones["wrist." + side]
    Mb = r.matrix_world @ pb.matrix
    palm = Mb @ Vector((0, pb.length * 0.55 + along, 0)) + offset
    o.parent = r; o.parent_type = 'BONE'; o.parent_bone = "wrist." + side
    Mt = Mb.to_3x3().to_4x4() @ rot.to_matrix().to_4x4(); Mt.translation = palm
    bpy.context.view_layer.update(); o.matrix_world = Mt
for b in BODIES:
    for m in b.modifiers:
        if m.type == 'ARMATURE': m.show_viewport = True
chalk = prop("prop_chalk", "chalk_benny"); attach(chalk, BENNY, "R", 440, rot=Euler((R(-90), 0, 0)))
vis(chalk, 1, 1490)
brush = prop("prop_brush", "brush_benny"); attach(brush, BENNY, "R", 1600, rot=Euler((0, 0, R(-90))), along=0.10)
vis(brush, 1490, 1849)
bucket = prop("prop_bucket", "paint_can"); bucket.location = (1.3, END + 1.2, 0.0); bucket.rotation_euler = (0, 0, R(168))
vis(bucket, 1483, 1849)
bpy.context.view_layer.update()
for ch in bucket.children:
    ch.parent = None; ch.location = bucket.location.copy(); ch.rotation_euler = bucket.rotation_euler.copy(); ch.scale = (1, 1, 1)
for ch in bucket.children: vis(ch, 1483, 1849)
tape_h = prop("prop_tape", "tape_hand"); attach(tape_h, LEO, "R", 180, rot=Euler((0, 0, R(90))))
vis(tape_h, 1, TOSS_F)
tape_f = prop("prop_tape", "tape_flying"); sc.frame_set(TOSS_F); bpy.context.view_layer.update()
p0 = tape_h.matrix_world.translation.copy(); vis(tape_f, TOSS_F, 1483)
tape_f.rotation_mode = 'XYZ'
for i in range(0, 41, 4):
    t = i / 40.0; ff = TOSS_F + int(26 * t)
    tape_f.location = p0 + Vector((0.8 * t, 1.6 * t, 1.1 * t - 1.25 * t * t * 1.0 - (p0.z - 0.02) * t * t))
    tape_f.rotation_euler = (R(400 * t), R(150 * t), 0)
    tape_f.keyframe_insert("location", frame=ff); tape_f.keyframe_insert("rotation_euler", frame=ff)
brush2 = prop("prop_brush", "brush_leo"); attach(brush2, LEO, "R", Y_F0 + 20, rot=Euler((0, 0, R(-90))), along=0.10)
vis(brush2, Y_F0, 2287)
phone = prop("prop_phone", "phone_leo"); attach(phone, LEO, "R", 2400, rot=Euler((0, 0, 0)))
vis(phone, 2287, 2653)
# phone screen (our own plane: local x = screen right, y = screen up, z = out of the screen)
sc.frame_set(2400); bpy.context.view_layer.update()
pm = phone.matrix_world.copy()
SW, SH = 0.066, 0.140
scr_imgs = {k: bpy.data.images.load(os.path.join(HERE, "..", "assets", "ui", k + ".png")) for k in ("screen_0", "screen_1", "screen_2", "screen_3", "screen_map")}
SCREENS = []
for i, skey in enumerate(("screen_0", "screen_1", "screen_2", "screen_3", "screen_map")):
    me = bpy.data.meshes.new(skey); me.from_pydata([(-SW / 2, -SH / 2, 0), (SW / 2, -SH / 2, 0), (SW / 2, SH / 2, 0), (-SW / 2, SH / 2, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new();
    for li, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[li].uv = c
    m = bpy.data.materials.new("mat_" + skey); m.use_nodes = True; nt = m.node_tree
    ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = scr_imgs[skey]
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[1].default_value = 1.6
    nt.links.new(ti.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs[0])
    me.materials.append(m)
    o = bpy.data.objects.new(skey, me); C_PR.objects.link(o); SCREENS.append(o)
# orient the screen plane to face Leo's head: centred on the phone, normal toward the eyes
sc.frame_set(2400); bpy.context.view_layer.update()
eye = LEO.matrix_world @ LEO.pose.bones["head"].head + Vector((0, 0, 0.08))
pc = phone.matrix_world.translation.copy()
nrm = (eye - pc).normalized()
up_hint = Vector((0, 0, 1)); xax = up_hint.cross(nrm).normalized(); yax = nrm.cross(xax).normalized()
pc = pc + nrm * 0.04 + yax * 0.055
SM_W = Matrix((xax, yax, nrm)).transposed().to_4x4(); SM_W.translation = pc + nrm * 0.006
# the phone body is rotated to sit behind the screen
phone_off = Matrix((nrm, xax, yax)).transposed().to_4x4(); phone_off.translation = pc - yax * 0.075 - nrm * 0.001
for i, o in enumerate(SCREENS):
    o.parent = phone.parent; o.parent_type = 'BONE'; o.parent_bone = phone.parent_bone
    M = SM_W.copy(); M.translation = SM_W.translation + nrm * 0.0004 * i
    o.matrix_world = M
phone.matrix_world = phone_off
SCR_F = [2287, 2437, 2490, 2527, 2600]
vis_ranges(SCREENS[0], [(2287, 2437)]); vis_ranges(SCREENS[1], [(2437, 2490)]); vis_ranges(SCREENS[2], [(2490, 2527)])
vis_ranges(SCREENS[3], [(2527, 2600)]); vis_ranges(SCREENS[4], [(2600, 2653)])

# ---------------- paint wear per year (S5) + end-mark reveal (S4) ----------------
pm_ = bpy.data.materials["smoot_paint"]; wear = pm_.node_tree.nodes["WEAR"].outputs[0]
def kw(f, v):
    wear.default_value = v; wear.keyframe_insert("default_value", frame=f)
kw(1, 0.0); kw(Y_F0, 0.0)
for i in range(len(YEARS)):
    f0 = Y_F0 + i * Y_LEN
    kw(f0 + 1, 0.95 if i < len(YEARS) - 1 else 0.6); kw(f0 + 22, 0.9 if i < len(YEARS) - 1 else 0.55); kw(f0 + 42, 0.0)
# end text: its own material with a wipe reveal following Benny's brush
for nm in ("mark_end", "mark_ear"):
    o = bpy.data.objects[nm]; m = pm_.copy(); m.name = "paint_reveal_" + nm; o.data.materials[0] = m
    m.node_tree.animation_data_clear()
    nt = m.node_tree; n = nt.nodes; l = nt.links
    tc = n.new("ShaderNodeTexCoord"); sep = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Object"], sep.inputs[0])
    rv = n.new("ShaderNodeValue"); rv.name = "REVEAL"
    cmp_ = n.new("ShaderNodeMath"); cmp_.operation = 'LESS_THAN'; l.new(sep.outputs[0], cmp_.inputs[0]); l.new(rv.outputs[0], cmp_.inputs[1])
    tr = n.new("ShaderNodeBsdfTransparent"); mixs = n.new("ShaderNodeMixShader")
    outn = n["Material Output"]; bsdf = n["Principled BSDF"]
    l.new(cmp_.outputs[0], mixs.inputs[0]); l.new(tr.outputs[0], mixs.inputs[1]); l.new(bsdf.outputs[0], mixs.inputs[2])
    l.new(mixs.outputs[0], outn.inputs[0])
    o.data.size = 0.30 if nm == "mark_end" else 0.22
    if nm == "mark_end": o.data.body = "SMOOTS"
    o.location = (1.55, END + (0.25 if nm == "mark_end" else 1.0), 0.004)
    rvo = rv.outputs[0]
    if nm == "mark_end":
        rvo.default_value = -0.62; rvo.keyframe_insert("default_value", frame=1500)
        rvo.default_value = 0.62; rvo.keyframe_insert("default_value", frame=1690)
    else:
        rvo.default_value = -2; rvo.keyframe_insert("default_value", frame=1690)
        rvo.default_value = 2; rvo.keyframe_insert("default_value", frame=1730)

n364 = bpy.data.objects["mark_end"].copy(); n364.data = n364.data.copy(); n364.data.body = "364.4"; n364.data.size = 0.34
n364.data.materials[0] = pm_; bpy.data.collections["SET_marks"].objects.link(n364); n364.location = (1.55, END + 0.62, 0.004)
# ---------------- cars: steady traffic on the bridge (S1-S5) ----------------
protos = [bpy.data.objects[n] for n in INFO["cars"]]
LANES = [(-1.9, 1), (-5.3, 1), (-8.9, -1), (-12.3, -1)]
ci = 0
for lx, dirn in LANES:
    t = -random.uniform(0, 300)
    while t < 2290:
        v = random.uniform(13, 17) / 60.0          # m per frame
        dur = int(760 / v)
        p = random.choice(protos); o = p.copy(); o.name = "car_%03d" % ci; C_CAR.objects.link(o); ci += 1
        ya, yb = (-60, 700) if dirn > 0 else (700, -60)
        fa, fb = int(t), int(t) + dur
        o.rotation_euler = (0, 0, 0 if dirn > 0 else math.pi)
        o.location = (lx, ya, -0.15); o.keyframe_insert("location", frame=fa)
        o.location = (lx, yb, -0.15); o.keyframe_insert("location", frame=fb)
        for fc in fcurves(o.animation_data.action):
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
        vis(o, max(1, fa), min(fb, 2653)) if fa < 2653 else vis(o, 99999, 99999)
        t += random.uniform(110, 260)
print("CARS", ci, flush=True)
# hide the whole bridge set in the map/tower worlds (and the map in the bridge world)
for o in list(bpy.data.collections["SET_bridge"].all_objects):
    if not (o.animation_data and o.animation_data.action):
        vis(o, 1, 2653)
for o in list(bpy.data.collections["SET_map"].all_objects) + list(C_TW.all_objects):
    vis(o, 2600)

# ---------------- TOWER: 260 smoots + 1 leg ----------------
# a static plank Adam (upright, arms at the sides), stacked head-to-feet on the plinth at the far pin
sc.frame_set(1); ctrl.location = (0, 0, 0); ctrl.rotation_euler = (0, 0, 0)
apply(ADAM, PLANK, None); bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
ev = ADAM_B.evaluated_get(dg); me = bpy.data.meshes.new_from_object(ev, depsgraph=dg)
me.transform(ADAM_B.matrix_world)
vs = np.array([v.co[:] for v in me.vertices]); mn = vs.min(0); mx = vs.max(0)
me.transform(Matrix.Translation(Vector((-(mn[0] + mx[0]) / 2, -(mn[1] + mx[1]) / 2, -mn[2]))))
PH = mx[2] - mn[2]; print("PIECE height", PH, flush=True)
me.name = "smoot_piece"
# leg: keep the right leg below the hip
import bmesh
legme = me.copy(); legme.name = "smoot_leg"; bm_ = bmesh.new(); bm_.from_mesh(legme)
cx = 0.0
kill = [v for v in bm_.verts if v.co.z > 0.86 or v.co.y > 0.02]
bmesh.ops.delete(bm_, geom=kill, context='VERTS'); bm_.to_mesh(legme); bm_.free()
PIECES = []
TB = PINP + Vector((0, 0, 2.0))
N_P = 260
def drop_frame(i):
    if i < 6: return 2975 + i * 26
    u = (i - 6) / (N_P - 6); return int(3131 + 290 * (u ** 0.75))
for i in range(N_P):
    o = bpy.data.objects.new("smoot_%03d" % i, me); C_TW.objects.link(o)
    zf = TB.z + i * PH; fl = drop_frame(i)
    o.location = (TB.x, TB.y, zf + 7.0); o.keyframe_insert("location", index=2, frame=fl - 10)
    o.location = (TB.x, TB.y, zf); o.keyframe_insert("location", index=2, frame=fl)
    for fc in fcurves(o.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = 'QUAD'; kp.easing = 'EASE_IN'
    o.rotation_euler = (0, 0, R(-35))
    vis(o, fl - 10)
    PIECES.append(o)
TOP = TB.z + N_P * PH
leg = bpy.data.objects.new("smoot_leg", legme); C_TW.objects.link(leg)
F_LEG = 3445
leg.rotation_mode = 'XYZ'; leg.rotation_euler = (0, 0, R(-35))
leg.location = (TB.x, TB.y, TOP + 7.0); leg.keyframe_insert("location", frame=F_LEG - 12)
leg.location = (TB.x, TB.y, TOP); leg.keyframe_insert("location", frame=F_LEG)
for ff, ang in ((F_LEG + 6, 4), (F_LEG + 12, -3), (F_LEG + 18, 1.5), (F_LEG + 24, 0)):
    leg.rotation_euler = (R(ang), 0, R(-35)); leg.keyframe_insert("rotation_euler", frame=ff)
vis(leg, F_LEG - 12)
vis_ranges(bpy.data.objects["route"], [(2600, 2946)])
print("TOWER top", TOP, flush=True)
# skyscraper: same height as the stack + leg
sky = bpy.data.objects["skyscraper"]; sk_h = sky.dimensions.z
sky.scale = [ (TOP + 0.95 - PINP.z) / sk_h ] * 3

# ---------------- route draw (S7) ----------------
route = bpy.data.objects["route"]
route.data.bevel_factor_end = 0.0; route.data.keyframe_insert("bevel_factor_end", frame=2700)
route.data.bevel_factor_end = 1.0; route.data.keyframe_insert("bevel_factor_end", frame=2900)

# ---------------- CAMERA (one continuous camera) ----------------
sc.render.motion_blur_position = 'START'
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.sensor_fit = 'AUTO'; cam.data.sensor_width = 36; cam.data.clip_start = 0.02; cam.data.clip_end = 30000
cam.rotation_mode = 'QUATERNION'
CK = []
def ck(f, loc, tgt, lens, roll=0.0, interp='BEZIER'):
    CK.append((f, Vector(loc), Vector(tgt), lens, roll, interp))
def adam_head(f):
    sc.frame_set(f); return ctrl.matrix_world @ Vector((0, 0, 0))
# S1: low behind Adam's feet looking up the sidewalk, then crane up to a high 3/4, then to overhead
ck(1, (3.1, -1.9, 0.8), (0.75, 1.15, 0.6), 28)
ck(150, (3.0, -1.6, 0.85), (0.75, 1.4, 0.65), 28)
ck(300, (-0.6, -4.2, 3.2), (1.0, 2.5, 0.3), 24)
ck(470, (-2.5, -7.5, 8.5), (1.0, 10.0, -0.5), 22)
ck(560, (AX + 0.4, 0.9, 7.0), (AX + 0.4, 0.92, 0), 30)
# S2 overhead, slow rotate, then descend to the head-end chalk line (macro), whip up
ck(700, (AX + 0.45, 1.0, 4.6), (AX + 0.45, 1.02, 0), 32)
ck(820, (AX + 0.55, 1.0, 4.2), (AX + 0.55, 1.02, 0), 32)
ck(900, (AX - 1.5, HEAD_Y - 0.8, 0.55), (AX + 0.45, HEAD_Y + 0.05, 0.0), 40)
ck(943, (AX - 1.2, HEAD_Y - 0.55, 0.45), (AX + 0.5, HEAD_Y + 0.05, 0.0), 45)
ck(972, (AX + 0.5, 1.8, 6.5), (AX + 0.5, 1.82, 0), 30)
# S3 overhead tracking (body vertical in frame, head at top), climbing as the speed ramps
def track_y(f):
    # follow Adam's control (toes) + half a body
    sc.frame_set(f); return ctrl.location.y + 0.9
for ff in list(range(990, F_WHOOSH0, 40)) + [F_WHOOSH0]:
    h = 6.5 + 7.0 * max(0, (ff - 1130)) / max(1, (F_WHOOSH0 - 1130))
    ck(ff, (AX + 0.6, track_y(ff) - 0.3, h), (AX + 0.6, track_y(ff) - 0.28, 0), 30)
ck(F_WHOOSH0 + 30, (AX + 0.6, (KEND - 1) * SM + 0.6, 12.0), (AX + 0.6, (KEND - 1) * SM + 0.62, 0), 30, interp='LINEAR')
ck(F_FINAL, (AX + 0.6, (KEND + 0.2) * SM, 7.5), (AX + 0.6, (KEND + 0.2) * SM + 0.02, 0), 30)
ck(1470, (AX + 0.6, (KEND + 0.3) * SM, 6.5), (AX + 0.6, (KEND + 0.3) * SM + 0.02, 0), 30)
# whip down to curb level at the far end, looking back along the bridge (-Y)
ck(1483, (2.4, END + 2.6, 0.55), (1.45, END - 0.6, 0.1), 30)
# S4: low macro on the painted word, slow arc, then pull back along the curb (looking -Y)
ck(1560, (2.1, END + 2.3, 0.75), (1.5, END - 0.2, 0.15), 30)
ck(1680, (1.0, END + 2.4, 0.8), (1.5, END - 0.2, 0.15), 30)
ck(1745, (0.15, END - 0.2, 2.4), (0.8, END - 22.0, 0.0), 30)
ck(1819, (0.6, END - 12.0, 1.6), (0.9, END - 40.0, 0.0), 30)
# S5: tracking along the curb (-Y), 3/4 low, past the marks; Leo at a different mark each year
for i, mk in enumerate(S5_MARKS):
    f0 = Y_F0 + i * Y_LEN; ym = mk * SM
    ck(f0, (3.0, ym + 3.4, 1.15), (1.0, ym - 0.2, 0.2), 30)
    ck(f0 + Y_LEN - 3, (2.8, ym + 2.6, 1.0), (1.0, ym - 0.4, 0.2), 30)
# S6: over Leo's right shoulder onto the phone; push into the screen
sc.frame_set(2400); bpy.context.view_layer.update()
sh_w = LEO.matrix_world @ LEO.pose.bones["upperarm01.R"].head
scr_c = SCREENS[0].matrix_world.translation.copy(); scr_n = SCREENS[0].matrix_world.to_3x3() @ Vector((0, 0, 1))
ck(2287, (3.6, PHY + 3.6, 1.6), (1.4, PHY - 0.2, 1.1), 30)
ck(2360, sh_w + Vector((0.34, 0.24, 0.26)), scr_c, 40)
ck(2520, sh_w + Vector((0.26, 0.18, 0.22)), scr_c, 45)
# push: end looking straight into the screen, map area (upper part of the screen) filling the frame
scr_up = SCREENS[0].matrix_world.to_3x3() @ Vector((0, 1, 0))
scr_x = SCREENS[0].matrix_world.to_3x3() @ Vector((1, 0, 0))
focus = scr_c + scr_up * 0.018 + scr_x * 0.006
sc.frame_set(2520); cam_ots = sh_w + Vector((0.26, 0.18, 0.22))
pdir = (scr_n * 1.0 + (cam_ots - focus).normalized() * 0.6).normalized()
ck(2600, focus + pdir * 0.20, focus, 45)
ck(2652, focus + pdir * 0.085, focus, 45, interp='LINEAR')
# S7: matched move into the map world (same view of the same map, then the flight along the route)
crop = json.load(open(os.path.join(HERE, "..", "assets", "ui", "screen_crop.json")))
mscale = (crop["cw"] * MAPW / 4096.0) / SW
ccw = Vector((X0 + (crop["cx"] / 4096 - 0.5) * MAPW, (0.5 - crop["cy"] / 4096) * MAPW, 0))
def scr2map(p_w):
    Ms = SCREENS[0].matrix_world.copy(); pl = Ms.inverted() @ p_w
    return ccw + Vector((pl.x, pl.y, pl.z)) * mscale
cam_after = scr2map(focus + pdir * 0.080); foc_after = scr2map(focus)
ck(2653, cam_after, foc_after, 45)
rpts = [Vector(p.co[:3]) for p in route.data.splines[0].points]
def rp(u):
    n = len(rpts) - 1; x = u * n; i = min(int(x), n - 1); t = x - i; return rpts[i].lerp(rpts[i + 1], t)
ck(2700, rp(0.0) + Vector((0, -250, 650)), rp(0.05), 35)
ck(2800, rp(0.45) + Vector((-200, -500, 700)), rp(0.5), 35)
ck(2900, rp(0.95) + Vector((-250, -450, 500)), rp(1.0), 35)
# dive to the far pin -> the tower base on the plinth
ck(2946, PINP + Vector((-25, -55, 18)), PINP + Vector((0, 0, 6)), 28)
# S8: ride up beside the stack; it grows; the skyscraper rises beside it
def top_at(f):
    n = sum(1 for i in range(N_P) if drop_frame(i) <= f); return TB.z + n * PH
ck(2990, PINP + Vector((-3.5, -6.5, 2.8)), PINP + Vector((0, 0, 3.2)), 26)
ck(3100, PINP + Vector((-4.5, -8.5, 11)), PINP + Vector((0, 0, 10.5)), 26)
for ff in range(3160, 3430, 30):
    tz = top_at(ff)
    ck(ff, PINP + Vector((-6, -12, tz + 1.0)), Vector((PINP.x + 3, PINP.y, tz - 1.5)), 26)
ck(3445, PINP + Vector((-7, -13, TOP + 1.5)), Vector((PINP.x + 3, PINP.y, TOP - 0.5)), 26)
ck(3530, PINP + Vector((-16, -32, TOP + 1.5)), Vector((PINP.x + 40, PINP.y + 45, TOP - 6)), 28)
ck(3690, PINP + Vector((-19, -37, TOP + 1.0)), Vector((PINP.x + 40, PINP.y + 45, TOP - 7)), 28)
CK.sort(key=lambda c: c[0])
prevq = None
for f, loc, tgt, lens, roll, interp in CK:
    d = (tgt - loc)
    up = 'Y'
    q = d.to_track_quat('-Z', 'Y')
    if abs(d.normalized().z) < 0.97:
        q = d.to_track_quat('-Z', 'Y')
    if prevq is not None and q.dot(prevq) < 0: q = -q
    prevq = q
    cam.location = loc; cam.rotation_quaternion = q; cam.data.lens = lens
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f)
    cam.data.keyframe_insert("lens", frame=f)
CKF = {c[0]: c[5] for c in CK}
for fc in fcurves(cam.animation_data.action) + fcurves(cam.data.animation_data.action):
    for kp in fc.keyframe_points:
        fr = int(round(kp.co[0]))
        kp.interpolation = CKF.get(fr, 'BEZIER') if CKF.get(fr) != 'LINEAR' else 'LINEAR'
# the matched jump into the map world: same view orientation relative to the screen
c52 = [c for c in CK if c[0] == 2652][0]
q52 = (c52[2] - c52[1]).to_track_quat('-Z', 'Y')
R_s = SCREENS[0].matrix_world.to_3x3().normalized()
q53 = (R_s.inverted() @ q52.to_matrix()).to_quaternion()
sc.frame_set(2700); q70 = cam.rotation_quaternion.copy()
if q53.dot(q70) < 0: q53 = -q53
cam.rotation_quaternion = q53; cam.keyframe_insert("rotation_quaternion", frame=2653)
# keep quaternion continuity for the keys after 2653
prev = q53
for fc_i in range(1):
    pass
# constant step at 2652->2653
for fc in fcurves(cam.animation_data.action):
    for kp in fc.keyframe_points:
        if int(round(kp.co[0])) == 2652: kp.interpolation = 'CONSTANT'

HOLD_F = set()
for i in range(len(YEARS) - 1):
    HOLD_F.add(Y_F0 + i * Y_LEN + Y_LEN - 1); HOLD_F.add(Y_F0 + i * Y_LEN + Y_LEN - 3)
for ob in (LEO, cam, brush2):
    for ad in (ob.animation_data,):
        if ad and ad.action:
            for fc in fcurves(ad.action):
                for kp in fc.keyframe_points:
                    if int(round(kp.co[0])) in HOLD_F: kp.interpolation = 'CONSTANT'
# ---------------- OVERLAYS (camera-parented, scaled with the lens so 1 unit = frame height) ----------------
ov = bpy.data.objects.new("OV_root", None); C_OV.objects.link(ov); ov.parent = cam; ov.location = (0, 0, -1.0)
drv = ov.driver_add("scale")
for i, fc in enumerate(drv):
    d_ = fc.driver; d_.type = 'SCRIPTED'; var = d_.variables.new(); var.name = "lens"; var.type = 'SINGLE_PROP'
    var.targets[0].id_type = 'CAMERA'; var.targets[0].id = cam.data; var.targets[0].data_path = "lens"
    d_.expression = "36/lens"
FB = bpy.data.fonts.load("/usr/share/fonts/opentype/inter/Inter-Black.otf")
def emat(name, col, s=1.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n_ in list(nt.nodes):
        if n_.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n_)
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = col + (1,); em.inputs[1].default_value = s
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs[0]); return m
M_W = emat("ov_white", (1, 1, 1), 1.0); M_SH = emat("ov_shadow", (0.0, 0.08, 0.16), 1.0); M_OR = emat("ov_orange", (1.0, 0.42, 0.0), 1.0)
def otext(name, body, size, x, y, m=M_W, shadow=True, align='CENTER'):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.font = FB; cu.align_x = align; cu.align_y = 'CENTER'
    o = bpy.data.objects.new(name, cu); C_OV.objects.link(o); o.parent = ov; o.location = (x, y, 0); o.data.materials.append(m)
    res = [o]
    if shadow:
        for j, (dx, dy) in enumerate(((0.06, -0.06), (-0.04, -0.04), (0.04, 0.04), (-0.04, 0.04), (0.05, 0.0), (-0.05, 0.0))):
            s = bpy.data.objects.new(name + "_sh%d" % j, cu); C_OV.objects.link(s); s.parent = ov
            s.material_slots[0].link = 'OBJECT'; s.material_slots[0].material = M_SH
            s.location = (x + size * dx, y + size * dy, -0.002); res.append(s)
    return res
def ticker(name, events, size, x, y, m=M_W):
    """events: [(frame, string)] -> one text object per distinct string, shown in turn; last one stays until hidden by (frame, None)"""
    objs = {}
    for i, (f, s) in enumerate(events):
        if s is None: continue
        f_off = events[i + 1][0] if i + 1 < len(events) else None
        if s not in objs: objs[s] = (otext("%s_%d" % (name, len(objs)), s, size, x, y, m), [])
        objs[s][1].append((f, f_off if f_off else 99999))
    for s, (os_, rng) in objs.items():
        for o in os_: vis_ranges(o, rng)
# name tag (S2)
for o in otext("tag_name", "OLIVER SMOOT", 0.055, 0, 0.36, M_OR): vis_ranges(o, [(596, 930)])
for o in otext("tag_sub", "1 SMOOT = 1.70 m", 0.032, 0, 0.30): vis_ranges(o, [(640, 930)])
# S3 counter
ev = [(975, "1"), (CYC[0][0], "2")]
cnt = 2
for fl, kk in CYC[1:]: ev.append((fl, str(kk + 1)))
for i in range(1, 21):
    ff = F_WHOOSH0 + int(1.5 * i); v = int(KFAST + 1 + (KEND - KFAST) * (i / 20) ** 1.4); ev.append((ff, str(v)))
ev.append((F_FINAL, "364.4")); ev.append((1483, None))
ticker("count", ev, 0.085, 0, 0.385)
for o in otext("count_unit", "SMOOTS", 0.034, 0, 0.33): vis_ranges(o, [(975, 1483)])
for o in otext("count_ear", "± 1 EAR", 0.04, 0, 0.285, M_OR): vis_ranges(o, [(F_FINAL + 6, 1483)])
# S5 years
ticker("year", [(Y_F0 + i * Y_LEN, y) for i, y in enumerate(YEARS)] + [(2287, None)], 0.1, 0, 0.36)
# S7 journey distance
ev = [(2700, "0")]
for i in range(1, 25):
    ff = 2700 + int(200 * i / 24); ev.append((ff, "{:,}".format(int(203500 * (i / 24)))))
ev.append((2946, None))
ticker("dist", ev, 0.075, 0, 0.385)
for o in otext("dist_unit", "SMOOTS", 0.034, 0, 0.335): vis_ranges(o, [(2700, 2946)])
for o in otext("dist_approx", "≈", 0.06, -0.21, 0.385): vis_ranges(o, [(2900, 2946)])
# S8 tower counter
ev = []
lastn = 0
for ff in range(2960, 3445, 2):
    n = sum(1 for i in range(N_P) if drop_frame(i) <= ff)
    if n != lastn: ev.append((ff, str(n))); lastn = n
ev.append((F_LEG, "260 + 1 LEG")); ev.append((99990, None))
ticker("tower", ev, 0.075, 0, 0.385)
for o in otext("tower_unit", "SMOOTS", 0.034, 0, 0.335): vis_ranges(o, [(2975, F_LEG)])
for o in C_OV.objects: o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False

# ---------------- finish ----------------
for b in BODIES:
    for m in b.modifiers:
        if m.type == 'ARMATURE': m.show_viewport = True
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("ANIM_SAVED", OUT, flush=True)
