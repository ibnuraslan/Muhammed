"""v205 - director final review of v204 (5 points):
1. no flat on-screen quote text (Quote0/1/2 hidden; the VO + captions carry the line, ear glow shows the voices)
2. no thought-bubble brain above her head (HoloBrain/HoloTumor hidden; hand to temple + worried face stay)
3. hospital exterior: the leaning grey box is replaced by a built hospital (3-storey block + tower, window rows, floor bands,
   glass entrance under a canopy with columns, HOSPITAL lettering, red cross, hedges); camera low and moving (crane/dolly)
4. MAIN's 'found one' cutaway reacts: surprise face, turns toward the scan and the doctor, leans back, camera pushes in
5. ending 43.0-46.53: one continuous push-in onto her face smiling with relief, MAIN beside the bed in frame"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v204_lib import *
from mathutils import Vector as V, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
C_PR = bpy.data.collections['PROPS']
cam = Cam()
def rekey(t0, t1):
    for idb in (cam.cam, cam.aim, cam.cam.data): clear_keys(idb, F(t0), F(t1) - 1)
def mat_rgb(name, rgb, rough=0.5, emit=0.0, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*rgb, 1); b.inputs['Emission Strength'].default_value = emit
    return m
def box(name, loc, size, mat, bevel=0.0):
    me = bpy.data.meshes.new(name)
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); C_PR.objects.link(o); o.location = loc; o.scale = size
    me.materials.append(mat)
    if bevel:
        md = o.modifiers.new('bv', 'BEVEL'); md.width = bevel; md.segments = 2
    return o
def arr(o, count, offset):
    md = o.modifiers.new('arr', 'ARRAY'); md.count = count; md.use_relative_offset = False; md.use_constant_offset = True
    md.constant_offset_displace = tuple(offset[i] / o.scale[i] for i in range(3)); return md
def text_obj(name, body, loc, rot, size, mat):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.size = size; cu.extrude = 0.04
    o = bpy.data.objects.new(name, cu); C_PR.objects.link(o); o.location = loc; o.rotation_euler = rot
    cu.materials.append(mat); return o

# ---- 1 + 2
hide(['Quote0', 'Quote1', 'Quote2', 'HoloBrain', 'HoloTumor'])
wb = bpy.data.objects['Woman_Body']; kb = wb.data.shape_keys.key_blocks
def key_face(f, vals, keys=('brows_sad', 'frown', 'happy', 'smile', 'eyes_wide', 'brows_up', 'surprised', 'blink_L', 'blink_R')):
    for k in keys:
        if k in kb: kb[k].value = vals.get(k, 0.0); kb[k].keyframe_insert('value', frame=f)
def clear_face(body, f0, f1):
    sk = body.data.shape_keys
    for fc in fcurves(sk):
        pts = [k for k in fc.keyframe_points if f0 <= k.co.x <= f1]
        for k in reversed(pts): fc.keyframe_points.remove(k)
# worried face while the voices tell her (26.4-28.0), in place of the bubble
clear_face(wb, F(26.3), F(27.95))
key_face(F(26.3), {'brows_sad': 0.3}); key_face(F(26.6), {'brows_sad': 0.8, 'frown': 0.35}); key_face(F(27.95), {'brows_sad': 0.8, 'frown': 0.35})

# ---- 3 hospital
hide(['Hospital'])
FY = 15.0; CX = 140.0
facade = mat_rgb('Hosp5_Facade', (0.82, 0.83, 0.80), 0.65)
band = mat_rgb('Hosp5_Band', (0.55, 0.60, 0.62), 0.5)
glass = mat_rgb('Hosp5_Glass', (0.10, 0.17, 0.24), 0.08, metal=0.4)
frame_m = mat_rgb('Hosp5_Frame', (0.25, 0.27, 0.29), 0.4, metal=0.6)
blue = mat_rgb('Hosp5_Blue', (0.05, 0.30, 0.55), 0.4, emit=0.6)
red = mat_rgb('Hosp5_Red', (0.85, 0.06, 0.06), 0.4, emit=1.5)
white = mat_rgb('Hosp5_White', (0.95, 0.95, 0.95), 0.4, emit=0.4)
hedge = mat_rgb('Hosp5_Hedge', (0.10, 0.32, 0.10), 0.8)
conc = mat_rgb('Hosp5_Conc', (0.62, 0.62, 0.60), 0.8)
W_, D_, H_ = 34.0, 12.0, 11.4
box('Hosp5_Main', (CX, FY + D_ / 2, H_ / 2), (W_, D_, H_), facade)
box('Hosp5_Tower', (CX, FY + 5 + 5, H_ + 6.5), (15.0, 10.0, 13.0), facade)
box('Hosp5_Roof', (CX, FY + D_ / 2, H_ + 0.15), (W_ + 0.3, D_ + 0.3, 0.3), band)
box('Hosp5_TowerRoof', (CX, FY + 10, H_ + 13.15), (15.3, 10.3, 0.3), band)
for k, z in enumerate((3.8, 7.6)):
    box('Hosp5_Band%d' % k, (CX, FY - 0.06, z), (W_ + 0.1, 0.16, 0.22), band)
for k, z in enumerate((H_ + 4.3, H_ + 8.6)):
    box('Hosp5_TBand%d' % k, (CX, FY + 4.94, z), (15.1, 0.16, 0.22), band)
# window rows (main: 3 floors x 13, skipping the entrance on the ground floor; tower: 3 x 5)
X0 = CX - W_ / 2 + 1.7; STEP = 2.6
for fl, z in enumerate((1.75, 5.65, 9.45)):
    if fl == 0:
        for side, xs, n in (('L', X0, 5), ('R', CX + 4.6, 5)):
            w = box('Hosp5_WinG%s' % side, (xs, FY - 0.03, z), (1.7, 0.08, 1.6), glass); arr(w, n, (STEP, 0, 0))
            fr = box('Hosp5_WinGF%s' % side, (xs, FY - 0.02, z), (1.9, 0.06, 1.8), frame_m); arr(fr, n, (STEP, 0, 0))
    else:
        w = box('Hosp5_Win%d' % fl, (X0, FY - 0.03, z), (1.7, 0.08, 1.9), glass); arr(w, 13, (STEP, 0, 0))
        fr = box('Hosp5_WinF%d' % fl, (X0, FY - 0.02, z), (1.9, 0.06, 2.1), frame_m); arr(fr, 13, (STEP, 0, 0))
for fl, z in enumerate((H_ + 2.2, H_ + 6.5, H_ + 10.8)):
    w = box('Hosp5_TWin%d' % fl, (CX - 5.2, FY + 4.97, z), (1.7, 0.08, 1.9), glass); arr(w, 5, (STEP, 0, 0))
# side wall windows (depth when the camera moves)
for sx, nm in ((-1, 'L'), (1, 'R')):
    w = box('Hosp5_SWin%s' % nm, (CX + sx * (W_ / 2 + 0.01), FY + 1.8, 5.65), (0.08, 1.7, 1.9), glass); arr(w, 4, (0, 2.6, 0))
# entrance: recessed glass doors, canopy on columns, lettering, red cross
box('Hosp5_Recess', (CX, FY + 0.6, 1.6), (6.4, 1.2, 3.2), frame_m)
box('Hosp5_Doors', (CX, FY - 0.02, 1.35), (5.6, 0.06, 2.7), glass)
for k, dx in enumerate((-1.4, 0.0, 1.4)):
    box('Hosp5_DoorMull%d' % k, (CX + dx, FY - 0.06, 1.35), (0.07, 0.06, 2.7), frame_m)
box('Hosp5_Canopy', (CX, FY - 2.2, 3.35), (9.0, 4.4, 0.32), band, bevel=0.03)
box('Hosp5_CanopyEdge', (CX, FY - 4.42, 3.35), (9.05, 0.06, 0.36), blue)
for k, dx in enumerate((-4.0, 4.0)):
    c = bpy.data.meshes.new('col')
    bpy.ops.mesh.primitive_cylinder_add(radius=0.16, depth=3.2, location=(CX + dx, FY - 4.0, 1.6))
    o = bpy.context.object; o.name = 'Hosp5_Col%d' % k
    for cl in list(o.users_collection): cl.objects.unlink(o)
    C_PR.objects.link(o); o.data.materials.append(frame_m)
t = text_obj('Hosp5_Sign', 'HOSPITAL', (CX, FY - 0.08, 4.85), (math.radians(90), 0, 0), 1.25, blue)
t2 = text_obj('Hosp5_Sign2', 'MAIN ENTRANCE', (CX, FY - 4.47, 3.35), (math.radians(90), 0, 0), 0.22, white)
box('Hosp5_CrossV', (CX, FY - 0.10, 8.5 + 0.5), (0.7, 0.12, 2.2), red)
box('Hosp5_CrossH', (CX, FY - 0.10, 9.0), (2.2, 0.12, 0.7), red)
box('Hosp5_CrossT_V', (CX, FY + 4.9, H_ + 11.0), (0.9, 0.12, 2.8), red)
box('Hosp5_CrossT_H', (CX, FY + 4.9, H_ + 11.0), (2.8, 0.12, 0.9), red)
box('Hosp5_Steps', (CX, FY - 0.9, 0.06), (8.0, 1.8, 0.12), conc)
for side in (-1, 1):
    h = box('Hosp5_Hedge%d' % side, (CX + side * 10.6, FY - 0.7, 0.45), (12.0, 0.9, 0.9), hedge, bevel=0.3)
    for k in range(3):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.75, location=(CX + side * (5.8 + k * 4.6), FY - 2.4, 0.75))
        o = bpy.context.object; o.name = 'Hosp5_Bush%d_%d' % (side, k)
        for cl in list(o.users_collection): cl.objects.unlink(o)
        C_PR.objects.link(o); o.data.materials.append(hedge); o.scale = (1.0, 1.0, 1.2)
        bpy.ops.object.shade_smooth() if False else None
# hospital cameras: 21.90-23.15 keep the follow shot (building now in its background);
# 23.15-24.30 low crane: from behind the couple, rising and pushing toward the entrance
rekey(23.15, 24.30)
def ext2(f, u):
    sc.frame_set(f); m_ = (world_bone('Woman_Rig', 'Head') + world_bone('Main_Rig', 'Head')) / 2
    e = ss(u)
    c = V((CX - 1.6 + 1.1 * e, m_.y - 3.4 + 0.5 * e, 0.9 + 1.0 * e))
    a = V((CX - 0.2, FY, 4.2 + 0.6 * e))
    return c, a, 24 + 3 * e
cam.track(23.15, 24.30, ext2)

# ---- 4 MAIN's reaction (33.25-34.0)
M = Actor('Main_Rig', 'MAIN_ROOT.001'); mr = M.root
mb = bpy.data.objects['Main_Body']; mkb = mb.data.shape_keys.key_blocks if mb.data.shape_keys else {}
R0, R1 = F(33.25), F(34.08)
sc.frame_set(R0); upd(); l0 = mr.location.copy(); yaw0 = math.degrees(mr.rotation_euler.z)
hr = M.hips_rest()
def hip_world(loc, yaw):
    return loc + Matrix.Rotation(math.radians(yaw), 3, 'Z') @ V((hr.x, hr.y, 0))
hp0 = hip_world(l0, yaw0)
clear_keys(mr, R0, R1)
for f in range(R0, R1 + 1, 2):
    u = ss((f - (R0 + 6)) / 22.0)
    yaw = yaw0 + 30 * u
    hp = hp0 + V((0.03, -0.10, 0)) * u
    M.key_root(f, hp - Matrix.Rotation(math.radians(yaw), 3, 'Z') @ V((hr.x, hr.y, 0)), yaw)
M.key_root(R1 + 1, l0, yaw0)       # back to the stored placement at the cut
interp_all(mr, 'CONSTANT')
lean(M, R0 + 4, R1, -9, ramp=14, step=2)
if mkb:
    sk = mb.data.shape_keys
    for fc in fcurves(sk):
        pts = [k for k in fc.keyframe_points if R0 <= k.co.x <= R1]
        for k in reversed(pts): fc.keyframe_points.remove(k)
    for f, vals in ((R0, {}), (R0 + 8, {'surprised': 0.9, 'eyes_wide': 0.8, 'brows_up': 0.7}), (R1, {'surprised': 0.75, 'eyes_wide': 0.6, 'brows_up': 0.6, 'brows_sad': 0.3})):
        for k in ('surprised', 'eyes_wide', 'brows_up', 'brows_sad', 'smile', 'happy', 'frown'):
            if k in mkb: mkb[k].value = vals.get(k, 0.0); mkb[k].keyframe_insert('value', frame=f)
    for k in ('surprised', 'eyes_wide', 'brows_up', 'brows_sad', 'smile', 'happy', 'frown'):
        if k in mkb: mkb[k].value = 0.0; mkb[k].keyframe_insert('value', frame=R1 + 1)
# camera: push in on his face as he turns
sc.frame_set(F(33.6)); upd(); mh = world_bone('Main_Rig', 'Head') + V((0, 0, 0.04))
sc.frame_set(R0); c_old = cam.cam.matrix_world.translation.copy()
rekey(33.25, 34.08)
cam.shot(33.25, 34.08, c_old, c_old.lerp(mh, 0.28), mh + V((0, 0, -0.12)), mh + V((0, 0, -0.05)), 40, 46)

# ---- 5 ending: push-in onto her smiling face, MAIN in frame
E0, E1 = F(43.0), F(46.53)
sc.frame_set(F(45.0)); upd()
wh = world_bone('Woman_Rig', 'Head'); mh = world_bone('Main_Rig', 'Head'); mhip = world_bone('Main_Rig', 'Hips')
side = V((wh.x - mhip.x, wh.y - mhip.y, 0)).normalized()          # from MAIN across her
rekey(43.0, 46.6)
c0 = wh + side * 1.55 + V((0, 0, 0.95)) + V((0.35, 0, 0)); c1 = wh + side * 0.62 + V((0, 0, 0.40)) + V((0.12, 0, 0))
a0 = wh.lerp(mh, 0.45) + V((0, 0, -0.10)); a1 = wh.lerp(mh, 0.16) + V((0, 0, 0.02))
cam.shot(43.0, 46.53, c0, c1, a0, a1, 28, 36, last=True)
clear_face(wb, E0 - 6, E1)
key_face(E0 - 6, {})
key_face(F(43.4), {'blink_L': 0.0, 'blink_R': 0.0})
key_face(F(44.2), {'happy': 0.55, 'smile': 0.3, 'brows_up': 0.25})
key_face(F(45.2), {'happy': 0.85, 'smile': 0.45, 'brows_up': 0.3})
key_face(E1, {'happy': 0.85, 'smile': 0.45, 'brows_up': 0.3})
cam.linear()
bpy.ops.wm.save_mainfile(compress=True)
print('PATCH11 DONE', 'side', side, 'mkb', bool(mkb))
