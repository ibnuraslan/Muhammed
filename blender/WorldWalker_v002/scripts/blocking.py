"""WorldWalker v001: blocking board for the scene plan (one still per beat moment, 270x480).
blender -b world.blend --python blocking.py -- <out_dir>"""
import bpy, sys, os, math
from mathutils import Vector, Matrix, Quaternion
PIPE = "/home/user/Muhammed/blender/pipeline"; HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(PIPE + "/anim_lib.py").read()); exec(open(PIPE + "/hand_poses.py").read()); exec(open(HERE + "/lib_anim.py").read())
exec(open(HERE + "/lib_world.py").read())
OUTD = sys.argv[sys.argv.index("--") + 1]; os.makedirs(OUTD, exist_ok=True)
def log(*a): print("LOG", *a)
O = bpy.data.objects; sc = bpy.context.scene
W_ = O["WORLD"]; CAM = O["CAM_Film"]; SUN = O["Sun"]
CTRL = {}; HUM = {}
for n in ("WalkA", "WalkB", "WalkC", "WalkS", "Guard1", "Guard2"):
    CTRL[n] = make_human_ctrl(O[n]); add_hand_limits(O[n]); HUM[n] = Human(CTRL[n])
exec(open(HERE + "/lib_story.py").read())
def ground_z(x, y): return drop(x, y)
def show_only(names, f):
    for n in CTRL:
        for o in [O[n]] + list(O[n].children):
            o.hide_render = n not in names
for n in ("SupportBoat", "Machete", "Rucksack_src", "Logo_Rucksack", "Logo_Boat") + tuple(o.name for o in O if o.name.startswith("Dust_")):
    O[n].hide_render = True
def look(pos, tgt, up=Vector((0, 0, 1))):
    z = (pos - tgt).normalized(); x = up.cross(z).normalized(); y = z.cross(x)
    M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = pos; return M
def set_site(s): W_.matrix_world = FR[s].inverted()
def sun_from(d): SUN.matrix_world = look(Vector(d).normalized() * 10, Vector((0, 0, 0)))
def pose_stand(n, f, x, y, yaw, flex=4.0, arms=(0.06, -0.06)):
    H = HUM[n]; c = CTRL[n]
    stand(H, c, f, Vector((x, y, drop(x, y))), yaw, flex=flex)
    fs(f)
    for s_, sw in zip("LR", arms): hang_hand(c, s_, f, swing=sw, bend=0.2)
def stride(n, f, x, y, yaw, ph=0.0):
    H = HUM[n]; c = CTRL[n]
    H.key_root(f, Vector((x, y, drop(x, y) + H.root_head.z - 0.03)), yaw=yaw, flex=3)
    fw = yaw_dir(yaw); lf = Vector((-fw.y, fw.x, 0))
    pts = {}
    for s_, sg, adv in (("L", 1, 0.28), ("R", -1, -0.28)):
        a_ = c.BN["foot." + s_].head_local; p = Vector((x, y, 0)) + lf * sg * 0.1 + fw * adv * math.cos(ph)
        pts[s_] = Vector((p.x, p.y, drop(p.x, p.y) + a_.z))
    plant_feet(c, f, pts, yaw); fs(f)
    for s_, sw in zip("LR", (-0.12, 0.12)): hang_hand(c, s_, f, swing=sw * math.cos(ph), bend=0.25)
def rucksack(n, f):
    bp = O["Rucksack_src"]; bp.hide_render = False; lg = O["Logo_Rucksack"]; lg.hide_render = False
    fs(f); M = W(O[n], "spine03")
    back = -(M.to_3x3() @ Vector((0, 0, 1))).normalized()
    up = (M.to_3x3() @ Vector((0, 1, 0))).normalized()
    hd = Wh(O[n], "spine03")
    fwd = (Wh(O[n], "eye.L") - Wh(O[n], "head")); fwd.z = 0; fwd.normalize()
    pos = hd - fwd * 0.22 + Vector((0, 0, -0.32))
    Z = Vector((0, 0, 1)); Y = -fwd; X = Y.cross(Z)
    bp.matrix_world = Matrix((X, Y, Z)).transposed().to_4x4() @ Matrix.Identity(4); bp.matrix_world.translation = pos
    lg.matrix_world = Matrix((X, -Z, Y)).transposed().to_4x4(); lg.matrix_world.translation = pos - fwd * 0.23 + Vector((0, 0, 0.36))
    lg.rotation_euler.rotate_axis('X', 0)
sc.render.resolution_x, sc.render.resolution_y = 270, 480; sc.cycles.samples = 12
shots = []
def shot(tag, f, site, cam, tgt, sun, who, setup):
    shots.append((tag, f, site, cam, tgt, sun, who, setup))
