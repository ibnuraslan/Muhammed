# exec'd from film_acting.py: grafted shoots growing (time-lapse), blossoms, fruit swelling, the 40-variety canopy load.
FL = {o.name[2:]: o for o in bpy.data.collections['FruitLib'].objects}   # variety -> library object
LEAFS = [bpy.data.objects[n] for n in ('island_tree_leaves_a_LOD0', 'island_tree_leaves_b_LOD0', 'island_tree_leaves_c_LOD0')]
C_GROW = coll('GROWTH')
if 'Stem' not in bpy.data.materials:
    _m = bpy.data.materials.new('Stem'); _m.use_nodes = True
    _m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*srgb('#5A4A2A'), 1)
M_BARK_FINE = bpy.data.materials['BarkFine']
def branch(name, pts, r0, r1, mat=None, coll_=None, res=12):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_mode = 'ROUND'; cu.bevel_depth = 1.0
    cu.bevel_resolution = 6; cu.resolution_u = res; cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        bp = sp.bezier_points[i]; bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
        bp.radius = r0 + (r1 - r0) * (i / (len(pts) - 1)) ** 0.8
    o = bpy.data.objects.new(name, cu); (coll_ or C_GROW).objects.link(o)
    o.data.materials.append(mat or M_BARK_FINE)
    return o

def smooth_keys(idb, path, keys):
    for f, v in keys:
        setattr(idb, path, v); idb.keyframe_insert(path, frame=f)

def fruit_at(variety, loc, f_in=None, dur=30, pidx=0, rotz=None, s=1.0, coll_=None, hang=True):
    src = FL[variety]; o = src.copy(); o.data = src.data; o.name = 'Fr_' + variety; (coll_ or C_GROW).objects.link(o)
    o.location = loc; o.rotation_euler = (rnd.uniform(-0.25, 0.25), rnd.uniform(-0.25, 0.25), rotz if rotz is not None else rnd.uniform(0, 6.28))
    o.pass_index = pidx
    if f_in is not None:
        key_hide(o, 1, True); key_hide(o, f_in, False)
        key_scale(o, 1, 0.001); key_scale(o, f_in, 0.05 * s); key_scale(o, f_in + dur, s)
    else:
        o.scale = (s, s, s)
    if hang:   # short stem up to the twig
        cu = bpy.data.curves.new('stem', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0012
        sp = cu.splines.new('POLY'); sp.points.add(1)
        r = 0.011 if src['kind'] == 'cherry' else 0.02
        top = 0.035 if src['kind'] == 'cherry' else 0.012
        sp.points[0].co = (0, 0, r * 0.9, 1); sp.points[1].co = (0.004, 0, r + top, 1)
        st = bpy.data.objects.new('Stem', cu); (coll_ or C_GROW).objects.link(st); cu.materials.append(bpy.data.materials['Stem'])
        st.parent = o
    return o

def blossom_mesh(col, name):
    bm = bmesh.new()
    for k in range(5):
        a = 2 * math.pi * k / 5
        r = bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=0.007)
        for v in r['verts']:
            v.co.x *= 1.0; v.co.y *= 0.75; v.co.z *= 0.18
            v.co.x += 0.0075
            x, y = v.co.x, v.co.y; v.co.x = x * math.cos(a) - y * math.sin(a); v.co.y = x * math.sin(a) + y * math.cos(a)
            v.co.z += 0.002 * (v.co.x ** 2 + v.co.y ** 2) / 0.0001
    c = bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=0.0025)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    m = bpy.data.materials.new(name + '_M'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*srgb(col), 1); p.inputs['Roughness'].default_value = 0.45
    p.inputs['Subsurface Weight'].default_value = 0.4; p.inputs['Subsurface Scale'].default_value = 0.003
    me.materials.append(m); return me
BLOSSOM = {'pink': blossom_mesh('#F2A6C0', 'BlossomPink'), 'white': blossom_mesh('#F6F0EA', 'BlossomWhite'),
           'magenta': blossom_mesh('#D9558E', 'BlossomMagenta'), 'pale': blossom_mesh('#F7D6DF', 'BlossomPale')}

def curve_pts(base, dirv, length, bend=Vector((0, 0, 0.25)), n=6):
    pts = []
    for k in range(n):
        u = k / (n - 1)
        pts.append(base + dirv.normalized() * length * u + bend * length * (u ** 2))
    return pts

