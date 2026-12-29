"""FIC-003 v206: director full audit (Dec 28), applied to the v205 package (film frames, 60 fps).
blender -b v205.blend --python patch_audit_v206.py -- OUT.blend TEXDIR
 1 MAIN's hair dark (near-black)          2 MAIN intercuts in the floating-houses stretch (<= 2 s without him)
 3 MAIN floats down onto his lawn past the mailbox ('mailboxes')
 4 TV close-up <= 1 s, then MAIN watching   5 floating MISSING tags -> newspaper clippings tucked into the frames
 6 'who died years ago' insert at 60 mm     7 'something worse' reframed (over his shoulder onto the photo)
 8 MAIN at the window in the foreground while the station dissolves
 9 no glowing ring on the build: patchy dust reveal + sparkle build-up; MAIN watching intercut
10 ending: MAIN on the porch facing his mother, camera moving (logo already removed in post since v204)"""
import bpy, sys, math, os
from mathutils import Vector, Quaternion, Matrix
from bpy_extras import anim_utils
A = sys.argv[sys.argv.index('--') + 1:]; OUT, TEX = A[0], A[1]
sc = bpy.context.scene; OB = bpy.data.objects; cam = sc.camera; arm = OB['Main_Rig']
HB = arm.pose.bones['mixamorig:Head']; Z = Vector((0, 0, 1)); FEND = 3144
def cbag(idb):
    ad = idb.animation_data; return anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
CF = {(f.data_path, f.array_index): f for f in cbag(cam).fcurves}
DF = {f.data_path: f for f in cbag(cam.data).fcurves}
FCS = [CF[('location', i)] for i in range(3)] + [CF[('rotation_quaternion', i)] for i in range(4)] + \
      [DF['lens'], DF['dof.focus_distance'], DF['dof.aperture_fstop']]
OLD = {f: [fc.evaluate(f) for fc in FCS] for f in range(1, FEND + 1)}          # snapshot of the v205 camera
def eye(f):
    sc.frame_set(f); return arm.matrix_world @ ((HB.head + HB.tail) / 2)
def look(loc, tgt):
    return (tgt - loc).to_track_quat('-Z', 'Y')
def vals(loc, tgt, lens, fstop, focus=None):
    q = look(loc, tgt); return [loc.x, loc.y, loc.z, q.w, q.x, q.y, q.z, lens, focus or (tgt - loc).length, fstop]
def blend(v0, v1, s):           # s: 0 -> v0, 1 -> v1 (slerp the quaternion)
    q0 = Quaternion(v0[3:7]); q1 = Quaternion(v1[3:7])
    if q0.dot(q1) < 0: q1 = -q1
    q = q0.slerp(q1, s); out = [a + (b - a) * s for a, b in zip(v0, v1)]; out[3:7] = [q.w, q.x, q.y, q.z]; return out
def write_shot(a, b, fn, label):
    """Replace camera frames a..b with fn(f) -> 10 values; hard cuts on both sides with motion-blur holds."""
    new = {f: fn(f) for f in range(a, b + 1)}
    prevq = None
    for f in range(a, b + 1):                                     # quaternion sign continuity
        q = Quaternion(new[f][3:7])
        if prevq is not None and q.dot(prevq) < 0: new[f][3:7] = [-x for x in new[f][3:7]]
        prevq = Quaternion(new[f][3:7])
    after = OLD.get(b + 1)
    for i, fc in enumerate(FCS):
        for k in [k for k in fc.keyframe_points if a - 1 < k.co.x < b + 1][::-1]: fc.keyframe_points.remove(k)
        kp = fc.keyframe_points.insert(a - 1, OLD[a - 1][i], options={'FAST'}); kp.interpolation = 'CONSTANT'
        kp = fc.keyframe_points.insert(a - 0.45, new[a][i], options={'FAST'}); kp.interpolation = 'LINEAR'
        for f in range(a, b + 1):
            kp = fc.keyframe_points.insert(f, new[f][i], options={'FAST'}); kp.interpolation = 'CONSTANT' if f == b else 'LINEAR'
        if after is not None:
            kp = fc.keyframe_points.insert(b + 0.55, after[i], options={'FAST'}); kp.interpolation = 'LINEAR'
            if not any(abs(k.co.x - (b + 1)) < 1e-3 for k in fc.keyframe_points):
                fc.keyframe_points.insert(b + 1, after[i], options={'FAST'}).interpolation = 'LINEAR'
        fc.update()
    print('SHOT', label, a, b)