F = 1
# 1a boot stomp
shot("01_B1a_f0030", 30, "CHILE", (0.55, -0.75, 0.16), (0.0, 0.05, 0.12), (1, -1, 1.2), ["WalkA"], lambda f: stride("WalkA", f, 0.0, -0.05, 180, 0.0))
shot("02_B1b_f0150", 150, "CHILE", (0.5, -1.2, 1.25), (0.0, 2.0, 1.05), (1, -1, 1.4), ["WalkA"], lambda f: (stride("WalkA", f, 0.0, 1.4, 180, 1.0), rucksack("WalkA", f)))
shot("03_B1b_f0215", 215, "CHILE", (6.0, -14.0, 40.0), (0.0, 6.0, 0.0), (1, -1, 2), ["WalkA"], lambda f: stride("WalkA", f, 0.0, 3.0, 180, 1.0))
shot("04_B1c_f0280", 280, None, None, None, None, [], None)
shot("05_B1d_f0400", 400, "JUNGLE", (0.0, -40.0, 9.0), (0.0, -24.0, 0.0), (1, -1, 2), [], None)
shot("06_B2_f0540", 540, "JUNGLE", (2.1, -2.8, 1.45), (0.0, -1.1, 1.25), (1, -1, 1.6), ["WalkA"], lambda f: pose_stand("WalkA", f, 0.0, -1.7, 180, arms=(0.05, 0.25)))
shot("07_B3_f0760", 760, "BERING", (2.4, -7.8, 0.7), (0.0, -5.6, 1.0), (1, -1, 1.2), ["WalkB"], lambda f: stride("WalkB", f, 0.0, -5.8, 180, 0.0))
shot("08_B4_f0960", 960, "BERING", (1.5, 3.4, 1.65), (0.0, 1.2, 1.25), (1, 1, 1.5), ["WalkB", "Guard1", "Guard2"],
     lambda f: (pose_stand("WalkB", f, 0.0, 1.2, 180), pose_stand("Guard1", f, 0.62, 1.35, 270 - 30), pose_stand("Guard2", f, -0.62, 1.35, 90 + 30)))
shot("09_B5_f1300", 1300, "BERING", (1.0, 0.0, 0.55), (0.0, 1.35, 0.2), (1, -1, 1.0), [], None)
shot("10_B6_f1700", 1700, "BERING", (1.1, 0.1, 0.7), (0.1, 1.3, 0.35), (1, -1, 1.3), ["WalkC"], lambda f: stride("WalkC", f, 0.0, 1.0, 180, 0.0))
shot("11_B7_f2150", 2150, "CASPIAN", (1.3, -3.2, 0.7), (0.4, 0.4, 0.0), (1, -1, 1.3), ["WalkS"], None)
shot("12_B7_f2300", 2300, "CASPIAN", (0.6, -1.4, -1.3), (0.0, 0.6, -0.25), (1, -1, 1.3), ["WalkS"], None)
shot("13_B8_f2800", 2800, None, None, None, None, [], None)
shot("14_B9_f3150", 3150, "EUROPE", (-1.0, -1.7, 1.75), (0.6, 9.0, 1.3), (1, -1, 1.3), ["WalkC"], lambda f: pose_stand("WalkC", f, 0.0, 0.0, 180))
# the swimmer pose (blocking): face down at the surface, one arm forward
def swimmer(f):
    H = HUM["WalkS"]; c = CTRL["WalkS"]
    for s_ in "LR":
        for con in O["WalkS"].pose.bones["lowerleg02." + s_].constraints: con.influence = 0.0
    H.key_root(f, Vector((0.0, 0.0, -0.12)), yaw=180, flex=88); fs(f)
    sh = Wh(O["WalkS"], "upperarm01.R"); HUM["WalkS"].key_hand("R", f, sh + Vector((0.0, 0.55, -0.05)), Vector((0, 1, -0.2)), Vector((0, 0, -1)))
    sh = Wh(O["WalkS"], "upperarm01.L"); HUM["WalkS"].key_hand("L", f, sh + Vector((0.08, -0.35, -0.35)), Vector((0, -1, -0.3)), Vector((1, 0, 0)))
for k, (tag, f, site, cam, tgt, sun, who, setup) in enumerate(shots):
    f = 1000 + k * 10      # posing scratch frames (blocking only)
    sc.frame_set(f)
    show_only(who, f)
    O["Rucksack_src"].hide_render = True; O["Logo_Rucksack"].hide_render = True; O["SupportBoat"].hide_render = True
    if setup: setup(f)
    if "WalkS" in who:
        swimmer(f)
        bt = O["SupportBoat"]; bt.hide_render = False; bt.matrix_world = Matrix.Translation((2.4, 0.6, -0.15)) @ Matrix.Rotation(math.radians(0), 4, 'Z')
        lg = O["Logo_Boat"]; lg.hide_render = False; lg.matrix_world = Matrix.Translation((1.62, 0.4, 0.33)) @ Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Rotation(math.radians(-90), 4, 'Y')
    else:
        O["Logo_Boat"].hide_render = True
    sc.frame_set(f)
    if site is None:
        W_.matrix_world = Matrix.Identity(4)
        if tag.startswith("04"):
            p = nvec(-5, -75) * 150; CAM.matrix_world = look(p, Vector((0, 0, 0)), Vector((0, 0, 1)))
            O["RouteLine"].data.bevel_factor_end = 0.0; O["GhostLine"].data.bevel_factor_end = 1.0
        else:
            p = nvec(55, -60) * 150; CAM.matrix_world = look(p, Vector((0, 0, 0)), Vector((0, 0, 1)))
            O["RouteLine"].data.bevel_factor_end = 1.0; O["GhostLine"].data.bevel_factor_end = 0.0
        SUN.matrix_world = look(p.normalized() * 10 + Vector((0, 0, 4)), Vector((0, 0, 0)))
    else:
        set_site(site); O["RouteLine"].data.bevel_factor_end = 1.0; O["GhostLine"].data.bevel_factor_end = 0.0
        CAM.matrix_world = W_.matrix_world @ FR[site] @ Matrix.Identity(4)
        CAM.matrix_world = look(Vector(cam), Vector(tgt))
        sun_from(sun)
    sc.render.filepath = os.path.join(OUTD, tag + ".png"); bpy.ops.render.render(write_still=True)
    print("SHOT", tag)
