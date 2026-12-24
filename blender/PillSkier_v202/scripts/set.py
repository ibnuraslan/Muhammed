"""PillSkier v201, stage 1: sets. blender -b --python set.py -- ASSETS_DIR OUT.blend
A camp (origin): foxhole berm, supply crate with the DA KRAS FILMS stencil, ammo box, rifle, lantern, stove, firs.
B forest run: a 480 m ski corridor along +X (x 40..520, y 0), dense snow-dusted firs both sides, rocks, stumps, logs.
C snowfield (centre 0, -400): open snow, fir edges far away, rocks; the mine and the plane are added by film.py.
World: Poly Haven snowy HDRI for light + a camera-ray sky gradient (#2CD3D9 top -> #B8D8E0 horizon), animatable for day/night."""
import bpy, sys, os, math, random, bmesh
from mathutils import Vector, Matrix, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

A = sys.argv[sys.argv.index('--') + 1:]
AS, OUT = A[0], A[1]
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; rnd = random.Random(30)
sc.render.engine = 'CYCLES'; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.render.fps = 60; sc.frame_start, sc.frame_end = 1, 2820
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
C_SET = coll('SET'); C_A = coll('SET_A', C_SET); C_B = coll('SET_B', C_SET); C_C = coll('SET_C', C_SET); C_LIB = coll('LIB')

# ---------------- world
w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; L = w.node_tree.links
for n in list(N): N.remove(n)
out = N.new('ShaderNodeOutputWorld')
env = N.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(AS + '/hdri/snowy_field_2k.hdr')
mpz = N.new('ShaderNodeMapping'); tco = N.new('ShaderNodeTexCoord'); L.new(tco.outputs['Generated'], mpz.inputs['Vector']); L.new(mpz.outputs[0], env.inputs['Vector'])
mpz.name = 'HDRIRot'
bg_light = N.new('ShaderNodeBackground'); bg_light.name = 'WorldLight'; bg_light.inputs['Strength'].default_value = 0.55
tint = N.new('ShaderNodeMix'); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'; tint.name = 'LightTint'; tint.inputs['Factor'].default_value = 1.0
L.new(env.outputs['Color'], tint.inputs[6]); tint.inputs[7].default_value = (1, 1, 1, 1); L.new(tint.outputs[2], bg_light.inputs['Color'])
# camera sky gradient by view-direction elevation
sep = N.new('ShaderNodeSeparateXYZ'); L.new(tco.outputs['Generated'], sep.inputs[0])
ramp = N.new('ShaderNodeMapRange'); ramp.name = 'SkyRamp'; L.new(sep.outputs['Z'], ramp.inputs['Value'])
ramp.inputs['From Min'].default_value = 0.0; ramp.inputs['From Max'].default_value = 0.55; ramp.interpolation_type = 'SMOOTHSTEP'
sky = N.new('ShaderNodeMix'); sky.data_type = 'RGBA'; sky.name = 'SkyMix'; L.new(ramp.outputs['Result'], sky.inputs['Factor'])
sky.inputs[6].default_value = (*srgb('#B8D8E0'), 1); sky.inputs[7].default_value = (*srgb('#2CD3D9'), 1)
bg_sky = N.new('ShaderNodeBackground'); bg_sky.name = 'SkyBG'; bg_sky.inputs['Strength'].default_value = 1.0; L.new(sky.outputs[2], bg_sky.inputs['Color'])
lp = N.new('ShaderNodeLightPath'); ms = N.new('ShaderNodeMixShader'); ms.name = 'CamSky'
L.new(lp.outputs['Is Camera Ray'], ms.inputs['Fac']); L.new(bg_light.outputs[0], ms.inputs[1]); L.new(bg_sky.outputs[0], ms.inputs[2])
L.new(ms.outputs[0], out.inputs['Surface'])

sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 3.2; sun.data.angle = math.radians(1.5); sun.data.color = (1.0, 0.95, 0.86)
sun.rotation_euler = Vector((-0.62, 0.38, -0.55)).to_track_quat('-Z', 'Y').to_euler()
moon = bpy.data.objects.new('Moon', bpy.data.lights.new('Moon', 'SUN')); sc.collection.objects.link(moon)
moon.data.energy = 0.0; moon.data.color = srgb('#8FB8FF'); moon.rotation_euler = (math.radians(48), 0, math.radians(140))

