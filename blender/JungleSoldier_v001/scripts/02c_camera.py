"""JungleSoldier v001 stage C: the ONE continuous camera (no cuts). Keys every frame from monotone (PCHIP) splines of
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
def at(obj, f): sc.frame_set(f); return obj.matrix_world.translation.copy()
FTR, JET = O["Fighter"], O["Jet"]
V = Vector
K = []   # (frame, cam position, aim point, lens)
def k(f, p, t, lens=28): K.append((f, V(p), V(t), lens))
# B1: under the canopy, straight up at the drop plane and the leaflet storm; fall with the leaflets to him
k(1, (1.3, 0.1, 0.45), (-6, 5, 40), 18)
k(70, (1.2, 0.0, 0.7), (6, 4, 36), 18)
k(140, (1.1, -0.4, 1.4), (4, 4, 14), 22)
k(200, (0.95, -0.1, 1.5), (0.6, 2.0, 2.0), 26)
k(250, (0.80, 0.45, 1.30), (0.55, 2.0, 1.10), 30)
k(300, (0.72, 0.85, 1.22), (0.55, 2.05, 1.02), 34)
k(368, (0.66, 1.05, 1.24), (0.52, 2.10, 1.13), 38)
# B2: the glare, the crumple, the fling onto the leaflet-covered ground
k(430, (0.36, 1.12, 1.22), (0.55, 2.10, 1.12), 38)
k(470, (0.95, 0.95, 0.95), (0.70, 1.90, 0.60), 32)
k(518, (0.85, 1.05, 0.45), (0.95, 1.80, 0.10), 30)
# B3: low angle as he rises and scans the sky, then tracking low beside him into the jungle
k(565, (0.25, 0.85, 0.40), (0.55, 2.10, 1.00), 24)
k(640, (-0.20, 0.25, 0.95), (0.55, 2.15, 1.50), 26)
k(720, (-0.70, 0.75, 0.70), (-0.30, 2.60, 1.00), 26)
k(800, (-1.40, 1.20, 0.85), (-1.40, 3.00, 1.05), 26)
k(880, (-2.00, 1.45, 1.05), (-2.30, 3.05, 0.95), 28)
# B4: crouched at his hideout beside the stolen-rice crate (logo), then the crane up over the canopy and out to the island
k(940, (-2.55, 1.25, 1.00), (-2.75, 3.20, 0.75), 28)
k(1000, (-2.20, 1.05, 1.25), (-2.75, 3.20, 0.80), 28)
k(1070, (-2.00, 0.40, 3.20), (-2.50, 3.10, 0.70), 26)
k(1140, (-1.20, -2.50, 11.0), (-1.80, 4.00, 0.50), 24)
k(1200, (0.00, -6.00, 21.0), (0.00, 40.0, 12.0), 24)
k(1243, (0.00, -6.50, 22.0), (8.00, 70.0, 14.0), 24)
# B5: dive back down to the rock: coconut, the strike, the rice, the roar overhead
k(1285, (-1.25, 2.35, 1.45), (-1.30, 0.75, 0.80), 28)
k(1318, (-1.12, 1.85, 0.62), (-1.32, 1.00, 0.40), 30)
k(1350, (-0.95, 2.00, 0.85), (-1.35, 0.80, 0.60), 28)
k(1410, (-0.95, 2.20, 1.20), (-1.70, 0.70, 0.65), 26)
k(1460, (-0.80, 1.90, 0.90), (-1.40, 0.60, 0.95), 28)
k(1520, (-0.60, 1.55, 0.45), (-1.30, 0.55, 1.20), 26)
# B6: whip up to the fighter screaming over the canopy; he sprints to the tree, back to the trunk
k(1560, (-0.55, 1.45, 0.50), (-12, 10, 24), 20)
k(1600, (-0.45, 1.40, 0.60), (22, 3, 22), 20)
k(1645, (0.40, 2.20, 1.20), (-0.50, 4.20, 1.10), 26)
k(1700, (0.60, 4.30, 1.40), (0.00, 6.80, 1.30), 28)
k(1770, (0.35, 5.25, 1.55), (0.00, 6.90, 1.45), 34)
k(1850, (-0.40, 5.45, 1.60), (0.00, 6.90, 1.50), 34)
k(1910, (0.00, 3.00, 2.50), (0.00, 6.50, 6.00), 24)
# the rise up into the sky, after the fighter (clear of the crown)
def ftr(f, off): return at(FTR, f) + V(off)
E2 = r'''
'''
k(1940, (0.0, -3.0, 20.0), tuple(at(FTR, 1940)), 26)
for f, off in ((1969, (-18, -26, 6)), (2000, (-16, -22, 5)), (2030, (-10, -16, 3))):
    k(f, tuple(ftr(f, off)), tuple(at(FTR, f) + V((0, 0, 0))), 30)
# B7: through the cloud bank: in goes the fighter, out comes the jet (camera passes through the cloud: ~12 frames of white)
k(2052, tuple(at(FTR, 2046) + V((-2, -3, 0))), tuple(at(FTR, 2046) + V((0, 30, 0))), 30)
for f, off in ((2075, (8, -20, 4)), (2110, (14, -18, 6)), (2140, (10, -16, 8)), (2168, (4, -18, 10))):
    k(f, tuple(at(JET, f) + V(off)), tuple(at(JET, f)), 32)
# B8: the jet dives over the island; the camera dives with it to the clearing: thirty years under the same tree
k(2205, (-10, 150, 70), tuple(at(JET, 2205)), 28)
k(2240, (0.0, -3.0, 9.0), tuple(at(JET, 2240)), 22)
k(2275, (0.25, 3.20, 1.40), (0.00, 6.80, 0.90), 28)
k(2318, (0.20, 5.40, 1.05), (0.00, 6.82, 0.88), 36)
# B9: the commander walks in; the soldier rises and takes his rifle
k(2365, (1.40, 4.70, 1.15), (0.00, 6.75, 0.95), 30)
k(2420, (1.90, 5.60, 1.05), (0.60, 6.70, 0.80), 30)
k(2470, (3.10, 3.20, 1.60), (4.60, -0.80, 1.45), 28)
k(2540, (1.00, -1.30, 1.60), (1.80, 1.40, 1.40), 26)
k(2600, (1.85, -0.90, 1.55), (1.85, 1.00, 1.45), 26)
# B10: the order
k(2680, (3.30, -0.30, 1.60), (1.25, 1.00, 1.55), 38)
k(2760, (-0.55, 0.35, 1.60), (2.45, 1.00, 1.52), 38)
k(2840, (-0.40, 1.80, 1.60), (2.45, 1.00, 1.50), 38)
k(2900, (1.85, -0.75, 1.50), (1.85, 1.00, 1.40), 28)
# B11: the salute, the hand-over
k(2950, (2.80, 0.20, 1.65), (1.25, 1.00, 1.60), 40)
k(3020, (1.85, -0.95, 1.35), (1.85, 1.10, 1.20), 28)
k(3080, (1.70, 0.05, 1.25), (1.75, 1.15, 1.10), 34)
k(3118, (1.90, -0.35, 1.45), (1.85, 1.00, 1.40), 30)
# B12: relief, then out of the jungle together; the camera cranes up and back
k(3170, (2.70, 0.30, 1.65), (1.25, 1.00, 1.58), 40)
k(3240, (3.20, -0.60, 1.60), (1.60, 0.60, 1.50), 30)
k(3300, (5.00, -2.40, 1.70), (3.00, -0.50, 1.50), 28)
k(END, (8.20, -4.80, 3.80), (5.80, -2.10, 1.40), 26)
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
for o in (CAM, CAM.data):
    for fc in iter_fcurves(o.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
sc["CAM_KEYS"] = str([(f, tuple(round(x, 2) for x in p), tuple(round(x, 2) for x in t), l) for f, p, t, l in K])
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("CAM_OK", OUT, len(K))
