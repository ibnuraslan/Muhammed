"""v202 director-review fixes, applied to the packed v201 file (v201 + review patches 1-2):
1. MRI 30.4-34.9 s: four held shots joined by hard cuts (no swings over bare walls): bore -> MAIN with the scan monitor in the
   room -> MAIN reaction close -> scan close-up only 34.2-34.9 s (0.7 s).
2. Recovery bed: the blanket starts at her hips (elbows/forearms rest on her above it, not through it), a raised fold over her
   feet (toes no longer poke through), hands lowered onto her, body raised 3 cm off the mattress/pillow.
3. Ending 44.4-46.5 s: slow push-in on the woman and MAIN instead of the static wide.
blender -b WTF-015_v202_60fps.blend --python review_patch3_v202.py   (saves in place)"""
import bpy
from mathutils import Vector as V
sc = bpy.context.scene
FPS = 60
def F(t): return 1 + round(t * FPS)
def fcurves(o):
    a = o.animation_data.action
    if hasattr(a, 'fcurves'):
        return list(a.fcurves)
    out = []
    for l in a.layers:
        for s in l.strips:
            for cb in s.channelbags: out += list(cb.fcurves)
    return out
def ss(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t

# ---------- 2. recovery bed
root = bpy.data.objects['WOMAN_ROOT']
for fc in fcurves(root):
    if fc.data_path == 'location' and fc.array_index == 2:
        for k in fc.keyframe_points:
            if k.co.x >= F(34.9) - 2 and k.co.y > 0.5:
                k.co.y += 0.03; k.handle_left.y += 0.03; k.handle_right.y += 0.03
for side in 'LR':
    t = bpy.data.objects['W_IKT_' + side]
    for fc in fcurves(t):
        if fc.data_path != 'location': continue
        for k in fc.keyframe_points:
            f = k.co.x
            if f < F(34.9) - 2: continue
            if side == 'R' and f > F(43.3) + 0.5: continue          # the wave keys stay
            if fc.array_index == 2: k.co.y = 0.875; k.handle_left.y = 0.875; k.handle_right.y = 0.875
bl = bpy.data.objects['Blanket']; mw = bl.matrix_world
for v in bl.data.vertices:
    w = mw @ v.co
    if w.x < 240.31: v.co.x += 0.27       # head end of the blanket moves down to her hips (mesh is in world coords: location baked)
    w = mw @ v.co
    if v.co.z > 0 and w.x > 240.30:
        v.co.z += 0.17 * ss((w.x - 240.30) / 0.28)
bl.data.update()

# ---------- camera helpers
cam = sc.camera
aim = [c.target for c in cam.constraints if c.type == 'TRACK_TO'][0]
def put(f, cl, al, lens):
    cam.location = cl; cam.keyframe_insert('location', frame=f)
    aim.location = al; aim.keyframe_insert('location', frame=f)
    cam.data.lens = lens; cam.data.keyframe_insert('lens', frame=f)
def shot(t0, t1, c0, c1, a0, a1, l0, l1, last=False):
    f0, f1 = F(t0), F(t1)
    for f in range(f0, f1 + (1 if last else 0)):
        u = ss((f - f0) / max(1, f1 - f0))
        put(f, c0.lerp(c1, u), a0.lerp(a1, u), lerp(l0, l1, u))

mrig = bpy.data.objects['Main_Rig']
sc.frame_set(F(32.0)); bpy.context.view_layer.update()
MH = mrig.matrix_world @ mrig.pose.bones['mixamorig:Head'].head
SCR = V((201.9, 2.33, 1.6))
print('MH', MH)
# ---------- 1. MRI 30.4-34.9
shot(30.40, 31.00, V((200.1, -0.25, 1.60)), V((200.0, -0.12, 1.56)), V((198.9, 1.0, 1.05)), V((198.9, 1.0, 1.05)), 28, 29)
TW = (MH + SCR) / 2 + V((0, 0, -0.05))
shot(31.00, 33.25, V((202.15, -1.55, 1.62)), V((202.2, -1.05, 1.62)), TW, TW + V((0.0, 0, 0.0)), 24, 26)
shot(33.25, 34.20, V((202.65, 2.0, 1.66)), V((202.55, 2.0, 1.66)), MH + V((0, 0, -0.06)), MH + V((0, 0, -0.06)), 32, 34)
shot(34.20, 34.90, V((201.9, 1.15, 1.62)), V((201.9, 0.95, 1.62)), SCR + V((0, 0, 0.08)), SCR + V((0, -0.3, 0.10)), 34, 32)
# ---------- 3. ending push-in (44.4 pose is the v201 wide)
shot(44.40, 46.50, V((240.2, -2.40, 1.80)), V((239.95, -1.35, 1.58)), V((239.9, 1.2, 1.15)), V((239.75, 1.25, 1.10)), 24, 27, last=True)
for idb in (cam, aim, cam.data):
    for fc in fcurves(idb):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
bpy.ops.wm.save_mainfile()
print('PATCHED3')