# ---------------- materials
def snow_mat(name='Snow'):
    """procedural snow (no visible tiling): soft albedo variation, two-scale bump, light SSS, faint sparkle."""
    m = bpy.data.materials.new(name); m.use_nodes = True; Nn = m.node_tree.nodes; Ll = m.node_tree.links; P_ = Nn['Principled BSDF']
    tc = Nn.new('ShaderNodeTexCoord')
    n1 = Nn.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 0.25; n1.inputs['Detail'].default_value = 4; Ll.new(tc.outputs['Object'], n1.inputs['Vector'])
    n2 = Nn.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 6.0; n2.inputs['Detail'].default_value = 6; n2.inputs['Roughness'].default_value = 0.6; Ll.new(tc.outputs['Object'], n2.inputs['Vector'])
    n3 = Nn.new('ShaderNodeTexNoise'); n3.inputs['Scale'].default_value = 60.0; n3.inputs['Detail'].default_value = 2; Ll.new(tc.outputs['Object'], n3.inputs['Vector'])
    cr = Nn.new('ShaderNodeValToRGB'); Ll.new(n1.outputs['Fac'], cr.inputs['Fac'])
    cr.color_ramp.elements[0].position = 0.3; cr.color_ramp.elements[0].color = (*srgb('#D9E2EA'), 1)
    cr.color_ramp.elements[1].position = 0.7; cr.color_ramp.elements[1].color = (*srgb('#F0F3F5'), 1)
    Ll.new(cr.outputs['Color'], P_.inputs['Base Color'])
    h = Nn.new('ShaderNodeMath'); h.operation = 'MULTIPLY_ADD'; Ll.new(n2.outputs['Fac'], h.inputs[0]); h.inputs[1].default_value = 1.0; Ll.new(n3.outputs['Fac'], h.inputs[2])
    bp = Nn.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35; bp.inputs['Distance'].default_value = 0.02; Ll.new(h.outputs[0], bp.inputs['Height'])
    Ll.new(bp.outputs['Normal'], P_.inputs['Normal'])
    P_.inputs['Roughness'].default_value = 0.62; P_.inputs['Specular IOR Level'].default_value = 0.45
    P_.inputs['Subsurface Weight'].default_value = 0.2; P_.inputs['Subsurface Radius'].default_value = (0.5, 0.75, 1.0); P_.inputs['Subsurface Scale'].default_value = 0.03
    return m
SNOW = snow_mat()

def snow_dust(m, amount=0.75, up=0.35):
    """mix a snow layer onto upward-facing surfaces of an asset material (keeps alpha)."""
    if not m or not m.use_nodes or m.get('dusted'): return
    m['dusted'] = 1
    Nn = m.node_tree.nodes; Ll = m.node_tree.links
    P_ = next((n for n in Nn if n.type == 'BSDF_PRINCIPLED'), None)
    if P_ is None: return
    geo = Nn.new('ShaderNodeNewGeometry'); sxyz = Nn.new('ShaderNodeSeparateXYZ'); Ll.new(geo.outputs['Normal'], sxyz.inputs[0])
    rr = Nn.new('ShaderNodeMapRange'); rr.interpolation_type = 'SMOOTHSTEP'; Ll.new(sxyz.outputs['Z'], rr.inputs['Value'])
    rr.inputs['From Min'].default_value = up; rr.inputs['From Max'].default_value = up + 0.35; rr.inputs['To Max'].default_value = amount
    nz = Nn.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 7.0; nz.inputs['Detail'].default_value = 3
    mm = Nn.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; Ll.new(rr.outputs['Result'], mm.inputs[0])
    nr = Nn.new('ShaderNodeMapRange'); Ll.new(nz.outputs['Fac'], nr.inputs['Value']); nr.inputs['From Min'].default_value = 0.35; nr.inputs['From Max'].default_value = 0.6
    Ll.new(nr.outputs['Result'], mm.inputs[1])
    src = P_.inputs['Base Color'].links[0].from_socket if P_.inputs['Base Color'].links else None
    mx = Nn.new('ShaderNodeMix'); mx.data_type = 'RGBA'; Ll.new(mm.outputs[0], mx.inputs['Factor'])
    if src: Ll.new(src, mx.inputs[6])
    else: mx.inputs[6].default_value = P_.inputs['Base Color'].default_value
    mx.inputs[7].default_value = (*srgb('#EEF2F6'), 1); Ll.new(mx.outputs[2], P_.inputs['Base Color'])
    rs = P_.inputs['Roughness'].links[0].from_socket if P_.inputs['Roughness'].links else None
    rm = Nn.new('ShaderNodeMix'); rm.data_type = 'FLOAT'; Ll.new(mm.outputs[0], rm.inputs['Factor'])
    if rs: Ll.new(rs, rm.inputs[2])
    else: rm.inputs[2].default_value = P_.inputs['Roughness'].default_value
    rm.inputs[3].default_value = 0.8; Ll.new(rm.outputs[0], P_.inputs['Roughness'])

