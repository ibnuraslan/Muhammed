"""LakeSword v004: restage the two beats that had no person on screen (person rule: no stretch over 0.7 s without one).

blender -b in.blend --python 20_restage_v004.py -- out.blend

  13-14 (f1218-1452, "What looked like rust was actually part of an ancient leather sheath"):
      v003 was 3.9 s of sword macro with nobody in frame. Now: the same lakeshore spot as shot 08. Dad kneels and the
      girl stands on either side of the crusted sword; a low camera starts at the blade tip and pushes along it while
      the crust turns into tooled leather. Both faces stay in frame; they look at the sword, then at each other.
  17 (f1616-1775, "had somehow remained hidden in the city"):
      v003 showed a sword sinking into an empty lake bed. Now: the warrior stands shin-deep in the shallows by the camp,
      looking out over the lake. The sheathed sword slips off his belt, splashes and settles on the sandy bottom beside
      him; he never notices. The camera pushes from a full shot down to the sword in the clear water, his body above it.

Every other shot keeps its v003 animation and camera. Same 1x timing, same VO frames.
Helpers: pipeline/anim_lib.py + pipeline/hand_poses.py + the v002c shot library (lib_shots.py, copied here).
"""
import sys, os, math
import bpy
from mathutils import Vector, Matrix, Quaternion
from mathutils.noise import noise
V = Vector; R_ = math.radians
HERE = os.path.dirname(os.path.abspath(__file__)); PIPE = os.path.join(HERE, "..", "..", "pipeline")
exec(open(os.path.join(PIPE, "anim_lib.py")).read())
exec(open(os.path.join(PIPE, "hand_poses.py")).read())
OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
def ss(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

# ---- ground heights (same functions as the v002c 02_sets.py that built the terrain)
def lake_h(x, y):
    z = -0.25 + 0.45 * ss((y - 2.5) / 3.5) + 0.05 * max(0.0, y - 6.0) ** 1.1
    z += 0.35 * ss((-y - 45.0) / 8.0) + 0.03 * max(0.0, -y - 53.0)
    return z + 0.025 * noise(V((x * 0.6, y * 0.6, 0.0))) + 0.008 * noise(V((x * 3.1, y * 3.1, 1.0)))
def camp_h(x, y):
    z = -0.4 + 0.5 * ss((y + 1.0) / 3.0) + 0.04 * max(0.0, y - 2.0) ** 1.1
    z += 0.35 * ss((-y - 45.0) / 8.0) + 0.03 * max(0.0, -y - 53.0)
    return z + 0.03 * noise(V((x * 0.5, y * 0.5, 2.0))) + 0.01 * noise(V((x * 2.7, y * 2.7, 3.0)))
def ground_z(x, y):
    if x < 50: return lake_h(x, y)
    if x > 250: return camp_h(x - 300, y)
    return 0.0
GZ = [0.0]

# the rigs already carry their IK controls (built by v002c 03_shots.py): wrap them, never rebuild
def make_human_ctrl(obj): return Rig(obj)
CH = ("Girl", "Dad", "ExpM", "ExpF", "Warrior", "Comp")
RIG = {n: make_human_ctrl(bpy.data.objects[n]) for n in CH}; HUM = {n: Human(RIG[n]) for n in CH}
PARK = {n: V((-400.0 - 10 * i, 0, 0)) for i, n in enumerate(CH)}
exec(open(os.path.join(HERE, "lib_shots.py")).read())

def P2(B, x, y): return V((B[0] + x, B[1] + y))
def stand_feet(n, f, root, yaw, spread=0.0, back=0.0):
    root = V((root[0], root[1], 0.0))
    for s in "LR":
        sx = 1 if s == "L" else -1
        xy = V(root) + rgt(yaw) * (-sx) * (0.11 * HSC[n] + spread) + fwd(yaw) * (0.02 - back * sx * 0.5)
        foot(n, s, f, (xy.x, xy.y, ground_z(xy.x, xy.y) + HUM[n].ankle[s].z), yaw + sx * 6)
HSC = {n: RIG[n].BN["head"].head_local.z / 1.6 for n in CH}
def stand(n, f, pos, yaw, dz=0.0, flex=0.0, spine=(3.0, 0, 0), head=(0, 0), feet=True, side=0.0):
    p = V((pos[0], pos[1], ground_z(pos[0], pos[1]) + HUM[n].root_head.z - 0.01 * HSC[n] + dz))
    body(n, f, p, yaw, flex=flex, spine=spine, head=head, side=side)
    if feet: stand_feet(n, f, pos, yaw)
    return p
def relaxed_arm(n, s, f, yaw, fwd_=0.04, out=0.04, up=0.0, pose="relaxed", swing=0.0):
    sx = 1 if s == "L" else -1; k = HSC[n]
    sh = wpos(n, "upperarm01." + s, f)
    down = V((0, 0, -1)); r = rgt(yaw) * (-sx)
    palm = sh + down * (0.58 * k - up) + r * (0.03 * k + out) + fwd(yaw) * (fwd_ + swing)
    hand(n, s, f, palm, -r, down + fwd(yaw) * 0.15, pole=sh + down * 0.3 * k + r * 0.2 - fwd(yaw) * 0.45, pose=pose)
def arms_relaxed(n, f, yaw, **kw):
    relaxed_arm(n, "L", f, yaw, fwd_=0.04 * HSC[n], out=0.04 * HSC[n], **kw); relaxed_arm(n, "R", f, yaw, fwd_=0.04 * HSC[n], out=0.04 * HSC[n], **kw)

def sword_copy(src, name, f0, f1):
    s0 = bpy.data.objects[src]; o = s0.copy(); o.name = name; o.animation_data_clear(); s0.users_collection[0].objects.link(o)
    sh0 = next(c for c in s0.children); h = sh0.copy(); h.name = name + ".sheath"; h.animation_data_clear(); s0.users_collection[0].objects.link(h)
    h.parent = o; h.matrix_parent_inverse = Matrix()
    for x in (o, h): vis_window(x, f0, f1)
    return o, h
def sword_M(grip, ydir, xdir):
    y = V(ydir).normalized(); x = (V(xdir) - y * V(xdir).dot(y)).normalized(); z = x.cross(y)
    return Matrix.Translation(V(grip)) @ Matrix((x, y, z)).transposed().to_4x4()
def set_M(o, M, f=None):
    o.rotation_mode = 'XYZ'; prev = o.rotation_euler.copy(); o.matrix_world = M
    o.rotation_euler = M.to_euler('XYZ', prev)      # Euler-compatible with the previous key: no long-way-round spin
    if f is not None:
        o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)

