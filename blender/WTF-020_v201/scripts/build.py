"""WTF-020 v201 build: blender -b --factory-startup --python build.py -- ASSETS_DIR RIG_BLEND OUT.blend
Timed to the client VO (timing/WTF-020_VO.words.json): frame = 1 + round(s*60). Plan: blender/director/plans/WTF-020_PLAN.md."""
import bpy, bmesh, sys, os, math, random, json
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from slib import *
from char import *
import mperf, worm as W
V = Vector
A = sys.argv[sys.argv.index('--') + 1:]
AS, RIGB, OUT = [os.path.abspath(a) for a in A[:3]]
FEND = 1980
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc.frame_start, sc.frame_end = 1, FEND; sc.render.fps = 60

# ---------------- shots (film frames from the VO word onsets)
SH = {1: (1, 200), 2: (201, 340), 3: (341, 553), 4: (554, 900), 5: (901, 970), 6: (971, 1026), 7: (1027, 1190),
      8: (1191, 1420), 9: (1421, 1525), 10: (1526, 1810), 11: (1811, 1880), 12: (1881, FEND)}
DECK_SHOTS = (1, 6, 9, 12)
C_DECK = coll('DECK'); C_CH = coll('CHAR'); C_MAC = coll('MACRO'); C_GUT = coll('GUT'); C_DEV = coll('DEVICES')

def area(name, energy, size, loc, tgt, col='#ffffff', C=None, shape='DISK'):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.size = size; l.color = srgb(col); l.shape = shape
    o = bpy.data.objects.new(name, l); (C or C_DECK).objects.link(o); o.location = loc
    o.rotation_euler = (V(tgt) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); return o

def append_blend(path, C, name):
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.objects = list(src.objects)
    root = bpy.data.objects.new(name, None); C.objects.link(root)
    ms = []
    for o in dst.objects:
        if o is None: continue
        C.objects.link(o)
        if o.parent is None: o.parent = root
        if o.type == 'MESH': ms.append(o)
    return root, ms

def fit(root, ms, size=None, axis='z', loc=(0, 0, 0), rz=0.0, rxy=(0.0, 0.0)):
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ V(c) for o in ms for c in o.bound_box]
    mn = V([min(p[i] for p in pts) for i in range(3)]); mx = V([max(p[i] for p in pts) for i in range(3)])
    s = 1.0 if size is None else size / (mx - mn)['xyz'.index(axis)]
    root.scale = (s, s, s); root.rotation_euler = (math.radians(rxy[0]), math.radians(rxy[1]), math.radians(rz)); bpy.context.view_layer.update()
    pts = [o.matrix_world @ V(c) for o in ms for c in o.bound_box]
    mn = V([min(p[i] for p in pts) for i in range(3)]); mx = V([max(p[i] for p in pts) for i in range(3)])
    c = (mn + mx) / 2; base = V((c.x, c.y, mn.z))
    root.location = root.location + V(loc) - base; bpy.context.view_layer.update()
    return mn - base + V(loc), mx - base + V(loc)

# ================= DECK (boat deck at the origin; MAIN faces +X, the sea + sky behind him at -X)
planks = pbr('Deck_Planks', os.path.join(AS, 'weathered_planks'), scale=3.0, tint='#ffffff', tint_fac=0.0, bright=1.35)
bpy.ops.mesh.primitive_plane_add(size=1); deck = bpy.context.object; deck.name = 'Deck_Floor'; link_to(deck, C_DECK)
deck.scale = (7.0, 9.0, 1); deck.location = (1.9, 0, 0); bpy.ops.object.transform_apply(scale=True); deck.data.materials.append(planks)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.cube_project(cube_size=1.0); bpy.ops.object.mode_set(mode='OBJECT')
hull = mat_basic('Hull_White', '#f4f7f6', rough=0.35, coat=0.3)
trim = mat_basic('Hull_Trim', '#1b7f9c', rough=0.3, coat=0.4)
def tube(name, p0, p1, r, mat, C=C_DECK, verts=16):
    d = V(p1) - V(p0); bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d.length)
    o = bpy.context.object; o.name = name; link_to(o, C); o.location = (V(p0) + V(p1)) / 2
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    bevel_all(o, 0.004, 2); return o
# gunwale (white hull edge with a teal trim stripe) + rail behind MAIN and along the +Y side
bpy.ops.mesh.primitive_cube_add(size=1); gw = bpy.context.object; gw.name = 'Gunwale'; link_to(gw, C_DECK)
gw.scale = (0.12, 9.0, 0.5); gw.location = (-1.62, 0, 0.0); gw.data.materials.append(hull); bevel_all(gw, 0.03, 3)
bpy.ops.mesh.primitive_cube_add(size=1); st = bpy.context.object; st.name = 'Gunwale_Stripe'; link_to(st, C_DECK)
st.scale = (0.125, 9.0, 0.06); st.location = (-1.62, 0, 0.19); st.data.materials.append(trim)
steel = mat_basic('Rail_Steel', '#e9eef0', rough=0.18, metal=1.0)
for y in [-3.6 + 0.9 * i for i in range(9)]:
    tube(f'RailPost{y:.1f}', (-1.6, y, 0.25), (-1.6, y, 1.05), 0.018, steel)
tube('RailTop', (-1.6, -3.7, 1.05), (-1.6, 3.7, 1.05), 0.022, steel); tube('RailMid', (-1.6, -3.7, 0.65), (-1.6, 3.7, 0.65), 0.016, steel)
bpy.ops.mesh.primitive_cube_add(size=1); gw2 = bpy.context.object; gw2.name = 'GunwaleR'; link_to(gw2, C_DECK)
gw2.scale = (7.0, 0.12, 0.5); gw2.location = (1.9, 4.5, 0.0); gw2.data.materials.append(hull); bevel_all(gw2, 0.03, 3)
for x in [-1.2 + 0.9 * i for i in range(8)]:
    tube(f'RailPostR{x:.1f}', (x, 4.48, 0.25), (x, 4.48, 1.05), 0.018, steel)