def append_objs(blend, names=None):
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if (names is None or n in names)]
    objs = [o for o in dst.objects if o is not None]
    for o in objs:
        C_LIB.objects.link(o)
    return objs

def lib_coll(name, objs):
    """wrap asset objects into a library collection (origin at the base) for instancing."""
    c = bpy.data.collections.new(name); C_LIB.children.link(c)
    for o in objs:
        for u in list(o.users_collection): u.objects.unlink(o)
        c.objects.link(o); o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0); o.parent = None
        for s in o.material_slots: snow_dust(s.material, 0.85, -0.05)
    return c

def inst(c, loc, rz=0.0, s=1.0, parent_coll=None, name=None):
    e = bpy.data.objects.new(name or ('I_' + c.name), None); e.instance_type = 'COLLECTION'; e.instance_collection = c
    e.location = loc; e.rotation_euler = (0, 0, rz); e.scale = (s, s, s); (parent_coll or C_SET).objects.link(e); return e

# ---------------- tree / rock libraries
fir = append_objs(AS + '/fir_tree_01/fir_tree_01_1k.blend', ['fir_tree_01_a_LOD1', 'fir_tree_01_b_LOD1', 'fir_tree_01_c_LOD1',
                                                           'fir_tree_01_a_LOD2', 'fir_tree_01_b_LOD2', 'fir_tree_01_c_LOD2'])
sap = append_objs(AS + '/fir_sapling_medium/fir_sapling_medium_1k.blend', ['fir_sapling_medium_a_LOD1', 'fir_sapling_medium_b_LOD1', 'fir_sapling_medium_c_LOD1'])
TREES = {o.name: lib_coll('T_' + o.name, [o]) for o in fir + sap}
FIR_NEAR = [TREES[k] for k in TREES if 'LOD1' in k and 'sapling' not in k]
FIR_FAR = [TREES[k] for k in TREES if 'LOD2' in k]
SAPS = [TREES[k] for k in TREES if 'sapling' in k]
rocks = append_objs(AS + '/rock_moss_set_01/rock_moss_set_01_1k.blend') + append_objs(AS + '/rock_moss_set_02/rock_moss_set_02_1k.blend')
ROCKS = [lib_coll('R_' + o.name, [o]) for o in rocks if o.type == 'MESH' and len(o.data.polygons) > 50][:8]
stump = lib_coll('Stump', [o for o in append_objs(AS + '/tree_stump_01/tree_stump_01_1k.blend') if o.type == 'MESH'][:1])
trunk = lib_coll('DeadTrunk', [o for o in append_objs(AS + '/dead_tree_trunk/dead_tree_trunk_1k.blend') if o.type == 'MESH'][:1])
branches = [lib_coll('Br_' + o.name, [o]) for o in append_objs(AS + '/dry_branches_medium_01/dry_branches_medium_01_1k.blend') if o.type == 'MESH']
print('LIB', len(FIR_NEAR), len(FIR_FAR), len(SAPS), len(ROCKS))

# ---------------- ground
def ground(name, cx, cy, sx, sy, res, amp, coll_, flat_fn=None, seed=0):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=res, y_segments=int(res * sy / sx), size=0.5)
    for v in bm.verts:
        v.co.x *= sx; v.co.y *= sy
        x, y = v.co.x + cx, v.co.y + cy
        h = amp * (math.sin(x * 0.07 + seed) * math.cos(y * 0.09 + seed * 0.7) + 0.5 * math.sin(x * 0.19 - y * 0.13 + seed * 2.1)
                   + 0.25 * math.sin(x * 0.53 + y * 0.41 + seed))
        if flat_fn: h *= flat_fn(x, y)
        v.co.z = h
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = (cx, cy, 0); coll_.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    me.materials.append(SNOW)
    return o