def shoot(name, base, dirv, length, f0, f1, r0=0.009, n_leaf=7, bloom=None, bloom_f=None, fruits=None, fruit_f=None, fruit_dur=40,
          pidx_branch=0, pidx_fruit=0, bloom_out=None):
    pts = curve_pts(base, dirv, length)
    o = branch(name, pts, r0, 0.0025, coll_=C_GROW)
    o.data.bevel_factor_mapping_end = 'SPLINE'; o.pass_index = pidx_branch
    for f, v in ((1, 0.0), (f0, 0.0), (f0 + (f1 - f0) // 3, 0.45), (f1, 1.0)):
        o.data.bevel_factor_end = v; o.data.keyframe_insert('bevel_factor_end', frame=f)
    key_hide(o, 1, True); key_hide(o, f0, False)
    def at(u):
        i = min(int(u * (len(pts) - 1)), len(pts) - 2); t = u * (len(pts) - 1) - i
        return pts[i] + (pts[i + 1] - pts[i]) * t, (pts[i + 1] - pts[i]).normalized()
    out = {'branch': o, 'leaves': [], 'blooms': [], 'fruits': []}
    for k in range(n_leaf):
        u = 0.25 + 0.72 * k / max(1, n_leaf - 1); p, tng = at(u)
        L_ = rnd.choice(LEAFS); lf = L_.copy(); lf.data = L_.data; C_GROW.objects.link(lf); lf.name = name + '_leaf'
        lf.location = p; q = tng.to_track_quat('Y', 'Z'); lf.rotation_euler = (q @ Quaternion(Vector((0, 1, 0)), rnd.uniform(-2.5, 2.5))).to_euler()
        lf.rotation_euler.x += rnd.uniform(-0.6, 0.6)
        fi = int(f0 + (f1 - f0) * u) + 2
        pop(lf, fi, 14, s1=rnd.uniform(0.45, 0.6), over=1.05); out['leaves'].append(lf)
    if bloom:
        for k in range(6):
            u = 0.45 + 0.55 * k / 5; p, tng = at(u)
            b = bpy.data.objects.new(name + '_bloom', BLOSSOM[bloom]); C_GROW.objects.link(b)
            b.location = p + Vector((rnd.uniform(-0.02, 0.02), rnd.uniform(-0.02, 0.02), 0.012))
            b.rotation_euler = (rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), rnd.uniform(0, 6.28))
            pop(b, bloom_f + k * 3, 8, f_out=bloom_out, s1=rnd.uniform(0.9, 1.2)); out['blooms'].append(b)
    if fruits:
        for k, var in enumerate(fruits):
            u = 0.5 + 0.5 * k / max(1, len(fruits) - 1); p, tng = at(u)
            side = tng.cross(Vector((0, 0, 1))).normalized() * (0.025 if k % 2 else -0.025)
            fr = fruit_at(var, p + side + Vector((0, 0, -0.035)), fruit_f + k * 2, fruit_dur, pidx_fruit); out['fruits'].append(fr)
    return out

# S07: peach shoot from bud 1 (grows 746-820, leaves, pink blossom 830-850; peaches swell before S10's peach land @1188)
SH1 = shoot('Shoot1_Peach', S1 + N1 * 0.006, Vector((0.2, -0.5, 0.85)), 0.42, 746, 820, bloom='pink', bloom_f=828, bloom_out=1150,
            fruits=['peach0', 'peach1', 'peach2'], fruit_f=1150, fruit_dur=30, pidx_branch=6, pidx_fruit=10)
# S09: cherry shoot from bud 2 (time-lapse 1050-1080, white blossom 1066, cherries swell 1084-1100)
SH2 = shoot('Shoot2_Cherry', G2 + N2 * (R2 + 0.006), Vector((-0.1, -0.6, 0.8)), 0.36, 1048, 1080, bloom='white', bloom_f=1062,
            bloom_out=1094, fruits=['cherry0', 'cherry1', 'cherry4', 'cherry0', 'cherry1', 'cherry3'], fruit_f=1082, fruit_dur=16, pidx_fruit=8)
# S10: almond shoot from cut 3 (grows off-screen 1100-1135, hulls by 1147)
SH3 = shoot('Shoot3_Almond', G3 + N3 * (R3 + 0.006), Vector((0.1, -0.7, 0.7)), 0.34, 1096, 1130, bloom='pale', bloom_f=1112,
            bloom_out=1140, fruits=['almond0', 'almond1', 'almond2'], fruit_f=1132, fruit_dur=14, pidx_fruit=9)
# plums of the host tree on the graft branch (S02, S10 plum land @1227): hanging cluster under branch points 4-5
PLUMS = []
for k in range(6):
    u = k / 5; p = PBP[4] + (PBP[5] - PBP[4]) * (0.2 + 0.6 * u)
    PLUMS.append(fruit_at('plum0' if k % 3 else 'plum1', p + Vector((rnd.uniform(-0.02, 0.02), rnd.uniform(-0.02, 0.02), -0.035 - PBR[4] * 0.7)), pidx=2))

# S11: three more grafted shoots burst in the lower canopy (apricot, nectarine, greengage), staggered
CANOPY_SHOOTS = []
for k, (nm, base, dv, bl, frs) in enumerate((
        ('Shoot4_Apricot', Vector((-0.55, -0.55, 1.95)), Vector((-0.4, -0.8, 0.2)), 'white', ['apri0', 'apri1', 'apri2']),
        ('Shoot5_Nectarine', Vector((0.55, -0.45, 2.05)), Vector((0.5, -0.8, 0.1)), 'magenta', ['nect0', 'nect1', 'nect2']),
        ('Shoot6_Gage', Vector((0.0, -0.75, 2.2)), Vector((0.05, -0.9, 0.25)), 'pink', ['gage0', 'gage1', 'gage2']))):
    f0 = 1262 + k * 10
    CANOPY_SHOOTS.append(shoot(nm, base, dv, 0.45, f0, f0 + 22, r0=0.012, bloom=bl, bloom_f=f0 + 14, bloom_out=f0 + 50,
                               fruits=frs, fruit_f=f0 + 30, fruit_dur=18, pidx_fruit=12))

# ---------------- the 40-variety load in the hero canopy: fruit hangs under real leaf clusters of the tree
def leaf_points(instancer, step=1):
    dg = bpy.context.evaluated_depsgraph_get(); pts = []
    for i_ in dg.object_instances:
        if i_.is_instance and i_.parent and i_.parent.original == instancer and i_.object.type == 'MESH':
            me = i_.object.data; mw = i_.matrix_world.copy()
            leafmat = [k for k, m in enumerate(me.materials) if m and 'leaves' in m.name]
            n = len(me.polygons); import numpy as _np
            ce = _np.empty(n * 3); me.polygons.foreach_get('center', ce); ce = ce.reshape(-1, 3)
            mi = _np.empty(n, _np.int32); me.polygons.foreach_get('material_index', mi)
            sel = _np.nonzero(_np.isin(mi, leafmat))[0][::step]
            pts += [mw @ Vector(ce[j]) for j in sel]
    return pts
hero = bpy.data.objects['HeroTree']
leafpos = leaf_points(hero, 7)
print('HERO leaf clusters', len(leafpos))
cand = [p for p in leafpos if p.z > 1.75]
rnd.shuffle(cand)
# farthest-point thinning to ~280 points, then k-means into 40 varietal groups
pick = [cand[0]]
for p in cand[1:]:
    if all((p - q).length > 0.22 for q in pick[-400:]): pick.append(p)
    if len(pick) >= 280: break
cent = [pick[i] for i in range(0, len(pick), max(1, len(pick) // 40))][:40]
for it in range(8):
    groups = [[] for _ in cent]
    for p in pick:
        j = min(range(len(cent)), key=lambda j: (p - cent[j]).length); groups[j].append(p)
    cent = [sum(g, Vector()) / len(g) if g else cent[j] for j, g in enumerate(groups)]
names = [v[0] for v in [(n,) for n in sorted(FL)]]
var_order = ['plum0'] + [n for n in names if n != 'plum0']
C_LOAD = coll('CANOPY_LOAD')
CANOPY_FRUIT = []
for j, g in enumerate(groups):
    var = var_order[j % len(var_order)]
    # the host plum clusters exist from the start; every other variety appears in the S11 burst window (staggered)
    f_in = None if var.startswith('plum0') else 1268 + (j * 37) % 70
    pidx = 12 + (j % 3)
    for p in g:
        o = fruit_at(var, p + Vector((0, 0, -0.06)), f_in, 24, pidx, coll_=C_LOAD)
        CANOPY_FRUIT.append(o)
print('CANOPY fruit', len(CANOPY_FRUIT), 'groups', len(groups), 'varieties', len(set(var_order[j % 40] for j in range(len(groups)))))

# ---------------- the peach tree (S03 rack focus): an orchard tree moved behind the pinch, with peaches
PT = bpy.data.objects.get('PeachTree') or bpy.data.objects['Orch_00']
PT.location = (2.9, -3.1, 0); PT.rotation_euler = (0, 0, 1.2); PT.scale = (0.95, 0.95, 0.95)
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
ppos = leaf_points(PT, 11)
ppos = [p for p in ppos if p.z > 1.6]; rnd.shuffle(ppos)
PEACHES = []
for p in ppos[:40]:
    if all((p - q.location).length > 0.25 for q in PEACHES):
        PEACHES.append(fruit_at(rnd.choice(['peach0', 'peach1', 'peach4']), p + Vector((0, 0, -0.06)), None, 1, 4, s=1.1))
print('PEACH tree peaches', len(PEACHES))
print('GROWTH_DONE')
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'film_sections.py')).read())