tube('RailTopR', (-1.6, 4.48, 1.05), (5.4, 4.48, 1.05), 0.022, steel)
# sea + far marker buoy
sea_m = mat_basic('Sea', '#1FA3B5', rough=0.16); sea_m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.25
bpy.ops.mesh.primitive_plane_add(size=1); sea = bpy.context.object; sea.name = 'Sea'; link_to(sea, C_DECK)
sea.scale = (900, 900, 1); sea.location = (0, 0, -0.9); sea.data.materials.append(sea_m)
tex = bpy.data.textures.new('SeaWaves', 'CLOUDS'); tex.noise_scale = 1.6
md = sea.modifiers.new('Sub', 'SUBSURF'); md.subdivision_type = 'SIMPLE'; md.levels = md.render_levels = 6
bm_ = sea.modifiers.new('Waves', 'DISPLACE'); bm_.texture = tex; bm_.strength = 0.18; bm_.texture_coords = 'GLOBAL'
# props from Poly Haven (CC0)
r_tab, ms_tab = append_blend(os.path.join(AS, 'WoodenTable_01', 'WoodenTable_01_1k.blend'), C_DECK, 'Table')
tmn, tmx = fit(r_tab, ms_tab, 0.78, 'z', (0.55, 0.0, 0.0), 90)
TOP = tmx.z; TFX = tmn.x                            # table top height, front edge (MAIN's side)
print('TABLE', tmn, tmx)
r_buoy, ms_buoy = append_blend(os.path.join(AS, 'lifebuoy', 'lifebuoy_1k.blend'), C_DECK, 'Lifebuoy')
fit(r_buoy, ms_buoy, 0.72, 'z', (-1.5, -1.05, 0.42)); r_buoy.rotation_euler = (0, math.radians(84), 0)
r_bar, ms_bar = append_blend(os.path.join(AS, 'Barrel_01', 'Barrel_01_1k.blend'), C_DECK, 'Barrel')
fit(r_bar, ms_bar, 0.9, 'z', (-1.05, 2.4, 0.0))
r_lj, ms_lj = append_blend(os.path.join(AS, 'life_jacket', 'life_jacket_1k.blend'), C_DECK, 'LifeJacket')
fit(r_lj, ms_lj, 0.55, 'x', (-1.05, 2.4, 0.0)); bpy.context.view_layer.update()
pts = [o.matrix_world @ V(c) for o in ms_bar for c in o.bound_box]; bz = max(p.z for p in pts)
r_lj.location.z += bz
r_mk, ms_mk = append_blend(os.path.join(AS, 'lateral_sea_marker', 'lateral_sea_marker_1k.blend'), C_DECK, 'Marker')
fit(r_mk, ms_mk, 3.2, 'z', (-38, 9, -1.2))
r_sh, ms_sh = append_blend(os.path.join(AS, 'lambis_shell', 'lambis_shell_1k.blend'), C_DECK, 'Shell')
fit(r_sh, ms_sh, 0.16, 'x', (TFX + 0.62, -0.42, TOP), 30)
# tray (white enamel dissection tray, rim) + knife lying on it
tray_m = mat_basic('Tray', '#f7fbfb', rough=0.22, coat=0.6)
bpy.ops.mesh.primitive_cube_add(size=1); tray = bpy.context.object; tray.name = 'Tray'; link_to(tray, C_DECK)
tray.scale = (0.42, 0.62, 0.03); tray.location = (TFX + 0.36, 0.0, TOP + 0.015); tray.data.materials.append(tray_m); bevel_all(tray, 0.012, 3)
bpy.ops.mesh.primitive_cube_add(size=1); trin = bpy.context.object; trin.name = 'TrayInner'; link_to(trin, C_DECK)
trin.scale = (0.39, 0.59, 0.004); trin.location = (TFX + 0.36, 0.0, TOP + 0.029); trin.data.materials.append(mat_basic('TrayInner', '#dff3f2', rough=0.3))
TRAY_Z = TOP + 0.031
r_kn, ms_kn = append_blend(os.path.join(AS, 'fish_knife', 'fish_knife_1k.blend'), C_DECK, 'Knife')
r_kn.rotation_euler = (0, math.radians(90), 0); bpy.context.view_layer.update()
fit(r_kn, ms_kn, 0.26, 'x', (TFX + 0.17, -0.22, TRAY_Z), 8, (0, 90))
# cool box + jars on the table's far side (dense, tidy)
cool = mat_basic('CoolBox', '#18b7d6', rough=0.3, coat=0.3); lid = mat_basic('CoolLid', '#f5f7f6', rough=0.3)
bpy.ops.mesh.primitive_cube_add(size=1); cb = bpy.context.object; cb.name = 'CoolBox'; link_to(cb, C_DECK)
cb.scale = (0.34, 0.5, 0.3); cb.location = (TFX + 1.0, 0.62, TOP + 0.15); cb.data.materials.append(cool); bevel_all(cb, 0.03, 3)
bpy.ops.mesh.primitive_cube_add(size=1); cl = bpy.context.object; cl.name = 'CoolLid'; link_to(cl, C_DECK)
cl.scale = (0.36, 0.52, 0.05); cl.location = (TFX + 1.0, 0.62, TOP + 0.32); cl.data.materials.append(lid); bevel_all(cl, 0.02, 3)
jar_g = mat_basic('JarCap', '#ff8a2a', rough=0.3); jar_b = mat_basic('JarBody', '#cfeff2', rough=0.12, coat=1.0)
for i, (x, y) in enumerate(((TFX + 0.78, -0.55), (TFX + 0.86, -0.42), (TFX + 0.74, -0.30))):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.045, depth=0.13); j = bpy.context.object; j.name = f'Jar{i}'; link_to(j, C_DECK)
    j.location = (x, y, TOP + 0.065); j.data.materials.append(jar_b); bevel_all(j, 0.008, 2)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.048, depth=0.03); c = bpy.context.object; c.name = f'JarCap{i}'; link_to(c, C_DECK)
    c.location = (x, y, TOP + 0.145); c.data.materials.append(jar_g); bevel_all(c, 0.006, 2)
    for p in list(j.data.polygons) + list(c.data.polygons): p.use_smooth = True

