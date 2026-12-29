"""ESC-004 v204 (director reviews Dec 24 x3: MAIN in every flagged empty stretch, orbit diagram cut with MAIN reaction inserts), stage 2: the film. Opens set.blend, adds MAIN (helmet + backpack on the Moon), the shovel (his only grip),
six astronaut diggers, filters, ships, the pit/berm/wall/fill animation, HUD counters, the one camera, render settings.
blender -b set.blend --python film.py -- RIG.blend ASSETS_DIR OUT.blend
All beat frames come from TIMING.md / the audited plan (blender/director/plans/ESC004_PLAN.md)."""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix, Euler, Quaternion
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hlib import *
from hlib import _tex
import char as CH
from char import append_grafter, add_ik, key_ik, key_pose, grip, P

A = sys.argv[sys.argv.index('--') + 1:]
RIG, AS, OUT = A[0], A[1], A[2]
GLB = os.path.join(AS, 'glb'); PH = os.path.join(AS, 'ph')
FEND = 6889
V = Vector
sc = bpy.context.scene; vl = bpy.context.view_layer; OB = bpy.data.objects
sc.frame_start, sc.frame_end = 1, FEND
rnd = random.Random(1004)
PIT = sc['PIT']; DEPTH = sc['DEPTH']; WALL_IN = sc['WALL_IN']; WALL_H = sc['WALL_H']
EY = V(sc['EY']); SP = V(sc['SP']); FLEET0 = V(sc['FLEET0'])
C_CH = coll('CHAR'); C_FX = coll('FX'); C_HUD = coll('HUD')
FONT = bpy.data.fonts.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf'))

def gn_ids(o, mod='GN'):
    ng = o.modifiers[mod].node_group
    return {s.name: s.identifier for s in ng.interface.items_tree if getattr(s, 'in_out', '') == 'INPUT'}
def gn_set(o, name, val, mod='GN'):
    getattr(o.modifiers[mod].properties.inputs, gn_ids(o, mod)[name]).value = val
def gn_key(o, name, frame, val=None, mod='GN'):
    sid = gn_ids(o, mod)[name]
    if val is not None: getattr(o.modifiers[mod].properties.inputs, sid).value = val
    o.keyframe_insert(f'modifiers["{mod}"].properties.inputs.{sid}.value', frame=frame)
def yawM(yaw): return Matrix.Rotation(math.radians(yaw), 3, 'Z')
def smooth(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t
def key_const(idb):
    ad = idb.animation_data
    if ad and ad.action:
        for fc in iter_fcurves(ad.action):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
def ranges_visible(o, rr):
    """visible only inside [(a,b),...] (keys hide_render + hide_viewport, constant)"""
    ad_ = o.animation_data
    if ad_ and ad_.action:          # replace (never merge with) earlier visibility keys
        for fc in list(iter_fcurves(ad_.action)):
            if fc.data_path in ('hide_render', 'hide_viewport'):
                for k in reversed(list(fc.keyframe_points)): fc.keyframe_points.remove(k)
    o.hide_render = True; o.hide_viewport = True
    o.keyframe_insert('hide_render', frame=1); o.keyframe_insert('hide_viewport', frame=1)
    for a, b in rr:
        o.hide_render = False; o.hide_viewport = False
        o.keyframe_insert('hide_render', frame=max(1, a)); o.keyframe_insert('hide_viewport', frame=max(1, a))
        o.hide_render = True; o.hide_viewport = True
        o.keyframe_insert('hide_render', frame=b + 1); o.keyframe_insert('hide_viewport', frame=b + 1)
    for fc in iter_fcurves(o.animation_data.action):
        if fc.data_path in ('hide_render', 'hide_viewport'):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
def vis_tree(o, rr):
    ranges_visible(o, rr)
    for c in o.children_recursive:
        if c.type in ('MESH', 'CURVE', 'FONT', 'EMPTY'): ranges_visible(c, rr)
def keys(o, path, fv, interp='BEZIER', idx=-1):
    """fv: list of (frame, value) for a property path on o"""
    for f, v in fv:
        setattr_path(o, path, v); o.keyframe_insert(path, frame=f, index=idx)
    ad = o.animation_data
    for fc in iter_fcurves(ad.action):
        if fc.data_path == path:
            for k in fc.keyframe_points: k.interpolation = interp
def setattr_path(o, path, v):
    if '.' in path:
        a, b = path.rsplit('.', 1); setattr(o.path_resolve(a), b, v)
    else:
        setattr(o, path, v)

# ====================================================================== beats (plan, frames)
B = {1: (1, 468), 2: (492, 1114), 3: (1138, 1471), 4: (1495, 1984), 5: (2008, 2319), 6: (2343, 2699), 7: (2723, 2989),
     8: (3013, 3702), 9: (3726, 4349), 10: (4373, 4661), 11: (4685, 5085), 12: (5109, 5309), 13: (5333, 5578),
     14: (5602, 5824), 15: (5848, 6448), 16: (6472, 6889)}
# set jumps (camera + world switch happen on these frames; the frame before keeps the old set)
J_TO_EARTH1 = 2066; J_TO_SPACE1 = 2991; J_TO_EARTH2 = 3726; J_TO_MOON1 = 4362; J_TO_SPACE2 = J_TO_MOON1   # v203: no B10 space bit
J_TO_EARTH3 = 4747; J_TO_MOON2 = 5106; J_TO_EARTH4 = 6459
# v202: B08 orbit diagram cut into short pieces with MAIN's reactions at the launch pad (Earth) between
INS = [(3100, 3725)]   # v203: one diagram piece (2991-3099), then MAIN at the pad under the Moon
WORLD = [(1, 0), (J_TO_EARTH1, 1), (J_TO_SPACE1, 0)] + [x for a, b in INS for x in ((a, 1), (b + 1, 0))] + [(J_TO_EARTH2, 1), (J_TO_SPACE2, 0), (J_TO_MOON1, 0), (J_TO_EARTH3, 1), (J_TO_MOON2, 0), (J_TO_EARTH4, 1)]
def world_at(f):
    w = 0
    for a, v in WORLD:
        if f >= a: w = v
    return w
def place_at(f):
    """which set the camera is in at frame f"""
    if f < J_TO_EARTH1: return 'moon'
    if f < J_TO_SPACE1: return 'earth'
    if f < J_TO_EARTH2: return 'earth' if any(a <= f <= b for a, b in INS) else 'space'
    if f < J_TO_SPACE2: return 'earth'
    if f < J_TO_MOON1: return 'space'
    if f < J_TO_EARTH3: return 'moon'
    if f < J_TO_MOON2: return 'earth'
    if f < J_TO_EARTH4: return 'moon'
    return 'earth'
SETS = [(1, 'moon'), (J_TO_EARTH1, 'earth'), (J_TO_SPACE1, 'space')] + [x for a, b in INS for x in ((a, 'earth'), (b + 1, 'space'))] + [(J_TO_EARTH2, 'earth'), (J_TO_SPACE2, 'space'),
        (J_TO_MOON1, 'moon'), (J_TO_EARTH3, 'earth'), (J_TO_MOON2, 'moon'), (J_TO_EARTH4, 'earth')]
def set_ranges(name):
    out = []
    for i, (a, s) in enumerate(SETS):
        b = SETS[i + 1][0] - 1 if i + 1 < len(SETS) else FEND
        if s == name and b >= a: out.append((a, b))
    return out
R_MOON, R_EARTH, R_SPACE = set_ranges('moon'), set_ranges('earth'), set_ranges('space')
wn = sc.world.node_tree.nodes
for nm in ('WORLD_SWITCH', 'WORLD_SWITCH_L'):
    for f, v in WORLD:
        wn[nm].inputs['Factor'].default_value = v; wn[nm].inputs['Factor'].keyframe_insert('default_value', frame=f)
key_const(sc.world.node_tree)
# whole sets hidden outside their ranges (no far geometry ever blocks or lights the other set)
for cname, rr in (('MOON', R_MOON), ('EARTH', R_EARTH), ('SPACE', R_SPACE)):
    for o in list(bpy.data.collections[cname].all_objects):
        if o is not None and o.type in ('MESH', 'CURVE', 'FONT'): ranges_visible(o, rr)

# ====================================================================== MAIN
root, rig, BODY = append_grafter(RIG, C_CH)
rig.name = 'Main_Rig'
IKT = add_ik(rig, C_CH)
for s in ('R', 'L'): IKT[s][2].pole_angle = 0.0
for o in C_CH.all_objects:
    if o.type == 'MESH': o.pass_index = 0
# helmet: thin clear bubble (no refraction: transparent + fresnel gloss, so the face reads) + white collar ring + slim backpack
M_GLASS = bpy.data.materials.new('HelmetGlass'); M_GLASS.use_nodes = True
Ng = M_GLASS.node_tree.nodes; Lg = M_GLASS.node_tree.links
for n in list(Ng):
    if n.type == 'BSDF_PRINCIPLED': Ng.remove(n)
tr = Ng.new('ShaderNodeBsdfTransparent'); gl = Ng.new('ShaderNodeEmission'); gl.inputs['Color'].default_value = (0.85, 0.95, 1.0, 1); gl.inputs['Strength'].default_value = 0.9
lw = Ng.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.12
mlw = Ng.new('ShaderNodeMath'); mlw.operation = 'MULTIPLY'; mlw.inputs[1].default_value = 0.55; Lg.new(lw.outputs['Facing'], mlw.inputs[0])
mxs = Ng.new('ShaderNodeMixShader'); Lg.new(mlw.outputs[0], mxs.inputs[0]); Lg.new(tr.outputs[0], mxs.inputs[1]); Lg.new(gl.outputs[0], mxs.inputs[2])
Lg.new(mxs.outputs[0], Ng['Material Output'].inputs[0])
try: M_GLASS.surface_render_method = 'BLENDED'
except Exception: pass
# v207: hair darker + matte in the red-wall stretch (its sheen read silver there); found by hairfix's map-range defaults
def _hair_keys():
    m = bpy.data.materials['Main_Hair']; mr = [n for n in m.node_tree.nodes if n.type == 'MAP_RANGE']
    rr = [n for n in mr if abs(n.inputs['To Min'].default_value - 0.30) < 1e-4][0]
    cm = [n for n in mr if abs(n.inputs['To Min'].default_value - 0.72) < 1e-4][0]
    Pb = m.node_tree.nodes['Principled BSDF']; sp0 = Pb.inputs['Specular IOR Level'].default_value
    for f_, vals in ((1, (0.30, 0.62, 0.72, 1.28, sp0)), (5330, (0.75, 0.95, 0.42, 0.70, 0.08)), (5640, (0.30, 0.62, 0.72, 1.28, sp0))):
        for node, i, v in ((rr, 'To Min', vals[0]), (rr, 'To Max', vals[1]), (cm, 'To Min', vals[2]), (cm, 'To Max', vals[3]), (Pb, 'Specular IOR Level', vals[4])):
            node.inputs[i].default_value = v; node.inputs[i].keyframe_insert('default_value', frame=f_)
    for fc in iter_fcurves(m.node_tree.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
_hair_keys()
# v207: against the red wall (B13-B14, f5330-5639) the fresnel veil washed his hair grey: veil down there only
for f_, v_, s_ in ((1, 0.55, 0.9), (5330, 0.14, 0.5), (5640, 0.55, 0.9)):
    mlw.inputs[1].default_value = v_; mlw.inputs[1].keyframe_insert('default_value', frame=f_)
    gl.inputs['Strength'].default_value = s_; gl.inputs['Strength'].keyframe_insert('default_value', frame=f_)
for fc in iter_fcurves(M_GLASS.node_tree.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
sc.frame_set(1); vl.update()
HB = rig.pose.bones[P + 'Head']; HM = rig.matrix_world @ HB.matrix
head_top = V(HM.translation); neck_b = rig.matrix_world @ rig.pose.bones[P + 'Neck'].head
head_c = head_top + V((0.02, 0, 0.115))
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=0.2, location=head_c)
HELM = bpy.context.active_object; HELM.name = 'Helmet'; link_to(HELM, C_CH); HELM.data.materials.append(M_GLASS)
for p in HELM.data.polygons: p.use_smooth = True
bm = bmesh.new(); bm.from_mesh(HELM.data)
for v in [v for v in bm.verts if (v.co.z < -0.15)]: bm.verts.remove(v)        # open bottom: the collar takes over
bm.to_mesh(HELM.data); bm.free()
HELM.visible_shadow = False
M_WHITE = mat_basic('SuitWhite', '#F2F3F5', rough=0.45)
M_GREY = mat_basic('SuitGrey', '#8E99A6', rough=0.4, metal=0.3)
bpy.ops.mesh.primitive_torus_add(major_radius=0.125, minor_radius=0.02, location=neck_b + V((-0.01, 0, -0.04)))
COLLAR = bpy.context.active_object; COLLAR.name = 'HelmetCollar'; link_to(COLLAR, C_CH); COLLAR.data.materials.append(M_WHITE)
COLLAR.scale = (1.05, 1.2, 0.6)
SP2 = rig.pose.bones[P + 'Spine2']; S2M = rig.matrix_world @ SP2.matrix
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.035, segments=3, affect='EDGES')
me = bpy.data.meshes.new('Backpack'); bm.to_mesh(me); bm.free()
PACK = OB.new('Backpack', me); C_CH.objects.link(PACK); me.materials.append(M_WHITE)
for p in me.polygons: p.use_smooth = True
# rig faces +X at rest: the back is -X
back_c = V(S2M.translation) + V((-0.19, 0, 0.02))
PACK.location = back_c; PACK.scale = (0.14, 0.34, 0.42)
# v207: suit chest pack (control box) for the Moon spacesuit; visibility set with the suit (audit block)
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.06, segments=2, affect='EDGES')
me = bpy.data.meshes.new('ChestPack'); bm.to_mesh(me); bm.free()
CHEST = OB.new('ChestPack', me); C_CH.objects.link(CHEST); me.materials.append(mat_basic('SuitPanel', '#7C838C', rough=0.5, metal=0.2))
for p in me.polygons: p.use_smooth = True
CHEST.location = V(S2M.translation) + V((0.20, 0, -0.06)); CHEST.scale = (0.06, 0.22, 0.13)
for o, bone in ((HELM, 'Head'), (COLLAR, 'Spine2'), (PACK, 'Spine2'), (CHEST, 'Spine2')):
    mw = o.matrix_world.copy()
    c = o.constraints.new('CHILD_OF'); c.target = rig; c.subtarget = P + bone
    Mb = rig.matrix_world @ rig.pose.bones[P + bone].matrix; c.inverse_matrix = Mb.inverted()
print('HELMET centre', head_c)

# camera-side soft fill that lights only MAIN (light linking): faces read in every lighting direction
FILL = OB.new('FaceFill', bpy.data.lights.new('FaceFill', 'AREA')); sc.collection.objects.link(FILL)
FILL.data.energy = 22; FILL.data.size = 1.2; FILL.data.color = (1.0, 0.97, 0.93)
try:
    FILL.light_linking.receiver_collection = C_CH
except Exception as e:
    print('light linking unavailable', e)

# ====================================================================== shovel (MAIN's only prop)
def import_join(path, name, coll_):
    before = set(OB); bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in OB if o not in before]; ms = [o for o in new if o.type == 'MESH']
    bpy.ops.object.select_all(action='DESELECT')
    for o in ms:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw; o.select_set(True)
    vl.objects.active = ms[0]; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if len(ms) > 1: bpy.ops.object.join()
    ob = vl.objects.active; ob.name = name
    for o in new:
        if o.name in OB and o != ob: OB.remove(o, do_unlink=True)
    link_to(ob, coll_); return ob
SHOV = import_join(os.path.join(GLB, 'shovel.glb'), 'Shovel', C_FX)
me = SHOV.data
zs = [v.co.z for v in me.vertices]; z0, z1 = min(zs), max(zs)
s = 1.15 / (z1 - z0)
band = [v.co for v in me.vertices if z0 + 0.55 * (z1 - z0) < v.co.z < z0 + 0.8 * (z1 - z0)]
cx = sum(c.x for c in band) / len(band); cy = sum(c.y for c in band) / len(band)
tipv = min(me.vertices, key=lambda v: v.co.z).co
for v in me.vertices:
    v.co = V(((v.co.x - cx) * s, (v.co.y - cy) * s, (v.co.z - z0) * s))
bm_ = bmesh.new(); bm_.from_mesh(me); bmesh.ops.recalc_face_normals(bm_, faces=bm_.faces[:]); bm_.to_mesh(me); bm_.free()
me.update()
SHOV['shaft_xy_at_tip'] = ((tipv.x - cx) * s, (tipv.y - cy) * s)
# clean materials (no rust/grime): wood shaft + painted steel blade by height
SHOV.data.materials.clear()
m = bpy.data.materials.new('ShovelClean'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; Pp = N['Principled BSDF']
tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sx.inputs[0])
cr = N.new('ShaderNodeMath'); cr.operation = 'GREATER_THAN'; cr.inputs[1].default_value = 0.36; L.new(sx.outputs['Z'], cr.inputs[0])
mc = N.new('ShaderNodeMix'); mc.data_type = 'RGBA'; L.new(cr.outputs[0], mc.inputs['Factor'])
mc.inputs[6].default_value = (*srgb('#3D7FD0'), 1); mc.inputs[7].default_value = (*srgb('#C58A45'), 1)
L.new(mc.outputs[2], Pp.inputs['Base Color'])
mm = N.new('ShaderNodeMath'); mm.operation = 'SUBTRACT'; mm.inputs[0].default_value = 1.0; L.new(cr.outputs[0], mm.inputs[1])
mr = N.new('ShaderNodeMath'); mr.operation = 'MULTIPLY_ADD'; L.new(mm.outputs[0], mr.inputs[0]); mr.inputs[1].default_value = 0.0; mr.inputs[2].default_value = 0.0
L.new(mr.outputs[0], Pp.inputs['Metallic']); Pp.inputs['Roughness'].default_value = 0.42; Pp.inputs['Coat Weight'].default_value = 0.3
SHOV.data.materials.append(m)
for p in SHOV.data.polygons: p.use_smooth = True; p.material_index = 0   # the GLB had 2 slots: index 1 rendered black
SHOV.rotation_mode = 'QUATERNION'
SHOV.pass_index = 2
C_CH.objects.link(SHOV)   # also lit by the face fill (light linking): the scoop side never goes black

