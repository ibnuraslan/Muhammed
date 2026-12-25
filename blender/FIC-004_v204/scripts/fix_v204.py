"""FIC-004 v204 = v203 + the 0:16 close-up (f954-987) as the same 65 mm medium close-up (director review of v203).
FIC-004 v203 = v202 fixes + director review of v202: MAIN close-ups at 1310-1365 / 2450-2543 become medium close-ups
(camera x3 back, lens x1.3, 65-70 mm); soft front fill on the girl for the low shot, framed wider (38-44 mm).
FIC-004 v202 fixes for the director review of v201 (Dec 24):
 1. ghosts -> one real cast figure (SECOND, re-baked standing with his own materials, no float, dim, behind MAIN)
 2. near-empty frames -> the little girl on the crossing (driver POV + low shot frozen in the headlights), short flash pulses
    instead of the long white/fog dissolves (cam framing for the RECIPIENT sign is in review/cam_patch13.json)
 3. distorted close-ups -> dolly back along the view axis x2 with the lens x2 (same framing, no wide-angle distortion)
 4./5. platform head crop and the end push-in -> review/cam_patch13.json
blender -b packed.blend --python fix_v202.py -- OUT.blend"""
import bpy, sys, os, math
from mathutils import Vector as V, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from hlib import iter_fcurves
import cast as CS
import girl as G
OUT = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene; vl = bpy.context.view_layer; OB = bpy.data.objects
cam = OB['FilmCam']; cd = cam.data

def fcs(idb):
    ad = idb.animation_data
    return list(iter_fcurves(ad.action)) if ad and ad.action else []
def clear_keys(idb, a, b, paths=None):
    for fc in fcs(idb):
        if paths and not any(p in fc.data_path for p in paths): continue
        for k in [k for k in fc.keyframe_points if a - 0.5 <= k.co.x <= b + 0.5][::-1]: fc.keyframe_points.remove(k)
        fc.update()
def const(idb, paths):
    for fc in fcs(idb):
        if any(p in fc.data_path for p in paths):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
def vis_range(o, a, b):
    """visible on [a, b] only (hide_render/hide_viewport keyed, constant)"""
    clear_keys(o, -99999, 99999, ('hide_render', 'hide_viewport'))
    for f, h in ((1, True), (a - 1, True), (a, False), (b, False), (b + 1, True)):
        o.hide_render = h; o.hide_viewport = h
        o.keyframe_insert('hide_render', frame=f); o.keyframe_insert('hide_viewport', frame=f)
    const(o, ('hide_render', 'hide_viewport'))
def set_hidden(o, a, b, hidden=True):
    """force the hide state on [a, b] without touching the keys outside"""
    sc.frame_set(a - 1); before = o.hide_render; sc.frame_set(b + 1); after = o.hide_render
    clear_keys(o, a - 1, b + 1, ('hide_render', 'hide_viewport'))
    for f, h in ((a - 1, before), (a, hidden), (b, hidden), (b + 1, after)):
        o.hide_render = h; o.hide_viewport = h
        o.keyframe_insert('hide_render', frame=f); o.keyframe_insert('hide_viewport', frame=f)
    const(o, ('hide_render', 'hide_viewport'))

# ---------------------------------------------------------------- 1. ghosts -> SECOND standing, real materials
P = 'mixamorig:'
def pose_down(rig, spread=0.12):
    for s, sg in (('Left', 1), ('Right', -1)):
        for bn in (s + 'Arm', s + 'ForeArm'):
            pb = rig.pose.bones[P + bn]; vl.update()
            M = pb.matrix.copy(); cur = (M.to_3x3() @ V((0, 1, 0))).normalized()
            want = V((0.08 if 'Fore' in bn else 0.0, sg * spread * (0.4 if 'Fore' in bn else 1.0), -1.0)).normalized()
            R = cur.rotation_difference(want).to_matrix().to_4x4(); t = M.translation.copy()
            pb.matrix = Matrix.Translation(t) @ R @ Matrix.Translation(-t) @ M; vl.update()
