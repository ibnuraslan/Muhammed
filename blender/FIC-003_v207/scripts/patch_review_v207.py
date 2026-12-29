"""FIC-003 v207: director final review of v206 (Dec 29), applied to the v206 package (film frames, 60 fps).
blender -b v206.blend --python patch_review_v207.py -- OUT.blend
 1 MAIN close-ups re-shot as 60 mm three-quarter medium close-ups (natural face, no glass squash):
   371-420 ('a suburban house'), 1521-1582 ('decades ago'), 1583-1665 ('then he notices')
 2 'the station disappear / in its place / another house' (2285-2370, 2421-2465): long-lens over MAIN's shoulder,
   his helmet + shoulder in frame, the island big behind/beyond him (no near-empty black frame)
 3 ending 2970-3144: camera pushes from the two-shot to his mother's face, MAIN steps in and offers his hand,
   she reaches up and takes it with both hands
 4 mother visibly older: salt-and-pepper hair, muted older clothing"""
import bpy, sys, math
from mathutils import Vector, Quaternion, Matrix
from bpy_extras import anim_utils
A = sys.argv[sys.argv.index('--') + 1:]; OUT = A[0]
sc = bpy.context.scene; OB = bpy.data.objects; cam = sc.camera; arm = OB['Main_Rig']; W = OB['Woman_Rig']
HB = arm.pose.bones['mixamorig:Head']; Z = Vector((0, 0, 1)); FEND = 3144
def cbag(idb):
    ad = idb.animation_data; return anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
CF = {(f.data_path, f.array_index): f for f in cbag(cam).fcurves}
DF = {f.data_path: f for f in cbag(cam.data).fcurves}
FCS = [CF[('location', i)] for i in range(3)] + [CF[('rotation_quaternion', i)] for i in range(4)] + \
      [DF['lens'], DF['dof.focus_distance'], DF['dof.aperture_fstop']]
OLD = {f: [fc.evaluate(f) for fc in FCS] for f in range(1, FEND + 1)}          # snapshot of the v206 camera
def eye(f):
    sc.frame_set(f); return arm.matrix_world @ ((HB.head + HB.tail) / 2)
def weye(f):
    sc.frame_set(f); h = W.pose.bones['mixamorig:Head']; return W.matrix_world @ ((h.head + h.tail) / 2)
def vals(loc, tgt, lens, fstop, focus=None):
    q = (tgt - loc).to_track_quat('-Z', 'Y'); return [loc.x, loc.y, loc.z, q.w, q.x, q.y, q.z, lens, focus or (tgt - loc).length, fstop]
def ease(s):
    s = min(1.0, max(0.0, s)); return s * s * (3 - 2 * s)
def write_shot(a, b, fn, label, last_linear=False):
    """Replace camera frames a..b with fn(f) -> 10 values; hard cuts on both sides with motion-blur holds."""
    new = {f: fn(f) for f in range(a, b + 1)}
    prevq = None
    for f in range(a, b + 1):
        q = Quaternion(new[f][3:7])
        if prevq is not None and q.dot(prevq) < 0: new[f][3:7] = [-x for x in new[f][3:7]]
        prevq = Quaternion(new[f][3:7])
    after = OLD.get(b + 1) if b < FEND else None
    for i, fc in enumerate(FCS):
        for k in [k for k in fc.keyframe_points if a - 1 < k.co.x < b + 1 + (1 if b >= FEND else 0)][::-1]:
            fc.keyframe_points.remove(k)
        kp = fc.keyframe_points.insert(a - 1, OLD[a - 1][i], options={'FAST'}); kp.interpolation = 'CONSTANT'
        kp = fc.keyframe_points.insert(a - 0.45, new[a][i], options={'FAST'}); kp.interpolation = 'LINEAR'
        for f in range(a, b + 1):
            kp = fc.keyframe_points.insert(f, new[f][i], options={'FAST'})
            kp.interpolation = 'CONSTANT' if (f == b and not last_linear) else 'LINEAR'
        if after is not None:
            kp = fc.keyframe_points.insert(b + 0.55, after[i], options={'FAST'}); kp.interpolation = 'LINEAR'
            if not any(abs(k.co.x - (b + 1)) < 1e-3 for k in fc.keyframe_points):
                fc.keyframe_points.insert(b + 1, after[i], options={'FAST'}).interpolation = 'LINEAR'
        fc.update()
    print('SHOT', label, a, b, 'lens', round(new[a][7], 1), '->', round(new[b][7], 1))

# ------------------------------------------------------------------ 1 natural 60 mm medium close-ups
def mcu_shot(a, b, yaw_deg, d0=1.55, d1=1.38, up=0.10, drop=0.17, lens=60, fs=4.0, follow_dir=False):
    ref = Vector(OLD[a][0:3])
    def fn(f):
        e = eye(f); r_ = ref if not follow_dir else Vector(OLD[f][0:3])
        d = r_ - e; d.z = 0; d.normalize(); d = Matrix.Rotation(math.radians(yaw_deg), 3, 'Z') @ d
        s = ease((f - a) / max(1, b - a)); dist = d0 + (d1 - d0) * s
        loc = e + d * dist + Z * up; tgt = e - Z * drop
        return vals(loc, tgt, lens, fs, focus=(e - loc).length)
    return fn