# ====================================================================== filters (one hero object, instanced everywhere)
def filter_obj():
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=14, radius1=0.0042, radius2=0.0042, depth=0.024)
    me = bpy.data.meshes.new('Filter'); bm.to_mesh(me); bm.free()
    m = bpy.data.materials.new('FilterMat'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; Pp = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sx.inputs[0])
    g = N.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = -0.004; L.new(sx.outputs['Z'], g.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(g.outputs[0], mx.inputs['Factor'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 900; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    cork = N.new('ShaderNodeMix'); cork.data_type = 'RGBA'; L.new(nz.outputs['Fac'], cork.inputs['Factor'])
    cork.inputs[6].default_value = (*srgb('#D07B2E'), 1); cork.inputs[7].default_value = (*srgb('#E9A65A'), 1)
    L.new(cork.outputs[2], mx.inputs[6]); mx.inputs[7].default_value = (*srgb('#F4F1EA'), 1)
    L.new(mx.outputs[2], Pp.inputs['Base Color']); Pp.inputs['Roughness'].default_value = 0.65
    me.materials.append(m)
    o = OB.new('FilterHero', me); bpy.data.collections['LIB'].objects.link(o); return o
FILTER = filter_obj()

def gn_scatter(name, target, count_density, seed, scale=1.0, coll_=C_FX, align=True):
    """static distribution of filters on a mesh surface (no jitter, fixed seed)"""
    ng = bpy.data.node_groups.new(name + '_GN', 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = ng.nodes; L = ng.links
    gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    d = N.new('GeometryNodeDistributePointsOnFaces'); d.inputs['Density'].default_value = count_density; d.inputs['Seed'].default_value = seed
    L.new(gi.outputs[0], d.inputs['Mesh'])
    oi = N.new('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value = FILTER
    ip = N.new('GeometryNodeInstanceOnPoints'); L.new(d.outputs['Points'], ip.inputs['Points']); L.new(oi.outputs['Geometry'], ip.inputs['Instance'])
    rr = N.new('FunctionNodeRandomValue'); rr.data_type = 'FLOAT_VECTOR'; rr.inputs['Min'].default_value = (0, 0, 0); rr.inputs['Max'].default_value = (6.28, 6.28, 6.28)
    rr.inputs['Seed'].default_value = seed
    L.new(rr.outputs['Value'], ip.inputs['Rotation']); ip.inputs['Scale'].default_value = (scale, scale, scale)
    j = N.new('GeometryNodeJoinGeometry'); L.new(gi.outputs[0], j.inputs[0]); L.new(ip.outputs[0], j.inputs[0])
    L.new(j.outputs[0], go.inputs[0])
    mod = target.modifiers.new('GN', 'NODES'); mod.node_group = ng
    return mod

# ====================================================================== stances (frame, x, y, z, yaw) ; yaw -90 = facing -Y (south)
M0 = V((0.0, -497.0, 0.0))
FLOOR_F0, FLOOR_F1 = 560, 1050
def floor_z(f): return -DEPTH * smooth((f - FLOOR_F0) / (FLOOR_F1 - FLOOR_F0))
STANCE = []
def stance(f, x, y, z, yaw, floor=False): STANCE.append((f, x, y, z, yaw, floor))
stance(1, M0.x, M0.y, 0.0, -90, floor=True)                       # B01-B04 in the pit at the south edge, faces the rim
EW = V((EY.x + 0.0, EY.y + 0.9, 0.0))
stance(J_TO_EARTH1, EW.x, EW.y, 0.0, -90)                          # B05-B06 Earth work heap
PADM = EY + V((-128.0, 50.0, 0.0))
stance(2700, PADM.x, PADM.y, 0.0, -130)                           # B07 by the launch pad (faces the pad)
# v202: stays at the pad through B08 (reaction inserts)
HERO_SHIP = FLEET0 + V((0.0, 0.0, 0.0))
FM = FLEET0 + V((-14.0, -26.0, 0.0))
stance(J_TO_EARTH2, FM.x, FM.y, 0.0, 70)                           # B09 at the fleet field edge, looks up at the hero ship
WT = V((WALL_IN + 3.0, -60.0, WALL_H + 1.2))
stance(J_TO_MOON1, WT.x, WT.y, WT.z, 180)                          # B10-B11 on the east wall top, faces into the ring; the Moon mountain behind him
WR = V((-PIT - 3.6, -300.0, 0.0))
MH = EY + V((-6.0, 124.0, 0.0))
stance(J_TO_EARTH3, MH.x, MH.y, 0.0, 77)                           # v202 B11: shovels onto the new heap (Earth)
stance(J_TO_MOON2, WR.x, WR.y, 0.0, 0)                             # B12 west rim, faces east into the pit
SR = V((3.7, -PIT - 1.7, 0.0))
stance(5330, SR.x, SR.y, 0.0, 90)                                  # B13-B14 south rim by the 5 FT pole, faces north
WT2 = V((WALL_IN + 0.9, -60.0, WALL_H + 1.2))
stance(5848, WT2.x, WT2.y, WT2.z, 180)
stance(5640, WT.x, WT.y, WT.z, 180)                                # v202 B14-B15: back on the east wall top: mountain behind, fill rising below
stance(J_TO_EARTH4, EW.x, EW.y, 0.0, -90)                          # B16 Earth work heap (the next pile)
STANCE.sort()
def stance_at(f):
    s = [x for x in STANCE if x[0] <= f]; s = s[-1] if s else STANCE[0]
    f0, x, y, z, yaw, fl = s
    if fl: z = floor_z(f)
    return x, y, z, yaw
def W(f, lx, ly, lz):
    x, y, z, yaw = stance_at(f); return V((x, y, z)) + yawM(yaw) @ V((lx, ly, lz))
def WD(f, d): return yawM(stance_at(f)[3]) @ V(d)
TAB_C = W(1500, 0.38, -0.06, 1.14)   # v203: the order tablet, in front of his chest, slightly to his right
def on_moon_char(f): return f < J_TO_EARTH1 or (J_TO_MOON1 <= f < J_TO_EARTH3) or (J_TO_MOON2 <= f < J_TO_EARTH4)
# root: keyed every 4 frames while on the sinking floor, constant jumps otherwise
for f in range(1, FEND + 1):
    s = [x for x in STANCE if x[0] == f]
    on_floor = stance_at(f) and [x for x in STANCE if x[0] <= f][-1][5]
    if s or (on_floor and f % 4 == 1):
        x, y, z, yaw = stance_at(f)
        root.location = (x, y, z); root.rotation_euler = (0, 0, math.radians(yaw))
        root.keyframe_insert('location', frame=f); root.keyframe_insert('rotation_euler', frame=f)
for fc in iter_fcurves(root.animation_data.action):
    kp = fc.keyframe_points
    for i, k in enumerate(kp):
        nxt = kp[i + 1].co.x if i + 1 < len(kp) else None
        k.interpolation = 'LINEAR' if (nxt and nxt - k.co.x <= 4) else 'CONSTANT'
# helmet + backpack only on the Moon
moon_char = [(1, J_TO_EARTH1 - 1), (J_TO_MOON1, J_TO_EARTH3 - 1), (J_TO_MOON2, J_TO_EARTH4 - 1)]
for o in (HELM, PACK): ranges_visible(o, moon_char)
ranges_visible(COLLAR, [(FEND + 5, FEND + 6)])

# ====================================================================== body FK, legs, face
BPOSE = {}; LEGS = {}; FACE = []
def body(f, lean=0.0, pitch=0.0, yaw=0.0, tilt=0.0, twist=0.0):
    BPOSE[f] = {'Spine': (lean * 0.4, twist * 0.3, 0), 'Spine1': (lean * 0.4, twist * 0.35, 0), 'Spine2': (lean * 0.2, twist * 0.35, 0),
                'Neck': (pitch * 0.4, yaw * 0.4, tilt * 0.4), 'Head': (pitch * 0.6, yaw * 0.6, tilt * 0.6)}
def legs(f, d):
    th = math.degrees(math.acos(max(0.3, (0.9 - d) / 0.9)))
    LEGS[f] = {'LeftUpLeg': (th, 0, 0), 'RightUpLeg': (th, 0, 0), 'LeftLeg': (-2 * th, 0, 0), 'RightLeg': (-2 * th, 0, 0),
               'LeftFoot': (th, 0, 0), 'RightFoot': (th, 0, 0), '_d': d}
def fb(f, name, ramp=8): FACE.append((f, name, ramp))
CH.EXPR.update({
    'strain': {'brows_down': 0.7, 'brows_angry': 0.35, 'vis_E': 0.45, 'stubborn': 0.3},
    'puff': {'vis_O': 0.35, 'brows_up': 0.2, 'happy': 0.15},
    'look_up': {'brows_up': 0.7, 'eyes_wide': 0.3},
    'shock': {'surprised': 1.2, 'eyes_wide': 0.8, 'brows_up': 0.7, 'vis_O': 0.4},
    'doubt': {'brows_sad': 0.5, 'frown': 0.45, 'smile_L': 0.2},
    'groan': {'sad': 0.55, 'brows_sad': 0.7, 'vis_A': 0.3},
    'satisfied': {'happy': 0.9, 'brows_up': 0.35, 'smile': 0.35},
    'grin': {'happy': 1.2, 'brows_up': 0.5, 'smile': 0.3},
    'deadpan': {'brows_down': 0.25, 'frown': 0.2},
    'sigh2': {'sad': 0.6, 'brows_sad': 0.6, 'vis_O': 0.3},
})

# ---------------- hands: fist frames (measured on this rig: see STATUS / checks/grip_*.jpg)
AX = {'R': V((-0.913, 0.049, 0.405)).normalized(), 'L': V((-0.933, 0.024, -0.36)).normalized()}
CF = {'R': V((0.0, 0.068, -0.022)), 'L': V((0.0, 0.095, 0.03))}
def fist_R(side, shaft_dir, want_y):
    """bone world rotation: fist axis along +/-shaft (sign picked for the most natural wrist), bone Y close to want_y"""
    best = None
    for sg in (1, -1):
        a_w = (shaft_dir * sg).normalized()
        y_w = (want_y - want_y.dot(a_w) * a_w)
        if y_w.length < 1e-6: continue
        y_w.normalize()
        a_l = AX[side]; y_l = V((0, 1, 0)); y_l = (y_l - y_l.dot(a_l) * a_l).normalized()
        Ml = Matrix((a_l, y_l, a_l.cross(y_l))).transposed(); Mw = Matrix((a_w, y_w, a_w.cross(y_w))).transposed()
        R = Mw @ Ml.transposed()
        score = (R @ V((0, 1, 0))).dot(want_y.normalized())
        if best is None or score > best[0]: best = (score, R)
    return best[1]
def shoulder(f, side, lean):
    sg = 1 if side == 'L' else -1
    b = math.radians(lean); return W(f, 0.02 + math.sin(b) * 0.45, sg * 0.18, 1.42 - (1 - math.cos(b)) * 0.45)
def pole(f, side):
    sg = 1 if side == 'L' else -1
    return W(f, -0.30, sg * 0.85, 0.75)

# ---------------- dig cycle (char-local: x fwd, y left, z up). R = right (top) hand, u = tip->top unit, roll = blade dump
DIG = [  # (phase, R local, u local (unnormalised), roll deg, hip drop, lean, head pitch)
    # R solved offline (scripts/solve_dig.py) so both wrists stay <= 0.46 m from the shoulders (arm 0.53 m) with the hands
    # 0.30 m apart; z includes +0.7 x hip drop (the hands come down with the hips at bake time)
    (0.00, (0.24, 0.02, 1.186), (-0.42, -0.03, 1.0), 0, 0.08, 26, -6),
    (0.24, (0.27, 0.00, 1.094), (-0.30, -0.02, 1.0), 0, 0.22, 46, -18),
    (0.44, (0.24, 0.02, 1.100), (-0.62, -0.04, 1.0), 0, 0.20, 40, -14),
    (0.64, (0.24, 0.01, 1.164), (-0.92, -0.05, 1.0), 0, 0.12, 30, -8),
    (0.82, (0.24, 0.02, 1.265), (-1.10, -0.04, 1.0), 75, 0.05, 16, -2),
]
REST_SHOVEL = (0.18, -0.30, 0.92), (-0.12, -0.10, 1.0)   # carried at the side, blade on the ground (not used for hands)
def dig_sample(t):
    t = t % 1.0
    ks = DIG + [(1.0,) + DIG[0][1:]]
    for i in range(len(ks) - 1):
        if ks[i][0] <= t <= ks[i + 1][0]:
            a, b = ks[i], ks[i + 1]; w = smooth((t - a[0]) / (b[0] - a[0]))
            return (V(a[1]).lerp(V(b[1]), w), V(a[2]).normalized().lerp(V(b[2]).normalized(), w).normalized(),
                    lerp(a[3], b[3], w), lerp(a[4], b[4], w), lerp(a[5], b[5], w), lerp(a[6], b[6], w))
GRIP_R, GRIP_L = 0.95, 0.70     # distance from the blade tip along the shaft
SHOVEL_TL = {}                  # frame -> (tip world, u world, n world)
DIGS = []                       # (f0, f1, period, kind)
def dig(f0, f1, period=72, kind='soil'): DIGS.append((f0, f1, period, kind))
def dig_state(f):
    for f0, f1, per, kind in DIGS:
        if f0 <= f <= f1: return (f - f0) / per, kind, f0
    return None
def shovel_world(f, Rl, ul, roll):
    x, y, z, yaw = stance_at(f); M = yawM(yaw); base = V((x, y, z))
    Rw = base + M @ Rl; uw = (M @ ul).normalized()
    tip = Rw - uw * GRIP_R
    fwd = M @ V((1, 0, 0)); n = (fwd - fwd.dot(uw) * uw).normalized()
    n = Matrix.Rotation(math.radians(-roll), 3, uw) @ n
    return tip, uw, n, Rw
def key_shovel(f, tip, uw, n):
    Xs = n.cross(uw).normalized(); Ys = uw.cross(Xs).normalized()   # shovel local: +Z shaft, +Y blade normal
    Mw = Matrix((Xs, Ys, uw)).transposed().to_4x4(); Mw.translation = tip
    SHOV.matrix_world = Mw
    SHOV.keyframe_insert('location', frame=f); SHOV.keyframe_insert('rotation_quaternion', frame=f)
def hands_on_shaft(f, tip, uw, lean):
    for side, sdist in (('R', GRIP_R), ('L', GRIP_L)):
        gp = tip + uw * sdist
        want = (gp - shoulder(f, side, lean)).normalized()
        R = fist_R(side, uw, want)
        wrist = gp - R @ CF[side]
        key_ik(IKT, side, f, wrist, [math.degrees(a) for a in R.to_euler('XYZ')], pole(f, side), 1.0)

# ====================================================================== MAIN's performance by beat
# B01-B02: digging, B03 stops to watch the slump, B04 order card
# v207 story order (client rule Dec 28): nothing before the VO says it. "Take seven people to the Moon" (s1-150): he
# stands and looks around (Earth, the crew); "give each of them a shovel" (s205): the shovels appear; "now start
# digging" (s512): the dig starts (the floor drops from s560 as before).
dig(512, 1130, 76)
body(1, 0, -14, 10); body(40, 0, -22, 20); body(80, 0, -4, -26); body(118, 0, -2, 16); body(150, 0, -6, 0)
body(200, 2, 6, -12); body(236, 0, 2, 0); body(292, 0, 8, 24); body(356, 0, 4, 12); body(430, 0, 2, -10); body(500, 2, 4, 0)
legs(1, 0.02); legs(500, 0.02)
fb(1, 'awe', 8); fb(60, 'grin', 6); fb(150, 'warm', 8); fb(205, 'focus', 8); fb(300, 'knowing', 8); fb(450, 'determined', 8)
body(1140, 6, 4, 0); body(1200, 4, -6, -8); body(1236, -6, -10, -4, 0, 0); body(1300, -4, -8, 6); body(1380, -8, -12, -6); body(1420, 0, 0, -18); body(1440, 0, 0, 16); body(1460, 0, 2, -10)
body(1500, 2, -4, 20); body(1560, 2, -8, 26); body(1600, 4, 6, 18); body(1660, 0, -18, -40); body(1760, 0, -22, -46); body(1900, 0, -26, -40); body(2007, 0, -20, -30)
legs(1140, 0.03); legs(2007, 0.03)
# B05-B06 Earth: scoops filters from the work heap (same shovel, same grip)
dig(J_TO_EARTH1, 2690, 80, 'filters')
# B07 at the pad: watches the chute, waves (open hand, no contact), follows the launch upward
body(2700, 2, 2, 20); body(2760, 2, 0, 10); body(2880, 0, -18, 0); body(2940, -2, -30, 0); body(2990, -2, -34, 0)
legs(2700, 0.02)
# B09 fleet edge: looks up at the hero ship
body(J_TO_EARTH2, 0, -26, 10); body(3790, 0, -30, -6); body(3850, 0, -34, 4); body(3960, 0, -20, -10); body(4060, 0, -36, 6); body(4160, 0, -40, 0); body(4260, 0, -38, 14); body(4361, 0, -40, 8)
legs(J_TO_EARTH2, 0.02)
# B10-B11 wall top: watches the mountain build, nods, then looks up at Earth (north = his left)
body(J_TO_MOON1, 0, 10, -8); body(4450, 0, 6, 6); body(4560, 0, 12, -4); body(4600, 0, 22, 0); body(4612, 0, 4, 0); body(4625, 0, 20, 0); body(4640, 0, 6, 0)
body(4690, 0, -14, -30); body(4720, 0, -26, -48); body(4746, 0, -28, -52)
# v203 B08 at the pad under the Moon (front-left, ~30 deg up): follows the ship up, finds the Moon, counts, head shakes
MY = 30   # head yaw towards the Moon (sign checked on test renders)
body(3100, -2, -36, 8); body(3160, -2, -30, MY * 0.6); body(3230, 0, -24, MY); body(3290, 0, -26, MY, 4)
body(3330, 0, -10, MY * 0.5); body(3360, 0, -8, MY * 0.2); body(3390, 0, -6, MY * 0.6); body(3430, 0, -18, MY)
body(3480, 0, -22, MY, -4); body(3530, 0, -20, MY * 0.8, 4); body(3560, 2, 6, 0, 6); body(3580, 2, 8, -14, 4); body(3600, 2, 8, 14, -4); body(3620, 2, 8, -12, 4)
body(3650, 0, -16, MY * 0.7); body(3700, 0, -22, MY); body(3725, 0, -22, MY)
# v202 B11 Earth: shovels filters onto the new heap
dig(J_TO_EARTH3, 5095, 80, 'filters')
legs(J_TO_MOON1, 0.02)
# B12 west rim: tosses filters into the pit
dig(J_TO_MOON2, 5329, 70, 'filters')
# B13-B14 south rim at the pole: looks down as the fill reaches the mark, then up at the mountain beyond the wall
body(5330, 4, 30, 10); body(5400, 4, 34, 4); body(5480, 2, 26, -6); body(5520, 0, 8, 0); body(5600, 0, -16, -30); body(5639, 0, -20, -34)
legs(5330, 0.02)
# v202 B14-B15 east wall top: looks back at the mountain, then down at the fill rising towards him
body(5640, 0, -6, 40, 0, 20); body(5720, 0, -4, 50, 0, 25); body(5900, 2, 26, 0); body(6050, 2, 24, -12); body(6200, 2, 18, 10); body(6330, 0, 10, 0); body(6458, 0, 6, -6)
legs(5640, 0.02)
# B16 Earth: the next pile, one more bite (loop of frame 1)
body(J_TO_EARTH4, 2, 6, 0); legs(J_TO_EARTH4, 0.03)
dig(J_TO_EARTH4, FEND, 76, 'filters')

# bake: shovel + hands + dig body every 2 frames inside dig ranges; idle hands outside
GN_CLUMP = []
def dig_body(f, lean, pitch, hd, kind):
    BPOSE[f] = {'Spine': (lean * 0.4, 0, 0), 'Spine1': (lean * 0.4, 0, 0), 'Spine2': (lean * 0.2, 0, 0),
                'Neck': (pitch * 0.4, 0, 0), 'Head': (pitch * 0.6, 0, 0)}
    legs(f, hd)
in_dig_frames = set()
# pass 1: body / legs for the dig ranges (so the real shoulders can be read in pass 2)
for f0, f1, per, kind in DIGS:
    for f in range(f0, f1 + 1, 4):
        Rl, ul, roll, hd, lean, pitch = dig_sample((f - f0) / per)
        dig_body(f, lean, pitch, hd, kind)
hips_ = rig.pose.bones[P + 'Hips']
for f in sorted(BPOSE): key_pose(rig, f, BPOSE[f])
for f in sorted(LEGS):
    d = LEGS[f]; key_pose(rig, f, {k: v for k, v in d.items() if not k.startswith('_')})
    hips_.location = (0, -d['_d'], 0); hips_.keyframe_insert('location', frame=f)
BPOSE.clear(); LEGS.clear()
# pass 2: shovel from the right (top) hand path; the left grip slides along the shaft to the lowest point that is
# within reach of the real left shoulder (<= 0.50 m) and forward of the hips (never in front of the crotch)
GRIP_LOG = []
for f0, f1, per, kind in DIGS:
    prev_sl = None
    for f in range(f0, f1 + 1, 2):
        t = (f - f0) / per
        Rl, ul, roll, hd, lean, pitch = dig_sample(t)
        Rl = Rl + V((0, 0, -hd * 0.7))
        tip, uw, n, Rw = shovel_world(f, Rl, ul, roll)
        sc.frame_set(f)
        shL = rig.matrix_world @ rig.pose.bones[P + 'LeftArm'].head; shR = rig.matrix_world @ rig.pose.bones[P + 'RightArm'].head
        x, y, z, yaw = stance_at(f); Minv = yawM(yaw).inverted(); base = V((x, y, z))
        best = None
        best = GRIP_R - 0.30
        if prev_sl is not None: best = prev_sl + max(-0.03, min(0.03, best - prev_sl))
        prev_sl = best
        key_shovel(f, tip, uw, n)
        for side, sdist, shp in (('R', GRIP_R, shR), ('L', best, shL)):
            gp = tip + uw * sdist
            want = (gp - shp).normalized()
            R = fist_R(side, uw, want)
            wrist = gp - R @ CF[side]
            key_ik(IKT, side, f, wrist, [math.degrees(a) for a in R.to_euler('XYZ')], pole(f, side), 1.0)
            GRIP_LOG.append((f, side, round((wrist - shp).length, 3)))
        SHOVEL_TL[f] = (tip, uw, n); in_dig_frames.add(f)
    grip(rig, f0, 'R', 'fist'); grip(rig, f0, 'L', 'fist'); grip(rig, f1, 'R', 'fist'); grip(rig, f1, 'L', 'fist')
print('GRIP reach max R', max(d for f, s_, d in GRIP_LOG if s_ == 'R'), 'L', max(d for f, s_, d in GRIP_LOG if s_ == 'L'), 'L>0.50 frames', sum(1 for f, s_, d in GRIP_LOG if s_ == 'L' and d > 0.50), 'R>0.50', sum(1 for f, s_, d in GRIP_LOG if s_ == 'R' and d > 0.50), 'of', sum(1 for f, s_, d in GRIP_LOG if s_ == 'L'))
# outside digs: hands off the shaft (shovel carried? no: it rests against him off screen) -> IK off, relaxed fingers
def rest(side, f):
    tgt, po, ik, cr = IKT[side]; ik.influence = 0; cr.influence = 0
    ik.keyframe_insert('influence', frame=f); cr.keyframe_insert('influence', frame=f)
dig_spans = sorted((a, b) for a, b, _, _ in DIGS)
for i, (a, b) in enumerate(dig_spans):
    if b < FEND:
        for side in ('R', 'L'): rest(side, b + 1)
        grip(rig, b + 1, 'R', 'relaxed'); grip(rig, b + 1, 'L', 'relaxed')
# v207: before the dig (s205-500) he holds the shovel planted at his right side, right hand on the top of the shaft
HOLD0, HOLD1 = 205, 500
for side in ('R', 'L'): rest(side, 1)
grip(rig, 1, 'R', 'relaxed'); grip(rig, 1, 'L', 'relaxed')
rest('R', HOLD0 - 6); rest('L', HOLD1)
Rl_h, ul_h = V(REST_SHOVEL[0]), V(REST_SHOVEL[1]).normalized()
for f in range(HOLD0, HOLD1 + 1, 4):
    tip, uw, n, Rw = shovel_world(f, Rl_h, ul_h, 0)
    sc.frame_set(f); shR = rig.matrix_world @ rig.pose.bones[P + 'RightArm'].head
    gp = tip + uw * GRIP_R
    R = fist_R('R', uw, (gp - shR).normalized()); wrist = gp - R @ CF['R']
    key_shovel(f, tip, uw, n)
    key_ik(IKT, 'R', f, wrist, [math.degrees(a) for a in R.to_euler('XYZ')], pole(f, 'R'), 1.0)
grip(rig, HOLD0 - 6, 'R', 'relaxed'); grip(rig, HOLD0, 'R', 'fist')
for f_, s_ in ((HOLD0, 0.05), (HOLD0 + 8, 1.0)):      # "a shovel": it pops into his hand
    SHOV.scale = (s_, s_, s_); SHOV.keyframe_insert('scale', frame=f_)
# the shovel is only visible while he holds it
ranges_visible(SHOV, [(HOLD0, HOLD1)] + [(a, b) for a, b in dig_spans])
key_const(SHOV) if False else None
# B07 wave: right hand open, at shoulder height out to his right side (never across the face), side-to-side
for f, dx in ((2770, 0.0), (2782, 0.07), (2794, -0.05), (2806, 0.07), (2818, -0.05), (2830, 0.05)):
    Mloc = WD(f, (0.15, -1.0, 0.0)).normalized()
    hp = W(f, 0.12, -0.42 - dx * 0.3, 1.62 + abs(dx) * 0.2)
    Rh = Matrix((WD(f, (0, -1, 0)).normalized(), V((0, 0, 1)), WD(f, (0, -1, 0)).normalized().cross(V((0, 0, 1))))).transposed()
    Yh = V((dx * 2.5, 0, 1)).normalized(); Zh = WD(f, (1, 0, 0)); Xh = Yh.cross(Zh).normalized(); Zh = Xh.cross(Yh)
    Mh = Matrix((Xh, Yh, Zh)).transposed()
    key_ik(IKT, 'R', f, hp, [math.degrees(a) for a in Mh.to_euler('XYZ')], W(f, -0.3, -1.0, 1.0), 1.0)
grip(rig, 2770, 'R', 'flat'); grip(rig, 2830, 'R', 'flat')
# hold the wave target at its first pose while the IK fades in (no sweep across the body)
for fh in (2700, 2762):
    for ch in ('location', 'rotation_euler'):
        IKT['R'][0].keyframe_insert(ch, frame=2770)
_t = IKT['R'][0]; _p = IKT['R'][1]
_loc = _t.location.copy(); _rot = _t.rotation_euler.copy(); _pl = _p.location.copy()
sc.frame_set(2770); vl.update(); _loc = _t.location.copy(); _rot = _t.rotation_euler.copy(); _pl = _p.location.copy()
for fh in (2692, 2762):
    _t.location = _loc; _t.rotation_euler = _rot; _p.location = _pl
    _t.keyframe_insert('location', frame=fh); _t.keyframe_insert('rotation_euler', frame=fh); _p.keyframe_insert('location', frame=fh)
rest('R', 2762); rest('R', 2846); grip(rig, 2846, 'R', 'relaxed'); rest('L', 2700)
IKT['R'][2].influence = 1.0; IKT['R'][2].keyframe_insert('influence', frame=2770); IKT['R'][3].influence = 1.0; IKT['R'][3].keyframe_insert('influence', frame=2770)

# v203: right hand on the tablet's right edge during B04 (IK position only)
_hold = TAB_C + WD(1500, (-0.03, -0.16, -0.02))
for f_ in (1494, 1640):
    key_ik(IKT, 'R', f_, _hold, (0, 0, 0), W(f_, -0.3, -0.9, 0.8), 1.0, 0.0)
rest('R', 1484); rest('R', 1656)
grip(rig, 1494, 'R', 'relaxed'); grip(rig, 1656, 'R', 'relaxed')
# v204: at the pad he points up at the Moon (right arm, IK position only)
_mdp = V((math.cos(math.radians(30)) * math.cos(math.radians(-95)), math.cos(math.radians(30)) * math.sin(math.radians(-95)), math.sin(math.radians(30))))
rest('R', 3236)
for f_ in (3248, 3312):
    key_ik(IKT, 'R', f_, W(f_, 0.02, -0.19, 1.47) + _mdp * 0.58, (0, 0, 0), W(f_, -0.3, -0.9, 1.0), 1.0, 0.0)
rest('R', 3324); grip(rig, 3248, 'R', 'flat'); grip(rig, 3324, 'R', 'relaxed')
# v207: acting in the long standing holds (director review of v204). IK position-only gestures, faded in/out over 10 f;
# the first/last pose is also keyed at the fade frames so the target never sweeps while the IK blends.
def sdir(az, el):   # stance-local direction (az + = his left, el + = up)
    a, e = math.radians(az), math.radians(el); return V((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))
def arm_pt(f, side, az, el, reach=0.56):
    sg = 1 if side == 'L' else -1
    return W(f, 0.02, sg * 0.19, 1.47) + WD(f, tuple(sdir(az, el))) * reach
def gesture(side, poses, hand='flat', fade=10, pole_l=(-0.30, 0.9, 1.0)):
    sg = 1 if side == 'L' else -1
    f0 = poses[0][0]; f1 = poses[-1][0]
    full = [(f0 - fade, poses[0][1])] + list(poses) + [(f1 + fade, poses[-1][1])]
    for k, (f, loc) in enumerate(full):
        infl = 0.0 if k in (0, len(full) - 1) else 1.0
        loc_w = loc(f) if callable(loc) else loc
        key_ik(IKT, side, f, loc_w, (0, 0, 0), W(f, pole_l[0], sg * pole_l[1], pole_l[2]), infl, 0.0)
    grip(rig, f0 - fade, side, 'relaxed'); grip(rig, f0, side, hand); grip(rig, f1, side, hand); grip(rig, f1 + fade, side, 'relaxed')
def shrug(f0, f1):
    for side in ('R', 'L'):
        sg = 1 if side == 'L' else -1
        gesture(side, [(f0, lambda f, s=sg: W(f, 0.24, s * 0.28, 1.12)), (f0 + 14, lambda f, s=sg: W(f, 0.26, s * 0.32, 1.18)),
                       (f1, lambda f, s=sg: W(f, 0.25, s * 0.30, 1.15))], pole_l=(-0.20, 0.50, 0.70))
def spread(f0, f1):   # "whoa": both open hands up and out
    for side in ('R', 'L'):
        sg = 1 if side == 'L' else -1
        gesture(side, [(f0, lambda f, s=sg: W(f, 0.28, s * 0.32, 1.38)), (f0 + 16, lambda f, s=sg: W(f, 0.30, s * 0.36, 1.45)),
                       (f1, lambda f, s=sg: W(f, 0.29, s * 0.35, 1.42))], pole_l=(-0.10, 0.60, 0.90))
def point(side, f0, f1, az, el):
    gesture(side, [(f0, lambda f: arm_pt(f, side, az, el)), (f0 + 10, lambda f: arm_pt(f, side, az, el + 4)),
                   (f1, lambda f: arm_pt(f, side, az, el))], 'point')
def pump(f0, f1):     # right fist pump: up by the shoulder, a short double pull
    gesture('R', [(f0, lambda f: W(f, 0.22, -0.26, 1.42)), (f0 + 10, lambda f: W(f, 0.20, -0.26, 1.22)),
                  (f0 + 20, lambda f: W(f, 0.22, -0.26, 1.40)), (f1, lambda f: W(f, 0.20, -0.26, 1.24))], 'fist',
            pole_l=(-0.10, 0.40, 0.55))   # elbow down by his side (the default pole swung it across the chest)
def shake(f0, n=3, amp=14, pitch=0, step=12, base=0):
    for k in range(n): body(f0 + k * step, 0, pitch, base + (amp if k % 2 == 0 else -amp), (4 if k % 2 else -4))
    body(f0 + n * step, 0, pitch, base)
# A 0:16.75-0:19 "but lunar soil is loose and dusty, keeps collapsing" (B03 pit floor)
shrug(1306, 1352); body(1310, -2, -6, 4, 8); body(1350, -2, -4, -4, -6)
point('R', 1376, 1408, -10, -32); body(1380, 6, 18, -8); body(1410, 4, 10, -4)
spread(1444, 1468)
fb(1306, 'doubt', 8); fb(1376, 'deadpan', 8); fb(1446, 'shock', 6)
# B 0:21-0:25 iron wall rising (seen behind/small: big arm moves)
point('R', 1690, 1752, -40, 34); body(1700, 0, -24, -42); body(1750, 0, -26, -44)
shake(1782, 4, 12, -20, 12, -40)
spread(1816, 1872); fb(1690, 'awe', 8); fb(1782, 'groan', 10); fb(1816, 'shock', 6)
# C 0:45-0:50 at the pad: after the Moon point, shrug at the trip count, then "whoa" at the years
shrug(3400, 3452); body(3404, 0, -8, 10, 8); body(3450, 0, -6, -6, -6)
spread(3492, 3548); fb(3400, 'doubt', 8); fb(3492, 'shock', 6)
# D 1:22-1:27: fist pump at FULL, points into the pit (behind view), turns to the mountain, shrugs, shakes his head
pump(5486, 5526); fb(5486, 'grin', 6)
point('R', 5550, 5612, 0, -36); body(5550, 4, 26, 0); body(5610, 2, 20, -4)
point('L', 5662, 5716, 75, 20); fb(5662, 'look_up', 8)
shrug(5736, 5786); fb(5736, 'doubt', 8)
shake(5796, 4, 14, 6, 11, 4)
# v207 B01: points at the boundary line as it is marked out (s271-444)
point('L', 284, 352, 35, -12)
# v207 B01 hook: "seven people" - an open left hand out towards the crew (the camera then swings to them)
gesture('L', [(52, lambda f: arm_pt(f, 'L', 55, -30, 0.38)), (66, lambda f: arm_pt(f, 'L', 60, -24, 0.42)),
              (116, lambda f: arm_pt(f, 'L', 58, -28, 0.40))], 'flat', pole_l=(-0.15, 0.55, 0.75))
# v207 audit beats: B08 pad - points then drops his arm and counts on his fingers, looks back to camera with a shrug
gesture('R', [(3346, lambda f: W(f, 0.30, -0.20, 1.30)), (3360, lambda f: W(f, 0.32, -0.18, 1.34)), (3384, lambda f: W(f, 0.30, -0.20, 1.30))], 'point', pole_l=(-0.10, 0.50, 0.70))
body(3650, 0, -14, -10); body(3672, 0, -4, -60, 0, -30); body(3700, 0, -2, -64, 0, -32); body(3725, 0, -6, -40, 0, -20)
shrug(3676, 3716); fb(3672, 'doubt', 8)
# wall top 1:31: points down at the fill rising, head shake
point('R', 6150, 6214, 0, -40); shake(6222, 3, 12, 14, 10, 0)
# E 1:28-1:31: points down at the fill rising (behind), head shake + shrug on his face, "whoa" as it climbs
point('R', 5866, 5920, 0, -42)
shake(5944, 4, 14, 18, 11, 0); shrug(5994, 6034); fb(5944, 'groan', 8); fb(5994, 'doubt', 8)
spread(6052, 6108); fb(6052, 'shock', 6)
# faces (expression change about every 0.3-0.6 s on the key beats)
for f0, f1, per, kind in DIGS:
    k = 0
    for f in range(f0, f1, per):
        fb(f + int(per * 0.18), 'strain', 6); fb(f + int(per * 0.7), 'puff' if k % 3 else 'determined', 8); k += 1
fb(1150, 'look_up', 8); fb(1236, 'shock', 6); fb(1270, 'doubt', 10); fb(1385, 'shock', 6); fb(1420, 'groan', 10)
fb(1500, 'knowing', 8); fb(1585, 'grin', 6); fb(1660, 'look_up', 10); fb(1760, 'awe', 10); fb(1900, 'awe_smile', 10)
fb(2700, 'warm', 8); fb(2770, 'grin', 6); fb(2880, 'look_up', 8); fb(2940, 'awe', 8)
fb(J_TO_EARTH2, 'look_up', 8); fb(3800, 'awe', 8); fb(3900, 'awe_smile', 10); fb(4030, 'shock', 6); fb(4100, 'grin', 8); fb(4250, 'awe', 10)
fb(J_TO_MOON1, 'focus', 8); fb(4500, 'halfsmile', 10); fb(4598, 'satisfied', 6); fb(4690, 'look_up', 8); fb(4718, 'shock', 6)
fb(3100, 'look_up', 8); fb(3150, 'awe', 8); fb(3240, 'awe_smile', 10); fb(3330, 'focus', 8); fb(3400, 'doubt', 10); fb(3470, 'look_up', 8); fb(3560, 'shock', 6); fb(3600, 'groan', 10); fb(3660, 'sigh2', 10)
fb(5640, 'look_up', 8); fb(5700, 'awe', 10); fb(5900, 'focus', 8); fb(6100, 'awe', 10); fb(6300, 'doubt', 10)
fb(5330, 'focus', 8); fb(5470, 'satisfied', 8); fb(5520, 'grin', 8); fb(5600, 'look_up', 8)
fb(6472, 'sigh2', 10); fb(6530, 'deadpan', 10)
# key body / legs / hips
hips = rig.pose.bones[P + 'Hips']
for f in sorted(BPOSE): key_pose(rig, f, BPOSE[f])
for f in sorted(LEGS):
    d = LEGS[f]; key_pose(rig, f, {k: v for k, v in d.items() if not k.startswith('_')})
    hips.location = (0, -d['_d'], 0); hips.keyframe_insert('location', frame=f)
# constant jumps at set changes for every bone channel and IK target (no in-between poses across a teleport)
jumps = sorted(set(x[0] for x in STANCE if x[0] > 1))
def hold_before(idb, frames):
    ad = idb.animation_data
    if not ad or not ad.action: return
    for fc in iter_fcurves(ad.action):
        kp = fc.keyframe_points
        for i in range(len(kp) - 1):
            a, b = kp[i].co.x, kp[i + 1].co.x
            if any(a < j <= b for j in frames) and b - a > 2: kp[i].interpolation = 'CONSTANT'
hold_before(rig, jumps)
for side in ('R', 'L'):
    for o in IKT[side][:2]: hold_before(o, jumps)
hold_before(SHOV, jumps + [b + 1 for a, b in dig_spans])
CH.face_beats(BODY, FACE, FEND)
expl = [130, 420, 760, 1180, 1330, 1450, 1620, 1820, 2150, 2400, 2600, 2800, 3800, 4000, 4430, 4560, 4660, 5200, 5420, 5560, 5720, 6500, 6650]
CH.blinks(BODY, sorted(set(expl + [f for f in range(70, FEND, 190) if all(abs(f - e) > 60 for e in expl)])))

# soil / filter clumps on the blade (lift -> toss), thrown forward, then hidden
M_SOIL = bpy.data.materials['Regolith'].copy(); M_SOIL.name = 'SoilClump'
for n_ in M_SOIL.node_tree.nodes:
    if n_.type == 'HUE_SAT': n_.inputs['Value'].default_value = 1.35
def clump(kind, name):
    if kind == 'soil':
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.09)
        for v in bm.verts: v.co *= 0.8 + 0.4 * rnd.random(); v.co.z *= 0.55
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(M_SOIL)
        for p in me.polygons: p.use_smooth = True
        o = OB.new(name, me); C_FX.objects.link(o); return o
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.085)
    for v in bm.verts: v.co.z *= 0.45
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(bpy.data.materials['FilterHeapNear'])
    o = OB.new(name, me); C_FX.objects.link(o)
    gn_scatter(name, o, 9000, 3, 1.0)
    return o
CLUMPS = {'soil': clump('soil', 'SoilClump'), 'filters': clump('filters', 'FilterClump')}
for o_ in CLUMPS.values(): C_CH.objects.link(o_)
for kind, o in CLUMPS.items():
    o.rotation_mode = 'QUATERNION'; vis = []
    for f0, f1, per, k in DIGS:
        if k != kind: continue
        for c0 in range(f0, f1, per):
            fa = c0 + int(per * 0.46); fr_ = c0 + int(per * 0.80); fe = fr_ + 22
            if fe > f1: break
            vis.append((fa, fe))
            for f in range(fa, fr_ + 1, 2):
                tip, uw, n = SHOVEL_TL.get(f, SHOVEL_TL.get(f - 1, (None, None, None)))
                if tip is None: continue
                o.location = tip + uw * 0.16 + n * 0.05
                o.rotation_quaternion = Matrix((n.cross(uw), uw, n)).transposed().to_quaternion() if False else (n.to_track_quat('Z', 'Y'))
                o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
            tip, uw, n = SHOVEL_TL.get(fr_, SHOVEL_TL.get(fr_ - 1))
            p0 = tip + uw * 0.16 + n * 0.05; vfwd = WD(fr_, (1.0, 0, 0))
            for k2 in range(1, 12):
                tt = k2 * 2 / 60.0
                o.location = p0 + vfwd * 2.2 * tt + V((0, 0, 1.8 * tt - (0.81 if on_moon_char(fr_) else 4.9) * tt * tt))
                o.keyframe_insert('location', frame=fr_ + k2 * 2)
    ranges_visible(o, vis)
    hold_before(o, [a for a, b in vis])

# ====================================================================== diggers (6 astronauts, CC-BY)
def import_digger():
    before = set(OB); bpy.ops.import_scene.gltf(filepath=os.path.join(GLB, 'astro1.glb'))
    new = [o for o in OB if o not in before]
    arm = [o for o in new if o.type == 'ARMATURE'][0]
    top = [o for o in new if o.parent is None]
    r = OB.new('Digger_SRC', None); C_CH.objects.link(r)
    for o in new:
        link_to(o, C_CH)
        if o.parent is None: o.parent = r
    vl.update()
    ms = [o for o in new if o.type == 'MESH']
    pts = [o.matrix_world @ V(c) for o in ms for c in o.bound_box]
    h = max(p.z for p in pts) - min(p.z for p in pts); s = 1.82 / h
    r.scale = (s, s, s); vl.update()
    pts = [o.matrix_world @ V(c) for o in ms for c in o.bound_box]
    r.location.z -= min(p.z for p in pts)
    return r, arm, ms, new
DIG_SRC, DARM, DMS, DNEW = import_digger()
print('DIGGER bones', [b.name for b in DARM.pose.bones][:8])
DPOS = [(-12.0, -497.4), (-8.4, -496.8), (-4.6, -497.2), (4.8, -497.0), (8.6, -497.5), (12.4, -496.9)]
DIGGERS = []
def biped_pose(arm_obj, f, ph):
    """simple two-hand digging pose on the 3ds Max biped: arms down-forward (never T-pose), spine bob"""
    s = math.sin(ph * 2 * math.pi)
    # measured on this biped: upper-arm local Z swings the arm forward, local Y lowers it (L +, R -)
    pose = {'Bip001 Spine_03': (0, 0, 8 + 8 * s), 'Bip001 Spine1_04': (0, 0, 4 + 5 * s),
            'Bip001 L UpperArm_010': (0, 64, 38 + 10 * s), 'Bip001 R UpperArm_021': (0, -64, 38 + 10 * s),
            'Bip001 L Forearm_011': (0, 0, 40 - 12 * s), 'Bip001 R Forearm_022': (0, 0, 40 - 12 * s)}
    for bn, e in pose.items():
        if bn not in arm_obj.pose.bones: continue
        pb = arm_obj.pose.bones[bn]; pb.rotation_mode = 'XYZ'
        pb.rotation_euler = [math.radians(a) for a in e]; pb.keyframe_insert('rotation_euler', frame=f)
for i, (x, y) in enumerate(DPOS):
    if i == 0:
        r, arm = DIG_SRC, DARM
    else:
        r = OB.new('Digger_%d' % i, None); C_CH.objects.link(r); r.scale = DIG_SRC.scale
        amap = {}
        for o in DNEW:
            c = o.copy()
            if o.type == 'ARMATURE': c.data = o.data; c.animation_data_clear()
            C_CH.objects.link(c); amap[o] = c
        for o, c in amap.items():
            c.parent = amap.get(o.parent, r) if o.parent is not None and o.parent in amap else r
            if c.parent == r and o.parent is not None and o.parent not in amap: c.parent = r
            c.matrix_parent_inverse = o.matrix_parent_inverse.copy()
            for md in c.modifiers:
                if md.type == 'ARMATURE' and md.object in amap: md.object = amap[md.object]
        arm = amap[DARM]
    r.location = (x, y, 0.0); r.rotation_euler = (0, 0, math.radians(rnd.uniform(-12, 12)))   # the model faces -Y natively (towards the apron cameras)
    DIGGERS.append((r, arm))
    # dig bob, phase offset; enter at f150-230 (rise from a kneel) and sink with the floor
    ph0 = rnd.random()
    for f in range(1, 2008, 10):
        biped_pose(arm, f, ph0 + (f / 76.0 if f > 512 + i * 8 else 0))   # v207: they dig from "now start digging"
    for f in range(1, 2008, 8):
        r.location = (x, y, floor_z(f)); r.keyframe_insert('location', frame=f)
    vis_tree(r, [(1, 2007)])
# digger shovels (simple copies of the shovel mesh, in front of each digger at blade-down angle, bobbing with them)
for i, (r, arm) in enumerate(DIGGERS):
    sh = OB.new('DiggerShovel%d' % i, SHOV.data); C_FX.objects.link(sh); sh.rotation_mode = 'XYZ'
    x, y = DPOS[i]
    for f in range(1, 2008, 10):
        bob = math.sin((rnd.random() if False else 0) + f / 76.0 * 2 * math.pi + i) if f > 512 + i * 8 else 0.0
        sh.location = (x - 0.05, y - 0.55, floor_z(f) + 0.05 + 0.12 * max(0, bob)); sh.rotation_euler = (math.radians(-24 - 8 * bob), 0, math.radians(rnd.uniform(-5, 5)))
        sh.keyframe_insert('location', frame=f); sh.keyframe_insert('rotation_euler', frame=f)
    ranges_visible(sh, [(205, 2007)])                 # v207: the shovels appear on "a shovel"
    for f_, s_ in ((205 + i * 2, 0.05), (213 + i * 2, 1.0)): sh.scale = (s_, s_, s_); sh.keyframe_insert('scale', frame=f_)

# ====================================================================== the pit, pole, line, berm, wall
PF = OB['PitFloor']
for f in range(FLOOR_F0 - 2, FLOOR_F1 + 3, 6):
    PF.location.z = floor_z(f); PF.keyframe_insert('location', index=2, frame=f)
    for k in range(4):
        w = OB['PitWall%d' % k]; w.scale.z = max(0.001, -floor_z(f)); w.keyframe_insert('scale', index=2, frame=f)
# 5 FT pole: planted at the south edge from frame 1 (survey marker); the dig reveals its foot stripes
POLE_P = V((2.0, -PIT + 1.4, 0.0))
M_RED = mat_basic('PoleRed', '#E5302A', rough=0.35); M_PW = mat_basic('PoleWhite', '#F7F7F2', rough=0.35)
for k in range(7):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.03, depth=0.3048, location=POLE_P + V((0, 0, -DEPTH + 0.3048 * (k + 0.5))))
    o = bpy.context.active_object; o.name = 'Pole%d' % k; link_to(o, C_FX); o.data.materials.append(M_RED if k % 2 == 0 else M_PW)
    o.pass_index = 4; ranges_visible(o, R_MOON)
pl = bpy.data.curves.new('PoleSign', 'FONT'); pl.body = '5 FT'; pl.font = FONT; pl.size = 0.16; pl.align_x = 'CENTER'; pl.extrude = 0.006
PSIGN = OB.new('PoleSign', pl); C_FX.objects.link(PSIGN); pl.materials.append(mat_basic('SignInk', '#E5302A', rough=0.4))
PSIGN.location = POLE_P + V((0.0, -0.05, 0.62)); PSIGN.rotation_euler = (math.radians(90), 0, 0)
bpy.ops.mesh.primitive_plane_add(size=1, location=POLE_P + V((0, -0.035, 0.665)), rotation=(math.radians(90), 0, 0))
pb_ = bpy.context.active_object; pb_.name = 'PoleBoard'; link_to(pb_, C_FX); pb_.scale = (0.56, 0.26, 1); pb_.data.materials.append(M_PW)
ranges_visible(PSIGN, R_MOON); ranges_visible(pb_, R_MOON)
# glowing boundary line (B01): drawn around the square f230-360
M_LINE = bpy.data.materials.new('BoundaryGlow'); M_LINE.use_nodes = True
Nl = M_LINE.node_tree.nodes
for n in list(Nl):
    if n.type == 'BSDF_PRINCIPLED': Nl.remove(n)
em = Nl.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*srgb('#33E6FF'), 1); em.inputs['Strength'].default_value = 3.5
M_LINE.node_tree.links.new(em.outputs[0], Nl['Material Output'].inputs[0])
prof = bpy.data.curves.new('LineProfile', 'CURVE'); prof.dimensions = '2D'; sp0 = prof.splines.new('POLY'); sp0.points.add(1)
sp0.points[0].co = (-0.75, 0, 0, 1); sp0.points[1].co = (0.75, 0, 0, 1)
PROF = OB.new('LineProfile', prof); bpy.data.collections['LIB'].objects.link(PROF)
cu = bpy.data.curves.new('BoundaryLine', 'CURVE'); cu.dimensions = '3D'; cu.bevel_mode = 'OBJECT'; cu.bevel_object = PROF; cu.twist_mode = 'Z_UP'
sp_ = cu.splines.new('POLY'); corners = [(0, -PIT), (PIT, -PIT), (PIT, PIT), (-PIT, PIT), (-PIT, -PIT), (0, -PIT)]
sp_.points.add(len(corners) - 1)
for i, (x, y) in enumerate(corners): sp_.points[i].co = (x, y, 0.06, 1)
LINE = OB.new('BoundaryLine', cu); C_FX.objects.link(LINE); cu.materials.append(M_LINE); LINE.pass_index = 5
cu.bevel_factor_mapping_end = 'SPLINE'
keys(cu, 'bevel_factor_end', [(1, 0.0), (232, 0.0), (360, 1.0)], 'LINEAR')
ranges_visible(LINE, [(232, 470)])   # marking device: gone before the camera drops to rim level
# corner flags
for k, (x, y) in enumerate(((PIT, PIT), (-PIT, PIT), (PIT, -PIT), (-PIT, -PIT))):
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.35, depth=24, location=(x, y, 12))
    fp = bpy.context.active_object; fp.name = 'FlagPole%d' % k; link_to(fp, C_FX); fp.data.materials.append(M_PW)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x + 4.5, y, 21), rotation=(math.radians(90), 0, 0))
    fl = bpy.context.active_object; fl.name = 'Flag%d' % k; link_to(fl, C_FX); fl.scale = (9, 5, 1); fl.data.materials.append(M_LINE)
    for o in (fp, fl):
        fz = 300 + 20 * k
        keys(o, 'scale', [(fz - 1, (o.scale.x, o.scale.y, 0.001)), (fz + 8, tuple(o.scale) if o != fp else (1, 1, 1))], 'BEZIER')
        ranges_visible(o, [(fz - 1, 1700)])