sc.frame_set(1)
rig = OB['Second_Rig']; RIG_FWD = rig.matrix_world.to_3x3() @ V((1, 0, 0)); ad = rig.animation_data; act = ad.action if ad else None
cons = [c for pb in rig.pose.bones for c in pb.constraints if c.type in ('IK', 'COPY_ROTATION', 'DAMPED_TRACK') and not c.mute]
for c in cons: c.mute = True
if ad: ad.action = None
for pb in rig.pose.bones: pb.matrix_basis = Matrix()
vl.update(); pose_down(rig); vl.update()
meshes = [o for o in bpy.data.collections['Rich'].objects if o.type == 'MESH' and not o.name.endswith('_p')]
hid = {o: o.hide_render for o in meshes}
for o in meshes: o.hide_render = False
tmpc = bpy.data.collections.new('tmpv'); sc.collection.children.link(tmpc)
vb = CS.bake_pose(rig, meshes, 'VicStand', tmpc, decimate=0.15)
for o, h in hid.items(): o.hide_render = h
if ad: ad.action = act
for c in cons: c.mute = False
for pb in rig.pose.bones: pb.matrix_basis = Matrix()
g1 = OB['Ghost1']; g1.data = vb.data; bpy.data.objects.remove(vb); bpy.data.collections.remove(tmpc)
g1.visible_shadow = True
for n in ('Ghost0', 'Ghost2'): bpy.data.objects.remove(OB[n])
clear_keys(g1, -99999, 99999, ('location', 'rotation'))
sc.frame_set(1420); vl.update()
dg = bpy.context.evaluated_depsgraph_get()
xy = V((3.35, -1.0, 0.0))             # behind the recipient chair, at MAIN's shoulder in the orbit
for o in OB:
    if o.name.startswith('Ghost'): o.hide_viewport = True
vl.update(); dg = bpy.context.evaluated_depsgraph_get()
hit, loc, *_ = sc.ray_cast(dg, V((xy.x, xy.y, 2.4)), V((0, 0, -1)))
floor = loc.z if hit else 0.0
g1.hide_viewport = False
cx = sum(v.co.x for v in g1.data.vertices) / len(g1.data.vertices); cy = sum(v.co.y for v in g1.data.vertices) / len(g1.data.vertices)
g1.data.transform(Matrix.Translation((-cx, -cy, 0)))          # mesh centred on its origin (the bake keeps the rig offset)
zmin = min(v.co.z for v in g1.data.vertices)
g1.location = (xy.x, xy.y, floor - zmin)
g1.rotation_euler = (0, 0, math.atan2(-0.15, -1.0) - math.atan2(RIG_FWD.y, RIG_FWD.x) + math.pi)   # faces -X (toward MAIN and the camera)
vis_range(g1, 1366, 1462)                              # on screen from the start of the orbit shot (no pop-in)
print('VICSTAND', tuple(round(c, 2) for c in g1.location), 'floor', round(floor, 3), len(g1.data.vertices), [m.name for m in g1.data.materials][:6])

# SECOND visible in his extraction chair for the RECIPIENT wide (f765-830): the transfer from his chair to the recipient chair
sc.frame_set(300); _vis = [o for o in bpy.data.collections['Rich'].all_objects if o.type == 'MESH' and not o.hide_render]
for o in _vis: set_hidden(o, 765, 830, hidden=False)
print('SECOND_SHOWN', len(_vis))