def smooth01(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t)

# A: camp, flat within 4 m of the origin
GA = ground('Ground_A', 0, 0, 70, 70, 140, 0.35, C_A, lambda x, y: smooth01(3.5, 9.0, math.hypot(x, y)), seed=1)
# B: corridor, flat for |y| < 3.5 (the ski track), x 20..540
GB = ground('Ground_B', 280, 0, 560, 140, 560, 0.6, C_B, lambda x, y: smooth01(3.5, 9.0, abs(y)), seed=2)
# C: snowfield, flat within 12 m of its centre
CC = Vector((0, -400, 0))
GC = ground('Ground_C', CC.x, CC.y, 260, 260, 260, 0.45, C_C, lambda x, y: smooth01(12, 30, math.hypot(x - CC.x, y - CC.y)), seed=3)

def gz(o, x, y):
    """ground height under (x, y) (ray cast)"""
    from mathutils.bvhtree import BVHTree
    if not hasattr(gz, 'cache'): gz.cache = {}
    if o.name not in gz.cache:
        gz.cache[o.name] = BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
    hit = gz.cache[o.name].ray_cast(Vector((x, y, 50)), Vector((0, 0, -1)), 200)
    return hit[0].z if hit[0] is not None else 0.0

# ---------------- scatter
def scatter(coll_, G, n, xr, yr, keep, near_ok, s_rng=(0.75, 1.2), lib=None, min_d=3.0, sink=0.0):
    pts = []
    tries = 0
    while len(pts) < n and tries < n * 40:
        tries += 1
        x = rnd.uniform(*xr); y = rnd.uniform(*yr)
        if not keep(x, y): continue
        if any((x - a) ** 2 + (y - b) ** 2 < min_d ** 2 for a, b in pts): continue
        pts.append((x, y))
        c = rnd.choice(lib(x, y) if callable(lib) else lib)
        inst(c, (x, y, gz(G, x, y) - sink), rnd.uniform(0, 6.28), rnd.uniform(*s_rng), coll_)
    return pts

# A: ring of firs around the camp (open toward +X for the camera), saplings closer
scatter(C_A, GA, 40, (-40, 40), (-40, 40), lambda x, y: 13 < math.hypot(x, y) < 40,
        True, lib=lambda x, y: FIR_NEAR if math.hypot(x, y) < 22 else FIR_FAR, min_d=4.0)
scatter(C_A, GA, 10, (-13, 13), (-13, 13), lambda x, y: 6.5 < math.hypot(x, y) < 13 and x < -1.5, True, (0.4, 0.7), SAPS, 3.5)
scatter(C_A, GA, 10, (-14, 14), (-14, 14), lambda x, y: 3.0 < math.hypot(x, y) < 14 and not (x > 0 and abs(y) < 4.5), True, (0.5, 1.2), ROCKS, 2.0, 0.15)
# B: corridor firs, 3 depth layers
scatter(C_B, GB, 520, (10, 560), (-55, 55), lambda x, y: 6.5 < abs(y) < 55, True,
        lib=lambda x, y: FIR_NEAR if abs(y) < 28 else FIR_FAR, min_d=3.6)
scatter(C_B, GB, 200, (10, 560), (-14, 14), lambda x, y: 4.8 < abs(y) < 14, True, (0.35, 0.8), SAPS, 2.8)
scatter(C_B, GB, 60, (10, 560), (-16, 16), lambda x, y: 4.0 < abs(y) < 16, True, (0.5, 1.4), ROCKS, 3.0, 0.15)
scatter(C_B, GB, 16, (10, 560), (-12, 12), lambda x, y: 4.5 < abs(y) < 12, True, (0.8, 1.1), [stump, trunk] + branches, 8.0, 0.05)
# C: far fir edges around the field + a few rocks
scatter(C_C, GC, 120, (CC.x - 125, CC.x + 125), (CC.y - 125, CC.y + 125), lambda x, y: 45 < math.hypot(x - CC.x, y - CC.y) < 125, True,
        lib=lambda x, y: FIR_NEAR if math.hypot(x - CC.x, y - CC.y) < 70 else FIR_FAR, min_d=5.0)