# berm grows f800-1080; south segments slump twice in B03 (f1230 / f1380) and regrow between
BERMS = [o for o in OB if o.name.startswith('Berm_')]
C_BL = bpy.data.collections.new('BERMLIT'); sc.collection.children.link(C_BL); C_BL.hide_render = False
for o in BERMS: C_BL.objects.link(o)
for k in range(4):
    if OB.get('PitWall%d' % k): C_BL.objects.link(OB['PitWall%d' % k])
BSUN = OB.new('BermFill', bpy.data.lights.new('BermFill', 'SUN')); sc.collection.objects.link(BSUN)
BSUN.data.energy = 2.2; BSUN.data.angle = math.radians(20); BSUN.rotation_euler = (math.radians(-62), 0, math.radians(8))
BSUN.light_linking.receiver_collection = C_BL
for f_, e_ in ((1, 0.0), (690, 0.0), (700, 2.2), (1460, 2.2), (1470, 0.0), (1645, 0.0), (1652, 2.2), (1990, 2.2), (2000, 0.0)):   # only in the re-staged B02-B04 shots
    BSUN.data.energy = e_; BSUN.data.keyframe_insert('energy', frame=f_)
for o in BERMS:
    keys(o, 'scale', [(1, (1, 1, 0.001)), (800, (1, 1, 0.001)), (1080, (1, 1, 1.0))], 'BEZIER')