CAM = bpy.data.objects["CAM_Film"]; CD = CAM.data
def key_cam(f0, n, keys, fstop):
    """re-key CAM_Film for frames f0..f0+n-1 (keys = [(u, pos, aim, lens)], smoothstep per segment, keyed every frame)"""
    for i in range(n):
        u = i / max(1, n - 1)
        for (u0, c0, a0, l0), (u1, c1, a1, l1) in zip(keys, keys[1:]):
            if u <= u1 or u1 == keys[-1][0]:
                t = ss((u - u0) / max(1e-6, u1 - u0)); break
        c = V(c0).lerp(V(c1), t); aim = V(a0).lerp(V(a1), t); lens = l0 + (l1 - l0) * t
        q = (aim - c).to_track_quat('-Z', 'Y'); f = f0 + i
        CAM.location = c; CAM.rotation_quaternion = q
        CD.lens = lens; CD.dof.focus_distance = (aim - c).length; CD.dof.aperture_fstop = fstop
        CAM.keyframe_insert("location", frame=f); CAM.keyframe_insert("rotation_quaternion", frame=f)
        for p in ("lens", "dof.focus_distance", "dof.aperture_fstop"): CD.keyframe_insert(p, frame=f)
    # keep the quaternion path continuous with the neighbour frames (no long-way-round flips)
    cb = CAM.animation_data.action.layers[0].strips[0].channelbag(CAM.animation_data.action_slot)
    fq = [cb.fcurves.find("rotation_quaternion", index=i) for i in range(4)]
    prev = None
    for f in range(sc.frame_start, sc.frame_end + 1):
        q = Quaternion([fc.evaluate(f) for fc in fq])
        if prev is not None and prev.dot(q) < 0 and f0 <= f < f0 + n:
            for i, fc in enumerate(fq):
                for kp in fc.keyframe_points:
                    if int(round(kp.co.x)) == f: kp.co.y = -q[i]; kp.handle_left.y = kp.handle_right.y = -q[i]
            q = -q
        prev = q
    for fc in cb.fcurves: fc.update()