# ---------------------------------------------------------------- 2a. flash pulses (no long white/fog dissolves)
ng = sc.compositing_node_group
fl = next(n for n in ng.nodes if n.bl_idname == 'ShaderNodeMix' and n.data_type == 'RGBA' and n.blend_type == 'MIX')
fcf = next(fc for fc in iter_fcurves(ng.animation_data.action) if fl.name in fc.data_path and 'inputs[0]' in fc.data_path)
old = [(round(k.co.x), k.co.y) for k in fcf.keyframe_points]; print('FLASH_OLD', old)
while fcf.keyframe_points: fcf.keyframe_points.remove(fcf.keyframe_points[0])
peaks = [f for f, v in old if v > 0.5]
clusters = []
for f in peaks:
    if clusters and f - clusters[-1][-1] < 30: clusters[-1].append(f)
    else: clusters.append([f])
NEW = [(1, 0.0)]
for c in clusters:
    m = round(sum(c) / len(c))
    if 1700 < m < 1960: continue                        # the old flare: moved to the girl shot -> plate cut
    NEW += [(m - 3, 0.0), (m, 0.30), (m + 3, 0.0)]
NEW += [(1901, 0.0), (1905, 0.7), (1909, 0.0)]
for f, v in sorted(NEW): fcf.keyframe_points.insert(f, v)
fcf.update(); print('FLASH_NEW', sorted(NEW))

# ---------------------------------------------------------------- 2b. the little girl on the crossing
girl, gc = G.append_girl(sc)
for o in [o for o in gc.all_objects if o.name.endswith(('teeth_base', 'tongue01', 'shoes02'))]: bpy.data.objects.remove(o)   # mouth closed; one pair of shoes
RBP = OB['RoadBackpack']
pack = G.add_pack(girl, RBP, gc)
GX = 0.5
def gy(f):                                              # walking onto the crossing, slowing to a stop at 99.25
    if f <= 1811: return 101.5 - (f - 1728) * (1.9 / 83)
    if f <= 1838: t = (f - 1811) / 27; return 99.6 - 0.35 * (1 - (1 - t) ** 2)
    return 99.25
ph = 0.0; prev = None
for f in range(1726, 1908):
    y = gy(f); v = abs(y - gy(f - 1)) if f > 1726 else 1.9 / 83
    amp = min(1.0, v / (1.9 / 83))
    ph += 2 * math.pi / 54 * amp
    turn = 0.0 if f < 1842 else min(1.0, (f - 1842) / 22) ** 0.8
    up = 0.0 if f < 1866 else min(1.0, (f - 1866) / 16)
    girl.location = (GX, y, 0.008 * math.cos(2 * ph) * amp); girl.rotation_euler = (0, 0, 0)
    girl.keyframe_insert('location', frame=f); girl.keyframe_insert('rotation_euler', frame=f)
    G.pose(girl, walk_phase=ph, walk_amp=amp, turn=turn, arms_up=up); G.key(girl, f)
for o in list(gc.all_objects):
    if o.type != 'ARMATURE': vis_range(o, 1726, 1905)
print('GIRL', len(gc.all_objects))
_gimgs = {n.image for o in gc.all_objects if o.type == 'MESH' for m in o.data.materials if m and m.node_tree for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image}
for im in _gimgs:                                       # package size: girl textures at <= 1K (hair 512)
    cap = 512 if 'long01' in im.name else 1024
    if max(im.size) > cap:
        r = cap / max(im.size); im.scale(int(im.size[0] * r), int(im.size[1] * r)); im.pack(); print('GIRL_TEX', im.name, tuple(im.size))
# the road backpack (aftermath prop) is not on the road before the impact
for o in [o for o in OB if o.name.startswith(('RoadBackpack', 'RoadStar'))]:
    set_hidden(o, 1700, 1906); print('ROAD_HIDDEN', o.name)