def slump(o, f, regrow=None):
    o.scale = (1, 1, 1.0); o.keyframe_insert('scale', frame=f)
    o.scale = (1, 1.25, 0.42); o.keyframe_insert('scale', frame=f + 26)
    if regrow:
        o.keyframe_insert('scale', frame=regrow[0]); o.scale = (1, 1, 1.0); o.keyframe_insert('scale', frame=regrow[1])
slump(OB['Berm_S1'], 1226, (1296, 1350)); slump(OB['Berm_S1'], 1378)
slump(OB['Berm_S0'], 1392); slump(OB['Berm_S2'], 1236, (1300, 1356)); slump(OB['Berm_S2'], 1400)
# dust plumes (alpha cards facing the camera are set by a Track To on the camera)
M_DUST = bpy.data.materials.new('Dust'); M_DUST.use_nodes = True
Nd = M_DUST.node_tree.nodes; Ld = M_DUST.node_tree.links
for n in list(Nd):
    if n.type == 'BSDF_PRINCIPLED': Nd.remove(n)
tcd = Nd.new('ShaderNodeTexCoord'); nzd = Nd.new('ShaderNodeTexNoise'); nzd.inputs['Scale'].default_value = 3.5; nzd.inputs['Detail'].default_value = 5
Ld.new(tcd.outputs['Generated'], nzd.inputs['Vector'])
gd = Nd.new('ShaderNodeTexGradient'); gd.gradient_type = 'SPHERICAL'
mpd = Nd.new('ShaderNodeMapping'); mpd.inputs['Location'].default_value = (0.5, 0.5, 0); Ld.new(tcd.outputs['Generated'], mpd.inputs['Vector'])
sb = Nd.new('ShaderNodeVectorMath'); sb.operation = 'SUBTRACT'; sb.inputs[1].default_value = (0.5, 0.5, 0.5); Ld.new(tcd.outputs['Generated'], sb.inputs[0])
ln = Nd.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; Ld.new(sb.outputs[0], ln.inputs[0])
fo = Nd.new('ShaderNodeMapRange'); fo.inputs['From Min'].default_value = 0.5; fo.inputs['From Max'].default_value = 0.1; Ld.new(ln.outputs['Value'], fo.inputs['Value'])
mu = Nd.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; Ld.new(fo.outputs['Result'], mu.inputs[0]); Ld.new(nzd.outputs['Fac'], mu.inputs[1])
oi = Nd.new('ShaderNodeObjectInfo'); mu2 = Nd.new('ShaderNodeMath'); mu2.operation = 'MULTIPLY'; Ld.new(mu.outputs[0], mu2.inputs[0]); Ld.new(oi.outputs['Alpha'], mu2.inputs[1])
dif = Nd.new('ShaderNodeBsdfDiffuse'); dif.inputs['Color'].default_value = (*srgb('#BDB7AE'), 1)
trd = Nd.new('ShaderNodeBsdfTransparent'); mxd = Nd.new('ShaderNodeMixShader')
Ld.new(mu2.outputs[0], mxd.inputs[0]); Ld.new(trd.outputs[0], mxd.inputs[1]); Ld.new(dif.outputs[0], mxd.inputs[2]); Ld.new(mxd.outputs[0], Nd['Material Output'].inputs[0])
DUSTS = []
def dust(name, loc, f0, size0, size1, dur=90):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc)
    o = bpy.context.active_object; o.name = name; link_to(o, C_FX); o.data.materials.append(M_DUST)
    o.visible_shadow = False
    keys(o, 'scale', [(f0, (size0, size0, 1)), (f0 + dur, (size1, size1, 1))], 'LINEAR')
    keys(o, 'color', [(f0, (1, 1, 1, 0.0)), (f0 + 12, (1, 1, 1, 0.85)), (f0 + dur, (1, 1, 1, 0.0))], 'BEZIER')
    ranges_visible(o, [(f0, f0 + dur)]); DUSTS.append(o); return o
for k, (x, f0) in enumerate(((0, 1236), (-30, 1244), (36, 1250), (6, 1386), (-50, 1398), (52, 1408))):
    dust('Dust%d' % k, V((x, -527, 9)), f0, 6, 34)
for f0, f1, per, kind in DIGS:          # small puff at every blade bite on the Moon
    if kind != 'soil': continue
    for c0 in range(f0, f1, per * 2):
        fb_ = c0 + int(per * 0.24)
        if fb_ + 40 > f1: break
        tip = SHOVEL_TL.get(fb_, SHOVEL_TL.get(fb_ + 1))[0]
        dust('Puff%d' % fb_, tip + V((0, 0, 0.12)), fb_, 0.15, 0.9, 40)
# iron courses drop one after another (B04), then stay
COURSES = sorted([o for o in OB if o.name.startswith('IronCourse')], key=lambda o: o.name)
for c, o in enumerate(COURSES):
    fl = 1680 + c * 20
    keys(o, 'location', [(1, (0, 0, 900.0)), (fl - 16, (0, 0, 140.0 + c * 36)), (fl, (0, 0, 0.0)), (fl + 3, (0, 0, 0.6)), (fl + 6, (0, 0, 0.0))], 'LINEAR')
    ranges_visible(o, [(fl - 16, J_TO_EARTH1 - 1)] + [r for r in R_MOON if r[0] >= J_TO_EARTH1])