def catchlight(name, f0, f1):
    """small specular-only point light by the lens so the eyes read (same as the v003 Catch_NN lights)"""
    L = bpy.data.lights.new(name, 'POINT'); L.energy = 3.0; L.shadow_soft_size = 0.02
    lo = bpy.data.objects.new(name, L); sc.collection.objects.link(lo); lo.parent = CAM; lo.location = (0.08, 0.1, 0)
    lo.visible_diffuse = False; lo.visible_transmission = False; lo.visible_volume_scatter = False
    key_vis(lo, 1, False); key_vis(lo, f0, True); key_vis(lo, f1 + 1, False)

def clear_obj_anim(o):
    if o.animation_data: o.animation_data_clear()

# =============================================================================== 13-14: family by the crusted sword
F13, F14E = 1218, 1452
DADK = V((0.12, 5.60)); GIRLS = V((0.10, 4.92))           # 08 spots moved 15-17 cm closer to the sword (faces fit the frame)
yawG, yawD = 180.0, 0.0
for f0, f1 in ((1218, 1290), (1291, 1452)):
    place_rig("Dad", f0, f1, True); place_rig("Girl", f0, f1, True)
# acting: both look down at the crust; on "leather sheath" (14) dad looks up to her, she looks back at him, both back to it
beats = [  # frame, dad head (pitch, yaw), dad lean, girl head (pitch, yaw), girl spine flex
    (1218, (30, 2), 6, (24, 2), 8), (1240, (32, -3), 7, (26, -2), 9), (1262, (31, 3), 8, (25, 3), 9), (1290, (33, 0), 8, (26, 0), 10),
    (1312, (34, 4), 9, (27, 4), 10), (1334, (30, 2), 8, (24, 0), 9), (1352, (12, -2), 6, (8, -4), 7), (1372, (8, 0), 5, (2, -2), 6),
    (1392, (10, 3), 5, (4, 2), 6), (1410, (22, 2), 7, (16, 3), 8), (1430, (31, -2), 8, (25, -1), 9), (1452, (33, 1), 8, (26, 1), 9)]
GZ[0] = ground_z(DADK.x, DADK.y)        # v002c kneel() used ground 0 (knees ~0.19 m inside the shore): kneel on the real ground
for k, (f, hd, ln, hg, sg) in enumerate(beats):
    stand("Girl", f, GIRLS, yawG, spine=(sg, 0, 0), head=hg, dz=0.004 * (k % 2))
    arms_relaxed("Girl", f, yawG)
    kneel("Dad", f, (DADK.x, DADK.y), yawD, lean=ln, spine=(ln + 2, 0, 0), head=hd)
    relaxed_arm("Dad", "L", f, yawD, out=0.06, fwd_=0.06); relaxed_arm("Dad", "R", f, yawD, out=0.06, fwd_=0.06)
GZ[0] = 0.0
# the crusted sword on the grass between them (Sword_Macro carries the crust -> leather morph keyed in v003)
mid = (GIRLS + DADK) / 2; SDIR = V((1.0, 0.22, 0.0)).normalized()
g0 = V((mid.x - 0.34, mid.y - 0.03))
zs = max(lake_h(g0.x + SDIR.x * t, g0.y + SDIR.y * t) for t in (0.0, 0.2, 0.4, 0.6, 0.8))
sm = bpy.data.objects["Sword_Macro"]
SM_M = sword_M(V((g0.x, g0.y, zs + 0.018)), SDIR, V((-SDIR.y, SDIR.x, 0)))
set_M(sm, SM_M)
sc["SWORD13_Z"] = zs
tip = SM_M @ V((0, 0.86, 0))
# camera: raised beside the blade tip, looking down about 30 deg: the blade lies diagonally across the lower frame,
# dad (kneeling) and the girl (standing) on either side with both faces in frame; a slow push while the crust turns to leather
smid = (SM_M @ V((0, 0, 0)) + tip) / 2
c0 = smid + V((1.0, -0.40, 0.86)); a0 = smid + V((-0.05, -0.05, 0.47))
c1 = smid + V((0.90, -0.40, 0.82)); a1 = smid + V((-0.04, -0.06, 0.49))
key_cam(1218, 1452 - 1218 + 1, [(0.0, c0, a0, 22), (1.0, c1, a1, 22)], fstop=11.0)
catchlight("Catch_13", 1218, 1452)

