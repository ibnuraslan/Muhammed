# exec'd from film.py. The sunlit garden corner: grass, planter box, shrubs, three twigs holding an orb web (vertical, XZ plane,
# centre W0), dew drops, the clamped gooseneck magnifier between the web and MAIN (who stands at +Y facing -Y).
import bmesh
C_SET = coll('SET'); C_WEB = coll('WEB')
W0 = V((0.0, 0.0, 1.50))       # web hub (world)
WR = 0.165                     # web radius

# ------------------------------------------------------------------ world: aqua sky, no clouds (gradient by view elevation)
wd = bpy.data.worlds.new('Sky'); sc.world = wd; wd.use_nodes = True
N = wd.node_tree.nodes; L = wd.node_tree.links; bg = N['Background']
tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sep.inputs[0])
ramp = N.new('ShaderNodeValToRGB'); L.new(sep.outputs['Z'], ramp.inputs[0])
ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (*srgb('#6FDCE3'), 1)   # view dir Z: 0 = horizon
ramp.color_ramp.elements[1].position = 0.55; ramp.color_ramp.elements[1].color = (*srgb('#0FA6D4'), 1)
eh = ramp.color_ramp.elements.new(0.10); eh.color = (*srgb('#2CD3D9'), 1)   # checklist aqua: #2CD3D9 edges, #B8D8E0 glow, no clouds
L.new(ramp.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 1.15
sun_d = bpy.data.lights.new('Sun', 'SUN'); sun_d.energy = 4.2; sun_d.color = srgb('#FFF1DA'); sun_d.angle = math.radians(2.5)
SUN = bpy.data.objects.new('Sun', sun_d); C_SET.objects.link(SUN)
SUN.rotation_euler = Euler((math.radians(48), 0, math.radians(-28)), 'XYZ')     # from -Y, a little +X, high: lights faces turned to -Y

# ------------------------------------------------------------------ materials
def tex_mat(name, folder, scale, tint=None, fac=0.0, bright=1.0, coord='UV'):
    return pbr(name, os.path.join(PH, folder), scale=scale, tint=tint, tint_fac=fac, bump=0.6, coord=coord, bright=bright)
M_GRASS = tex_mat('Grass', 'leafy_grass', 3.0, tint='#7BD34A', fac=0.35, bright=1.25)
M_BARK = tex_mat('Bark', 'bark_brown_02', 6.0, tint='#B07A4A', fac=0.25, bright=1.2, coord='Object')
M_SILK = mat_basic('Silk', '#F4FBFF', rough=0.15, emit=0.12, emit_col='#FFFFFF', coat=0.0)
M_SILK.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.9
M_DEW = bpy.data.materials.new('Dew'); M_DEW.use_nodes = True
pd = M_DEW.node_tree.nodes['Principled BSDF']; pd.inputs['Transmission Weight'].default_value = 1.0; pd.inputs['Roughness'].default_value = 0.0
pd.inputs['IOR'].default_value = 1.33; pd.inputs['Base Color'].default_value = (*srgb('#E9FBFF'), 1)

# ------------------------------------------------------------------ ground + planter + shrubs + small plants
bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0.6, 0)); G = bpy.context.active_object; G.name = 'Ground'; link_to(G, C_SET)
G.data.materials.append(M_GRASS)
def append_objs(blend, names=None):
    with bpy.data.libraries.load(blend, link=False) as (s, d):
        d.objects = [n for n in s.objects if (names is None or n in names)]
    out = []
    for o in d.objects:
        if o is None: continue
        C_SET.objects.link(o); out.append(o)
    return out
def place_group(objs, loc, rot_z=0.0, scale=1.0):
    root = bpy.data.objects.new('G_' + objs[0].name, None); C_SET.objects.link(root)
    for o in objs:
        if o.parent is None: o.parent = root
    root.location = loc; root.rotation_euler = (0, 0, rot_z); root.scale = (scale, scale, scale); return root
PB = append_objs(os.path.join(PH, 'planter_box_01', 'planter_box_01_2k.blend'))
place_group(PB, (-0.05, 0.05, 0.0), 0.0, 1.0)
def shrub(folder, lod_suffix, loc, rz, s):
    objs = append_objs(os.path.join(PH, folder, folder + '_2k.blend'))
    keep = [o for o in objs if lod_suffix in o.name]
    for o in objs:
        if o not in keep: bpy.data.objects.remove(o, do_unlink=True)
    return place_group(keep[:1], loc, rz, s)