ranges_visible(OB['WallTopLip'], [(1880, J_TO_EARTH1 - 1)] + [r for r in R_MOON if r[0] >= J_TO_EARTH1])
# height ruler on the west wall's inner face (B04 + B15)
M_RULE = mat_basic('RulerWhite', '#FFFFFF', rough=0.4, emit=1.5)
RX = -WALL_IN + 0.15; RY = -150.0
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((RX, RY, WALL_H / 2)) @ Matrix.Diagonal((0.2, 2.0, WALL_H, 1)))
for k in range(0, 361, 10):
    w = 14 if k % 50 == 0 else 6
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((RX, RY + w / 2, k)) @ Matrix.Diagonal((0.2, w, 1.0, 1)))
RULER = OB.new('Ruler', bpy.data.meshes.new('Ruler')); bm.to_mesh(RULER.data); bm.free(); C_FX.objects.link(RULER); RULER.data.materials.append(M_RULE)
RLAB = []
for k in (100, 200, 300):
    t = bpy.data.curves.new('RL%d' % k, 'FONT'); t.body = '%d m' % k; t.font = FONT; t.size = 14; t.extrude = 0.2
    o = OB.new('RulerLabel%d' % k, t); C_FX.objects.link(o); t.materials.append(M_RULE)
    o.location = (RX + 0.4, RY + 3, k - 5); o.rotation_euler = (math.radians(90), 0, math.radians(90)); RLAB.append(o)
for o in [RULER] + RLAB: ranges_visible(o, [(1700, J_TO_EARTH1 - 1)] + [r for r in R_MOON if r[0] >= J_TO_EARTH1])

# ====================================================================== holo order card (B04): floats beside MAIN, never touched
M_HOLO = bpy.data.materials.new('Holo'); M_HOLO.use_nodes = True
Nh = M_HOLO.node_tree.nodes
for n in list(Nh):
    if n.type == 'BSDF_PRINCIPLED': Nh.remove(n)
eh = Nh.new('ShaderNodeEmission'); eh.inputs['Color'].default_value = (*srgb('#0E4C7A'), 1); eh.inputs['Strength'].default_value = 1.6
M_HOLO.node_tree.links.new(eh.outputs[0], Nh['Material Output'].inputs[0])
M_TXT = mat_basic('HoloText', '#FFFFFF', rough=0.4, emit=3.0); M_STAMP = mat_basic('Stamp', '#FF3B30', rough=0.4, emit=2.5)
CARD = OB.new('OrderCard', None); C_FX.objects.link(CARD)
cpos = W(1500, 0.55, 0.62, 1.55); CARD.location = cpos
CARD.rotation_euler = (0, 0, 0)
bpy.ops.mesh.primitive_plane_add(size=1); cp = bpy.context.active_object; cp.name = 'CardPanel'; link_to(cp, C_FX)
cp.parent = CARD; cp.location = (0, 0, 0); cp.scale = (0.62, 0.42, 1); cp.data.materials.append(M_HOLO)
def txt(name, body_, size, loc, mat, parent):
    t = bpy.data.curves.new(name, 'FONT'); t.body = body_; t.font = FONT; t.size = size; t.align_x = 'CENTER'; t.align_y = 'CENTER'
    o = OB.new(name, t); C_FX.objects.link(o); t.materials.append(mat); o.parent = parent; o.location = loc; return o
t1 = txt('CardT1', 'ORDER: IRON', 0.075, (0, 0.11, 0.003), M_TXT, CARD)
t2 = txt('CardT2', '100,000,000 t', 0.085, (0, -0.01, 0.003), M_TXT, CARD)
st = txt('CardStamp', 'ORDERED', 0.07, (0.05, -0.13, 0.006), M_STAMP, CARD); st.rotation_euler = (0, 0, math.radians(12))
# v203 (director): the order is a tablet in MAIN's right hand, not a floating full-screen card
TS = 0.40   # card -> tablet screen scale
_face = W(1500, 0.08, 0.0, 1.62)
CARD.location = TAB_C; CARD.rotation_mode = 'QUATERNION'
TAB_N = (WD(1500, (1.0, 0.0, 0.0)) * 0.7 + V((0, 0, 1.0))).normalized()
CARD.rotation_quaternion = TAB_N.to_track_quat('Z', 'Y')   # he shows the screen: faces forward-up
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, -0.012)) @ Matrix.Diagonal((0.70, 0.50, 0.02, 1)))
TAB = OB.new('TabletBody', bpy.data.meshes.new('TabletBody')); bm.to_mesh(TAB.data); bm.free(); C_FX.objects.link(TAB); TAB.parent = CARD
TAB.data.materials.append(mat_basic('TabletShell', '#1C1F24', rough=0.35))
keys(CARD, 'scale', [(1496, (0.001, 0.001, 0.001)), (1506, (TS, TS, TS)), (1640, (TS, TS, TS)), (1650, (0.001, 0.001, 0.001))], 'BEZIER')   # v203: tablet appears in his hand, gone before the wall shot
keys(st, 'scale', [(1578, (2.4, 2.4, 2.4)), (1584, (0.92, 0.92, 0.92)), (1588, (1, 1, 1))], 'BEZIER')
for o in (cp, t1, t2, TAB): ranges_visible(o, [(1496, 1651)])
ranges_visible(st, [(1578, 1651)])

# ====================================================================== ships
def ship_proto(name, length):
    r, ms = import_glb(os.path.join(GLB, 'cargoship.glb'), bpy.data.collections['LIB'], name, target_size=length, axis='max')
    ob = bake_root(r, bpy.data.collections['LIB'], name)
    return ob
SHIP_SM = ship_proto('ShipSmall', 8.0)
SHIP_BIG = ship_proto('ShipBig', 40.0)
# measure the ship's long axis + thrusters: the model's flat bottom faces -Z; cargo box faces +Y?
def ship_inst(name, proto, coll_):
    o = OB.new(name, proto.data); coll_.objects.link(o); o.rotation_mode = 'XYZ'; return o
M_FLAME = bpy.data.materials.new('Flame'); M_FLAME.use_nodes = True
Nf = M_FLAME.node_tree.nodes
for n in list(Nf):
    if n.type == 'BSDF_PRINCIPLED': Nf.remove(n)
ef = Nf.new('ShaderNodeEmission'); ef.inputs['Color'].default_value = (*srgb('#7FE3FF'), 1); ef.inputs['Strength'].default_value = 12
M_FLAME.node_tree.links.new(ef.outputs[0], Nf['Material Output'].inputs[0])
def flame(parent, scale_len, name):
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.22 * scale_len, radius2=0.0, depth=0.9 * scale_len, location=(0, 0, 0))
    o = bpy.context.active_object; o.name = name; link_to(o, C_FX); o.data.materials.append(M_FLAME)
    o.rotation_euler = (math.pi, 0, 0); o.parent = parent; o.location = (0, 0, -0.45 * scale_len - 0.1 * scale_len); o.visible_shadow = False
    return o
# B07 hero launch ship on the pad
PADC = EY + V((-150.0, 70.0, 1.0))
LSHIP = ship_inst('LaunchShip', SHIP_SM, C_FX)
LSHIP.location = PADC + V((0, 0, 1.2)); LSHIP.pass_index = 6
lf = flame(LSHIP, 8.0 * 0.35, 'LaunchFlame')
for f, z in ((1, 0.0), (2880, 0.0), (2900, 3.0), (2930, 30.0), (2960, 110.0), (2990, 240.0)):
    LSHIP.location = PADC + V((0, 0, 1.2 + z)); LSHIP.keyframe_insert('location', frame=f)
ranges_visible(LSHIP, [(J_TO_EARTH1, J_TO_SPACE1 - 1)]); ranges_visible(lf, [(2878, J_TO_SPACE1 - 1)])
keys(lf, 'scale', [(2878, (0.4, 0.4, 0.2)), (2890, (1, 1, 1.3)), (2900, (1, 1, 1))], 'BEZIER')
# chute from the mountain flank to the ship hatch: open trough + moving filter stream
CH0 = EY + V((-104.0, 112.0, 26.0)); CH1 = PADC + V((0, 0, 9.5))
d_ = CH1 - CH0
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0.5, 0, 0)) @ Matrix.Diagonal((1.0, 2.4, 0.15, 1)))
for s in (-1, 1): bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0.5, s * 1.25, 0.45)) @ Matrix.Diagonal((1.0, 0.12, 0.9, 1)))
CHUTE = OB.new('Chute', bpy.data.meshes.new('Chute')); bm.to_mesh(CHUTE.data); bm.free(); C_FX.objects.link(CHUTE)
CHUTE.data.materials.append(bpy.data.materials['BeltFrame'])
CHUTE.location = CH0; CHUTE.scale = (d_.length, 1, 1); CHUTE.rotation_euler = d_.to_track_quat('X', 'Z').to_euler()
M_STREAM = bpy.data.materials.new('FilterStream'); M_STREAM.use_nodes = True
Ns = M_STREAM.node_tree.nodes; Ls = M_STREAM.node_tree.links; Ps = Ns['Principled BSDF']
tcs = Ns.new('ShaderNodeTexCoord'); mps = Ns.new('ShaderNodeMapping'); Ls.new(tcs.outputs['UV'], mps.inputs['Vector'])
vos = Ns.new('ShaderNodeTexVoronoi'); vos.inputs['Scale'].default_value = 40; Ls.new(mps.outputs[0], vos.inputs['Vector'])
crs = Ns.new('ShaderNodeValToRGB'); Ls.new(vos.outputs['Color'], crs.inputs['Fac']); crs.color_ramp.interpolation = 'CONSTANT'
crs.color_ramp.elements[0].color = (*srgb('#D07B2E'), 1); crs.color_ramp.elements[1].position = 0.6; crs.color_ramp.elements[1].color = (*srgb('#F4F1EA'), 1)
Ls.new(crs.outputs['Color'], Ps.inputs['Base Color']); Ps.inputs['Roughness'].default_value = 0.7
bpy.ops.mesh.primitive_plane_add(size=1); STRM = bpy.context.active_object; STRM.name = 'ChuteStream'; link_to(STRM, C_FX)
STRM.data.materials.append(M_STREAM); STRM.parent = CHUTE; STRM.location = (0.5, 0, 0.12); STRM.scale = (1.0, 2.2, 1)
keys(mps, 'inputs[1].default_value', [(2723, (0, 0, 0)), (2860, (-18.0, 0, 0))], 'LINEAR', idx=-1) if False else None
mps.inputs['Location'].default_value = (0, 0, 0); mps.inputs['Location'].keyframe_insert('default_value', frame=2700)
mps.inputs['Location'].default_value = (-9.0, 0, 0); mps.inputs['Location'].keyframe_insert('default_value', frame=2860)
for fc in iter_fcurves(M_STREAM.node_tree.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'LINEAR'
ranges_visible(CHUTE, [(J_TO_EARTH1, J_TO_SPACE1 - 1)]); ranges_visible(STRM, [(2700, 2862)])
# ---- space diorama: the one-ship loop (B08) + the swarm (B09 end)
EARTH_C = SP; MOON_C = SP + V((70.0, 30.0, 240.0))
def loop_point(t):
    """ellipse between the two globes (t 0..1), slightly above the plane"""
    a = (MOON_C - EARTH_C); c = (EARTH_C + MOON_C) / 2; L_ = a.length; ax = a.normalized(); up = V((0, -1, 0)); sd = ax.cross(up).normalized()
    return c + ax * math.cos(2 * math.pi * t) * (L_ / 2 + 2) + sd * math.sin(2 * math.pi * t) * 55 + up * math.sin(2 * math.pi * t) * 8
cu = bpy.data.curves.new('LoopPath', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.35
sp_ = cu.splines.new('POLY'); sp_.points.add(119)
for i in range(120): sp_.points[i].co = (*loop_point(i / 119.0), 1)
LOOP = OB.new('LoopPath', cu); C_FX.objects.link(LOOP); cu.materials.append(M_LINE)
ranges_visible(LOOP, [(J_TO_SPACE1, INS[0][0] - 1)])
SSHIP = ship_inst('LoopShip', SHIP_SM, C_FX); SSHIP.scale = (1.6, 1.6, 1.6); SSHIP.pass_index = 6
for f in range(J_TO_SPACE1, J_TO_EARTH2, 2):
    t = (f - J_TO_SPACE1) / 66.0
    p = loop_point(t); q = loop_point(t + 0.01)
    SSHIP.location = p; SSHIP.rotation_euler = (q - p).to_track_quat('Y', 'Z').to_euler()
    SSHIP.keyframe_insert('location', frame=f); SSHIP.keyframe_insert('rotation_euler', frame=f)
ranges_visible(SSHIP, [(J_TO_SPACE1, J_TO_EARTH2 - 1)])
SWARM = []
for i in range(40):
    o = ship_inst('Swarm%02d' % i, SHIP_SM, C_FX); o.scale = (1.3, 1.3, 1.3); SWARM.append(o)
    for f in range(J_TO_SPACE2, J_TO_MOON1, 2):
        t = ((f - J_TO_SPACE2) / 150.0 + i / 40.0) % 1.0
        p = loop_point(t); q = loop_point(t + 0.01)
        o.location = p; o.rotation_euler = (q - p).to_track_quat('Y', 'Z').to_euler()
        o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    ranges_visible(o, [(J_TO_SPACE2, J_TO_MOON1 - 1)])
# ---- fleet: 40 x 25 instances (GN grid) with a wave launch keyed by a "Launch" value
FLEET = OB.new('Fleet', bpy.data.meshes.new('FleetPts')); C_FX.objects.link(FLEET); FLEET.location = FLEET0
ng = bpy.data.node_groups.new('FleetGN', 'GeometryNodeTree')
ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
ng.interface.new_socket('Launch', in_out='INPUT', socket_type='NodeSocketFloat')
ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
N = ng.nodes; L = ng.links; gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
gr = N.new('GeometryNodeMeshGrid'); gr.inputs['Size X'].default_value = 39 * 30; gr.inputs['Size Y'].default_value = 24 * 30
gr.inputs['Vertices X'].default_value = 40; gr.inputs['Vertices Y'].default_value = 25
mp_ = N.new('GeometryNodeMeshToPoints'); L.new(gr.outputs['Mesh'], mp_.inputs['Mesh'])
tr_ = N.new('GeometryNodeTransform'); tr_.inputs['Translation'].default_value = (585, 360, 0); L.new(mp_.outputs[0], tr_.inputs['Geometry'])
# skip the hero slot (0,0): it is a real object with the stencil
pos = N.new('GeometryNodeInputPosition'); vlen = N.new('ShaderNodeVectorMath'); vlen.operation = 'LENGTH'; L.new(pos.outputs[0], vlen.inputs[0])
cmp = N.new('FunctionNodeCompare'); cmp.data_type = 'FLOAT'; cmp.operation = 'LESS_THAN'; cmp.inputs['B'].default_value = 1.0
L.new(vlen.outputs['Value'], cmp.inputs['A'])
dl = N.new('GeometryNodeDeleteGeometry'); L.new(tr_.outputs[0], dl.inputs['Geometry']); L.new(cmp.outputs['Result'], dl.inputs['Selection'])
oi_ = N.new('GeometryNodeObjectInfo'); oi_.inputs['Object'].default_value = SHIP_BIG
ip = N.new('GeometryNodeInstanceOnPoints'); L.new(dl.outputs[0], ip.inputs['Points']); L.new(oi_.outputs['Geometry'], ip.inputs['Instance']); ip.inputs['Scale'].default_value = (3.0, 3.0, 3.0)   # ~30 m 'enormous' cargo ships
# wave: height = max(0, Launch - dist/40)^2 * 60 (front rows lift first)
dist = N.new('ShaderNodeVectorMath'); dist.operation = 'LENGTH'; L.new(pos.outputs[0], dist.inputs[0])
dv = N.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = 60.0; L.new(dist.outputs['Value'], dv.inputs[0])
sb_ = N.new('ShaderNodeMath'); sb_.operation = 'SUBTRACT'; L.new(gi.outputs['Launch'], sb_.inputs[0]); L.new(dv.outputs[0], sb_.inputs[1])
mx_ = N.new('ShaderNodeMath'); mx_.operation = 'MAXIMUM'; mx_.inputs[1].default_value = 0.0; L.new(sb_.outputs[0], mx_.inputs[0])
pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.0; L.new(mx_.outputs[0], pw.inputs[0])
ml = N.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; ml.inputs[1].default_value = 40.0; L.new(pw.outputs[0], ml.inputs[0])
cz = N.new('ShaderNodeCombineXYZ'); L.new(ml.outputs[0], cz.inputs['Z'])
ti = N.new('GeometryNodeTranslateInstances'); L.new(ip.outputs[0], ti.inputs['Instances']); L.new(cz.outputs[0], ti.inputs['Translation'])
L.new(ti.outputs[0], go.inputs[0])
FLEET.modifiers.new('GN', 'NODES').node_group = ng
gn_key(FLEET, 'Launch', 1, 0.0); gn_key(FLEET, 'Launch', 4020, 0.0); gn_key(FLEET, 'Launch', 4200, 7.0); gn_key(FLEET, 'Launch', 4361, 11.0)   # v203: keeps lifting while MAIN watches
ranges_visible(FLEET, [(J_TO_EARTH2, J_TO_SPACE2 - 1)])
HSHIP = ship_inst('HeroShip', SHIP_BIG, C_FX); HSHIP.location = FLEET0 + V((0, 0, 0.0)); HSHIP.pass_index = 6; HSHIP.scale = (3.0, 3.0, 3.0)
hf = flame(HSHIP, 40 * 0.12, 'HeroFlame')   # v203: smaller (seen close behind MAIN now)
for f, z in ((J_TO_EARTH2, 0.0), (4020, 0.0), (4060, 10.0), (4120, 80.0), (4200, 320.0)):
    HSHIP.location = FLEET0 + V((0, 0, z)); HSHIP.keyframe_insert('location', frame=f)
ranges_visible(HSHIP, [(J_TO_EARTH2, J_TO_SPACE2 - 1)]); ranges_visible(hf, [(4018, J_TO_SPACE2 - 1)])
STEN = bpy.data.curves.new('Stencil', 'FONT'); STEN.body = '1,700 t'; STEN.font = FONT; STEN.size = 4.2; STEN.align_x = 'CENTER'; STEN.align_y = 'CENTER'
STO = OB.new('HullStencil', STEN); C_FX.objects.link(STO); STEN.materials.append(mat_basic('StencilInk', '#FFD21F', rough=0.4, emit=0.6))
STO.parent = HSHIP
LOGO_DARK = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'brand', 'DaKrasFilms_logo_white.png'))
def logo_plane(name, img, w, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), board=None):
    m = bpy.data.materials.new(name + 'Mat'); m.use_nodes = True; N_ = m.node_tree.nodes; L_ = m.node_tree.links; P_ = N_['Principled BSDF']
    t = N_.new('ShaderNodeTexImage'); t.image = img; L_.new(t.outputs['Color'], P_.inputs['Base Color']); L_.new(t.outputs['Alpha'], P_.inputs['Alpha'])
    P_.inputs['Emission Color'].default_value = (1, 1, 1, 1); L_.new(t.outputs['Color'], P_.inputs['Emission Color']); P_.inputs['Emission Strength'].default_value = 0.4
    bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.active_object; o.name = name; link_to(o, C_FX)
    asp = img.size[1] / img.size[0]; o.scale = (w, w * asp, 1); o.data.materials.append(m)
    if parent: o.parent = parent
    o.location = loc; o.rotation_euler = rot; return o
