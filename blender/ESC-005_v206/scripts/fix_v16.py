"""v16 patch (ESC-005_v206), director final review of v205. Applied after fix_v13/14/15.
1 no rings: the queue ribbon and every route trail are drawn ON the globe surface (r 6.03, was 6.2-7.6 m: they floated
  as rings), thin glowing lines.
2 no pictogram signs: the six numbered stands are removed; the 3D people carry the story: pregnant woman | woman with
  her baby | child | teen | young man | grown woman with her own baby (gen_figures.py, ages set here).
3 globe-only stretch 53.5-56 s: back to MAIN within 1 s (new close-up f3336-3376; the S8 close-up starts f3261).
4 MAIN acts in the terminal close-ups and the finale: checks his watch, sighs, gestures down the line (arm IK keyed).
5 the road at 41 s cuts to MAIN at the tail from f2459 (was f2501).
blender -b v12.blend --python fix_v13.py --python fix_v14.py --python fix_v15.py --python fix_v16.py -- OUT.blend"""
import bpy, sys, math
from mathutils import Vector, Matrix
sc = bpy.context.scene; cam = sc.camera; R = bpy.data.objects['Main_Rig']
def fcs(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    a = ad.action
    try: return list(a.fcurves)
    except Exception: pass
    out = []
    for l in a.layers:
        for s in l.strips:
            for cb in s.channelbags: out += list(cb.fcurves)
    return out
# ---- 1 surface paths
for o in bpy.data.objects:
    if o.type == 'CURVE' and (o.name == 'QueueRibbon' or o.name.startswith('Trail')):
        for s in o.data.splines:
            for p in s.points:
                v = Vector(p.co[:3]); r = v.length
                if r > 1e-6: v *= 6.03 / r; p.co = (*v, p.co[3])
        o.data.bevel_depth = min(o.data.bevel_depth, 0.028)
print('V16 paths on the surface')
# ---- 2 remove the pictogram stands
for g in range(1, 7):
    st = bpy.data.objects.get(f'Stand{g}')
    for ob in ([st] + list(st.children_recursive) if st else []) + [bpy.data.objects.get(f'StandSlot{g}')]:
        if not ob: continue
        if ob.animation_data: ob.animation_data_clear()
        ob.hide_render = True; ob.hide_viewport = True
# ages across the line (objects made by gen_figures.py)
def setfig(n, data_obj=None, scale=None, loc=None):
    o = bpy.data.objects.get(n)
    if not o: return
    if scale: o.scale = (scale,) * 3
    if loc: o.location = Vector(loc)
setfig('Gen2_Kid', scale=0.62, loc=(-3.2, 4.68, 0))       # baby/toddler beside its mother
setfig('Gen4_Kid', scale=1.55)                            # teen (KidTee scaled to ~1.5 m)
setfig('Gen6_Kid', scale=0.62, loc=(-8.2, 4.68, 0))
g3 = bpy.data.objects.get('Gen3_Man')                     # gen 3 = the child itself
if g3:
    ko = bpy.data.objects['Gen2_Kid']
    g3.data = ko.data; g3.scale = (1.0,) * 3
    for i, sl in enumerate(g3.material_slots): sl.link = 'OBJECT'
    for i, sl in enumerate(ko.material_slots):
        if i < len(g3.material_slots): g3.material_slots[i].material = sl.material
# gen 4: the teen alone (hide the adult man there; gen 5 is the young adult)
g4 = bpy.data.objects.get('Gen4_Man')
if g4: g4.hide_render = True; g4.hide_viewport = True
# move the six groups forward to the rope (y 4.48, in front of the row) and make their outline glow read
for o in bpy.data.objects:
    if o.name.startswith('Gen') and not o.name.endswith('_Glow'):
        o.location.y -= 0.32
        for sl in o.material_slots:
            m = sl.material
            if m and '_G' in m.name:
                for n in m.node_tree.nodes:
                    if n.type == 'LAYER_WEIGHT': n.inputs['Blend'].default_value = 0.42
                    if n.type == 'MATH' and n.operation == 'MULTIPLY' and abs(n.inputs[1].default_value - 12.0) < 1e-3: n.inputs[1].default_value = 16.0
                    if n.type == 'MATH' and n.operation == 'POWER': n.inputs[1].default_value = 2.6
# ---- camera windows (hold rig)
hold = bpy.data.objects['CamHold']; con = cam.constraints['HoldShot']
def head(f): sc.frame_set(f); return R.matrix_world @ R.pose.bones['mixamorig:Head'].head
def look(pos, tgt): return Matrix.Translation(pos) @ (tgt - pos).to_track_quat('-Z', 'Y').to_matrix().to_4x4()
def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def hdir(v): return Vector((v.x, v.y, 0)).normalized()
def facing(f):
    sc.frame_set(f); pb = R.pose.bones['mixamorig:Head']
    return hdir((R.matrix_world.to_3x3() @ pb.matrix.to_3x3()).col[2])
def rot(v, deg):
    a = math.radians(deg); return Vector((v.x * math.cos(a) - v.y * math.sin(a), v.x * math.sin(a) + v.y * math.cos(a), 0))
mats = {}
d0 = facing(3300)
for f in range(3336, 3377):                                   # 3: back to MAIN within 1 s
    t = (f - 3336) / 40; h = head(f); dr = rot(d0, -25 + 6 * t)
    mats[f] = look(h + dr * (2.8 - 0.3 * ease(t)) + Vector((0, 0, 0.05)), h - Vector((0, 0, 0.18)))
for f in range(3261, 3271):                                   # S8 starts 10 frames earlier
    sc.frame_set(3271); mats[f] = hold.matrix_world.copy()
# 5: tail shot from f2459, same framing rule as S5 (fix_v13)
def orig(f):
    m = con.mute; con.mute = True; sc.frame_set(f); M = cam.matrix_world.copy(); con.mute = m; return M
TB = bpy.data.objects['TailBoard'].matrix_world.translation.copy(); ref = orig(2577).translation
for f in range(2459, 2501):
    h = head(f); dr = hdir(ref - h)
    mats[f] = look(h + dr * 2.3 + Vector((0, 0, 0.25)), h.lerp(TB, 0.3) - Vector((0, 0, 0.1)))
for f, M in sorted(mats.items()):
    hold.matrix_world = M; hold.keyframe_insert('location', frame=f); hold.keyframe_insert('rotation_euler', frame=f)
for f, v in ((2459, 1.0), (3261, 1.0), (3306, 0.0), (3336, 1.0)):
    con.influence = v; con.keyframe_insert('influence', frame=f)
for c in fcs(hold) + [c for c in fcs(cam) if 'HoldShot' in c.data_path]:
    for k in c.keyframe_points: k.interpolation = 'CONSTANT'
    c.update()
lc = [c for c in fcs(cam.data) if c.data_path == 'lens'][0]
for f, v in ((3335, lc.evaluate(3335)), (3336, 55.0), (3376, 55.0)):
    k = lc.keyframe_points.insert(f, v, options={'FAST'}); k.interpolation = 'CONSTANT'
lc.update()
kl = bpy.data.lights.get('CUKey')
if kl:
    for f, v in ((3261, 70.0), (3335, 0.0), (3336, 70.0), (3376, 70.0), (3377, 0.0)):
        kl.energy = v; kl.keyframe_insert('energy', frame=f)
    for c in fcs(kl):
        for k in c.keyframe_points: k.interpolation = 'CONSTANT'
# ---- 4 acting: arm IK keyed in body space
IKL, IKR = bpy.data.objects['IK_L'], bpy.data.objects['IK_R']
def infl_curve(side):
    dp = f'pose.bones["mixamorig:{side}ForeArm"].constraints["IK"].influence'
    return next((c for c in fcs(R) if c.data_path == dp), None)
def body(f):
    sc.frame_set(f); hips = R.matrix_world @ R.pose.bones['mixamorig:Hips'].head
    fw = facing(f); lf = Vector((0, 0, 1)).cross(fw).normalized(); return hips, fw, lf
def key_target(obj, f, p):
    for i in range(3):
        c = next((c for c in fcs(obj) if c.data_path == 'location' and c.array_index == i), None)
        if c is None: obj.location = p; obj.keyframe_insert('location', frame=f); continue
        k = c.keyframe_points.insert(f, p[i], options={'FAST'}); k.interpolation = 'BEZIER'; c.update()
def key_infl(side, f, v):
    c = infl_curve(side)
    if c: k = c.keyframe_points.insert(f, v, options={'FAST'}); k.interpolation = 'BEZIER'; c.update()
def act_watch(a, b):                      # left wrist up in front of the chest, head down to it, then back
    hips, fw, lf = body(a); cur = IKL.matrix_world.translation.copy()
    p = hips + fw * 0.34 - lf * 0.02 + Vector((0, 0, 0.48))
    key_infl('Left', a, infl_curve('Left').evaluate(a) if infl_curve('Left') else 0.0); key_target(IKL, a, cur)
    key_target(IKL, a + 12, p); key_infl('Left', a + 12, 1.0)
    key_target(IKL, b - 10, p); key_infl('Left', b - 10, 1.0)
    key_infl('Left', b, 0.0); key_target(IKL, b, cur)
def act_gesture(a, b, side_sign=-1):      # right arm sweeps out down the line
    hips, fw, lf = body(a); cur = IKR.matrix_world.translation.copy()
    p = hips + fw * 0.35 + lf * (0.62 * side_sign) + Vector((0, 0, 0.45))
    key_infl('Right', a, infl_curve('Right').evaluate(a) if infl_curve('Right') else 0.0); key_target(IKR, a, cur)
    key_target(IKR, a + 14, p); key_infl('Right', a + 14, 1.0)
    key_target(IKR, b - 12, p + fw * 0.05); key_infl('Right', b - 12, 1.0)
    key_infl('Right', b, 0.0); key_target(IKR, b, cur)
HB = 'pose.bones["mixamorig:Head"].rotation_quaternion'
hc = sorted([c for c in fcs(R) if c.data_path == HB], key=lambda c: c.array_index)
from mathutils import Quaternion
def head_down(a, b, deg=22):
    for f, d in ((a + 4, 0), (a + 16, deg), (b - 12, deg), (b, 0)):
        q0 = Quaternion([c.evaluate(f) for c in hc]); q = q0 @ Quaternion((1, 0, 0), math.radians(d))
        for i, c in enumerate(hc): k = c.keyframe_points.insert(f, q[i], options={'FAST'}); k.interpolation = 'BEZIER'
    for c in hc: c.update()
B = bpy.data.objects['Main_Body']; KB = B.data.shape_keys.key_blocks
def sigh(a, b):
    for name, v in (('sad', 0.55), ('brows_sad', 0.7), ('vis_M', 0.5)):
        kb = KB[name]
        for f, val in ((a - 1, 0.0), (a + 8, v), (b - 8, v), (b + 1, 0.0)): kb.value = val; kb.keyframe_insert('value', frame=f)
act_watch(2863, 2925); head_down(2863, 2925); sigh(2926, 2948)     # 47.5-49 s
act_gesture(3150, 3205)                                             # 52.5-53.3 s
act_watch(3453, 3540); head_down(3453, 3540); sigh(3540, 3562)      # 57.5-59.3 s, before his closing point
act_gesture(2994, 3055)
print('V16 acting keyed')
sc.frame_set(1)
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if argv and argv[0].endswith('.blend'):
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=argv[0], compress=True); print('SAVED', argv[0])