SHRUBS = [shrub('shrub_02', 'LOD0', (-0.52, 0.06, 0.0), 0.4, 1.3), shrub('shrub_04', 'LOD0', (0.70, 0.16, 0.0), 2.0, 0.75),
          shrub('shrub_02', 'LOD0', (-1.00, 1.10, 0.0), 1.9, 3.4), shrub('shrub_04', 'LOD0', (-0.55, 1.55, 0.0), 0.9, 3.4), shrub('shrub_02', 'LOD1', (-1.60, 1.50, 0.0), 2.4, 3.6),
          shrub('shrub_04', 'LOD1', (-1.45, 0.55, 0.0), 1.4, 3.0), shrub('shrub_02', 'LOD1', (-0.10, 2.10, 0.0), 0.3, 3.6), shrub('shrub_04', 'LOD1', (1.05, 0.95, 0.0), 2.9, 2.6),
          shrub('shrub_02', 'LOD1', (-1.3, 1.6, 0.0), 1.3, 1.6), shrub('shrub_04', 'LOD1', (1.4, 1.4, 0.0), 0.2, 1.7),
          shrub('shrub_02', 'LOD1', (0.2, -1.6, 0.0), 2.6, 1.4), shrub('shrub_04', 'LOD1', (-1.0, -1.2, 0.0), 1.1, 1.3)]
FERN = append_objs(os.path.join(PH, 'fern_02', 'fern_02_2k.blend'))
for i, o in enumerate(FERN):
    o.location = (-0.35 + 0.22 * i, -0.25 - 0.05 * (i % 2), 0.0); o.rotation_euler = (0, 0, i * 1.7); o.scale = (1.4, 1.4, 1.4)

# ------------------------------------------------------------------ twigs (bark tubes) that the web hangs from
def tube_curve(name, pts, r, mat, coll_=C_SET, taper=None):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3; cu.use_fill_caps = True
    sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1); sp.use_endpoint_u = True; sp.order_u = 3
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    if taper:
        for p, w in zip(sp.points, taper): p.radius = w
    o = bpy.data.objects.new(name, cu); coll_.objects.link(o); cu.materials.append(mat); return o
# web anchor points (world) and the twigs passing through them
ANCH = [V((-0.26, 0.0, 1.78)), V((0.06, 0.02, 2.005)), V((0.30, 0.0, 1.30)), V((-0.02, 0.0, 1.16)), V((-0.30, 0.0, 1.28))]
TW1 = tube_curve('Twig_A', [(-0.10, 0.06, 0.25), (-0.28, 0.04, 1.0), (-0.32, 0.01, 1.30), (-0.29, 0.0, 1.60), (-0.26, 0.0, 1.78), (-0.10, 0.02, 1.98), (0.12, 0.02, 2.02)],
                 0.007, M_BARK, taper=[1.4, 1.2, 1.0, 0.9, 0.8, 0.6, 0.4])
TW2 = tube_curve('Twig_B', [(0.68, 0.14, 0.0), (0.62, 0.10, 0.45), (0.50, 0.05, 0.85), (0.42, 0.03, 1.05), (0.33, 0.01, 1.22), (0.30, 0.0, 1.30), (0.31, -0.01, 1.40)],
                 0.006, M_BARK, taper=[2.2, 1.9, 1.6, 1.3, 1.0, 0.9, 0.8, 0.5])
TW3 = tube_curve('Twig_C', [(0.12, 0.07, 0.30), (0.02, 0.03, 0.80), (-0.02, 0.0, 1.16), (-0.08, -0.01, 1.30)], 0.006, M_BARK, taper=[1.4, 1.2, 0.9, 0.5])
# little leaves on the twigs (bright green, so macro backgrounds are never empty)
M_LEAF = mat_basic('Leaf', '#4DB52E', rough=0.45, coat=0.25)
def leaf(loc, rot, s):
    bpy.ops.mesh.primitive_circle_add(vertices=16, radius=1.0, fill_type='NGON', location=loc); o = bpy.context.active_object
    o.scale = (s * 0.45, s, 1); o.rotation_euler = rot; link_to(o, C_SET); o.data.materials.append(M_LEAF)
    sd = o.modifiers.new('Sub', 'SUBSURF'); sd.levels = 1
    bd = o.modifiers.new('Bend', 'SIMPLE_DEFORM'); bd.deform_method = 'BEND'; bd.angle = math.radians(35); bd.deform_axis = 'X'
    return o