write_shot(371, 420, mcu_shot(371, 420, 28), 'MCU A 60mm (a suburban house)')
write_shot(1521, 1582, mcu_shot(1521, 1582, -26), 'MCU B 60mm (decades ago)')
def clear_path(fn, a, b, step=2, rad=0.30):
    """True when no geometry sits within rad of the camera and nothing but MAIN blocks the view of his eye."""
    DIRS = [Vector(v) for v in [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]]
    mine = {o.name for o in OB if o.parent == arm or o.name.startswith('Suit_')} | {arm.name}
    for f in list(range(a, b + 1, step)) + [b]:
        v = fn(f); c = Vector(v[0:3]); e = eye(f); dg = bpy.context.evaluated_depsgraph_get()
        if any(sc.ray_cast(dg, c, d, distance=rad)[0] for d in DIRS): return False
        hit, loc, n, i, ob, m = sc.ray_cast(dg, c, (e - c).normalized(), distance=(e - c).length)
        if hit and ob.name not in mine: return False
    return True
for yaw in (22, 34, -20, -32, 10, 46, -44):
    fnC = mcu_shot(1583, 1665, yaw, d0=1.50, d1=1.40)
    if clear_path(fnC, 1583, 1665): print('SHOT C yaw', yaw, 'clear'); break
    print('SHOT C yaw', yaw, 'blocked')
else:
    raise SystemExit('no clear yaw for shot C')
write_shot(1583, 1665, fnC, 'MCU C 60mm (then he notices)')

# ------------------------------------------------------------------ 2 long-lens over MAIN's shoulder onto the island
def island_target(f):
    v = OLD[f]; loc = Vector(v[0:3]); q = Quaternion(v[3:7]); fwd = q @ Vector((0, 0, -1))
    return loc + fwd * v[8] if v[8] > 20 else loc + fwd * (loc.length)
ISL = Vector((0.0, 0.0, 4.6))
for _f in (2300, 2360, 2440): print("ISLCHK", _f, tuple(round(x, 1) for x in island_target(_f)), round(OLD[_f][8], 1))
def ots_isl(a, b, b0=1.0, b1=2.1, ang=0.17, up=0.12, l0=50, l1=62, fs=8.0):
    """over MAIN's shoulder from inside the window: starts tight on his helmet + shoulder (frame never empty
    while the island is still dust), pulls back as the island and house form. The camera sits off his shoulder
    at a constant angle (side = ang * distance) and aims halfway between his helmet and the island, so the helmet
    holds the left of frame and the island the right, never overlapping."""
    def fn(f):
        e = eye(f); g = (ISL - e).normalized(); r = g.cross(Z).normalized()
        s = ease((f - a) / max(1, b - a)); bk = b0 + (b1 - b0) * s
        loc = e - g * bk + r * (ang * bk) + Z * up
        hpt = e - Z * 0.10; ipt = ISL + Z * 0.6
        d = ((hpt - loc).normalized() + (ipt - loc).normalized()).normalized()
        return vals(loc, loc + d * 10, l0 + (l1 - l0) * s, fs, focus=(ISL - loc).length)
    return fn
write_shot(2285, 2370, ots_isl(2285, 2370), 'OTS island (station disappear / in its place)')
write_shot(2421, 2465, ots_isl(2421, 2465, b0=1.7, b1=2.0, l0=58, l1=62), 'OTS island (slowly materializes)')

# ------------------------------------------------------------------ 3 ending: step in, hands meet, push to her face
F0 = 2970
sc.frame_set(F0)
mh = arm.matrix_world @ arm.pose.bones['mixamorig:Head'].head; wh0 = weye(F0)
TOW = (wh0 - mh); TOW.z = 0; TOW.normalize()                    # MAIN -> mother, horizontal
STEP = 0.16
def rekey(o, keys):
    """keys: list of (frame, world_location, interp). Removes o's location keys after F0-1 first."""
    fcs = {fc.array_index: fc for fc in cbag(o).fcurves if fc.data_path == 'location'}
    for fc in fcs.values():
        for k in [k for k in fc.keyframe_points if k.co.x > F0 - 1][::-1]: fc.keyframe_points.remove(k)
    for f, w, it in keys:
        sc.frame_set(int(math.floor(f)), subframe=f - math.floor(f))
        pm = o.parent.matrix_world @ o.matrix_parent_inverse if o.parent else Matrix.Identity(4)
        loc = pm.inverted() @ w
        for i, fc in fcs.items():
            fc.keyframe_points.insert(f, loc[i], options={'FAST'}).interpolation = it
    for fc in fcs.values(): fc.update()