# ================= worm tree (shared by the deck cut face texture and the macro slab)
random.seed(3)
SEGS = W.gen_tree(seed=11, gmax=9)
tips = [s for s in SEGS if s['tip']]
print('TREE', len(SEGS), 'segments', len(tips), 'tips')
# S2 aims at the densest cluster of tail tips
def _dens(t): return sum(1 for u in tips if (u['pts'][-1] - t['pts'][-1]).length < 0.6)
_best = max(tips, key=_dens); TIPC = sum((u['pts'][-1] for u in sorted(tips, key=lambda u: (u['pts'][-1] - _best['pts'][-1]).length)[:8]), V((0, 0))) / 8
print('TIPC', TIPC, _dens(_best))
# three stolon tails: tips nearest the S10 spot (upper right of the slab)
SPOT = V((0.75, 1.55))
stol_tips = sorted(tips, key=lambda s: (s['pts'][-1] - SPOT).length)[:3]
pores = [(s['pts'][-1], s['r1'] * 2.2) for s in tips if s not in stol_tips]
rr = random.Random(5)
for _ in range(260):     # sponge canals (empty pores) everywhere on the face
    p = V((rr.uniform(-2.3, 2.3), rr.uniform(-3.4, 3.4)))
    if (p.x / 2.35) ** 2 + (p.y / 3.35) ** 2 < 1: pores.append((p, rr.uniform(0.02, 0.05)))
MASK = W.mask_image(SEGS, 'CutFaceMask', pores=pores, path=os.path.join(os.path.dirname(OUT), 'cutface_mask.png'))