# ------------------------------------------------------------------ 1 hair near-black
m = bpy.data.materials['Main_Hair']; N = m.node_tree.nodes; L = m.node_tree.links
bsdf = [n for n in N if n.type == 'BSDF_PRINCIPLED'][0]
src = bsdf.inputs['Base Color'].links[0].from_socket
mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
mul.inputs[7].default_value = (0.16, 0.14, 0.13, 1.0)
L.new(src, mul.inputs[6]); L.new(mul.outputs[2], bsdf.inputs['Base Color'])
mus = bpy.data.materials.get('Main_Moustache') or bpy.data.materials.get('Main_Beard')
print('HAIR darkened (x0.16); moustache material', mus.name if mus else None)

# ------------------------------------------------------------------ helpers for the inserts
LOTA_H = lambda f: OB['LotA'].matrix_world @ Vector((0, 0, 3.0))
LOTE_H = Vector((93.5, 36.0, 19.0))
def face_cu(f, tgt, dist=0.75, side=0.16, lens=50, fs=4.0):
    e = eye(f); g = (tgt - e).normalized(); r = g.cross(Z).normalized()
    return vals(e + g * dist + r * side + Z * 0.02, e + Z * 0.01, lens, fs)
def ots(f, tgt, back=0.65, side=0.30, up=0.10, lens=32, fs=8.0):
    e = eye(f); g = (tgt - e).normalized(); r = g.cross(Z).normalized()
    return vals(e - g * back + r * side + Z * up, tgt, lens, fs)

# ------------------------------------------------------------------ 2 MAIN in the floating-houses stretch
write_shot(371, 420, lambda f: face_cu(f, LOTA_H(f)), 'react A (suburban house)')
write_shot(531, 575, lambda f: ots(f, LOTA_H(f), back=0.55, side=0.22, up=0.08, lens=28), 'ots B (soon an entire)')
write_shot(671, 710, lambda f: ots(f, LOTE_H, lens=30), 'ots C (in orbit)')
# ------------------------------------------------------------------ 3 MAIN floats down onto his lawn past the mailbox
MB = OB['Mail-Box.009'].matrix_world.translation.copy()
def lawn(f):
    e = eye(f); away = (MB - e); away.z = 0; away.normalize(); rr = away.cross(Z).normalized()
    loc = MB + away * 1.6 + rr * 0.35 + Z * 0.15; tgt = e - Z * 0.55
    return vals(loc, tgt, 35, 5.6, focus=(e - loc).length)
write_shot(815, 874, lawn, 'lawn+mailbox with MAIN')
# ------------------------------------------------------------------ 4 TV <= 1 s, then MAIN watching
SCR = OB['TVScreen'].matrix_world.translation.copy()
write_shot(1332, 1375, lambda f: (lambda e: vals(e + (SCR - e).normalized() * 0.95 + Z * 0.02, e, 45, 4.0))(eye(f)), 'MAIN watching TV')
# ------------------------------------------------------------------ 6 insert at 60 mm
def insert60(f):
    v = list(OLD[f]); e = eye(f); loc = Vector(v[0:3]); loc = e + (loc - e) * 1.4
    v[0:3] = [loc.x, loc.y, loc.z]; v[7] = 60.0; v[8] = v[8] + (loc - Vector(OLD[f][0:3])).length; return v
write_shot(2726, 2770, insert60, 'insert 60 mm, medium CU')
# ------------------------------------------------------------------ 7 'something worse': over his shoulder onto the photo, blend into the old move
PHOTO = OB['FamilyPhoto'].matrix_world.translation.copy()
def worse(f):
    nv = ots(f, PHOTO, back=0.55, side=-0.30, up=0.06, lens=35, fs=5.6)
    if f <= 1745: return nv
    s = (f - 1745) / 30.0; s = s * s * (3 - 2 * s); return blend(nv, OLD[f], s)