# =============================================================================== 12: both experts' faces in frame
# v003 aimed at x=100.2 with a 38 mm lens: ExpM's head was cut by the right edge on "a thousand years old" (they nod
# to each other). Same camera path, aim centred between them, 30 mm.
key_cam(1061, 1217 - 1061 + 1, [(0.0, V((100.55, -0.55, 1.55)), V((100.25, 1.3, 1.33)), 30), (1.0, V((100.45, -0.4, 1.55)), V((100.25, 1.3, 1.36)), 30)], fstop=8.0)

# =============================================================================== 17: the sword slips off the warrior's belt into the lake
F17, F17E = 1616, 1775
CO = V((300, 0, 0)); P = P2(CO, 0.9, 0.30); yawW = 0.0                 # shin-deep in the camp shallows, facing the lake
D = 1652                                                               # the sword slips here
place_rig("Warrior", F17, F17E, True)
wbeats = [(1616, (2, -18), 0), (1636, (0, -26), 2), (1652, (4, -30), 4), (1670, (2, -20), 2), (1690, (0, -6), 0),
          (1710, (-2, 8), 0), (1730, (0, 16), 1), (1752, (2, 22), 2), (1775, (2, 26), 2)]
for k, (f, hd, sd) in enumerate(wbeats):
    stand("Warrior", f, P, yawW, spine=(3 + (k % 2), 4 * math.sin(k), sd), head=hd, side=sd * 0.5)
    arms_relaxed("Warrior", f, yawW)
# belt sword (bone-parented to root, exactly like 15/16) until it slips
R = RIG["Warrior"]; r = bpy.data.objects["Warrior"]
belt, belt_sh = sword_copy("Sword_Warrior", "Sword_Warrior_17a", F17, D - 1)
rootM = R.BN["root"].matrix_local
hip = V((0.30, 0.13, R.BN["pelvis.L"].head_local.z + 0.02))
Mrest = sword_M(hip, V((0.18, 0.95, -1.0)), V((0, 1, 0.95)))
belt.parent = r; belt.parent_type = 'BONE'; belt.parent_bone = "root"; belt.matrix_parent_inverse = Matrix()
sc.frame_set(F17); bpy.context.view_layer.update()
belt.matrix_world = r.matrix_world @ R.PB["root"].matrix @ rootM.inverted() @ Mrest
bpy.context.view_layer.update()
sc.frame_set(D); bpy.context.view_layer.update()
M_slip = belt.matrix_world.copy()
# the falling sword: Sword_Warrior_17 (re-keyed from scratch)
sw = bpy.data.objects["Sword_Warrior_17"]; swh = bpy.data.objects["Sword_Warrior_17.sheath"]
clear_obj_anim(sw); clear_obj_anim(swh)
for x in (sw, swh): vis_window(x, D, F17E)
g_slip = M_slip.translation.copy(); ax0 = (M_slip.to_3x3() @ V((0, 1, 0))).normalized(); xd0 = M_slip.to_3x3() @ V((1, 0, 0))
rest_dir = V((0.55, -0.83, 0.0)).normalized()                         # lies diagonally toward the camera, to his left
grip_rest = V((P.x + 0.36, P.y - 0.02))
bed = max(camp_h(grip_rest.x - 300 + rest_dir.x * t, grip_rest.y + rest_dir.y * t) for t in (0.0, 0.2, 0.4, 0.6, 0.8))
flat = V((-rest_dir.y, rest_dir.x, 0))
tip_d = g_slip + ax0 * 0.86
fall = [(D, M_slip),
        (D + 6, sword_M(g_slip + V((0.02, 0.0, -0.10)), ax0, xd0)),                                    # slides out of the frog
        (D + 12, sword_M(g_slip + V((0.06, -0.02, -0.24)), (ax0 + V((0.25, -0.15, 0))).normalized(), xd0)),   # tip into the water
        (D + 24, sword_M(V((grip_rest.x - 0.10, grip_rest.y + 0.10, bed + 0.30)), (rest_dir + V((0, 0, -0.9))).normalized(), flat)),
        (D + 44, sword_M(V((grip_rest.x - 0.02, grip_rest.y + 0.02, bed + 0.10)), (rest_dir + V((0, 0, -0.25))).normalized(), flat)),
        (D + 60, sword_M(V((grip_rest.x, grip_rest.y, bed + 0.035)), (rest_dir + V((0, 0, -0.02))).normalized(), flat)),
        (D + 72, sword_M(V((grip_rest.x, grip_rest.y, bed + 0.03)), rest_dir, flat)),
        (F17E, sword_M(V((grip_rest.x, grip_rest.y, bed + 0.03)), rest_dir, flat))]