# ================= DECK sponge: two halves of a lumpy demosponge, already cut; they topple open on the tray (f70-110)
SP_MAUVE = '#8A5A6E'; SP_CREAM = '#E8D3B0'
def sponge_mats(prefix):
    mo = bpy.data.materials.new(prefix + '_Out'); mo.use_nodes = True; N = mo.node_tree.nodes; L = mo.node_tree.links; P = N['Principled BSDF']
    vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 60.0
    tc = N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Object'], vo.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.05; cr.color_ramp.elements[0].color = (*srgb('#3a1f2c'), 1)
    cr.color_ramp.elements[1].position = 0.22; cr.color_ramp.elements[1].color = (*srgb(SP_MAUVE), 1)
    L.new(vo.outputs['Distance'], cr.inputs[0]); L.new(cr.outputs[0], P.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.6; L.new(vo.outputs['Distance'], bp.inputs['Height']); L.new(bp.outputs[0], P.inputs['Normal'])
    P.inputs['Roughness'].default_value = 0.75
    return mo
def cutface_mat(name, mapping, groove='#F2A36B'):
    """cream cut face; the canal/worm pattern from the mask image: grooves read darker, the worm lines peach."""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping')
    mp.inputs['Location'].default_value = mapping[0]; mp.inputs['Scale'].default_value = mapping[1]; mp.inputs['Rotation'].default_value = mapping[2]
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    ti = N.new('ShaderNodeTexImage'); ti.image = MASK; ti.extension = 'EXTEND'; L.new(mp.outputs[0], ti.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements
    e[0].position = 0.25; e[0].color = (*srgb('#5a2c22'), 1); e[1].position = 0.97; e[1].color = (*srgb(SP_CREAM), 1)
    e2 = e.new(0.6); e2.color = (*srgb(groove), 1)
    L.new(ti.outputs['Color'], cr.inputs[0]); L.new(cr.outputs[0], P.inputs['Base Color'])
    vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 90.0; L.new(tc.outputs['Object'], vo.inputs['Vector'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35; L.new(vo.outputs['Distance'], bp.inputs['Height']); L.new(bp.outputs[0], P.inputs['Normal'])
    P.inputs['Roughness'].default_value = 0.7
    return m
def lumpy(name, sz, seed, C, subdiv=5):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    rnd = random.Random(seed); lumps = [(V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized(), rnd.uniform(0.05, 0.16), rnd.uniform(0.25, 0.6)) for _ in range(14)]
    for v in bm.verts:
        n = v.co.normalized(); d = 1.0
        for c, a, w in lumps: d += a * math.exp(-((n - c).length / w) ** 2)
        d += 0.012 * math.sin(n.x * 23 + seed) * math.sin(n.y * 19) * math.sin(n.z * 21)
        v.co = V((n.x * sz[0], n.y * sz[1], n.z * sz[2])) * d
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); C.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    return o
def bisect_half(src, name, keep_pos, C, mat_out, mat_cut, axis='Y', zfloor=None):
    me = src.data.copy(); o = bpy.data.objects.new(name, me); C.objects.link(o)
    bm = bmesh.new(); bm.from_mesh(me)
    no = V((0, 1, 0)) if axis == 'Y' else V((0, 0, 1))
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    r = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=no, clear_inner=keep_pos, clear_outer=not keep_pos)
    for fc in bm.faces: fc.material_index = 0
    f = bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
    tri = bmesh.ops.triangulate(bm, faces=f['faces'])
    for fc in tri['faces']: fc.material_index = 1; fc.smooth = False
    print('CUTFACES', name, len(f['faces']), len(tri['faces']))
    if zfloor is not None:
        for v in bm.verts:
            if v.co.z < zfloor: v.co.z = zfloor + (v.co.z - zfloor) * 0.15
    me.materials.clear(); me.materials.append(mat_out); me.materials.append(mat_cut)
    bm.to_mesh(me); bm.free()
    return o
sp_out = sponge_mats('Sponge')
SPW = (0.15, 0.115, 0.095)
src = lumpy('SpongeSrc', SPW, 2, C_DECK)
# the deck cut face maps the slab pattern: slab x (-2.2..2.2) -> sponge x, slab y (-3.3..3.3) -> sponge z
cfm = cutface_mat('Sponge_Cut', ((0.5, 0.5, 0.5 - 0.0), (1 / 0.30, 1, 1 / 0.30), (0, 0, 0)))
# cut face is the local XZ plane (y = 0); the image reads (x, y) -> use object (x, z): mapping rotates X 90 deg
N_ = cfm.node_tree.nodes['Mapping']; N_.inputs['Rotation'].default_value = (math.radians(90), 0, 0)
N_.inputs['Scale'].default_value = (1 / 0.34, 1 / 0.34, 1 / 0.34); N_.inputs['Location'].default_value = (0.5, 0.5, 0.5)
HL, HR = bisect_half(src, 'SpongeHalfL', True, C_DECK, sp_out, cfm, zfloor=-0.075), bisect_half(src, 'SpongeHalfR', False, C_DECK, sp_out, cfm, zfloor=-0.075)
bpy.data.objects.remove(src)
SP_C = V((TFX + 0.36, 0.0, TRAY_Z + 0.075 * 0.98))
for h in (HL, HR):
    bpy.context.view_layer.update()
    s = 1 if sum(v.co.y for v in h.data.vertices) > 0 else -1
    ymax = max(abs(v.co.y) for v in h.data.vertices)
    piv = bpy.data.objects.new(h.name + '_Piv', None); C_DECK.objects.link(piv)
    piv.location = SP_C + V((0, s * ymax * 0.92, -0.074)); h.parent = piv; h.location = V((0, -s * ymax * 0.92, 0.074))
    piv.rotation_mode = 'XYZ'
    # topple: slight rock (f40-70), fall outward f70-104 (cut face up), settle bounce f104-118
    for f, a in ((1, 0), (40, 0), (55, 3), (68, 1), (100, 90), (106, 84), (112, 90), (FEND, 90)):
        piv.rotation_euler = (math.radians(-a * s), 0, 0); piv.keyframe_insert('rotation_euler', frame=f)
print('HALVES', [(h.name, sum(v.co.y for v in h.data.vertices) > 0) for h in (HL, HR)]); set_interp(bpy.data.objects['SpongeHalfL_Piv'], 'BEZIER'); set_interp(bpy.data.objects['SpongeHalfR_Piv'], 'BEZIER')

# deck lights: warm sun key from the camera side, cool sky fill
sun = bpy.data.lights.new('Sun', 'SUN'); sun.energy = 3.2; sun.color = srgb('#fff2dc'); sun.angle = math.radians(3)
so = bpy.data.objects.new('Sun', sun); C_DECK.objects.link(so); so.rotation_euler = (math.radians(42), 0, math.radians(68))
area('L_FaceKey', 140, 1.4, (1.3, -1.2, 2.2), (-0.2, 0, 1.55), '#fff1dc')
area('L_Fill', 70, 2.0, (1.2, 1.6, 1.8), (-0.2, 0, 1.4), '#dff4ff')

# ================= MAIN
MR, MRIG, MBODY, MC = append_char(RIGB, 'Main', C_CH, 'MAIN_ROOT')
mperf.palm_info(MRIG)
T = add_ik(MRIG, C_CH, 'M')
Y, Z, X = (0, 1, 0), (0, 0, 1), (1, 0, 0)
def eyes():
    bpy.context.view_layer.update(); r = MRIG.matrix_world; pb = MRIG.pose.bones
    return (r @ pb['mixamorig:LeftEye'].head + r @ pb['mixamorig:RightEye'].head) / 2
MR.location = V((TFX - 0.27, 0.0, 0.0)); bpy.context.view_layer.update()
def LEAN(a, look=0.0, tilt=0.0, back=0.0):
    return [('Hips', Y, a), ('LeftUpLeg', Y, -a), ('RightUpLeg', Y, -a), ('Spine', Y, 3 - back), ('Spine1', Y, 3 - back), ('Spine2', Y, 2),
            ('Neck', Y, 4), ('Head', Y, 6 + tilt), ('Neck', Z, look * 0.4), ('Head', Z, look * 0.6)]
def body(f, rots, off=None):
    a = rots[0][2] if rots and rots[0][0] == 'Hips' else 0
    mperf.key_body(MRIG, f, rots, off if off is not None else (-a * 0.0022, 0, -a * 0.0006))
def shoulder(s):
    bpy.context.view_layer.update(); return MRIG.matrix_world @ MRIG.pose.bones['mixamorig:' + ('Left' if s == 'L' else 'Right') + 'Arm'].head
def palm_down(s, f, loc, fwd=(1, 0.15, 0)):
    M = mperf.hand_rot(s, V(fwd), V((0, 0, 1)) if s == 'L' else V((0, 0, -1)))
    key_ik_m(T, s, f, V(loc), M, shoulder(s) + V((-0.35, 0.4 if s == 'L' else -0.4, -0.35)))
PL = V((TFX + 0.17, 0.40, TOP + 0.03)); PR = V((TFX + 0.17, -0.40, TOP + 0.03))
# body timeline: S1 lean in (f20) + brows up (f120) + glance to camera (f200); S6 react; S9 lean close; S12 grin + nod + lean
BT = [(1, LEAN(14)), (24, LEAN(20)), (70, LEAN(22, tilt=4)), (118, LEAN(18, look=-4, back=2)), (160, LEAN(20, look=-8)), (200, LEAN(19, look=-18)),
      (971, LEAN(18, look=-6)), (990, LEAN(14, look=-12, back=3, tilt=-4)), (1010, LEAN(16, look=-16, tilt=-2)), (1026, LEAN(17, look=-14)),
      (1421, LEAN(18)), (1460, LEAN(24, tilt=6)), (1500, LEAN(27, look=6, tilt=8)), (1525, LEAN(28, look=8, tilt=8)),
      (1881, LEAN(14, look=-10, back=3)), (1905, LEAN(12, look=-16, back=4, tilt=-4)), (1930, LEAN(15, look=-12, tilt=2)), (1955, LEAN(20, look=-6, tilt=4)), (FEND, LEAN(22, look=-4, tilt=5))]
for f, r in BT: body(f, r)
for f in (1, 200, 971, 1026, 1421, 1525, 1881, FEND):
    sc.frame_set(f); palm_down('L', f, PL, (0.95, 0.25, 0)); palm_down('R', f, PR, (0.95, -0.25, 0))
grip(MRIG, 1, 'L', 'flat'); grip(MRIG, 1, 'R', 'flat')
set_interp(MRIG, 'BEZIER')
for s in 'LR':
    for o in T[s][:2]: set_interp(o, 'BEZIER')
FB = [(2, 'focus', 6), (30, 'squint', 8), (75, 'eyeswide', 6), (118, 'surprise', 6), (150, 'disbelief', 8), (196, 'delight', 6),
      (972, 'eyeswide', 6), (992, 'disbelief', 6), (1012, 'delight', 6),
      (1422, 'focus', 6), (1455, 'squint', 8), (1490, 'think', 6), (1512, 'eyeswide', 6),
      (1882, 'delight', 6), (1900, 'grin', 6), (1925, 'laugh', 6), (1950, 'grin', 6), (1966, 'delight', 6)]
for k, v in list(EXPR.items()): EXPR[k] = {kk: min(1.6, vv * 1.5) for kk, vv in v.items()}
face_beats(MBODY, FB, FEND)
blinks(MBODY, [56, 172, 1000, 1470, 1915, 1972])
JAW = MRIG.pose.bones['mixamorig:Jaw']; JAW.rotation_mode = 'QUATERNION'
for f, d in ((1, 0), (110, 0), (122, 6), (150, 7), (180, 2), (971, 1), (992, 8), (1012, 3), (1421, 0), (1881, 1), (1900, 5), (1925, 9), (1945, 4), (FEND, 3)):
    JAW.rotation_quaternion = Quaternion((1, 0, 0), math.radians(-d)); JAW.keyframe_insert('rotation_quaternion', frame=f)

# ================= MACRO: the sponge's cut face at 1:~15 scale, at (100,0,0). z = 0 is the cut plane.
M0 = V((100, 0, 0))
slab_m = cutface_mat('Slab_Cut', ((0.5, 0.5, 0), (1 / 4.4, 1 / 6.6, 1), (0, 0, 0)), groove='#b98d6c')
slab_m.node_tree.nodes['Voronoi Texture'].inputs['Scale'].default_value = 7.0
me = bpy.data.meshes.new('Slab'); bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=300, y_segments=450, size=1.0)
for v in bm.verts: v.co.x *= 2.2; v.co.y *= 3.3
bmesh.ops.delete(bm, geom=[v for v in bm.verts if (v.co.x / 2.36) ** 2 + (v.co.y / 3.36) ** 2 > 1.0], context='VERTS')
uvl = bm.loops.layers.uv.new('UVMap')
for fc in bm.faces:
    for lp in fc.loops: lp[uvl].uv = ((lp.vert.co.x + 2.2) / 4.4, (lp.vert.co.y + 3.3) / 6.6)
bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth = True
slab = bpy.data.objects.new('Slab', me); C_MAC.objects.link(slab); slab.location = M0; me.materials.append(slab_m)
tx = bpy.data.textures.new('SlabMask', 'IMAGE'); tx.image = MASK; tx.extension = 'EXTEND'
d = slab.modifiers.new('Grooves', 'DISPLACE'); d.texture = tx; d.texture_coords = 'UV'; d.direction = 'Z'; d.strength = 0.075; d.mid_level = 1.0
# the slab mapping in the material uses object coords: (x+2.2)/4.4 -> mapping above (loc 0.5, scale 1/4.4,1/6.6)
mp = slab_m.node_tree.nodes['Mapping']; mp.inputs['Location'].default_value = (0.5, 0.5, 0); mp.inputs['Scale'].default_value = (1 / 4.4, 1 / 6.6, 1)
# the sponge body under the cut face (lumpy mauve, cut at z = 0)
sb = lumpy('SpongeBody', (2.45, 3.45, 2.0), 9, C_MAC, 5)
sbm = sb.data; bm = bmesh.new(); bm.from_mesh(sbm)
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, -0.004), plane_no=(0, 0, 1), clear_outer=True)
bm.to_mesh(sbm); bm.free(); sbm.materials.append(sponge_mats('SpongeBig'))
sb.location = M0
sbm.materials[0].node_tree.nodes['Voronoi Texture'].inputs['Scale'].default_value = 5.0
for nm, e, s_, l, t, c in (('M_Key', 900, 4.0, (-2.5, -4.0, 5.0), (0, 0, 0), '#fff4e0'), ('M_Rim', 600, 4.0, (3.5, 3.5, 3.0), (0, 0, 0), '#bff6ff'),
                           ('M_Fill', 350, 5.0, (3.5, -3.5, 2.5), (0, 0, 0), '#e0fbff')):
    area(nm, e, s_, M0 + V(l), M0 + V(t), c, C_MAC)