write_shot(1666, 1775, worse, 'worse OTS')
# ------------------------------------------------------------------ 8 MAIN in the foreground at the window while the station dissolves
STC = Vector((6.0, -53.8, 1.0))
write_shot(2097, 2255, lambda f: ots(f, STC, back=0.80, side=0.26, up=0.06, lens=32, fs=8.0), 'window OTS')
# ------------------------------------------------------------------ 9 build: MAIN watching insert (copy of his window profile framing)
write_shot(2371, 2420, lambda f: list(OLD[2270]), 'MAIN watches the build')
g = bpy.data.node_groups['Dissolve']
g.nodes['Emission'].inputs['Strength'].default_value = 0.0          # no glowing edge band (it read as a ring)
g.nodes['Noise Texture'].inputs['Scale'].default_value = 9.0          # patchy, dust-like reveal
g.nodes['Math'].inputs[1].default_value = 0.45
# sparkle build-up: Geometry Nodes points in the house volume, each glints once as HOME_T passes its own random time
home = [o for o in bpy.data.collections['CHILDHOOD'].all_objects if o.type == 'MESH']
mn = Vector([min((o.matrix_world @ Vector(c))[i] for o in home for c in o.bound_box) for i in range(3)])
mx = Vector([max((o.matrix_world @ Vector(c))[i] for o in home for c in o.bound_box) for i in range(3)])
mn = Vector((max(mn.x, -12), max(mn.y, -12), max(mn.z, -3))); mx = Vector((min(mx.x, 12), min(mx.y, 12), min(mx.z, 12)))
def rv_set(node, lo, hi, kind):
    for sk in node.inputs:
        if sk.type == kind and sk.name == 'Min': sk.default_value = lo
        if sk.type == kind and sk.name == 'Max': sk.default_value = hi
me_ = bpy.data.meshes.new('BuildSparklesMesh'); me_.from_pydata([(0, 0, 0)], [], []); box = OB.new('BuildSparkles', me_)
bpy.data.collections['FX'].objects.link(box)
smat = bpy.data.materials.new('SparkleM'); smat.use_nodes = True; sn = smat.node_tree.nodes
for n_ in list(sn): sn.remove(n_)
em = sn.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (1.0, 0.82, 0.48, 1); em.inputs['Strength'].default_value = 10.0
out = sn.new('ShaderNodeOutputMaterial'); smat.node_tree.links.new(em.outputs[0], out.inputs[0])
ng = bpy.data.node_groups.new('SparkleGN', 'GeometryNodeTree')
ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
n = ng.nodes; l = ng.links
go = n.new('NodeGroupOutput'); n.new('NodeGroupInput')
pts = n.new('GeometryNodePoints'); pts.inputs['Count'].default_value = 1400
rpos = n.new('FunctionNodeRandomValue'); rpos.data_type = 'FLOAT_VECTOR'; rv_set(rpos, mn, mx, 'VECTOR')
rpos.inputs['Seed'].default_value = 3
l.new([o for o in rpos.outputs if o.type == 'VECTOR'][0], pts.inputs['Position'])
prog = n.new('ShaderNodeValue'); prog.name = 'PROG'; prog.outputs[0].default_value = -1.0
rt = n.new('FunctionNodeRandomValue'); rt.data_type = 'FLOAT'; rv_set(rt, 0.0, 0.68, 'VALUE'); rt.inputs['Seed'].default_value = 7
sub = n.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; l.new(prog.outputs[0], sub.inputs[0]); l.new([o for o in rt.outputs if o.type == 'VALUE'][0], sub.inputs[1])
ab = n.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; l.new(sub.outputs[0], ab.inputs[0])
mr = n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.06
mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0; l.new(ab.outputs[0], mr.inputs['Value'])
rsz = n.new('FunctionNodeRandomValue'); rsz.data_type = 'FLOAT'; rv_set(rsz, 0.15, 0.35, 'VALUE'); rsz.inputs['Seed'].default_value = 11
mulz = n.new('ShaderNodeMath'); mulz.operation = 'MULTIPLY'; l.new(mr.outputs['Result'], mulz.inputs[0]); l.new([o for o in rsz.outputs if o.type == 'VALUE'][0], mulz.inputs[1])
ico = n.new('GeometryNodeMeshIcoSphere'); ico.inputs['Radius'].default_value = 1.0; ico.inputs['Subdivisions'].default_value = 1
inst = n.new('GeometryNodeInstanceOnPoints'); l.new(pts.outputs[0], inst.inputs['Points']); l.new(ico.outputs['Mesh'], inst.inputs['Instance'])
l.new(mulz.outputs[0], inst.inputs['Scale'])
real = n.new('GeometryNodeRealizeInstances'); l.new(inst.outputs[0], real.inputs[0])
setm = n.new('GeometryNodeSetMaterial'); setm.inputs['Material'].default_value = smat; l.new(real.outputs[0], setm.inputs['Geometry'])
l.new(setm.outputs[0], go.inputs[0])
md = box.modifiers.new('Sparkles', 'NODES'); md.node_group = ng
box.visible_shadow = False
pv = prog.outputs[0]
for f, v in ((1, -1.0), (2364, -1.0), (2365, 0.0), (2500, 1.0), (FEND, 1.0)):
    pv.default_value = v; pv.keyframe_insert('default_value', frame=f)