# ====================================================================== Moon mountain (B10+), pit fill (B12-B13), rising pile (B15)
def cone(name, r, h, loc, mat, seed):
    rr = random.Random(seed); bm = bmesh.new(); seg, rings = 96, 20
    top = bm.verts.new((0, 0, h)); rows = []
    for i in range(1, rings + 1):
        t = i / rings; row = []
        for k in range(seg):
            a = 2 * math.pi * k / seg; rad = r * t * (1 + 0.05 * (math.sin(a * 5 + seed) + rr.random() - 0.5))
            row.append(bm.verts.new((rad * math.cos(a), rad * math.sin(a), max(0, h * (1 - t) ** 1.2))))
        rows.append(row)
    for k in range(seg): bm.faces.new((top, rows[0][k], rows[0][(k + 1) % seg]))
    for i in range(rings - 1):
        for k in range(seg): bm.faces.new((rows[i][k], rows[i + 1][k], rows[i + 1][(k + 1) % seg], rows[i][(k + 1) % seg]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    o = OB.new(name, me); C_FX.objects.link(o); o.location = loc; return o
M_HEAP = bpy.data.materials['FilterHeap']
MMTN = cone('MoonMountain', 650.0, 430.0, V((1330.0, -40.0, 0.0)), M_HEAP, 11)
keys(MMTN, 'scale', [(1, (0.001, 0.001, 0.001)), (4420, (0.001, 0.001, 0.001)), (4470, (0.35, 0.35, 0.3)), (4620, (1, 1, 1)),
                     (5120, (1, 1, 1)), (5300, (0.97, 0.97, 0.95)), (5600, (0.95, 0.95, 0.93)), (5848, (0.94, 0.94, 0.92)), (6440, (0.6, 0.6, 0.35))], 'BEZIER')
ranges_visible(MMTN, [(4420, J_TO_EARTH3 - 1), (J_TO_MOON2, J_TO_EARTH4 - 1)])
bpy.ops.mesh.primitive_grid_add(x_subdivisions=60, y_subdivisions=60, size=2 * PIT - 0.2)
FILLF = bpy.context.active_object; FILLF.name = 'PitFill'; link_to(FILLF, C_FX); FILLF.data.materials.append(bpy.data.materials['FilterHeapNear'])
keys(FILLF, 'location', [(5106, (0, 0, -DEPTH + 0.02)), (5130, (0, 0, -DEPTH + 0.02)), (5320, (0, 0, -1.15)), (5345, (0, 0, -1.15)), (5480, (0, 0, 0.02))], 'BEZIER')
ranges_visible(FILLF, [(5106, J_TO_EARTH4 - 1)])
gn_scatter('PitFillTop', FILLF, 0.0, 1, 1.0) if False else None
# pile: displaced mound over the ring interior, rises 0 -> ~300 m (scale z)
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=80, y_segments=80, size=WALL_IN - 0.5)
nz_r = random.Random(5)
for v in bm.verts:
    x, y = v.co.x / WALL_IN, v.co.y / WALL_IN; r2 = min(1.0, (x * x + y * y))
    v.co.z = 0.84 + 0.16 * (1 - r2) + 0.025 * math.sin(v.co.x * 0.02 + 1) * math.cos(v.co.y * 0.017) + 0.01 * (nz_r.random() - 0.5)
PILE = OB.new('Pile', bpy.data.meshes.new('Pile')); bm.to_mesh(PILE.data); bm.free(); C_FX.objects.link(PILE)
PILE.data.materials.append(M_HEAP)
for p in PILE.data.polygons: p.use_smooth = True
keys(PILE, 'scale', [(5848, (1, 1, 0.002)), (5870, (1, 1, 0.01)), (6380, (1, 1, 300.0)), (6448, (1, 1, 306.0))], 'BEZIER')
ranges_visible(PILE, [(5860, J_TO_EARTH4 - 1)])
# dump ships over the pit (B12, B15) and the arrival ships (B10): hovering instances with falling filter streams
DUMPS = []
M_FALL = bpy.data.materials.new('FilterFall'); M_FALL.use_nodes = True
Nq = M_FALL.node_tree.nodes; Lq = M_FALL.node_tree.links; Pq = Nq['Principled BSDF']
tcq = Nq.new('ShaderNodeTexCoord'); vq = Nq.new('ShaderNodeTexVoronoi'); vq.inputs['Scale'].default_value = 1.4; Lq.new(tcq.outputs['Object'], vq.inputs['Vector'])
crq = Nq.new('ShaderNodeValToRGB'); Lq.new(vq.outputs['Color'], crq.inputs['Fac']); crq.color_ramp.interpolation = 'CONSTANT'
crq.color_ramp.elements[0].color = (*srgb('#D9893B'), 1); crq.color_ramp.elements[1].position = 0.55; crq.color_ramp.elements[1].color = (*srgb('#F6F2EA'), 1)
Lq.new(crq.outputs['Color'], Pq.inputs['Base Color']); Pq.inputs['Roughness'].default_value = 0.8
nq = Nq.new('ShaderNodeTexNoise'); nq.inputs['Scale'].default_value = 0.08; nq.inputs['Detail'].default_value = 4; Lq.new(tcq.outputs['Object'], nq.inputs['Vector'])
rq = Nq.new('ShaderNodeMapRange'); rq.inputs['From Min'].default_value = 0.42; rq.inputs['From Max'].default_value = 0.62; Lq.new(nq.outputs['Fac'], rq.inputs['Value'])
trq = Nq.new('ShaderNodeBsdfTransparent'); mq = Nq.new('ShaderNodeMixShader'); Lq.new(rq.outputs['Result'], mq.inputs[0])
Lq.new(trq.outputs[0], mq.inputs[1]); Lq.new(Pq.outputs[0], mq.inputs[2]); Lq.new(mq.outputs[0], Nq['Material Output'].inputs[0])
def dump_ship(name, loc, rr, stream_len):
    o = ship_inst(name, SHIP_BIG, C_FX); o.location = loc; o.rotation_euler = (0, 0, rnd.uniform(0, 6.28)); o.scale = (2.0, 2.0, 2.0)
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=26.0, radius2=12.0, depth=stream_len)
    s = bpy.context.active_object; s.name = name + '_Stream'; link_to(s, C_FX); s.data.materials.append(M_FALL); s.visible_shadow = False
    s.location = loc + V((0, 0, -stream_len / 2 - 2))
    ranges_visible(o, rr); ranges_visible(s, rr); DUMPS.append((o, s)); return o, s
for k, (x, y) in enumerate(((1150, -200), (1380, 120), (1250, -380))):     # B10 arrivals over the Moon mountain site
    o, s = dump_ship('ArriveShip%d' % k, V((x, y, 330.0)), [(J_TO_MOON1, 4660)], 320)
    for f, z in ((J_TO_MOON1, 700.0), (4440, 330.0), (4660, 330.0)):
        o.location.z = z; o.keyframe_insert('location', index=2, frame=f); s.location.z = z - 162; s.keyframe_insert('location', index=2, frame=f)
    keys(s, 'scale', [(4430, (1, 1, 0.01)), (4446, (1, 1, 1.0))], 'BEZIER')
for k, (x, y) in enumerate(((-200, 120), (150, -60), (260, 300), (-320, -250), (40, 380))):     # B12 + B15 dumps over the pit
    o, s = dump_ship('DumpShip%d' % k, V((x, y, 150.0)), [(J_TO_MOON2, 5329), (5848, J_TO_EARTH4 - 1)], 140)
    for f, z in ((J_TO_MOON2, 150.0), (5848, 150.0), (5870, 153.0), (6380, 300 * 0.93 + 150.0), (6448, 306 * 0.93 + 150.0)):
        o.location.z = z; o.keyframe_insert('location', index=2, frame=f); s.location.z = z - 72; s.keyframe_insert('location', index=2, frame=f)
# ====================================================================== Earth yard: belts with moving filters, work heap, new heap, sign
for bo in [o for o in OB if o.name.startswith('Belt') and o.type == 'EMPTY']:
    L_ = bo['length']; h = bo['height']
    bpy.ops.mesh.primitive_plane_add(size=1); s = bpy.context.active_object; s.name = bo.name + '_Flow'; link_to(s, C_FX)
    s.parent = bo; s.location = (L_ / 2, 0, h + 0.05); s.scale = (L_, bo['width'] * 0.8, 1)
    m = M_STREAM.copy(); m.name = bo.name + '_FlowMat'; s.data.materials.append(m)
    mp2 = [n for n in m.node_tree.nodes if n.type == 'MAPPING'][0]
    mp2.inputs['Scale'].default_value = (L_ / 1.2, 1.0, 1.0)
    mp2.inputs['Location'].default_value = (0, 0, 0); mp2.inputs['Location'].keyframe_insert('default_value', frame=1)
    mp2.inputs['Location'].default_value = (-FEND / 60.0 * 1.2 / L_ * L_ / 1.2 * 0.9, 0, 0); mp2.inputs['Location'].keyframe_insert('default_value', frame=FEND)
    for fc in iter_fcurves(m.node_tree.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    ranges_visible(s, R_EARTH)
SKYM_MAT = bpy.data.materials['MoonBall'].copy(); SKYM_MAT.name = 'SkyMoonMat'
_pb = SKYM_MAT.node_tree.nodes['Principled BSDF']
SKYM_MAT.node_tree.links.new([n for n in SKYM_MAT.node_tree.nodes if n.type == 'HUE_SAT'][0].outputs['Color'], _pb.inputs['Emission Color']); _pb.inputs['Emission Strength'].default_value = 0.7
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1.0); SKYM = bpy.context.active_object; SKYM.name = 'SkyMoon'; link_to(SKYM, C_FX)
SKYM.data.materials.append(SKYM_MAT); SKYM.visible_shadow = False
for p_ in SKYM.data.polygons: p_.use_smooth = True
def skymoon_at(f, base, yaw, dist=4000.0, rad=230.0):
    az = math.radians(yaw + 35.0); el = math.radians(30.0)
    SKYM.location = base + V((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el))) * dist; SKYM.scale = (rad, rad, rad)
    SKYM.keyframe_insert('location', frame=f); SKYM.keyframe_insert('scale', frame=f)
skymoon_at(1, PADM, -130); skymoon_at(J_TO_EARTH2, FM, 70)
key_const(SKYM)
ranges_visible(SKYM, [(INS[0][0], J_TO_MOON1 - 1)])
WH = OB['WorkHeap']; gn_scatter('WorkHeapF', WH, 14000, 9, 1.0)
NH = OB['EarthNewHeap']
keys(NH, 'scale', [(1, (0.001, 0.001, 0.001)), (J_TO_EARTH3, (0.25, 0.25, 0.2)), (5085, (0.75, 0.75, 0.7)), (J_TO_EARTH4, (1.0, 1.0, 1.0)), (FEND, (1.12, 1.12, 1.1))], 'BEZIER')
ranges_visible(NH, [(J_TO_EARTH3, J_TO_MOON2 - 1), (J_TO_EARTH4, FEND)])
ranges_visible(OB['EarthMountain'], [r for r in R_EARTH if r[0] < J_TO_MOON1])
keys(OB['EarthMountain'], 'scale', [(J_TO_EARTH1, (0.82, 0.82, 0.8)), (2330, (1, 1, 1))], 'BEZIER')
ranges_visible(WH, R_EARTH)
# yard sign with the DA KRAS FILMS logo (white logo on a deep-blue board) behind the work heap
SIGN = OB.new('YardSign', None); C_FX.objects.link(SIGN); SIGN.location = EY + V((5.8, 5.8, 0)); SIGN.rotation_euler = (0, 0, math.radians(-28))
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, 2.6)) @ Matrix.Diagonal((3.4, 0.12, 1.6, 1)))
for s in (-1, 1): bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((s * 1.4, 0.1, 1.0)) @ Matrix.Diagonal((0.12, 0.12, 2.0, 1)))
sb_o = OB.new('YardSignBoard', bpy.data.meshes.new('YardSignBoard')); bm.to_mesh(sb_o.data); bm.free(); C_FX.objects.link(sb_o); sb_o.parent = SIGN
sb_o.data.materials.append(mat_basic('SignBlue', '#164B8F', rough=0.45))
lg_ = logo_plane('YardLogo', LOGO_DARK, 3.0, SIGN, (0, -0.07, 2.6), (math.radians(90), 0, 0))
vis_tree(SIGN, R_EARTH)
# logo also on the launch ship and the hero ship hull (white on the blue hull)
logo_plane('ShipLogo', LOGO_DARK, 3.2, LSHIP, (0, 0, 0), (0, 0, 0)).name = 'LaunchShipLogo'

# ====================================================================== HUD: camera-locked counters/labels (GN string -> mesh, keyed value)
def hud_group():
    ng = bpy.data.node_groups.new('HUDText', 'GeometryNodeTree')
    for nm, tp in (('Value', 'NodeSocketFloat'), ('Decimals', 'NodeSocketInt'), ('Prefix', 'NodeSocketString'), ('Suffix', 'NodeSocketString'),
                   ('ShowValue', 'NodeSocketBool'), ('Size', 'NodeSocketFloat')):
        ng.interface.new_socket(nm, in_out='INPUT', socket_type=tp)
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = ng.nodes; L = ng.links; gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    vs = N.new('FunctionNodeValueToString'); L.new(gi.outputs['Value'], vs.inputs['Value']); L.new(gi.outputs['Decimals'], vs.inputs['Decimals'])
    sw = N.new('GeometryNodeSwitch'); sw.input_type = 'STRING'; L.new(gi.outputs['ShowValue'], sw.inputs['Switch']); L.new(vs.outputs['String'], sw.inputs['True'])
    jn = N.new('GeometryNodeStringJoin')
    L.new(gi.outputs['Suffix'], jn.inputs['Strings']); L.new(sw.outputs['Output'], jn.inputs['Strings']); L.new(gi.outputs['Prefix'], jn.inputs['Strings'])   # multi-input order is reversed
    s2c = N.new('GeometryNodeStringToCurves'); s2c.inputs['Font'].default_value = FONT
    for k_, v_ in (('Align X', ('Center', 'CENTER')), ('Align Y', ('Middle', 'MIDDLE'))):
        for vv in v_:
            try: s2c.inputs[k_].default_value = vv; break
            except Exception: pass
    L.new(jn.outputs['String'], s2c.inputs['String']); L.new(gi.outputs['Size'], s2c.inputs['Size'])
    rl = N.new('GeometryNodeRealizeInstances'); L.new(s2c.outputs['Curve Instances'], rl.inputs['Geometry'])
    fc_ = N.new('GeometryNodeFillCurve'); L.new(rl.outputs[0], fc_.inputs['Curve'])
    sm1 = N.new('GeometryNodeSetMaterial'); sm1.inputs['Material'].default_value = mat_basic('HUDWhite', '#FFFFFF', rough=0.5, emit=1.0)
    L.new(fc_.outputs[0], sm1.inputs['Geometry'])
    # dark outline: curve -> stroke (thick), behind the fill
    c2m = N.new('GeometryNodeCurveToMesh'); prof = N.new('GeometryNodeCurvePrimitiveCircle'); prof.inputs['Resolution'].default_value = 6
    mrad = N.new('ShaderNodeMath'); mrad.operation = 'MULTIPLY'; mrad.inputs[1].default_value = 0.07; L.new(gi.outputs['Size'], mrad.inputs[0])
    L.new(mrad.outputs[0], prof.inputs['Radius']); L.new(rl.outputs[0], c2m.inputs['Curve']); L.new(prof.outputs['Curve'], c2m.inputs['Profile Curve'])
    sm2 = N.new('GeometryNodeSetMaterial'); sm2.inputs['Material'].default_value = mat_basic('HUDInk', '#0B1220', rough=0.5)
    L.new(c2m.outputs[0], sm2.inputs['Geometry'])
    tz = N.new('GeometryNodeTransform'); tz.inputs['Translation'].default_value = (0, 0, -0.02); L.new(sm2.outputs[0], tz.inputs['Geometry'])
    sh = N.new('GeometryNodeTransform'); L.new(fc_.outputs[0], sh.inputs['Geometry'])
    mo = N.new('ShaderNodeMath'); mo.operation = 'MULTIPLY'; mo.inputs[1].default_value = 0.06; L.new(gi.outputs['Size'], mo.inputs[0])
    mn = N.new('ShaderNodeMath'); mn.operation = 'MULTIPLY'; mn.inputs[1].default_value = -1.0; L.new(mo.outputs[0], mn.inputs[0])
    cx_ = N.new('ShaderNodeCombineXYZ'); L.new(mo.outputs[0], cx_.inputs['X']); L.new(mn.outputs[0], cx_.inputs['Y']); cx_.inputs['Z'].default_value = -0.04
    L.new(cx_.outputs[0], sh.inputs['Translation'])
    sm3 = N.new('GeometryNodeSetMaterial'); sm3.inputs['Material'].default_value = mat_basic('HUDShadow', '#000000', rough=0.5)
    L.new(sh.outputs[0], sm3.inputs['Geometry'])
    j = N.new('GeometryNodeJoinGeometry'); L.new(sm1.outputs[0], j.inputs[0]); L.new(tz.outputs[0], j.inputs[0]); L.new(sm3.outputs[0], j.inputs[0])
    L.new(j.outputs[0], go.inputs[0]); return ng
HUDG = hud_group()
for nm in ('HUDWhite', 'HUDInk', 'HUDShadow'):
    m = bpy.data.materials[nm]; Pm = m.node_tree.nodes['Principled BSDF']
    Pm.inputs['Emission Color'].default_value = Pm.inputs['Base Color'].default_value; Pm.inputs['Emission Strength'].default_value = 1.0 if nm == 'HUDWhite' else 0.0
camd = bpy.data.cameras.new('FilmCam'); CAM = OB.new('FilmCam', camd); sc.collection.objects.link(CAM); sc.camera = CAM
camd.sensor_fit = 'AUTO'; camd.sensor_width = 36; camd.clip_start = 0.02; camd.clip_end = 400000
HUD = OB.new('HUD_ROOT', None); C_HUD.objects.link(HUD); HUD.parent = CAM
HUDS = []
def hud(name, f0, f1, prefix='', suffix='', value=None, dec=0, y=0.50, size=0.11, show_value=False):
    """value: list of (frame, v) keys (counter) or None (static label). y in frame half-heights (+1 = top edge)."""
    o = OB.new('HUD_' + name, bpy.data.meshes.new('HUD_' + name)); C_HUD.objects.link(o); o.parent = HUD
    md = o.modifiers.new('GN', 'NODES'); md.node_group = HUDG
    gn_set(o, 'Prefix', prefix); gn_set(o, 'Suffix', suffix); gn_set(o, 'Decimals', dec); gn_set(o, 'Size', size)
    gn_set(o, 'ShowValue', value is not None)
    if value:
        for f, v in value: gn_key(o, 'Value', f, v)
        for fc in iter_fcurves(o.animation_data.action):
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    o.location = (0, y, 0)
    o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False; o.visible_transmission = False; o.visible_volume_scatter = False
    keys(o, 'scale', [(f0, (0.001, 0.001, 0.001)), (f0 + 5, (1.15, 1.15, 1.15)), (f0 + 9, (1, 1, 1)), (f1 - 4, (1, 1, 1)), (f1, (0.001, 0.001, 0.001))], 'BEZIER')
    ranges_visible(o, [(f0, f1)]); HUDS.append(o); return o
def ease_counter(f0, f1, v0, v1, n=14, p=2.2):
    return [(round(f0 + (f1 - f0) * i / n), v0 + (v1 - v0) * (1 - (1 - i / n) ** p)) for i in range(n + 1)]