# ---- worm curves on the slab
wmat = W.worm_mat('Worm'); emat = W.eye_mat()
DEP = lambda r: (0.55 * r / 0.058 + 0.25) * 0.075
WORM = {}
for s in SEGS:
    pts2 = s['pts']; n = len(pts2)
    rads = [s['r0'] + (s['r1'] - s['r0']) * i / (n - 1) for i in range(n)]
    pts3 = [V((p.x, p.y, -DEP(r) * 0.8 + r * 1.15)) + M0 for p, r in zip(pts2, rads)]
    dive = s['tip'] and s not in stol_tips
    if dive:                                  # the tail end goes down into its canal (pore)
        pts3[-1] = pts3[-1] + V((0, 0, -0.10)); pts3[-2] = pts3[-2] + V((0, 0, -0.035))
    o = W.make_curve(f'W{s["id"]:03d}', pts3, rads, C_MAC, wmat)
    WORM[s['id']] = o; s['obj'] = o; s['pts3'] = pts3
    if s['tip']:
        W.wriggle(o, pts3, 0.035 + 0.02 * random.random(), 0.10 + 0.05 * random.random(), random.uniform(0, 6.28), 'mid' if dive else 'tip')
# depth (generation) and path lengths for growth + pulse
def path_len(s):
    L = s['obj']['length']; p = s['parent']
    return L + (path_len(SEGS[p]) if p >= 0 else 0.0)