for i in range(26):
    t = rnd.random()
    tw = rnd.choice([(V((-0.29, 0.0, 1.6)), V((-0.10, 0.02, 1.98))), (V((-0.10, 0.02, 1.98)), V((0.10, 0.02, 2.02))), (V((0.30, 0.0, 1.30)), V((0.50, 0.05, 0.85)))])
    p = tw[0].lerp(tw[1], t) + V((rnd.uniform(-0.02, 0.02), rnd.uniform(0.01, 0.05), rnd.uniform(-0.02, 0.02)))
    leaf(p, (rnd.uniform(0.3, 1.2), rnd.uniform(-0.5, 0.5), rnd.uniform(0, 6.28)), rnd.uniform(0.018, 0.032))

# ------------------------------------------------------------------ the orb web (parented to WEBROOT so it can bounce)
WEBROOT = bpy.data.objects.new('WEBROOT', None); C_WEB.objects.link(WEBROOT); WEBROOT.location = W0
SILK_R = 0.000055
def silk(name, pts_local, r=SILK_R, cyclic=False, parent=WEBROOT, mat=M_SILK, coll_=C_WEB):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 1
    sp = cu.splines.new('POLY'); sp.points.add(len(pts_local) - 1); sp.use_cyclic_u = cyclic
    for p, q in zip(sp.points, pts_local): p.co = (q[0], q[1], q[2], 1)
    o = bpy.data.objects.new(name, cu); coll_.objects.link(o); cu.materials.append(mat); o.parent = parent; return o
NRAD = 22
RAD_ANG = sorted([2 * math.pi * i / NRAD + rnd.uniform(-0.06, 0.06) for i in range(NRAD)])
RAD_LEN = [WR * (0.92 + 0.12 * math.sin(3 * a + 1.0)) for a in RAD_ANG]
def rad_pt(i, r): a = RAD_ANG[i % NRAD]; return V((math.cos(a) * r, 0.0, math.sin(a) * r))
# frame polygon + anchors to the twigs (world anchors -> local)
FRAME = [rad_pt(i, RAD_LEN[i]) for i in range(NRAD)]
silk('Web_Frame', FRAME, r=SILK_R * 1.4, cyclic=True)
for k, a in enumerate(ANCH):
    al = a - W0; best = min(range(NRAD), key=lambda i: (FRAME[i] - al).length)
    silk(f'Web_Anchor{k}', [FRAME[best], al], r=SILK_R * 1.6)
for i in range(NRAD):
    silk(f'Web_Rad{i:02d}', [V((0, 0, 0)), FRAME[i]], r=SILK_R * 1.15)
# capture spiral: polyline through the radials, slight sag between them; the segment the caterpillar chews is separate
SPIRAL = []
r = 0.030; i = 0; step = 0.0060
while r < WR * 0.86:
    SPIRAL.append(rad_pt(i, r)); i += 1; r += step / NRAD
SNAP_IDX = None
CHEW = V((-0.006, 0.0, -0.052))           # where the caterpillar chews through (local), on the path of its first crawl
best = min(range(len(SPIRAL) - 1), key=lambda j: ((SPIRAL[j] + SPIRAL[j + 1]) / 2 - CHEW).length)
SNAP_IDX = best
silk('Web_Spiral_a', SPIRAL[:best + 1], r=SILK_R)
silk('Web_Spiral_b', SPIRAL[best + 1:], r=SILK_R)
SNAP_A, SNAP_B = SPIRAL[best], SPIRAL[best + 1]
print('SNAP segment', tuple(SNAP_A), tuple(SNAP_B))
# the snapping segment: two halves hinged at their radial ends (keyed in anim.py)
def half(name, p_anchor, p_mid):
    piv = bpy.data.objects.new(name + '_piv', None); C_WEB.objects.link(piv); piv.parent = WEBROOT; piv.location = p_anchor
    o = silk(name, [V((0, 0, 0)), p_mid - p_anchor], parent=piv); return piv
MIDP = (SNAP_A + SNAP_B) / 2
SNAP_L = half('Web_Snap_L', SNAP_A, MIDP); SNAP_R = half('Web_Snap_R', SNAP_B, MIDP)
# hub mesh (dense little zig-zag at the centre)
hub = [V((math.cos(t) * (0.004 + 0.0015 * math.sin(7 * t)), 0, math.sin(t) * (0.004 + 0.0015 * math.sin(7 * t)))) for t in [k * 0.35 for k in range(70)]]
for k, p in enumerate(hub): hub[k] = p * (1 + k / 40)
silk('Web_Hub', hub, r=SILK_R * 1.2)
# dew drops on the spiral and radials (instanced spheres on a point cloud)
dm = bpy.data.meshes.new('DewPts'); pts = []
for k in range(380):
    j = rnd.randrange(len(SPIRAL) - 1); t = rnd.random(); p = SPIRAL[j].lerp(SPIRAL[j + 1], t)
    if (p - CHEW).length < 0.03: continue
    pts.append(p + V((0, -0.0004, 0)))
