"""JungleSoldier v003 stage C: the ONE continuous camera (no cuts). Keys every frame from monotone (PCHIP) splines of
position and aim point, level horizon (aim from world up), lens keyed per framing.
blender -b b.blend --python 02c_camera.py -- <out.blend>"""
import bpy, sys, math, os
from mathutils import Vector, Matrix
PIPE = "/home/user/Muhammed/blender/pipeline"
exec(open(PIPE + "/anim_lib.py").read())
HERE = os.path.dirname(os.path.abspath(__file__)); exec(open(HERE + "/lib_anim.py").read())
OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene; O = bpy.data.objects
END = sc.frame_end
# the strand hair is render-only while keying (every frame_set would rebuild ~180k strands); restored before saving
STRANDS = [m for o in bpy.data.objects for m in o.modifiers if o.type == 'CURVES' and m.type == 'NODES']
for m in STRANDS: m.show_viewport = False
def at(obj, f): sc.frame_set(f); return obj.matrix_world.translation.copy()
def hip(rig, f): sc.frame_set(f); A = bpy.data.objects[rig]; return A.matrix_world @ A.pose.bones["upperleg01.L"].head.lerp(A.pose.bones["upperleg01.R"].head, 0.5)
FTR, JET = O["Fighter"], O["Jet"]
V = Vector
K = []   # (frame, cam position, aim point, lens)
def k(f, p, t, lens=28): K.append((f, V(p), V(t), lens))
# B1: under the canopy, straight up at the drop plane and the leaflet storm; fall with the leaflets to him
_s1 = hip("Soldier", 1)
k(1, (_s1.x + 0.75, _s1.y - 0.85, 0.35), (_s1.x - 5, _s1.y + 6, 34), 18)
k(45, (_s1.x + 0.78, _s1.y - 0.95, 0.42), (_s1.x - 5.5, _s1.y + 6, 27), 18)
k(75, (_s1.x + 0.80, _s1.y - 1.00, 0.45), (_s1.x - 5.0, _s1.y + 6, 17), 18)
k(105, (1.10, -0.20, 1.10), (0.60, 2.40, 4.5), 20)
k(145, (0.95, 0.05, 1.20), (0.55, 2.10, 1.30), 24)
k(200, (0.90, 0.20, 1.15), (0.52, 2.05, 1.15), 26)
k(250, (0.85, 0.30, 1.12), (0.50, 2.00, 1.08), 28)
k(300, (0.80, 0.45, 1.05), (0.50, 2.00, 1.05), 30)
k(368, (0.72, 0.75, 0.92), (0.55, 2.10, 1.05), 30)
# B2: the glare, the crumple, the fling onto the leaflet-strewn ground (face kept in frame)
k(430, (0.45, 0.85, 0.92), (0.55, 2.10, 1.08), 30)
k(470, (0.95, 0.50, 1.10), (0.60, 2.00, 0.85), 26)
k(518, (0.90, 0.55, 0.95), (0.70, 1.95, 0.70), 26)
# B3: low angle as he rises and scans the sky, then tracking low beside him into the jungle
k(565, (0.30, 0.70, 1.15), (0.55, 2.10, 1.25), 26)
k(640, (-0.20, 0.30, 1.45), (0.55, 2.15, 1.45), 28)
k(720, (-0.90, 1.00, 1.35), (-0.30, 2.60, 1.20), 28)
k(800, (-1.80, 1.60, 1.35), (-1.40, 3.00, 1.15), 28)
k(880, (-2.00, 1.45, 1.05), (-2.70, 3.10, 0.90), 28)
# B4: crouched at his hideout beside the stolen-rice crate (logo), then the crane up over the canopy and out to the island
k(940, (-2.80, 0.75, 1.05), (-2.80, 3.20, 0.65), 24)
k(1000, (-2.60, 0.65, 1.20), (-2.80, 3.20, 0.70), 24)
k(1035, (-3.20, -1.20, 1.60), (-2.30, 2.70, 0.80), 24)
k(1070, (-2.60, -0.80, 2.60), (-1.35, 0.60, 0.60), 26)
k(1140, (-3.00, -1.60, 5.00), (-1.35, 0.70, 0.60), 24)
k(1195, (-2.20, -2.40, 6.00), (-1.35, 0.60, 0.60), 24)
k(1243, (-1.60, -2.00, 4.50), (-1.40, 0.60, 0.60), 24)
# B5: dive back down to the rock: coconut, the strike, the rice, the roar overhead
k(1262, (-0.90, -0.30, 3.20), (-1.30, 0.40, 0.60), 26)
k(1285, (-0.55, 2.10, 1.25), (-1.35, 0.40, 0.95), 26)
k(1300, (-1.30, 2.00, 1.20), (-1.40, 0.40, 0.95), 26)
k(1318, (-2.35, 0.80, 0.90), (-1.45, 0.70, 0.55), 30)
k(1345, (-2.30, 1.10, 1.00), (-1.40, 0.50, 0.75), 30)
k(1380, (-2.20, 1.60, 1.10), (-1.50, 0.50, 0.80), 28)
k(1420, (-2.40, 1.20, 1.00), (-1.40, 0.50, 0.75), 30)
k(1445, (-1.20, 1.70, 0.95), (-1.40, 0.40, 0.95), 28)
k(1520, (-0.75, 1.55, 0.55), (-1.35, 0.36, 1.15), 26)
# B6: whip up to the fighter screaming over the canopy; he sprints to the tree, back to the trunk
k(1545, (-0.85, 1.70, 0.50), (-1.45, -0.40, 2.10), 22)
k(1585, (-0.80, 1.75, 0.48), (-1.40, -0.60, 2.30), 22)
k(1605, (0.30, 1.50, 0.95), (-1.00, 1.90, 1.20), 24)
k(1645, (1.60, 4.40, 1.50), (-0.30, 4.00, 1.25), 26)
k(1700, (2.20, 4.10, 1.55), (0.35, 5.95, 1.30), 28)
k(1735, (1.70, 4.40, 1.50), (0.15, 6.30, 1.30), 30)
k(1770, (0.35, 5.25, 1.55), (0.00, 6.90, 1.45), 34)
k(1800, (0.75, 5.30, 1.30), (0.00, 6.90, 1.25), 34)
k(1850, (-0.55, 5.35, 1.45), (0.00, 6.90, 1.40), 34)
k(1895, (0.70, 4.90, 1.25), (0.00, 6.90, 1.20), 32)
k(1960, (1.30, 4.60, 0.95), (0.00, 6.80, 0.95), 30)
k(2040, (0.90, 4.00, 1.00), (0.00, 6.80, 0.85), 30)
k(2120, (-0.80, 4.30, 1.00), (0.00, 6.80, 0.85), 30)
k(2200, (-1.10, 5.00, 0.90), (0.00, 6.80, 0.90), 32)
k(2275, (0.25, 3.90, 1.20), (0.00, 6.82, 0.95), 30)
k(2318, (0.20, 5.70, 1.10), (0.00, 6.82, 1.00), 40)
# B9: the commander walks in; the soldier rises and takes his rifle
k(2365, (1.40, 4.70, 1.15), (0.00, 6.75, 0.95), 30)
k(2405, (-0.60, 5.60, 1.05), (0.20, 6.85, 0.75), 30)
k(2432, (-0.95, 6.05, 1.00), (0.35, 6.95, 0.55), 32)
k(2445, (-0.40, 5.20, 1.40), (0.55, 6.50, 1.10), 30)
_h = hip("Soldier", 2475)
k(2475, (_h.x + 1.70, _h.y - 0.90, 1.55), (_h.x, _h.y, 1.15), 28)
k(2540, (2.60, 3.00, 1.60), (1.20, 1.50, 1.40), 26)
k(2600, (1.70, 2.90, 1.55), (1.70, 1.00, 1.45), 26)
# B10: the order, from the rifle-hand (+y) side: his left hand and the rifle face the lens
k(2680, (2.70, 2.90, 1.60), (1.70, 1.00, 1.50), 32)
k(2760, (1.55, 3.10, 1.60), (1.75, 1.00, 1.50), 30)
k(2805, (1.75, 2.95, 1.58), (1.80, 1.00, 1.50), 32)
k(2850, (1.95, 2.90, 1.56), (1.75, 1.00, 1.48), 32)
k(2900, (2.60, 2.60, 1.55), (1.50, 1.00, 1.45), 30)
# B11: the salute seen over the commander's shoulder, then the hand-over from the same (hand) side, start to end
k(2950, (3.30, 1.95, 1.60), (1.25, 1.00, 1.55), 34)
k(2990, (3.25, 2.15, 1.55), (1.25, 1.00, 1.50), 34)
k(3015, (3.10, 2.45, 1.40), (1.75, 1.10, 1.10), 30)
k(3040, (2.90, 2.60, 1.35), (1.75, 1.10, 1.00), 30)
k(3070, (2.00, 2.75, 1.20), (1.72, 1.12, 0.98), 34)
k(3100, (1.80, 2.60, 1.15), (1.72, 1.12, 0.98), 34)
k(3130, (1.85, 2.70, 1.40), (1.55, 1.05, 1.35), 32)
# B12: he turns towards the lens: push in to a medium close-up of his face (relief, tears)
def eyes(f): sc.frame_set(f); A = bpy.data.objects["Soldier"]; return (A.matrix_world @ A.pose.bones["eye.L"].head + A.matrix_world @ A.pose.bones["eye.R"].head) / 2
_e1, _e2, _e3 = eyes(3200), eyes(3270), eyes(END)
k(3200, (1.75, 2.45, 1.50), tuple(_e1), 36)
k(3270, (_e2.x + 0.34, _e2.y + 1.05, _e2.z + 0.02), tuple(_e2), 42)
k(END, (_e3.x + 0.27, _e3.y + 0.80, _e3.z + 0.02), tuple(_e3), 50)
K.sort(key=lambda x: x[0])
fx = [pchip([(f, p[i]) for f, p, t, l in K]) for i in range(3)]
tx = [pchip([(f, t[i]) for f, p, t, l in K]) for i in range(3)]
lx = pchip([(f, l) for f, p, t, l in K])
CAM = sc.camera; CAM.animation_data_clear(); CAM.data.animation_data_clear()
CAM.rotation_mode = 'XYZ'
prev = None
for f in range(1, END + 1):
    p = V([fx[i](f) for i in range(3)]); t = V([tx[i](f) for i in range(3)])
    q = (t - p).to_track_quat('-Z', 'Y'); e = q.to_euler('XYZ', prev) if prev is not None else q.to_euler('XYZ')
    prev = e
    CAM.location = p; CAM.rotation_euler = e
    CAM.keyframe_insert("location", frame=f); CAM.keyframe_insert("rotation_euler", frame=f)
    CAM.data.lens = lx(f); CAM.data.keyframe_insert("lens", frame=f)