# headlights growing from -X along the lane (the car itself is implied: light, engine, tyres)
HL = []
for s_ in (-1, 1):
    L = bpy.data.lights.new(f'Headlight{s_}', 'SPOT'); L.spot_size = math.radians(70); L.spot_blend = 0.6; L.color = (1.0, 0.97, 0.9)
    L.use_shadow = True; L.shadow_soft_size = 0.08
    o = bpy.data.objects.new(f'Headlight{s_}', L); sc.collection.objects.link(o); o.rotation_euler = (0, -math.pi / 2, 0)
    for f, x, e in ((1812, -30.0, 2500), (1850, -16.0, 6000), (1880, -8.5, 12000), (1903, -4.6, 20000)):
        o.location = (x, 98.1 + 0.6 * s_, 0.68); o.keyframe_insert('location', frame=f); L.energy = e; L.keyframe_insert('energy', frame=f)
    vis_range(o, 1812, 1906); HL.append(o)

# v203: soft low front fill on the girl's face for the low shot (eyes out of the sun's shadow)
GF = bpy.data.lights.new('GirlFill', 'AREA'); GF.size = 0.9; GF.energy = 40; GF.color = (1.0, 0.95, 0.9)
gfo = bpy.data.objects.new('GirlFill', GF); sc.collection.objects.link(gfo); gfo.location = (-0.6, 97.6, 1.05)
gfo.rotation_euler = (V((GX, 99.25, 0.95)) - gfo.location).to_track_quat('-Z', 'Y').to_euler(); gfo.visible_camera = False
vis_range(gfo, 1812, 1906)

# ---------------------------------------------------------------- 2c. driver POV frames aim at the girl
POV = OB['CarPOV']; cam_paths = ('location', 'rotation_euler'); dpaths = ('lens', 'focus_distance', 'aperture_fstop')
def girl_chest(f):
    sc.frame_set(f); return girl.matrix_world @ girl.pose.bones['spine02'].head
def pov_patch(a, b, l0, l1):
    rows = []
    for f in range(a, b + 1):
        sc.frame_set(f); loc = POV.matrix_world @ V((0.05, 0.37, 1.30)); rows.append((f, loc, girl_chest(f)))
    sc.frame_set(a - 1); prev = cam.matrix_world.to_euler()
    clear_keys(cam, a, b); clear_keys(cd, a, b);
    for f, loc, tgt in rows:
        t = (f - a) / max(1, b - a); t = t * t * (3 - 2 * t)
        e = (tgt - loc).to_track_quat('-Z', 'Y').to_euler(); e.make_compatible(prev); prev = e
        cam.location = loc; cam.rotation_euler = e; cd.lens = l0 + (l1 - l0) * t
        cd.dof.focus_distance = (tgt - loc).length; cd.dof.aperture_fstop = 8
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); cd.keyframe_insert('lens', frame=f)
        cd.dof.keyframe_insert('focus_distance', frame=f); cd.dof.keyframe_insert('aperture_fstop', frame=f)
    for fc in fcs(cam) + fcs(cd):
        for k in fc.keyframe_points:
            if abs(k.co.x - b) < 0.01: k.interpolation = 'CONSTANT'     # clean cut out of the patch, no smear frame
    print('POV_PATCH', a, b)
pov_patch(1737, 1765, 85, 95)
pov_patch(1791, 1811, 85, 100)

# ---------------------------------------------------------------- 3. close-ups: dolly back x2, lens x2 (same framing)
MAIN = OB['Main_Rig']; HB = MAIN.pose.bones[P + 'Head']
clip0 = cd.clip_start
def dolly_zoom(a, b, k, kl=None):
    kl = kl or k
    rows = []
    for f in range(a, b + 1):
        sc.frame_set(f); mw = cam.matrix_world; loc = mw.translation.copy(); fwd = -(mw.to_3x3().col[2]).normalized()
        head = MAIN.matrix_world @ HB.head; d = (head - loc).dot(fwd); piv = loc + fwd * d
        rows.append((f, piv + (loc - piv) * k, cam.rotation_euler.copy(), cd.lens * kl, cd.dof.focus_distance * k, cd.dof.aperture_fstop, d * k))
    clear_keys(cam, a, b); clear_keys(cd, a, b);
    for f, loc, rot, lens, fd, fs, dn in rows:
        cam.location = loc; cam.rotation_euler = rot; cd.lens = lens; cd.dof.focus_distance = fd; cd.dof.aperture_fstop = fs
        cd.clip_start = max(0.1, dn - 0.45)
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); cd.keyframe_insert('lens', frame=f)
        cd.dof.keyframe_insert('focus_distance', frame=f); cd.dof.keyframe_insert('aperture_fstop', frame=f); cd.keyframe_insert('clip_start', frame=f)
    cd.clip_start = clip0
    for f in (1, a - 1, b + 1): cd.keyframe_insert('clip_start', frame=f)
    const(cd, ('clip_start',))
    print('DOLLY_ZOOM', a, b, k, round(rows[0][6], 2))