for f, M in fall: set_M(sw, M, f)
cb = sw.animation_data.action.layers[0].strips[0].channelbag(sw.animation_data.action_slot)
for fc in cb.fcurves:
    if fc.data_path in ("location", "rotation_euler"):
        for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'
# splash rings where the tip breaks the surface (water at z=0)
sc.frame_set(D + 12); bpy.context.view_layer.update()
entry = sw.matrix_world @ V((0, 0.86, 0)); entry.z = 0.004
ring_mat = bpy.data.materials.new("M_Ripple"); ring_mat.use_nodes = True
nt = ring_mat.node_tree; bsdf = nt.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.92, 0.98, 1.0, 1); bsdf.inputs["Roughness"].default_value = 0.3
ring_mat.blend_method = 'BLEND' if hasattr(ring_mat, "blend_method") else None
for i, (fa, life, rmax) in enumerate(((D + 11, 44, 0.55), (D + 17, 40, 0.38), (D + 26, 36, 0.22))):
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.012, major_segments=64, minor_segments=6, location=entry)
    ring = bpy.context.active_object; ring.name = "Ripple17_%d" % i; ring.scale = (1, 1, 0.35)
    for c in ring.users_collection: c.objects.unlink(ring)
    bpy.data.collections["SET_Camp"].objects.link(ring)
    ring.data.materials.append(ring_mat)
    ring.visible_shadow = False
    for f, s in ((fa, 0.03), (fa + life, rmax)):
        ring.scale = (s, s, 0.35 + 0 * s); ring.keyframe_insert("scale", frame=f)
    # thin out as it spreads: minor radius scales with z only, so fade by sinking it under the surface
    ring.location = entry; ring.keyframe_insert("location", frame=fa)
    ring.location = entry - V((0, 0, 0.02)); ring.keyframe_insert("location", frame=fa + life)
    key_vis(ring, 1, False); key_vis(ring, fa, True); key_vis(ring, fa + life, False)
# camera: full shot of him in the shallows -> follows the sword down -> the sword on the sand, his legs and body above it
sc.frame_set(F17); bpy.context.view_layer.update()
gz = camp_h(P.x - 300, P.y)
srest = V((grip_rest.x, grip_rest.y, bed)) + rest_dir * 0.40
c0 = V((P.x + 1.15, P.y - 3.0, 0.95)); a0 = V((P.x + 0.10, P.y, gz + 1.00))
c1 = V((P.x + 1.05, P.y - 2.55, 0.88)); a1 = V((P.x + 0.22, P.y - 0.05, gz + 0.62))
c2 = V((P.x + 1.0, P.y - 2.45, 1.0)); a2 = V((P.x + 0.28, P.y - 0.18, gz + 0.62))
key_cam(F17, F17E - F17 + 1, [(0.0, c0, a0, 28), (0.22, c0.lerp(c1, 0.5), a0.lerp(a1, 0.6), 28), (0.45, c1, a1, 26), (1.0, c2, a2, 24)], fstop=8.0)
catchlight("Catch_17", F17, F17E)

print("RESTAGE13 sword z", round(zs, 3), "tip", tuple(round(x, 2) for x in tip))
print("RESTAGE17 slip", tuple(round(x, 2) for x in g_slip), "rest", tuple(round(x, 2) for x in grip_rest), "bed", round(bed, 3))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED", OUT)