for s in SEGS: s['end_len'] = path_len(s); s['start_len'] = s['end_len'] - s['obj']['length']
MAXL = max(s['end_len'] for s in SEGS)
G0, G1 = 560, 880                                  # growth (S4): from the head, along the tunnels
for s in SEGS:
    o = s['obj']; cu = o.data
    fa = G0 + (G1 - G0) * s['start_len'] / MAXL; fb = G0 + (G1 - G0) * s['end_len'] / MAXL
    for f, v in ((1, 1.0), (553, 1.0), (554, 0.0), (int(fa), 0.0), (int(fb) + 1, 1.0)):
        cu.bevel_factor_end = v; cu.keyframe_insert('bevel_factor_end', frame=f)
    for fc in iter_fcurves(cu.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT' if int(k.co.x) in (553,) else 'LINEAR'
    s['grow_end'] = int(fb) + 1
    # glow pulse (S3): tips -> head, staged by depth from the tips
    gmax = max(x['gen'] for x in SEGS)
    t0 = 362 + (gmax - s['gen']) * 15
    W.key_prop(o, 'pulse', [(1, 1.4), (t0, 1.4), (t0 + 20, -0.4), (t0 + 21, -1.0)])
# tip glow wave (S8, counter): sorted by distance from the head
tips_sorted = sorted(tips, key=lambda s: s['end_len'])
for i, s in enumerate(tips_sorted):
    f = 1200 + int(100 * i / len(tips_sorted))
    W.key_prop(s['obj'], 'glow', [(1, 0.0), (f, 0.0), (f + 8, 1.0), (1420, 1.0), (1421, 0.0)])
# ---- head at the root of the trunk (points -Y, into its canal end)
trunk = SEGS[0]
hroot, hpro, hparts = W.make_head('Head', C_MAC, wmat, emat, r=0.075)
hp0 = trunk['pts3'][0]; hd = (trunk['pts3'][0] - trunk['pts3'][2]).normalized()
hroot.location = hp0 + hd * 0.035; hroot.rotation_euler = (0, 0, math.atan2(hd.y, hd.x))
W.drv(hroot, 'rotation_euler', f'{math.atan2(hd.y, hd.x):.4f}+0.10*sin(frame*0.09)', 2)
W.key_prop(hpro, 'glow', [(1, 0.0), (466, 0.0), (476, 1.0), (553, 1.0), (554, 0.0)])
hpro['rings'] = 0.0
# ---- stolons: the last section of the three chosen tails (S10/S11)
STOL = []
smat = W.worm_mat('Stolon', base='#FFB37A')
for i, s in enumerate(stol_tips):
    p3 = s['pts3']; d = (p3[-1] - p3[-3]); d.z = 0; d.normalize(); r = s['r1'] * 1.1
    root = bpy.data.objects.new(f'Stolon{i}', None); C_MAC.objects.link(root); root.location = p3[-1] + d * 0.004
    root.rotation_euler = (0, 0, math.atan2(d.y, d.x))
    sl = 0.24; spts = [V((sl * t, 0.0, 0.0)) for t in (0, 0.17, 0.34, 0.5, 0.67, 0.84, 1.0)]
    srad = [r * 0.75, r, r, r, r, r * 0.95, r * 0.8]
    body_ = W.make_curve(f'Stolon{i}_Body', spts, srad, C_MAC, smat); body_.parent = root
    W.wriggle(body_, spts, 0.025, 0.16, i * 2.0, 'all')
    eyes_ = []
    for k, (x, y, z) in enumerate(((0.93, 0.45, 0.62), (0.93, -0.45, 0.62), (0.84, 0.5, 0.7), (0.84, -0.5, 0.7))):
        e = W.sphere(f'Stolon{i}_Eye{k}', r * 0.34, (sl * x, r * y, r * z), emat, C_MAC, 12); e.parent = root; eyes_.append(e)
    for e in eyes_:
        e.scale = (0, 0, 0); e.keyframe_insert('scale', frame=1); e.keyframe_insert('scale', frame=1631 + 14 * i)
        e.scale = (1.3, 1.3, 1.3); e.keyframe_insert('scale', frame=1638 + 14 * i); e.scale = (1, 1, 1); e.keyframe_insert('scale', frame=1643 + 14 * i)
    # hidden while the tree regrows (S4) until its tail arrives, then a smooth appearance
    ge = s['grow_end']
    for f, k in ((1, 1.0), (553, 1.0), (554, 0.0), (ge, 0.0), (ge + 14, 1.0), (1540 + 10 * i, 1.0), (1610 + 10 * i, 1.45)):
        root.scale = (k, k, k); root.keyframe_insert('scale', frame=f)
    for fc in iter_fcurves(root.animation_data.action):
        for kp in fc.keyframe_points:
            if int(kp.co.x) == 553: kp.interpolation = 'CONSTANT'
    # detach (f1731+) and swim up (S11) with a curving path
    f0 = 1731 + 15 * i; P0 = root.location.copy()
    side = V((-d.y, d.x, 0))
    path = [(1, P0), (f0, P0), (f0 + 22, P0 + d * 0.16 + V((0, 0, 0.06))), (1810, P0 + d * 0.42 + side * 0.08 * (i - 1) + V((0, 0, 0.30))),
            (1880, P0 + d * 0.60 + side * 0.22 * (i - 1) + V((0, 0, 0.55 + 0.08 * i)))]
    for f, p in path:
        root.location = p; root.keyframe_insert('location', frame=f)
    ang = math.atan2(d.y, d.x)
    for f, (ax, az) in ((1, (0, 0)), (f0, (0, 0)), (f0 + 22, (-0.25, 0.2)), (1810, (-0.6, -0.15)), (1880, (-0.95, 0.25))):
        root.rotation_euler = (0, ax, ang + az); root.keyframe_insert('rotation_euler', frame=f)
    set_interp(root, 'BEZIER')
    STOL.append((root, body_, eyes_, s))

# ================= GUT cutaway (S7): one Y-fork of the body, sliced lengthwise (open half-tube), gut inside, at (200,0,0)
G0V = V((200, 0, 0))
def ypaths():
    tr = [V((-2.0 + 0.4 * i, 0.03 * math.sin(i), 0)) for i in range(6)]
    a = [V((0, 0, 0)) + V((0.42 * i, 0.30 * i ** 1.05, 0)) for i in range(5)]
    b = [V((0, 0, 0)) + V((0.42 * i, -0.30 * i ** 1.05, 0)) for i in range(5)]
    return tr, a, b
prof = bpy.data.curves.new('HalfProfile', 'CURVE'); prof.dimensions = '2D'
psp = prof.splines.new('POLY'); npf = 17; psp.points.add(npf - 1)
for i in range(npf):
    a = math.pi + math.pi * i / (npf - 1); psp.points[i].co = (math.cos(a), math.sin(a), 0, 1)
profo = bpy.data.objects.new('HalfProfile', prof); C_GUT.objects.link(profo); profo.hide_render = True; profo.hide_viewport = True
flesh = mat_basic('Gut_Flesh', '#f0b08a', rough=0.45, coat=0.2); skin = mat_basic('Gut_Skin', '#F2A36B', rough=0.35, coat=0.4)
cutm = mat_basic('Gut_CutRim', '#e9716b', rough=0.5)
gutm = bpy.data.materials.new('Gut_Glow'); gutm.use_nodes = True
Ng = gutm.node_tree.nodes; Lg = gutm.node_tree.links; Pg = Ng['Principled BSDF']
Pg.inputs['Base Color'].default_value = (*srgb('#2fd8c0'), 1); Pg.inputs['Roughness'].default_value = 0.25; Pg.inputs['Coat Weight'].default_value = 0.6
uvn = Ng.new('ShaderNodeUVMap'); sepg = Ng.new('ShaderNodeSeparateXYZ'); Lg.new(uvn.outputs[0], sepg.inputs[0])
tval = Ng.new('ShaderNodeValue'); tval.name = 'Time'
fcv = tval.outputs[0].driver_add('default_value'); fcv.driver.type = 'SCRIPTED'; fcv.driver.expression = 'frame/60'
def gm(op, a, b):
    n = Ng.new('ShaderNodeMath'); n.operation = op
    for i, x in enumerate((a, b)):
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: Lg.new(x, n.inputs[i])
    return n.outputs[0]
off = Ng.new('ShaderNodeAttribute'); off.attribute_type = 'OBJECT'; off.attribute_name = 'uoff'
wave = gm('SINE', gm('MULTIPLY', gm('SUBTRACT', gm('ADD', sepg.outputs['X'], off.outputs['Fac']), gm('MULTIPLY', tval.outputs[0], 0.9)), 18.0), 0)
pulse = gm('POWER', gm('MULTIPLY', gm('ADD', wave, 1.0), 0.5), 3.0)
Pg.inputs['Emission Color'].default_value = (*srgb('#57ffd9'), 1); Lg.new(gm('ADD', gm('MULTIPLY', pulse, 3.5), 0.6), Pg.inputs['Emission Strength'])
GUT = []
for k, pth in enumerate(ypaths()):
    pts3 = [p + G0V for p in pth]
    # outer body: open half tube (cut lengthwise), solidified (rim = the cut flesh)
    cu = bpy.data.curves.new(f'GutBody{k}', 'CURVE'); cu.dimensions = '3D'; cu.bevel_mode = 'OBJECT'; cu.bevel_object = profo; cu.resolution_u = 10
    cu.use_fill_caps = False
    sp = cu.splines.new('NURBS'); sp.points.add(len(pts3) - 1)
    rr_ = 0.5 if k == 0 else 0.42
    for i, (p, q) in enumerate(zip(sp.points, pts3)): p.co = (*q, 1); p.radius = rr_ * (1.0 - 0.06 * i / len(pts3))
    sp.use_endpoint_u = True; sp.order_u = 4
    ob = bpy.data.objects.new(f'GutBody{k}', cu); C_GUT.objects.link(ob)
    cu.materials.append(flesh); cu.materials.append(skin); cu.materials.append(cutm)
    so_ = ob.modifiers.new('Thick', 'SOLIDIFY'); so_.thickness = 0.10; so_.offset = 1.0; so_.material_offset = 1; so_.material_offset_rim = 2; so_.use_rim = True
    GUT.append(ob)
    # the gut channel inside, along the bottom of the open body
    g3 = [p + V((0, 0, -rr_ * 0.45)) for p in pts3]
    go = W.make_curve(f'GutTube{k}', g3, [rr_ * 0.30] * len(g3), C_GUT, gutm); go['uoff'] = 0.0 if k == 0 else 1.0
    # gut wall septa (body segments) as thin rings
# sponge face under the cutaway (fills the frame)
bpy.ops.mesh.primitive_plane_add(size=1); gp = bpy.context.object; gp.name = 'GutFloor'; link_to(gp, C_GUT)
gp.scale = (12, 12, 1); gp.location = G0V + V((0, 0, -0.52)); gp.data.materials.append(bpy.data.materials['Slab_Cut'])
for nm, e, s_, l, t, c in (('G_Key', 700, 3.0, (-1.5, -3.0, 4.0), (0, 0, 0), '#fff4e0'), ('G_Rim', 500, 3.0, (2.5, 3.0, 2.5), (0, 0, 0), '#bff6ff')):
    area(nm, e, s_, G0V + V(l), G0V + V(t), c, C_GUT)

# ================= camera
cam_data = bpy.data.cameras.new('Cam'); CAM = bpy.data.objects.new('Cam', cam_data); sc.collection.objects.link(CAM); sc.camera = CAM

# ================= DEVICES: rings + tags (billboards facing the camera), counter (child of the camera)
FONT = bpy.data.fonts.load(os.path.join(HERE, '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf'))
def key_scale(o, f, s):
    o.scale = (s, s, s); o.keyframe_insert('scale', frame=f)
def tag_obj(name, label, col, size, parent):
    bpy.ops.object.text_add(); tx = bpy.context.object; tx.name = name + '_Tag'; link_to(tx, C_DEV)
    tx.data.body = label; tx.data.font = FONT; tx.data.size = size; tx.data.align_x = 'CENTER'; tx.data.align_y = 'CENTER'
    tx.data.materials.append(emit_mat(name + '_TM', '#ffffff', 2.2)); tx.parent = parent; tx.location = (0, 0, 0.01)
    bpy.ops.mesh.primitive_plane_add(size=1); p = bpy.context.object; p.name = name + '_Plate'; link_to(p, C_DEV); p.parent = parent
    p.scale = (size * (0.78 * len(label) + 0.7), size * 1.5, 1); p.data.materials.append(mat_basic(name + '_PM', col, rough=0.5, emit=0.9))
    p.visible_shadow = False; tx.visible_shadow = False
    return tx, p
def ring_dev(name, target, r_world, col, on_off, label=None, tag_xy=(0, 0.3), tag_size=0.1, front=0.05):
    piv = bpy.data.objects.new(name, None); C_DEV.objects.link(piv)
    cl = piv.constraints.new('COPY_LOCATION'); cl.target = target
    tt = piv.constraints.new('TRACK_TO'); tt.target = CAM; tt.track_axis = 'TRACK_Z'; tt.up_axis = 'UP_Y'
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.03, major_segments=72, minor_segments=8)
    t = bpy.context.object; t.name = name + '_Ring'; link_to(t, C_DEV); t.parent = piv
    t.data.materials.append(emit_mat(name + '_M', col, 2.6)); t.visible_shadow = False
    key_scale(t, 1, 0)
    for a, b in on_off:
        key_scale(t, a, 0); key_scale(t, a + 5, r_world * 1.18); key_scale(t, a + 9, r_world); key_scale(t, b - 6, r_world); key_scale(t, b, 0)
    if label:
        tp = bpy.data.objects.new(name + '_TagPiv', None); C_DEV.objects.link(tp); tp.parent = piv; tp.location = (tag_xy[0], tag_xy[1], front)
        tag_obj(name, label, '#0a86b8' if col == '#22e6ff' else '#d99a00', tag_size, tp)
        key_scale(tp, 1, 0)
        for a, b in on_off:
            key_scale(tp, a + 2, 0); key_scale(tp, a + 7, 1.15); key_scale(tp, a + 11, 1.0); key_scale(tp, b - 6, 1.0); key_scale(tp, b, 0)
    return piv