def mcu(a, b, D, L, drop=0.12):
    """v203: constant medium close-up (head and shoulders): the original view direction, the head at distance D, lens L,
    the aim dropped below the head so the head sits in the upper part of the frame"""
    rows = []
    for f in range(a, b + 1):
        sc.frame_set(f); mw = cam.matrix_world; fwd = -(mw.to_3x3().col[2]).normalized()
        head = MAIN.matrix_world @ HB.head
        rows.append((f, head - V((0, 0, drop)) - fwd * D, cam.rotation_euler.copy(), cd.dof.aperture_fstop))
    clear_keys(cam, a, b); clear_keys(cd, a, b)
    for f, loc, rot, fs in rows:
        cam.location = loc; cam.rotation_euler = rot; cd.lens = L; cd.dof.focus_distance = D; cd.dof.aperture_fstop = fs
        cd.clip_start = max(0.1, D - 0.5)
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); cd.keyframe_insert('lens', frame=f)
        cd.dof.keyframe_insert('focus_distance', frame=f); cd.dof.keyframe_insert('aperture_fstop', frame=f); cd.keyframe_insert('clip_start', frame=f)
    cd.clip_start = clip0
    for f in (1, a - 1, b + 1): cd.keyframe_insert('clip_start', frame=f)
    const(cd, ('clip_start',))
    print('MCU', a, b, D, L)
mcu(954, 987, 1.6, 65)                                  # v204
# v204: soften the caricature brows/eyes on the 0:16 shot (surprised 1.0 + brows_up + eyes_wide read lumpy and droopy)
_mb = OB['Main_Body']; _sk = _mb.data.shape_keys; CAPS = {'surprised': 0.25, 'brows_up': 0.2, 'eyes_wide': 0.2, 'brows_angry': 0.1}
_vals = {}
for f in range(953, 989):
    sc.frame_set(f); _vals[f] = {n: _sk.key_blocks[n].value for n in CAPS if n in _sk.key_blocks}
for f, vv in _vals.items():
    for n, v in vv.items():
        kb = _sk.key_blocks[n]; kb.value = v if f in (953, 988) else min(v, CAPS[n]); kb.keyframe_insert('value', frame=f)
print('V204_FACE', {n: round(v, 2) for n, v in _vals[970].items()})
mcu(1310, 1365, 1.6, 65)
mcu(2450, 2543, 1.7, 65)
# soft fill on his face at the hospital window (backlit) for the 2450-2543 close-up
sc.frame_set(2490); head = MAIN.matrix_world @ HB.head
FL = bpy.data.lights.new('FaceFillWin', 'AREA'); FL.size = 1.0; FL.energy = 60; FL.color = (1.0, 0.95, 0.88)
fo = bpy.data.objects.new('FaceFillWin', FL); sc.collection.objects.link(fo); fo.location = head + V((0.35, 1.3, 0.3))
fo.rotation_euler = (head - fo.location).to_track_quat('-Z', 'Y').to_euler(); fo.visible_camera = False
vis_range(fo, 2448, 2545)

bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print('SAVED', round(os.path.getsize(OUT) / 1e6, 1))