scatter(C_C, GC, 22, (CC.x - 40, CC.x + 40), (CC.y - 40, CC.y + 40), lambda x, y: 9 < math.hypot(x - CC.x, y - CC.y) < 40, True, (0.6, 1.5), ROCKS, 4.0, 0.2)

# ---------------- camp A props
def place(blend, loc, rz, s=1.0, name=None, coll_=None, names=None):
    objs = append_objs(blend, names)
    root = bpy.data.objects.new(name or os.path.basename(blend)[:-9], None); (coll_ or C_A).objects.link(root)
    for o in objs:
        for u in list(o.users_collection): u.objects.unlink(o)
        (coll_ or C_A).objects.link(o)
        if o.parent is None: o.parent = root
        for sl in o.material_slots: snow_dust(sl.material, 0.55, 0.6)
    root.location = loc; root.rotation_euler = (0, 0, rz); root.scale = (s, s, s)
    return root, objs

crate, crate_objs = place(AS + '/wooden_crate_02/wooden_crate_02_1k.blend', (0.62, 0.0, 0.0), math.radians(90), 1.0, 'Crate')
bpy.context.view_layer.update()
mn = Vector((1e9,) * 3); mx_ = Vector((-1e9,) * 3)
for o in crate_objs:
    if o.type != 'MESH': continue
    for c in o.bound_box:
        w_ = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w_)); mx_ = Vector(map(max, mx_, w_))
h = mx_.z - mn.z; s_ = 0.80 / h            # crate top at 0.80 m (waist height, he stands at it)
crate.scale = (s_,) * 3; bpy.context.view_layer.update()
mn = Vector((1e9,) * 3); mx_ = Vector((-1e9,) * 3)
for o in crate_objs:
    if o.type != 'MESH': continue
    for c in o.bound_box:
        w_ = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w_)); mx_ = Vector(map(max, mx_, w_))
crate.location += Vector((0.36 - mn.x, -(mn.y + mx_.y) / 2, -mn.z)); d_ = Vector((0.36 - mn.x, -(mn.y + mx_.y) / 2, -mn.z)); mn += d_; mx_ += d_
bpy.context.view_layer.update()
print('CRATE', [round(v, 3) for v in (mn.x, mn.y, mx_.x, mx_.y, mx_.z - mn.z)])
crate['top_z'] = mx_.z; crate['front_x'] = mx_.x; crate['back_x'] = mn.x; crate['half_y'] = (mx_.y - mn.y) / 2

# DA KRAS FILMS stencil on the crate front (+X face), readable (not mirrored)
logo_img = bpy.data.images.load(REPO + '/blender/assets/brand/DaKrasFilms_logo_white.png')
lw = 0.44; lh = lw * logo_img.size[1] / logo_img.size[0]
bpy.ops.mesh.primitive_plane_add(size=1.0); lg = bpy.context.active_object; lg.name = 'LogoStencil'; link(lg, C_A)
lg.scale = (lw, lh, 1); lg.rotation_euler = (math.radians(90), 0, math.radians(90))
lg.location = (crate['front_x'] + 0.008, 0.0, crate['top_z'] * 0.60)
lw2 = 0.62; lg.scale = (lw2, lw2 * logo_img.size[1] / logo_img.size[0], 1)
# painted olive stencil panel behind the logo (also covers the crate texture's printed letter)
bpy.ops.mesh.primitive_plane_add(size=1.0); pnl = bpy.context.active_object; pnl.name = 'StencilPanel'; link(pnl, C_A)
pnl.scale = (0.78, 0.34, 1); pnl.rotation_euler = (math.radians(90), 0, math.radians(90)); pnl.location = (crate['front_x'] + 0.005, 0.0, crate['top_z'] * 0.60)
pm = mat_basic_paint = bpy.data.materials.new('StencilPaint'); pm.use_nodes = True; pp = pm.node_tree.nodes['Principled BSDF']
pp.inputs['Base Color'].default_value = (*srgb('#3F4630'), 1); pp.inputs['Roughness'].default_value = 0.75
pnl.data.materials.append(pm)
lm = bpy.data.materials.new('LogoStencil'); lm.use_nodes = True; lm.blend_method = 'HASHED'
Nn = lm.node_tree.nodes; Ll = lm.node_tree.links; Pp = Nn['Principled BSDF']
tx = Nn.new('ShaderNodeTexImage'); tx.image = logo_img; tx.extension = 'CLIP'
Ll.new(tx.outputs['Color'], Pp.inputs['Base Color']); Pp.inputs['Roughness'].default_value = 0.8
nz = Nn.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 60; mm = Nn.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'
wear = Nn.new('ShaderNodeMapRange'); Ll.new(nz.outputs['Fac'], wear.inputs['Value']); wear.inputs['From Min'].default_value = 0.25; wear.inputs['From Max'].default_value = 0.4
Ll.new(tx.outputs['Alpha'], mm.inputs[0]); Ll.new(wear.outputs['Result'], mm.inputs[1]); Ll.new(mm.outputs[0], Pp.inputs['Alpha'])
lg.data.materials.append(lm)