hud('7people', 19, 150, '7 PEOPLE')
hud('7shovels', 157, 262, '7 SHOVELS')
hud('1km2', 361, 468, '1 km', '')
hud('1km2b', 361, 468, '', '', None, y=0.50) if False else None
hud('5ft', 570, 760, '', ' FT DEEP', ease_counter(570, 730, 0, 5), 0)
hud('5ftm', 762, 880, '5 FT (1.5 m)')
hud('wall', 900, 1110, 'GIANT WALL')
hud('loose', 1168, 1256, 'LOOSE + DUSTY')
hud('collapse', 1262, 1468, 'KEEPS COLLAPSING')
hud('iron', 1528, 1650, '100,000,000 t IRON', y=0.62, size=0.085)
hud('ruler', 1700, 1880, '', ' m HIGH', ease_counter(1690, 1870, 0, 360), 0)
hud('several', 1884, 1984, 'SEVERAL HUNDRED', y=0.56, size=0.09)
hud('several2', 1884, 1984, 'METERS HIGH', y=0.44, size=0.09)
hud('every', 2250, 2340, 'EVERY FILTER', y=0.56, size=0.1)
hud('every2', 2250, 2340, 'EVER THROWN AWAY', y=0.44, size=0.08)
hud('300t', 2400, 2575, '', ' TRILLION', ease_counter(2400, 2550, 0, 300), 0)
hud('50mt', 2580, 2699, '50,000,000 t', y=0.50, size=0.1)
hud('load', 2745, 2870, 'LOAD THEM UP')
hud('tomoon', 2875, 2985, 'TO THE MOON')
hud('20trips', 3030, 3240, '20 TRIPS / DAY')
hud('1t', 3244, 3356, '1 t PER TRIP')
hud('years', 3360, 3636, '', ' YEARS', ease_counter(3360, 3620, 0, 6849, 24, 1.6), 0)
hud('7000', 3640, 3702, 'ALMOST 7,000 YEARS', size=0.085)
hud('1700', 3760, 3890, '1,700 t EACH')
hud('ships', 3900, 4046, '', ' SHIPS', ease_counter(3900, 4030, 1, 1000), 0)
hud('ships2', 4050, 4200, '1,000 SHIPS')
hud('1trip', 4240, 4349, '1 TRIP / DAY')
hud('day', 4380, 4540, 'DAY ', '', ease_counter(4380, 4530, 1, 30, 29, 1.0), 0)
hud('allmoon', 4552, 4661, 'ALL ON THE MOON', size=0.095)
hud('same', 4700, 4810, 'SAME MONTH')
hud('375', 4860, 5085, '+', ' BILLION', ease_counter(4860, 5000, 0, 375), 0)
hud('dump', 5140, 5309, 'INTO THE PIT')
hud('15t', 5345, 5466, '', ' TRILLION', ease_counter(5345, 5450, 0, 1.5, 14, 1.8), 1)
hud('full', 5470, 5578, 'FULL', size=0.14)
hud('left', 5640, 5824, '300 TRILLION LEFT', size=0.09)
hud('rise', 5900, 6290, '', ' m', ease_counter(5880, 6380, 0, 300, 20, 1.2), 0)
hud('hundreds', 6000, 6150, 'HUNDREDS OF METERS', y=0.38, size=0.08)
hud('most', 6300, 6448, 'MOST OF THE WALL', size=0.095)
hud('next', 6540, 6700, 'THE NEXT PILE', size=0.1)
# superscript 2 for km: a small "2" label beside "1 km"
h2 = hud('km2sup', 361, 468, '2', size=0.055); h2.location = (0.115, 0.535, 0)
OB['HUD_1km2'].location = (-0.02, 0.50, 0)

# ====================================================================== the camera (one camera; PCHIP inside each segment; constant jump between)
CK = []      # (frame, loc, target, lens)  -- a segment ends where the next key is marked 'jump'
JUMPS = set()
def ck(f, loc, tgt, lens, jump=False):
    CK.append((f, V(loc), V(tgt), lens))
    if jump: JUMPS.add(f)
def face(f, up=1.62, fwd=0.08): return W(f, fwd, 0, up)
def blade(f): return SHOVEL_TL.get(f, SHOVEL_TL.get(f + 1, SHOVEL_TL.get(f - 1)))[0]
# ---- B01 hook: low close on the bite, rack up to the face (Earth behind him), slide along the diggers, crane up to the square
ck(1, W(1, 2.9, -1.3, 1.25), face(1, 1.35), 26)          # v207 hook: push in on MAIN looking around (no digging yet)
ck(40, W(40, 2.2, -1.0, 1.3), face(40, 1.4), 28)
ck(85, W(85, 1.45, -0.6, 1.15), face(85, 1.45), 28)
ck(125, W(125, 1.6, -0.25, 1.15), face(125, 1.5), 30)
ck(143, W(143, 2.0, 1.9, 1.35), V((-3.4, -497.2, 1.1)), 26)
ck(165, V((-4.0, -501.4, 1.6)), V((-6.2, -497.2, 1.0)), 24)
ck(215, V((-8.6, -501.6, 1.7)), V((-10.0, -497.0, 0.9)), 24)
ck(250, V((-12.0, -503.5, 3.2)), V((0.0, -497.0, 0.6)), 24)        # behind the digger line, MAIN at the far end
ck(290, W(290, -2.0, -1.5, 1.9), W(290, 1.5, 1.5, 0.8), 24)            # v203: MAIN stays in frame for the 1 km² reveal
ck(330, W(330, -3.5, -2.5, 3.5), W(330, 2.0, 2.5, 0.4), 22)
ck(380, W(380, -7.0, -4.0, 7.0), W(380, 3.0, 5.0, 0.0), 20)
ck(420, W(420, -6.0, -3.5, 6.0), W(420, 2.0, 4.0, 0.3), 20)
ck(468, W(468, -4.0, -2.0, 4.0), W(468, 1.0, 2.5, 0.6), 22)
# ---- B02 down to rim level beside MAIN (the dig sinks), track along the edge, crane to the berm
ck(499, W(499, -3.8, -1.9, 3.8), W(499, 1.0, 2.2, 0.6), 22)
ck(500, W(500, 3.0, 2.5, 2.2), face(500, 1.3), 24, jump=True)   # v203: cut, no swoop over him
ck(535, V((5.0, -505.5, 2.0)), V((1.0, -497.5, 0.9)), 26)
ck(590, V((4.6, -502.9, 0.75)), V((1.0, -497.7, 0.55)), 24)   # front-right of MAIN + pole, clear of the sign board
ck(650, W(650, 1.0, -1.6, 0.4), face(650, 1.3), 28)
ck(720, W(720, 2.0, 1.2, 0.9), face(720, 1.4), 26, jump=True)           # v203: face / berm alternation (director: not from behind for long)
ck(800, W(800, 1.8, 1.5, 0.8), face(800, 1.4), 28)
ck(840, W(840, -2.6, 1.4, 1.8), W(840, 4.0, 0.2, 1.8), 24, jump=True)
ck(930, W(930, -2.8, 1.2, 2.0), W(930, 5.0, 0.0, 2.4), 24)
ck(940, W(940, 2.0, -1.4, 0.9), face(940, 1.4), 26, jump=True)
ck(1030, W(1030, 1.8, -1.6, 0.8), face(1030, 1.4), 28)
ck(1040, W(1040, -3.0, 1.2, 2.2), W(1040, 5.0, 0.0, 2.8), 24, jump=True)
ck(1130, W(1130, -2.8, 1.6, 2.0), W(1130, 5.0, 0.2, 3.0), 24)
ck(1140, W(1140, 1.8, 0.9, 0.5), face(1140, 1.5), 26, jump=True)
ck(1225, W(1225, 1.6, 0.8, 0.5), face(1225, 1.5), 28)
ck(1226, W(1226, -2.2, 1.0, 1.9), W(1226, 5.0, -0.2, 1.4), 24, jump=True)   # v207: over his shoulder, the slump right beyond him (was ground-only)
ck(1290, W(1290, -2.0, -0.7, 1.9), W(1290, 5.0, -0.6, 1.4), 24)
ck(1300, W(1300, 1.9, -1.0, 0.7), face(1300, 1.45), 26, jump=True)
ck(1370, W(1370, 1.7, -0.9, 0.7), face(1370, 1.45), 28)
ck(1371, W(1371, -3.6, -1.0, 2.0), W(1371, 5.0, -1.0, 2.0), 22, jump=True)
ck(1384, W(1384, -3.5, -1.0, 2.0), W(1384, 5.0, -1.0, 2.0), 22)
ck(1385, W(1385, 2.0, 0.9, 0.8), face(1385, 1.45), 24, jump=True)
ck(1410, W(1410, 2.2, 0.9, 0.5), face(1410, 1.45), 26)
ck(1470, W(1470, 1.9, 0.7, 0.6), face(1470, 1.5), 30)
# ---- B04 MAIN + order card, push past the card, fly to the west wall base, crane up with the courses, rise to a high wide
ck(1500, W(1500, 1.9, 0.5, 1.35), (face(1500, 1.45) + TAB_C) / 2, 26)    # v203: MAIN + the tablet in his hand
ck(1559, W(1559, 1.5, 0.4, 1.35), (face(1559, 1.45) + TAB_C) / 2, 28)
ck(1560, TAB_C + (WD(1560, (1.0, 0.0, 0.0)) * 0.7 + V((0, 0, 1.0))).normalized() * 0.62 + WD(1560, (0, 0.05, 0)), TAB_C, 30, jump=True)   # 1 s insert: the order on the tablet in his hand
ck(1625, TAB_C + (WD(1625, (1.0, 0.0, 0.0)) * 0.7 + V((0, 0, 1.0))).normalized() * 0.52 + WD(1625, (0, 0.04, 0)), TAB_C, 32)
ck(1626, W(1626, 1.6, 0.2, 1.45), face(1626, 1.5), 30, jump=True)
ck(1651, W(1651, 1.4, 0.2, 1.45), face(1651, 1.5), 32)
ck(1652, W(1652, -3.0, 0.9, 0.6), W(1652, 4.0, 0.3, 3.2), 18, jump=True)               # v202: MAIN low in frame, the courses fall and the wall climbs beyond him
ck(1735, W(1735, -3.3, 1.0, 0.6), W(1735, 4.0, 0.3, 4.0), 18)
ck(1736, W(1736, -1.5, 0.8, 1.2), W(1736, 4.0, 0.2, 3.6), 20, jump=True)   # v207: close behind him, the wall climbs beyond (MAIN large)
ck(1810, W(1810, -1.3, -0.6, 1.1), W(1810, 4.0, -0.2, 5.0), 20)
ck(1811, W(1811, 1.8, 0.9, 0.6), face(1811, 1.5) + V((0, 0, 0.4)), 26, jump=True)   # v207: his face, head shake at the height
ck(1880, W(1880, 1.5, 0.4, 0.6), face(1880, 1.5) + V((0, 0, 0.4)), 28)
ck(1940, W(1940, 1.9, 0.7, 0.45), face(1940, 1.55) + V((0, 0, 0.3)), 24, jump=True)   # v204: MAIN large, awe at the finished ring
ck(1984, W(1984, 1.5, 0.6, 0.45), face(1984, 1.55) + V((0, 0, 0.3)), 28)
# ---- B05 tilt up to Earth, whip, Earth yard: descend to MAIN scooping filters
SKYE = OB['SkyEarth'].location
_de = (SKYE - W(1995, 0, 0, 0)).normalized(); _dh = V((_de.x, _de.y, 0)).normalized()
ck(1995, W(1995, 0, 0, 0) - _dh * 3.6 + V((0, 0, 2.2)), W(1995, 0, 0, 1.55) + _de * 2.2, 32, jump=True)   # v204: MAIN large, Earth above him
ck(2065, W(2065, 0, 0, 0) - _dh * 3.0 + V((0, 0, 2.1)), W(2065, 0, 0, 1.55) + _de * 2.0, 34)
ck(J_TO_EARTH1, W(J_TO_EARTH1, 3.4, -1.6, 1.6), face(J_TO_EARTH1, 1.3), 24, jump=True)   # v204: straight to MAIN at the heap
ck(2120, W(2120, 3.0, -1.4, 1.5), face(2120, 1.3), 25)
ck(2180, W(2180, 2.8, -1.3, 1.4), face(2180, 1.3), 26)
ck(2250, W(2250, 2.6, -1.2, 1.3), face(2250, 1.3), 26)
ck(2319, W(2319, 1.9, -0.9, 1.1), face(2319, 1.25), 30)
# ---- B06 close on the load, pull back + rise (the mountain), orbit to the dial, push to the needle
ck(2343, W(2343, 1.3, -0.6, 0.6), W(2343, 0.5, 0.0, 0.5), 28)
ck(2400, W(2400, 1.6, -0.5, 0.9), W(2400, 0.4, 0.0, 0.8), 28)
ck(2430, EY + V((30.0, -60.0, 25.0)), EY + V((0.0, 120.0, 50.0)), 22, jump=True)   # v204: the mountain (object shot ~1.1 s)
ck(2500, EY + V((60.0, -130.0, 75.0)), EY + V((0.0, 150.0, 60.0)), 22)
ck(2501, W(2501, 2.2, -1.0, 1.0), face(2501, 1.4), 26, jump=True)   # v204: MAIN cut-in
ck(2560, W(2560, 1.8, -0.8, 0.9), face(2560, 1.4), 28)
DC = OB['Dial_ROOT'].location + V((0, 0, 20.0)); DN = OB['Dial_ROOT'].matrix_world.to_3x3() @ V((0, -1, 0))
ck(2561, DC + DN * 60 + V((20, 0, 8)), DC, 24, jump=True)   # v204: the dial (object shot ~1.3 s)
ck(2640, DC + DN * 26 + V((5, 0, 2)), DC, 28)
ck(2641, W(2641, 2.2, -1.0, 1.0), face(2641, 1.4), 26, jump=True)   # v204: MAIN cut-in
ck(2699, W(2699, 1.8, -0.8, 0.9), face(2699, 1.4), 28)
# ---- B07 chute into the ship, ship on the pad, MAIN waves, launch, whip up
# v204: no 'up and over' move: cut from MAIN to the chute
ck(2700, PADC + V((26.0, -30.0, 22.0)), (CH0 + CH1) / 2, 24, jump=True)   # v204: cut from MAIN to the chute when he moves to the pad
ck(2769, PADC + V((18.0, -26.0, 14.0)), (CH0 + CH1) / 2, 24)
ck(2770, W(2770, 3.0, -1.2, 1.5), face(2770, 1.4), 26, jump=True)   # v204: cut to MAIN at the pad (no tiny wide)
ck(2830, W(2830, 3.2, -1.4, 1.5), face(2830, 1.5), 28)
ck(2880, PADC + V((22.0, -30.0, 2.0)), PADC + V((0, 0, 6)), 22)
ck(2930, PADC + V((16.0, -18.0, 22.0)), PADC + V((0, 0, 31)), 24)
ck(2944, W(2944, 2.4, 0.7, 0.6), face(2944, 1.62) + V((0, 0, 0.4)), 26, jump=True)   # v203: his face following the launch
ck(2990, W(2990, 2.2, 0.6, 0.6), face(2990, 1.62) + V((0, 0, 0.4)), 28)
# ---- B08 space: settle on the wide, chase the ship, swing to the Moon, push to the ship, pull out, orbit, push
def ship_p(f): return loop_point((f - J_TO_SPACE1) / 66.0)
MID = (EARTH_C + MOON_C) / 2
ck(J_TO_SPACE1, MID + V((70.0, -270.0, -50.0)), MID, 22, jump=True)
ck(3060, MID + V((40.0, -235.0, -30.0)), MID, 22)
ck(3099, MID + V((10.0, -220.0, -40.0)), MID, 22)
_md = V((math.cos(math.radians(30)) * math.cos(math.radians(-95)), math.cos(math.radians(30)) * math.sin(math.radians(-95)), math.sin(math.radians(30))))
ck(3100, W(3100, 2.6, -1.4, 0.5), face(3100) + _md * 0.3, 24, jump=True)            # v204: push in on his face, the Moon above
ck(3229, W(3229, 1.4, -0.8, 0.45), face(3229) + _md * 0.25, 28)
ck(3230, W(3230, -2.5, -2.0, 0.6), W(3230, 0, 0, 1.6) + _md * 4.0, 22, jump=True)   # orbit to his side while he points at the Moon
ck(3329, W(3329, 0.4, -2.8, 0.9), W(3329, 0, 0, 1.6) + _md * 4.0, 24)   # v207: wider orbit
ck(3330, W(3330, 2.4, -0.5, 0.15), face(3330, 1.6), 28, jump=True)                   # counts the trips
ck(3429, W(3429, 1.4, -0.2, 0.1), face(3429, 1.6), 34)
ck(3430, W(3430, 0.3, -2.4, 1.0), W(3430, 0.15, 0.1, 1.55), 26, jump=True)   # profile, the Moon ahead of him
ck(3555, W(3555, 1.3, -1.9, 1.0), W(3555, 0.15, 0.1, 1.55), 28)
ck(3556, W(3556, 1.9, 0.3, 0.05), face(3556, 1.58), 32, jump=True)                    # head shake at the years
ck(3640, W(3640, 1.2, 0.25, 0.05), face(3640, 1.58), 36)
ck(3641, W(3641, -2.0, -1.4, 0.7), W(3641, 0, 0, 1.7) + _md * 3.0, 24, jump=True)
ck(3725, W(3725, -0.6, -2.2, 1.2), W(3725, 0, 0, 1.6) + _md * 2.0, 26)   # v207: arcs round to his side as he looks back
# ---- B09 Earth fleet: low on the hero hull (stencil) with MAIN, pull out along the row, rise high, wave launch, follow up; space swarm
ck(J_TO_EARTH2, W(J_TO_EARTH2, -3.0, -1.0, 0.6), W(J_TO_EARTH2, 6.0, 1.0, 4.0), 22, jump=True)   # v203: low behind MAIN, the hero hull above him
ck(3790, W(3790, -2.6, -0.8, 0.5), W(3790, 6.0, 0.9, 5.0), 24)
ck(3850, W(3850, -3.2, -1.2, 2.0), W(3850, 6.0, 0.8, 2.2), 22)           # v203: over MAIN's shoulder along the rows
ck(3920, W(3920, -4.5, -2.0, 3.2), W(3920, 8.0, 0.8, 2.8), 22)
ck(4000, W(4000, -3.0, 0.8, 1.2), W(4000, 4.0, -0.4, 3.0), 22)
ck(4080, W(4080, -2.0, 1.6, 0.7), W(4080, 3.0, -0.9, 3.0), 22)              # low behind-left: the ships lifting beyond him
ck(4160, W(4160, -1.6, 1.4, 0.6), W(4160, 3.0, -1.2, 3.6), 22)
ck(4250, W(4250, -1.7, -0.6, 0.6), W(4250, 3.0, 0.5, 3.6), 20)              # v204: closer behind him: the swarm heads for the Moon
ck(4361, W(4361, -1.5, -0.5, 0.6), W(4361, 3.0, 0.6, 3.8), 20)
# ---- B10 Moon: ships descending beyond the east wall, the mountain builds, orbit to MAIN on the wall top
ck(J_TO_MOON1, WT + V((-3.0, -1.5, 1.6)), WT + V((5.0, 0.0, 0.8)), 24, jump=True)   # v204: MAIN close, the mountain building behind him
ck(4440, WT + V((-3.6, -1.8, 1.9)), WT + V((5.0, 0.0, 0.6)), 24)
ck(4520, WT + V((-3.4, 1.6, 1.8)), WT + V((5.0, 0.0, 0.7)), 24)
ck(4590, WT + V((-4.0, -2.0, 1.3)), face(4590), 26)
ck(4661, WT + V((-3.0, -1.5, 1.1)), face(4661), 30)
# ---- B11 low on MAIN looking up (north), whip up to Earth, the yard refills, orbit the new heap, push to the counter
ck(4700, WT + V((-1.6, 2.2, 0.9)), face(4700, 1.7), 28)
_de2 = (SKYE - WT).normalized(); _dh2 = V((_de2.x, _de2.y, 0)).normalized()
ck(4718, WT + V((-1.5, 2.1, 0.95)), face(4718, 1.7), 28)   # v207: hold on MAIN, then CUT to MAIN + Earth (no whip through empty sky)
ck(4719, WT - _dh2 * 6.6 + V((0, 0, 1.2)), WT + V((0, 0, 1.5)) + _de2 * 6.6, 40, jump=True)
ck(4744, WT - _dh2 * 7.0 + V((0, 0, 1.2)), WT + V((0, 0, 1.5)) + _de2 * 7.0, 40)   # v203: MAIN + Earth (long lens), no empty sky
NHC = EY + V((0.0, 150.0, 0.0))
ck(J_TO_EARTH3, W(J_TO_EARTH3, -2.0, -0.6, 1.7), W(J_TO_EARTH3, 5.0, 0.3, 1.4), 24, jump=True)   # v204: close over his shoulder, the heap beyond
ck(4859, W(4859, -2.4, -0.9, 1.9), W(4859, 5.0, 0.3, 1.6), 24)
ck(4860, W(4860, 2.0, 1.0, 0.9), face(4860, 1.35), 26, jump=True)   # his face, digging
ck(4929, W(4929, 1.6, 0.8, 0.8), face(4929, 1.35), 28)
ck(4930, W(4930, -2.4, 0.8, 1.9), W(4930, 6.0, 0.0, 2.0), 24, jump=True)
ck(5009, W(5009, -2.0, 0.7, 1.8), W(5009, 6.0, 0.0, 2.2), 24)
ck(5010, W(5010, 1.8, -1.2, 0.8), face(5010, 1.35), 26, jump=True)
ck(5085, W(5085, 1.5, -1.0, 0.8), face(5085, 1.35), 28)
# ---- B12 back to the Moon: rim-level wide of the dumps, close on MAIN's toss (west rim), crane over the pit
ck(J_TO_MOON2, V((-470.0, -360.0, 40.0)), V((0.0, 0.0, 140.0)), 22, jump=True)
ck(5170, WR + V((3.4, -2.0, 1.2)), face(5170, 1.4), 26)
ck(5240, WR + V((2.6, -1.4, 1.0)), WR + V((1.0, 0, 0.8)), 28)
ck(5299, WR + V((2.4, -1.3, 1.0)), WR + V((1.0, 0, 0.8)), 28)
ck(5300, WR + V((-3.0, -2.5, 3.0)), WR + V((4.0, 0.0, 0.8)), 22, jump=True)          # v203: MAIN stays in frame
ck(5326, WR + V((-3.5, -3.0, 3.4)), WR + V((5.0, 0.0, 0.6)), 22)
# ---- B13 low at the pole: the fill rises to the 5 FT mark, MAIN looks down, push out over the flat filter plain
ck(5333, W(5333, -1.5, -0.9, 1.9), W(5333, 3.1, 1.7, 0.2), 26, jump=True)   # v204b: over his shoulder down at the pole: fill nearing 5 FT
ck(5430, W(5430, -1.1, -1.1, 1.8), W(5430, 3.1, 1.7, 0.3), 28)
ck(5431, W(5431, 2.0, -0.8, 1.3), face(5431, 1.5), 28, jump=True)                    # v204b: his face as it hits the mark
ck(5529, W(5529, 1.5, -0.6, 1.4), face(5529, 1.5), 30)
ck(5530, W(5530, -1.6, -0.5, 1.9), W(5530, 4.0, 0.9, 0.4), 24, jump=True)   # v204b: closer over his shoulder across the full pit
ck(5578, W(5578, -1.9, -0.6, 2.1), W(5578, 5.0, 1.0, 0.3), 24)
ck(5630, W(5630, -2.3, -0.7, 2.4), W(5630, 6.0, 1.1, 0.2), 24)
# ---- B14 track toward the east wall and rise over it: the mountain beyond is barely dented
ck(5640, WT + V((-3.0, -1.7, 1.5)), face(5640, 1.4), 24, jump=True)                  # v207: closer, the mountain behind him (he points at it)
ck(5729, WT + V((-2.4, -0.6, 1.6)), face(5729, 1.4), 26)
ck(5730, WT + V((-1.7, 1.3, 1.55)), face(5730, 1.5), 30, jump=True)               # v207: medium on his face: shrug, head shake
ck(5824, WT + V((-1.4, 0.6, 1.6)), face(5824, 1.5), 32)
ck(5848, WT2 + V((2.2, -0.7, 2.8)), WT2 + V((-6.0, 0.2, -2.5)), 22, jump=True)        # v204: closer over his shoulder, the fill rises below him
ck(5930, WT2 + V((2.3, 0.7, 2.8)), WT2 + V((-6.0, -0.2, -2.5)), 22)
ck(5931, WT2 + V((-2.6, 1.0, 0.9)), face(5931, 1.5), 26, jump=True)                    # v203: his face
ck(6040, WT2 + V((-2.3, 0.8, 0.8)), face(6040, 1.5), 28)
ck(6041, WT2 + V((2.1, 0.9, 2.5)), WT2 + V((-6.5, -0.3, -2.3)), 22, jump=True)
ck(6140, WT2 + V((2.2, -0.8, 2.5)), WT2 + V((-6.5, 0.3, -2.1)), 22)
ck(6141, WT2 + V((-2.4, -1.2, 1.0)), face(6141, 1.5), 26, jump=True)
ck(6250, WT2 + V((-1.6, -0.2, 1.1)), face(6250, 1.5), 30)    # v207: push in while he reacts
ck(6251, WT2 + V((2.6, -1.0, 2.8)), WT2 + V((-7.0, 0.3, -2.6)), 22, jump=True)
ck(6448, WT2 + V((3.4, -1.4, 3.4)), WT2 + V((-8.0, 0.4, -3.2)), 22)
# ---- B16 Earth: descend to the yard (new heap growing), track to MAIN, low push into the bite (frame-1 composition), logo sign
ck(J_TO_EARTH4, W(J_TO_EARTH4, 2.3, -1.2, 1.5), face(J_TO_EARTH4, 1.3), 26, jump=True)   # v204b: straight to MAIN at the next pile, medium
ck(6580, W(6580, 2.0, -1.6, 1.4), face(6580, 1.3), 26)
ck(6700, W(6700, 1.4, -0.9, 0.7), W(6700, 0.3, 0.2, 1.0), 24)
ck(6780, W(6780, 1.15, -0.62, 0.42), W(6780, 0.45, 0.1, 0.9), 22)
ck(FEND, W(FEND, 1.0, -0.5, 0.36), W(FEND, 0.45, 0.15, 0.95), 22)