for fc in cbag(ng).fcurves:
    for k in fc.keyframe_points: k.interpolation = 'LINEAR'
for f, h in ((1, True), (2363, True), (2364, False), (2466, True)):
    box.hide_render = h; box.keyframe_insert('hide_render', frame=f); box.hide_viewport = h; box.keyframe_insert('hide_viewport', frame=f)
print('SPARKLES bounds', tuple(round(x, 1) for x in mn), tuple(round(x, 1) for x in mx))

# ------------------------------------------------------------------ 5 tags -> clippings
for n_ in ('Tag1979', 'Tag1986', 'Tag1992'):
    t = OB[n_]
    if t.animation_data: t.animation_data_clear()
    t.hide_render = True; t.hide_viewport = True
for k, yr in enumerate((1979, 1986, 1992)):
    root = OB[f'MissFrame{k}_root']; ph = OB[f'MissPhoto{k}']
    img = bpy.data.images.load(os.path.join(TEX, f'clip_{yr}.png')); img.pack()
    mt = bpy.data.materials.new(f'Clip{yr}M'); mt.use_nodes = True; nn = mt.node_tree.nodes; bs = nn['Principled BSDF']
    tx = nn.new('ShaderNodeTexImage'); tx.image = img
    mt.node_tree.links.new(tx.outputs['Color'], bs.inputs['Base Color']); mt.node_tree.links.new(tx.outputs['Alpha'], bs.inputs['Alpha'])
    bs.inputs['Roughness'].default_value = 0.85
    bpy.ops.mesh.primitive_plane_add(size=1); cp = bpy.context.active_object; cp.name = f'Clipping{yr}'
    for c in list(cp.users_collection): c.objects.unlink(cp)
    for c in ph.users_collection: c.objects.link(cp)
    cp.data.materials.append(mt)
    # sit in the photo's plane, over its lower-right corner, a little tilted, 1.5 mm in front of the glass
    pm = ph.matrix_world.copy(); nrm = (pm.to_3x3() @ Vector((0, 0, 1))).normalized()
    to_cam = (OLD_CAM := Vector(OLD[1440][0:3])) - pm.translation
    if nrm.dot(to_cam) < 0: nrm = -nrm
    ax = pm.to_3x3().normalized()
    cp.matrix_world = Matrix.Translation(pm.translation + ax @ Vector((0.055, -0.075, 0)) + nrm * 0.0015) @ \
        (ax.to_4x4() @ Matrix.Rotation(math.radians(-9 + 6 * k), 4, 'Z') @ Matrix.Diagonal((0.085, 0.108, 1, 1)))
    cp.parent = root; cp.matrix_parent_inverse = root.matrix_world.inverted()
    print('CLIPPING', yr, tuple(round(x, 3) for x in cp.matrix_world.translation))