ring_dev('R_Head', hroot, 0.16, '#ffd21f', [(468, 553)], 'ONE HEAD', tag_xy=(0.0, 0.27), tag_size=0.055, front=0.1)
gut_fork = bpy.data.objects.new('GutForkPt', None); C_GUT.objects.link(gut_fork); gut_fork.location = G0V + V((0.05, 0, -0.2))
ring_dev('R_Gut', gut_fork, 0.62, '#22e6ff', [(1100, 1190)], 'GUT', tag_xy=(0.0, 0.95), tag_size=0.16, front=0.2)
ring_dev('R_Eyes', STOL[0][2][0], 0.07, '#ffd21f', [(1667, 1745)], 'EYES', tag_xy=(0.0, 0.085), tag_size=0.026, front=0.05)
# counter (S8): 1 -> 2 -> 4 ... 256 -> 500+, doubling, child of the camera, top of the frame
CNT = ['1', '2', '4', '8', '16', '32', '64', '128', '256', '500+']
cnt_piv = bpy.data.objects.new('Counter', None); C_DEV.objects.link(cnt_piv); cnt_piv.parent = CAM; cnt_piv.location = (0, 0.36, -1.0)
cnt_fr = [1196 + 11 * i for i in range(9)] + [1303]
for i, (lab, f) in enumerate(zip(CNT, cnt_fr)):
    p = bpy.data.objects.new(f'Cnt{i}', None); C_DEV.objects.link(p); p.parent = cnt_piv
    tx, pl = tag_obj(f'Cnt{i}', lab, '#d99a00' if i < 9 else '#e0287a', 0.10 if i < 9 else 0.115, p)
    fe = cnt_fr[i + 1] if i + 1 < len(cnt_fr) else 1420
    key_scale(p, 1, 0); key_scale(p, f - 1, 0); key_scale(p, f + 3, 1.18); key_scale(p, f + 6, 1.0)
    key_scale(p, fe, 1.0 if i < 9 else 1.0); key_scale(p, fe + 1, 0.0)
    for fc in iter_fcurves(p.animation_data.action):
        for kp in fc.keyframe_points:
            if int(kp.co.x) in (fe, fe + 1, f - 1): kp.interpolation = 'CONSTANT'