def solve_camera():
    keys_ = sorted(CK, key=lambda k: k[0])
    segs = []; cur = []
    for k in keys_:
        if k[0] in JUMPS and cur: segs.append(cur); cur = []
        cur.append(k)
    segs.append(cur)
    CAM.rotation_mode = 'XYZ'; prev = None
    for si, sg in enumerate(segs):
        fa = sg[0][0]; fb_ = segs[si + 1][0][0] - 1 if si + 1 < len(segs) else FEND
        fr = [k[0] for k in sg]
        if len(sg) == 1:
            ch = [lambda x, v=sg[0][1][i]: v for i in range(3)]; ct = [lambda x, v=sg[0][2][i]: v for i in range(3)]; cl = lambda x, v=sg[0][3]: v
        else:
            ch = [pchip(fr, [k[1][i] for k in sg]) for i in range(3)]; ct = [pchip(fr, [k[2][i] for k in sg]) for i in range(3)]
            cl = pchip(fr, [k[3] for k in sg])
        for f in range(fa, fb_ + 1):
            loc = V([c(f) for c in ch]); tgt = V([c(f) for c in ct])
            q_ = (tgt - loc).to_track_quat('-Z', 'Y')
            e = q_.to_euler('XYZ', prev) if (prev is not None and f != fa) else q_.to_euler('XYZ')   # v203: closest equivalent euler (no flips the retime could blend through)
            prev = e
            CAM.location = loc; CAM.rotation_euler = e; camd.lens = cl(f)
            CAM.keyframe_insert('location', frame=f); CAM.keyframe_insert('rotation_euler', frame=f); camd.keyframe_insert('lens', frame=f)
            # HUD at a distance where the frame half-height = 0.2 m (any lens)
            HUD.location = (0, 0, -0.2 * cl(f) / 18.0); HUD.scale = (0.2, 0.2, 0.2)
            HUD.keyframe_insert('location', frame=f); HUD.keyframe_insert('scale', frame=f)
    for idb in (CAM, camd, HUD):
        for fc in iter_fcurves(idb.animation_data.action):
            for k in fc.keyframe_points:
                k.interpolation = 'CONSTANT' if (int(k.co.x) + 1) in JUMPS else 'LINEAR'
solve_camera()
# the face fill rides with the camera (offset up/right), aimed at MAIN
# v203: the order tablet is held, not camera-facing
FILL.parent = CAM; FILL.location = (0.6, 0.5, 0.2); FILL.rotation_euler = (0, 0, 0)
# dust cards face the camera
for o in DUSTS:
    c = o.constraints.new('TRACK_TO'); c.target = CAM; c.track_axis = 'TRACK_Z'; c.up_axis = 'UP_Y'
# hide MAIN's set-specific visibility: whole character hidden while parked off-set
OFF = [(J_TO_SPACE2, J_TO_MOON1 - 1)]
VISC = []
last = 1
for a, b in OFF:
    VISC.append((last, a - 1)); last = b + 1
VISC.append((last, FEND))
for o in C_CH.objects:
    if o.name.startswith('Main_') and o.type == 'MESH': ranges_visible(o, VISC)
# (Earth set) the MAIN-visible objects done; stencil + hull logo placement on the hero ship (computed from its bounds)
bb = [V(c) for c in SHIP_BIG.bound_box]; mn = V([min(p[i] for p in bb) for i in range(3)]); mx = V([max(p[i] for p in bb) for i in range(3)])
print('SHIP_BIG bounds', mn, mx)
STO.location = ((mn.x + mx.x) / 2, mn.y - 0.04, (mn.z + mx.z) / 2 + 2.2); STO.rotation_euler = (math.radians(90), 0, 0); STEN.size = 1.6   # on the camera-facing (-Y) hull side
hl = logo_plane('HeroLogo', LOGO_DARK, 3.6, HSHIP, ((mn.x + mx.x) / 2, mn.y - 0.05, (mn.z + mx.z) / 2 - 1.2), (math.radians(90), 0, 0))
vis_tree(HSHIP, [(J_TO_EARTH2, J_TO_SPACE2 - 1)])
bbs = [V(c) for c in SHIP_SM.bound_box]; mns = V([min(p[i] for p in bbs) for i in range(3)]); mxs = V([max(p[i] for p in bbs) for i in range(3)])
ls = OB['LaunchShipLogo']; ls.location = (mxs.x + 0.03, (mns.y + mxs.y) / 2, (mns.z + mxs.z) / 2); ls.rotation_euler = (math.radians(90), 0, math.radians(90))
ls.scale = (2.0, 2.0 * LOGO_DARK.size[1] / LOGO_DARK.size[0], 1)
ranges_visible(ls, [(J_TO_EARTH1, J_TO_SPACE1 - 1)])
# dial needle sweeps to the end of the scale on "50 million tonnes"
NEEDLE = OB['DialNeedle']; NEEDLE.rotation_mode = 'XYZ'
keys(NEEDLE, 'rotation_euler', [(1, (0, math.radians(135), 0)), (2560, (0, math.radians(135), 0)), (2650, (0, math.radians(-128), 0)), (2662, (0, math.radians(-120), 0)), (2672, (0, math.radians(-124), 0))], 'BEZIER')


# ====================================================================== v207 director audit (Dec 28)
def r_and(ra, rb):
    out = []
    for a0, a1 in ra:
        for b0, b1 in rb:
            lo, hi = max(a0, b0), min(a1, b1)
            if lo <= hi: out.append((lo, hi))
    return out
def r_not(ra, lo=1, hi=None):
    hi = hi or FEND; out = []; cur = lo
    for a, b in sorted(ra):
        if a > cur: out.append((cur, a - 1))
        cur = max(cur, b + 1)
    if cur <= hi: out.append((cur, hi))
    return out
# 1) no flat titles: every camera-locked HUD label/counter is removed (the VO carries them)
for o in list(HUDS):
    bpy.data.objects.remove(o, do_unlink=True)
# 2) no logos in the scene (yard sign logo, launch ship, hero ship)
for nm in ('YardLogo', 'LaunchShipLogo', 'HeroLogo'):
    if nm in OB: bpy.data.objects.remove(OB[nm], do_unlink=True)
# 1b) numbers that matter live in the scene: the yard board beside the pile is a counter (same GN text, on the board)
def board_text(name, prefix, suffix, value, dec, size, vis, z=2.6):
    o = OB.new('BOARD_' + name, bpy.data.meshes.new('BOARD_' + name)); C_FX.objects.link(o)
    md = o.modifiers.new('GN', 'NODES'); md.node_group = HUDG
    gn_set(o, 'Prefix', prefix); gn_set(o, 'Suffix', suffix); gn_set(o, 'Decimals', dec); gn_set(o, 'Size', size)
    gn_set(o, 'ShowValue', value is not None)
    if value:
        for f, v in value: gn_key(o, 'Value', f, v)
        for fc in iter_fcurves(o.animation_data.action):
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    o.parent = SIGN; o.location = (0, -0.09, z); o.rotation_euler = (math.radians(90), 0, 0)
    ranges_visible(o, vis); return o
board_text('trillion', '', ' TRILLION', [(1, 0.0)] + ease_counter(2400, 2550, 0, 300), 0, 0.30, [(J_TO_EARTH1, J_TO_SPACE1 - 1)])
board_text('billion', '+', ' BILLION', [(1, 0.0)] + ease_counter(4860, 5000, 0, 375), 0, 0.30, [(J_TO_EARTH3, J_TO_MOON2 - 1), (J_TO_EARTH4, FEND)])
# 4a) Moon sky seen by the camera: black with stars (was a navy gradient); lighting ambient unchanged
for nd in sc.world.node_tree.nodes:
    if nd.type == 'VALTORGB' and nd.color_ramp.elements[0].color[2] > 0.3 and nd.color_ramp.elements[0].color[0] < 0.1:
        nd.color_ramp.elements[0].color = (0.004, 0.005, 0.008, 1); nd.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1)
        print('AUDIT sky -> black')
# 4b) the wall top MAIN stands on reads as lunar ground (regolith scan with craters), not a flat grey slab
OB['WallTopLip'].data.materials.clear(); OB['WallTopLip'].data.materials.append(bpy.data.materials['Regolith'])
# 4c) MAIN in a spacesuit on the Moon: white copies of his own shirt, trousers and arms (same rig and modifiers, so
#     they deform exactly like him), grey gloves and boots; collar ring, bubble helmet and backpack as before.
#     Tee + chinos on Earth.
MS = bpy.data.materials.new('SuitFabric'); MS.use_nodes = True
pn = MS.node_tree.nodes['Principled BSDF']; at = MS.node_tree.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'suitcol'
MS.node_tree.links.new(at.outputs['Color'], pn.inputs['Base Color']); pn.inputs['Roughness'].default_value = 0.82
nz = MS.node_tree.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 140.0
bmp = MS.node_tree.nodes.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.08
MS.node_tree.links.new(nz.outputs['Fac'], bmp.inputs['Height']); MS.node_tree.links.new(bmp.outputs['Normal'], pn.inputs['Normal'])
WHITE, GLOVE, BOOT = (0.86, 0.85, 0.82, 1), (0.30, 0.32, 0.35, 1), (0.20, 0.21, 0.23, 1)
HANDK = ('Hand', 'Thumb', 'Index', 'Middle', 'Ring', 'Pinky')
R_MAIN_MOON = r_and(VISC, R_MOON)
SUITS = []
for src, cut_head, base in (('Main_Shirt', False, WHITE), ('Main_Trousers', False, WHITE), ('Main_Body', True, WHITE), ('Main_Footwear', False, BOOT)):
    o0 = OB[src]; o = o0.copy(); o.data = o0.data.copy(); o.name = src.replace('Main_', 'Main_Suit'); C_CH.objects.link(o)
    o.animation_data_clear()
    if o.data.shape_keys: o.shape_key_clear()
    me = o.data; vg = {g.index: g.name for g in o.vertex_groups}
    def wsum(v, keys_): return sum(g.weight for g in v.groups if any(k in vg.get(g.group, '') for k in keys_))
    if cut_head:
        kill = [v.index for v in me.vertices if wsum(v, ('Head', 'Neck')) > 0.35]
        bm_ = bmesh.new(); bm_.from_mesh(me); bm_.verts.ensure_lookup_table()
        bmesh.ops.delete(bm_, geom=[bm_.verts[i] for i in kill], context='VERTS'); bm_.to_mesh(me); bm_.free()
    off = {'Main_Shirt': 0.014, 'Main_Trousers': 0.012, 'Main_Body': 0.008, 'Main_Footwear': 0.006}[src]
    for v in me.vertices: v.co += v.normal * off          # sits just outside his clothes/skin (no z-fighting), a little bulkier
    ca = me.color_attributes.new('suitcol', 'FLOAT_COLOR', 'POINT')
    for v in me.vertices:
        c = base
        if src == 'Main_Body':
            if wsum(v, ('Foot', 'Toe')) > 0.4: c = BOOT
            elif wsum(v, HANDK) > 0.4: c = GLOVE
        ca.data[v.index].color = c
    me.materials.clear(); me.materials.append(MS)
    for p_ in me.polygons: p_.material_index = 0
    ranges_visible(o, R_MAIN_MOON); SUITS.append(o)
for nm in ('Main_Shirt', 'Main_Trousers', 'Main_Footwear'):
    ranges_visible(OB[nm], r_and(VISC, r_not(R_MOON)))
ranges_visible(OB['ChestPack'], R_MAIN_MOON)
print('AUDIT suit parts', [o.name for o in SUITS], 'moon ranges', R_MAIN_MOON)

# ====================================================================== render settings (preview defaults; package.py sets the final)
r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.cycles.samples = 64; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.04
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 6; sc.cycles.transparent_max_bounces = 16
sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
r.use_motion_blur = True; r.motion_blur_shutter = 0.5; r.motion_blur_position = 'START'
r.use_persistent_data = True
sc.render.film_transparent = False
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 2; sc.cycles.texture_limit_render = '2048'
r.image_settings.file_format = 'PNG'; r.filepath = '//render/ESC004_'
bpy.data.collections['LIB'].hide_render = True
vl.layer_collection.children['LIB'].exclude = False
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('FILM_OK', OUT, 'camera keys', len(CK))