ammo, _ = place(AS + '/ammo_box/ammo_box_1k.blend', (0.75, 0.62, 0.0), math.radians(70), 1.3, 'AmmoBox')
rifle, _ = place(AS + '/bolt_action_rifle_7_62/bolt_action_rifle_7_62_1k.blend', (0.55, -0.62, 0.0), 0, 1.0, 'Rifle',
                 names=['bolt_action_rifle_7_62', 'bolt_action_rifle_7_62_bolt_a', 'bolt_action_rifle_7_62_bolt_b', 'bolt_action_rifle_7_62_trigger', 'bolt_action_rifle_7_62_wrap'])
rifle.rotation_euler = (math.radians(-72), 0, math.radians(90)); rifle.location = (0.95, -0.58, 0.02)   # leaning on the crate side
lantern, _ = place(AS + '/Lantern_01/Lantern_01_1k.blend', (0.0, 0.0, 0.0), math.radians(30), 1.1, 'Lantern')
stove, _ = place(AS + '/barrel_stove/barrel_stove_1k.blend', (-2.2, 1.6, 0.0), 0, 0.9, 'Stove', names=['barrel_stove'])
# foxhole berm: a snow ring behind him (radius 2.6, open toward +X), with logs on top
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=120, y_segments=40, size=0.5)
for v in bm.verts:
    a = math.radians(60) + (v.co.x + 0.5) * math.radians(240); r = 2.7 + v.co.y * 2.4
    hgt = 0.75 * math.exp(-((r - 2.7) / 0.8) ** 2) * (0.85 + 0.15 * math.sin(a * 5))
    v.co = Vector((r * math.cos(a), r * math.sin(a), hgt))
me = bpy.data.meshes.new('Berm'); bm.to_mesh(me); bm.free()
berm = bpy.data.objects.new('Berm', me); C_A.objects.link(berm); me.materials.append(SNOW)
for p in me.polygons: p.use_smooth = True
for k, (ang, rz) in enumerate(((150, 60), (205, 115), (255, 165))):
    a = math.radians(ang); inst(trunk, (2.75 * math.cos(a), 2.75 * math.sin(a), 0.62), math.radians(rz), 0.9, C_A, 'BermLog%d' % k)
# lantern on the crate top, back-left corner
lantern.location = (crate['back_x'] + 0.10, -crate['half_y'] + 0.10, crate['top_z'])
# skis + poles leaning on the berm are added by film.py (they are animated props)

# ---------------- render settings (final; the preview script overrides)
cy = sc.cycles
cy.samples = 96; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.03; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 6; cy.transparent_max_bounces = 12
cy.caustics_reflective = False; cy.caustics_refractive = False
sc.render.use_persistent_data = True; sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 2
bpy.context.view_layer.layer_collection.children['LIB'].exclude = True
try:
    sc.cycles.use_camera_cull = True; sc.cycles.camera_cull_margin = 0.15
    sc.cycles.use_distance_cull = True; sc.cycles.distance_cull_margin = 60.0
    for c_ in C_LIB.children:
        for o in c_.objects:
            o.cycles.use_camera_cull = True
            if 'LOD2' in o.name or 'LOD1' in o.name: o.cycles.use_distance_cull = True
    print('CULL on')
except Exception as e: print('CULL fail', e)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SET_SAVED', OUT)