bpy.ops.object.text_add(); bl = bpy.context.object; bl.name = 'CntLabel'; link_to(bl, C_DEV); bl.data.body = 'BRANCHES'; bl.data.font = FONT
bl.data.size = 0.045; bl.data.align_x = 'CENTER'; bl.parent = cnt_piv; bl.location = (0, -0.15, 0); bl.data.materials.append(emit_mat('CntLabelM', '#ffffff', 2.0))
key_scale(bl, 1, 0); key_scale(bl, 1196, 0); key_scale(bl, 1202, 1.0); key_scale(bl, 1420, 1.0); key_scale(bl, 1421, 0)

# ================= CAMERA
exec(open(os.path.join(HERE, 'camera.py')).read())

# ================= world (aqua sky, no clouds: #2CD3D9 high -> #B8D8E0 horizon) + render settings
w = bpy.data.worlds.new('Sky'); sc.world = w; w.use_nodes = True; Nw = w.node_tree.nodes; Lw = w.node_tree.links
bg = Nw['Background']; tcw = Nw.new('ShaderNodeTexCoord'); sepw = Nw.new('ShaderNodeSeparateXYZ'); Lw.new(tcw.outputs['Generated'], sepw.inputs[0])
crw = Nw.new('ShaderNodeValToRGB'); e = crw.color_ramp.elements
e[0].position = 0.0; e[0].color = (*srgb('#B8D8E0'), 1); e[1].position = 0.32; e[1].color = (*srgb('#2CD3D9'), 1)
Lw.new(sepw.outputs['Z'], crw.inputs[0]); Lw.new(crw.outputs[0], bg.inputs['Color']); bg.inputs['Strength'].default_value = 1.0
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.cycles.samples = 64; sc.cycles.use_adaptive_sampling = True; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 2
sc.cycles.transparent_max_bounces = 16; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5; sc.render.motion_blur_position = 'START'
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.0
sc.render.fps = 60; sc.frame_start, sc.frame_end = 1, FEND
sc.render.image_settings.file_format = 'PNG'
sc['FEND'] = FEND
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('SAVED', OUT)