# quality bar: shallow focus on the close-ups (focus on the aim point), a rim light behind the subject that follows
# the camera, and a small catchlight above the lens
CAM.data.dof.use_dof = True
RIM = bpy.data.objects.get("RimSpot")
if RIM is None:
    ld = bpy.data.lights.new("RimSpot", 'SPOT'); ld.spot_size = math.radians(55); ld.spot_blend = 0.6; ld.color = (1.0, 0.82, 0.55)
    ld.shadow_soft_size = 0.3; RIM = bpy.data.objects.new("RimSpot", ld); sc.collection.objects.link(RIM)
CL = bpy.data.objects.get("CatchLight")
if CL is None:
    ld = bpy.data.lights.new("CatchLight", 'POINT'); ld.energy = 6.0; ld.shadow_soft_size = 0.04; ld.color = (1.0, 0.97, 0.92)
    CL = bpy.data.objects.new("CatchLight", ld); sc.collection.objects.link(CL); CL.parent = CAM; CL.location = (0, 0.22, 0)
RIM.animation_data_clear(); RIM.data.animation_data_clear()
for f in range(1, END + 1):
    p = V([fx[i](f) for i in range(3)]); t = V([tx[i](f) for i in range(3)]); L = lx(f); dist = (t - p).length
    CAM.data.dof.focus_distance = max(0.3, dist); CAM.data.dof.aperture_fstop = 5.6 if L >= 44 else (2.8 if L >= 34 else (4.5 if L >= 28 else 9.0))
    if dist > 9.0: CAM.data.dof.aperture_fstop = 16.0
    CAM.data.dof.keyframe_insert("focus_distance", frame=f); CAM.data.dof.keyframe_insert("aperture_fstop", frame=f)
    if f % 2 and f != END: continue
    back = (t - p); back.z = 0
    back = back.normalized() if back.length > 1e-4 else V((0, 1, 0))
    RIM.location = t + back * 2.6 + V((0, 0, 1.3)); RIM.rotation_euler = (t - RIM.location).to_track_quat('-Z', 'Y').to_euler()
    RIM.data.energy = 650.0 if dist < 8.0 else 0.0
    RIM.data.volume_factor = 0.0
    RIM.keyframe_insert("location", frame=f); RIM.keyframe_insert("rotation_euler", frame=f); RIM.data.keyframe_insert("energy", frame=f)
for o in (CAM, CAM.data, RIM, RIM.data):
    for fc in iter_fcurves(o.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
sc["CAM_KEYS"] = str([(f, tuple(round(x, 2) for x in p), tuple(round(x, 2) for x in t), l) for f, p, t, l in K])
for m in STRANDS: m.show_viewport = True
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("CAM_OK", OUT, len(K))