dm.from_pydata(pts, [], []); DEWP = bpy.data.objects.new('DewPts', dm); C_WEB.objects.link(DEWP); DEWP.parent = WEBROOT
bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.0006, location=(0, 0, -5)); DROP = bpy.context.active_object
DROP.name = 'DewDrop'; DROP.scale = (1, 0.8, 1.15); link_to(DROP, C_WEB); DROP.data.materials.append(M_DEW); DROP.parent = DEWP
DROP.location = (0, 0, 0); DEWP.instance_type = 'VERTS'; DEWP.show_instancer_for_render = False
bpy.ops.object.shade_smooth()

# ------------------------------------------------------------------ the clamped gooseneck magnifier (no hand grip anywhere)
MAG = append_objs(os.path.join(PH, 'magnifying_glass_01', 'magnifying_glass_01_2k.blend'))
MAGR = bpy.data.objects.new('MagRoot', None); C_SET.objects.link(MAGR)
for o in MAG:
    if o.parent is None: o.parent = MAGR
vl.update()
mpts = [o.matrix_world @ V(c) for o in MAG if o.type == 'MESH' for c in o.bound_box]
mn = V([min(p[i] for p in mpts) for i in range(3)]); mx = V([max(p[i] for p in mpts) for i in range(3)])
print('MAG bbox', tuple(mn), tuple(mx))
for o in MAG:
    if o.type == 'MESH':
        for m in o.data.materials:
            if m and m.use_nodes:
                for n in m.node_tree.nodes:
                    if n.type == 'BSDF_PRINCIPLED' and n.inputs['Transmission Weight'].default_value > 0.5:
                        n.inputs['IOR'].default_value = 1.22; n.inputs['Roughness'].default_value = 0.0
                        print('MAG glass', m.name)
MAG_BB = (mn, mx)

# ------------------------------------------------------------------ v203: dense clipped garden hedge behind MAIN (no open field in his shots)
def hedge_mat():
    m = bpy.data.materials.new('Hedge'); m.use_nodes = True; N = m.node_tree.nodes; Lk = m.node_tree.links; P = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord')
    vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 38.0; Lk.new(tc.outputs['Object'], vo.inputs['Vector'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 6.0; nz.inputs['Detail'].default_value = 6; Lk.new(tc.outputs['Object'], nz.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (*srgb('#1F6B1E'), 1); cr.color_ramp.elements[1].color = (*srgb('#7CCB3A'), 1)
    mx = N.new('ShaderNodeMath'); mx.operation = 'MULTIPLY'; Lk.new(vo.outputs['Distance'], mx.inputs[0]); Lk.new(nz.outputs['Fac'], mx.inputs[1])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Max'].default_value = 0.45; Lk.new(mx.outputs[0], mr.inputs['Value']); Lk.new(mr.outputs['Result'], cr.inputs[0])
    Lk.new(cr.outputs['Color'], P.inputs['Base Color']); P.inputs['Roughness'].default_value = 0.55; P.inputs['Sheen Weight'].default_value = 0.3
    bm = N.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = 0.9; Lk.new(vo.outputs['Distance'], bm.inputs['Height']); Lk.new(bm.outputs['Normal'], P.inputs['Normal'])
    return m
M_HEDGE = hedge_mat()
def hedge(name, center, size, rz=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=center); o = bpy.context.active_object; o.name = name; link_to(o, C_SET)
    o.scale = size; o.rotation_euler = (0, 0, rz); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bv = o.modifiers.new('Bev', 'BEVEL'); bv.width = 0.18; bv.segments = 4
    sd = o.modifiers.new('Sub', 'SUBSURF'); sd.levels = 3; sd.render_levels = 3
    tx = bpy.data.textures.new(name + '_n', 'CLOUDS'); tx.noise_scale = 0.22; tx.noise_depth = 3
    d = o.modifiers.new('Disp', 'DISPLACE'); d.texture = tx; d.strength = 0.12; d.texture_coords = 'GLOBAL'
    o.data.materials.append(M_HEDGE); bpy.ops.object.shade_smooth(); return o
hedge('HedgeBack', (-0.9, 1.55, 0.62), (3.6, 0.7, 1.25))
hedge('HedgeSide', (-1.75, 0.25, 0.62), (0.7, 2.4, 1.25))