# ------------------------------------------------------------------ 10 ending: MAIN on the porch facing his mother
F0 = 2970
sc.frame_set(F0)
W = OB['Woman_Rig']; wh = W.matrix_world @ W.pose.bones['mixamorig:Hips'].head
yaw = 0.617; EX = Vector((math.cos(yaw), math.sin(yaw), 0)); EY = Vector((-math.sin(yaw), math.cos(yaw), 0))
target_root = Vector((wh.x, wh.y, 1.415)) + EX * 1.05
e0 = eye(F0); root0 = arm.matrix_world.translation.copy()
face0 = (STC - e0); face0.z = 0; face0.normalize()                  # he faces the station through the window
want = -EX
ang = math.atan2(face0.cross(want).z, face0.dot(want))
D = Matrix.Translation(target_root) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Translation(-root0)
def hold_move(o, f0):
    """o keeps its animation up to f0-1, then from f0 on is moved by D (constant), with a blur hold at f0-0.45."""
    fcs = {(fc.data_path, fc.array_index): fc for fc in cbag(o).fcurves}
    sc.frame_set(f0); mw = D @ o.matrix_world
    pm = o.parent.matrix_world if o.parent else Matrix.Identity(4)
    lm = pm.inverted() @ mw; loc, rot, _ = lm.decompose(); eul = rot.to_euler(o.rotation_mode if o.rotation_mode != 'QUATERNION' else 'XYZ')
    for (dp, i), fc in fcs.items():
        if dp not in ('location', 'rotation_euler'): continue
        old_prev = fc.evaluate(f0 - 1); v = loc[i] if dp == 'location' else eul[i]
        for k in [k for k in fc.keyframe_points if k.co.x > f0 - 1][::-1]: fc.keyframe_points.remove(k)
        fc.keyframe_points.insert(f0 - 1, old_prev, options={'FAST'}).interpolation = 'CONSTANT'
        fc.keyframe_points.insert(f0 - 0.45, v, options={'FAST'}).interpolation = 'CONSTANT'
        fc.keyframe_points.insert(FEND, v, options={'FAST'}).interpolation = 'CONSTANT'
        fc.update()
hold_move(OB['Grafter_ROOT'], F0); hold_move(OB['IK_L'], F0); hold_move(OB['IK_R'], F0)
sc.frame_set(F0 + 10)
print('MAIN on porch: root', tuple(round(x, 2) for x in arm.matrix_world.translation), 'mother hips', tuple(round(x, 2) for x in wh))
# final shot: behind MAIN's right shoulder onto her face, slow push + gentle arc + slight rise, both in frame
def final(f):
    s = (f - F0) / (FEND - F0); s2 = s * s * (3 - 2 * s)
    me = eye(f); we = W.matrix_world @ ((W.pose.bones['mixamorig:Head'].head + W.pose.bones['mixamorig:Head'].tail) / 2)
    g = (we - me); g.z = 0; g.normalize(); r = g.cross(Z).normalized()
    a = math.radians(-2 + 11 * s2)
    off = (-g * (2.3 - 0.55 * s2)) @ Matrix.Rotation(a, 3, 'Z') if False else (Matrix.Rotation(a, 3, 'Z') @ (-g * (2.3 - 0.55 * s2)))
    loc = me + off + r * 0.85 + Z * (0.05 + 0.12 * s2)
    tgt = we * 0.70 + me * 0.30 - Z * 0.25
    return vals(loc, tgt, 35 + 3 * s2, 5.6, focus=(we - loc).length)
write_shot(F0, FEND - 1, final, 'final porch two-shot')
# last frame: keep the move going (no constant hold)
v = final(FEND)
for i, fc in enumerate(FCS):
    for k in [k for k in fc.keyframe_points if k.co.x > FEND - 0.6][::-1]: fc.keyframe_points.remove(k)
    fc.keyframe_points.insert(FEND, v[i], options={'FAST'}).interpolation = 'LINEAR'
    for k in fc.keyframe_points:
        if abs(k.co.x - (FEND - 1)) < 1e-3: k.interpolation = 'LINEAR'
    fc.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print('SAVED', OUT)