def wpos(o, f):
    sc.frame_set(f); return o.matrix_world.translation.copy()
P = {n: wpos(OB[n], F0 + 2) for n in ('Grafter_ROOT', 'IK_L', 'IK_R', 'Woman_IK_L', 'Woman_IK_R')}
S0, S1 = 2988, 3062                                               # MAIN's step
H0, H1 = 3000, 3078                                               # hands meet
M = mh * 0.0 + Vector(((P['IK_R'].x + wh0.x) / 2, (P['IK_R'].y + wh0.y) / 2, P['IK_R'].z - 0.13)) + TOW * 0.04
for n in ('Grafter_ROOT', 'IK_L'):
    rekey(OB[n], [(F0 - 0.45, P[n], 'CONSTANT'), (S0, P[n], 'BEZIER'), (S1, P[n] + TOW * STEP, 'BEZIER'),
                  (FEND, P[n] + TOW * STEP, 'CONSTANT')])
hand_end = M + TOW * -0.05 + Z * 0.01
rekey(OB['IK_R'], [(F0 - 0.45, P['IK_R'], 'CONSTANT'), (S0, P['IK_R'], 'BEZIER'),
                   (H1, hand_end, 'BEZIER'), (FEND, hand_end + Z * 0.012, 'CONSTANT')])
rsd = TOW.cross(Z).normalized()
wr_end = M + TOW * 0.03 - rsd * 0.045 - Z * 0.03
wl_end = M + TOW * 0.03 + rsd * 0.045 - Z * 0.02
for n, wend in (('Woman_IK_R', wr_end), ('Woman_IK_L', wl_end)):
    p0 = P[n]
    rekey(OB[n], [(F0 - 0.45, p0, 'CONSTANT'), (H0, p0, 'BEZIER'), (H1, wend, 'BEZIER'), (FEND, wend + Z * 0.01, 'CONSTANT')])
print('ENDING TOW', tuple(round(x, 2) for x in TOW), 'meet', tuple(round(x, 2) for x in M))
def final(f):
    s = ease((f - F0) / (FEND - F0))
    me = eye(f); we = weye(f)
    g = (we - me); g.z = 0; g.normalize(); r = g.cross(Z).normalized()
    a = math.radians(-2 + 9 * s)
    off = Matrix.Rotation(a, 3, 'Z') @ (-g * (2.3 - 1.05 * s))
    loc = me + off + r * (0.85 - 0.25 * s) + Z * (0.05 + 0.10 * s)
    tgt = we * (0.70 + 0.22 * s) + me * (0.30 - 0.22 * s) - Z * (0.25 - 0.12 * s)
    return vals(loc, tgt, 35 + 13 * s, 5.6, focus=(we - loc).length)
write_shot(F0, FEND, final, 'final: push to mother, hands meet', last_linear=True)

# ------------------------------------------------------------------ 4 mother older
def insert_after_base(mat):
    nt = mat.node_tree; b = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    return nt, b, b.inputs['Base Color'].links[0].from_socket
nt, b, src = insert_after_base(bpy.data.materials['Woman_Hair'])
N = nt.nodes; L = nt.links
tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (60, 60, 5)
nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.0; nz.inputs['Detail'].default_value = 4.0
L.new(tc.outputs['Object'], mp.inputs['Vector']); L.new(mp.outputs['Vector'], nz.inputs['Vector'])
mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.38; mr.inputs['From Max'].default_value = 0.62
mr.inputs['To Min'].default_value = 0.15; mr.inputs['To Max'].default_value = 0.70; L.new(nz.outputs['Fac'], mr.inputs['Value'])
grey = N.new('ShaderNodeMix'); grey.data_type = 'RGBA'; grey.blend_type = 'MIX'
grey.inputs[7].default_value = (0.42, 0.40, 0.38, 1.0)
L.new(mr.outputs['Result'], grey.inputs['Factor']); L.new(src, grey.inputs[6]); L.new(grey.outputs[2], b.inputs['Base Color'])
b.inputs['Sheen Weight'].default_value = 0.12
nt, b, src = insert_after_base(bpy.data.materials['Woman_Shirt'])
hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Hue'].default_value = 0.47
hs.inputs['Saturation'].default_value = 0.75; hs.inputs['Value'].default_value = 0.62
nt.links.new(src, hs.inputs['Color']); nt.links.new(hs.outputs['Color'], b.inputs['Base Color'])
nt, b, src = insert_after_base(bpy.data.materials['Woman_Trousers'])
hs = nt.nodes.new('ShaderNodeMix'); hs.data_type = 'RGBA'; hs.blend_type = 'MULTIPLY'; hs.inputs['Factor'].default_value = 1.0
hs.inputs[7].default_value = (0.42, 0.33, 0.26, 1.0)                 # taupe-brown slacks
nt.links.new(src, hs.inputs[6]); nt.links.new(hs.outputs[2], b.inputs['Base Color'])
print('MOTHER aged: grey streak hair, muted top + darker trousers')
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print('SAVED', OUT)
