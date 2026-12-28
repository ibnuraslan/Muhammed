# exec'd from film.py (after film_devices.py): the crowds of the client reference (blender/director/reference/pee_crowd):
# huge crowds of the studio cast seen from BEHIND, each with a thin yellow arc stream (never anatomy).
#  CROWD_SHORE: the west waterfront strip of Manhattan (between the river and the first block), facing inland, rows 2 m apart
#               (a stream lands 1.1-1.5 m ahead: never on the person in front). Hook + "urinating into Manhattan every single day".
#  CROWD_WALL : the top of the 500 m wall all round the island: one front row at the inner edge peeing over it into the sea,
#               two back rows without streams. "By then everyone on Earth would have urinated another 20 million liters".
import random
CROWD_BLEND = os.environ.get('ESC_CROWD_BLEND', '/tmp/claude-0/s/637868448172/scratchpad/crowd_var.blend')
with bpy.data.libraries.load(CROWD_BLEND, link=False) as (src_, dst_):
    dst_.collections = [c for c in src_.collections if c in ('CROWD_S', 'CROWD_W', 'CROWD_N')]
CR = {c.name: c for c in dst_.collections}
def crowd_tree(col):
    ng = bpy.data.node_groups.new('Crowd_' + col.name, 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = ng.nodes; Lk_ = ng.links
    gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    ci = N.new('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = col
    ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True
    ip = N.new('GeometryNodeInstanceOnPoints'); ip.inputs['Pick Instance'].default_value = True
    na_i = N.new('GeometryNodeInputNamedAttribute'); na_i.data_type = 'INT'; na_i.inputs['Name'].default_value = 'cr_idx'
    na_r = N.new('GeometryNodeInputNamedAttribute'); na_r.data_type = 'FLOAT'; na_r.inputs['Name'].default_value = 'cr_rot'
    na_s = N.new('GeometryNodeInputNamedAttribute'); na_s.data_type = 'FLOAT'; na_s.inputs['Name'].default_value = 'cr_s'
    cx = N.new('ShaderNodeCombineXYZ'); Lk_.new(na_r.outputs['Attribute'], cx.inputs['Z'])
    e2r = N.new('FunctionNodeEulerToRotation'); Lk_.new(cx.outputs[0], e2r.inputs[0])
    Lk_.new(gi.outputs[0], ip.inputs['Points']); Lk_.new(ci.outputs[0], ip.inputs['Instance'])
    Lk_.new(na_i.outputs['Attribute'], ip.inputs['Instance Index']); Lk_.new(e2r.outputs[0], ip.inputs['Rotation'])
    Lk_.new(na_s.outputs['Attribute'], ip.inputs['Scale']); Lk_.new(ip.outputs[0], go.inputs[0])
    return ng
def crowd_object(name, pts, rots, col, rng):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in pts], [], [])
    n_ = len(pts)
    me.attributes.new('cr_rot', 'FLOAT', 'POINT').data.foreach_set('value', rots)
    me.attributes.new('cr_idx', 'INT', 'POINT').data.foreach_set('value', [rng.randrange(len(col.objects)) for _ in range(n_)])
    me.attributes.new('cr_s', 'FLOAT', 'POINT').data.foreach_set('value', [rng.uniform(0.94, 1.06) for _ in range(n_)])
    ob = OB.new(name, me); C_DEV.objects.link(ob)
    md = ob.modifiers.new('crowd', 'NODES'); md.node_group = crowd_tree(col)
    print('CROWD', name, n_, flush=True)
    return ob
rngc = random.Random(11)
# --- the west shore (x of the outline at 34th St ~ -1550; the island ground runs 160 m further out)
SH_X0, SH_X1, SH_Y0, SH_Y1 = -1704.0, -1568.0, -520.0, 640.0
pts, rots = [], []
x_ = SH_X0
while x_ <= SH_X1:
    y_ = SH_Y0 + rngc.uniform(0, 0.8)
    while y_ <= SH_Y1:
        pts.append(V((x_ + rngc.uniform(-0.25, 0.25), y_ + rngc.uniform(-0.18, 0.18), 0.0))); rots.append(rngc.uniform(-0.45, 0.45))
        y_ += 0.82
    x_ += 2.0
CROWD_SHORE = crowd_object('CrowdShore', pts, rots, CR['CROWD_S'], rngc)
show_ranges(CROWD_SHORE, [(1, 340)])
# the liquid they make: a thin glossy yellow film on the strip, running inland to the first block
M_FILM = bpy.data.materials.new('PeeFilm'); M_FILM.use_nodes = True
pf = M_FILM.node_tree.nodes['Principled BSDF']; pf.inputs['Base Color'].default_value = (*srgb('#8E6624'), 1); pf.inputs['Roughness'].default_value = 0.06
pf.inputs['Alpha'].default_value = 0.75
film_ = OB.new('PeeFilmShore', bpy.data.meshes.new('PeeFilmShore')); C_DEV.objects.link(film_)
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5); bmesh.ops.scale(bm, vec=(SH_X1 - SH_X0 + 22, SH_Y1 - SH_Y0 + 10, 1), verts=bm.verts)
bm.to_mesh(film_.data); bm.free(); film_.data.materials.append(M_FILM)
film_.location = ((SH_X0 + SH_X1) / 2 + 9, (SH_Y0 + SH_Y1) / 2, 0.012); show_ranges(film_, [(1, 340)])
# --- the wall top: inner top ring of the Wall mesh (verts n..2n-1 = inner ring at z 500, verts 3n..4n-1 = outer ring)
WALL_O = OB['Wall']; wv = WALL_O.data.vertices; nW = len(wv) // 4
W_IN = [WALL_O.matrix_world @ wv[nW + i].co for i in range(nW)]; W_OUT = [WALL_O.matrix_world @ wv[3 * nW + i].co for i in range(nW)]
ptsF, rotsF, ptsB, rotsB = [], [], [], []
for i in range(nW):
    a_, b_ = W_IN[i], W_IN[(i + 1) % nW]; ao, bo = W_OUT[i], W_OUT[(i + 1) % nW]
    seg = (b_ - a_); Ls = seg.length; t_ = seg.normalized()
    inward = ((a_ + b_) / 2 - (ao + bo) / 2); inward.z = 0; inward.normalize()      # from the outer face toward the island
    yaw = math.atan2(inward.y, inward.x)
    s_ = rngc.uniform(0, 0.7)
    while s_ < Ls:
        p_ = a_ + t_ * s_
        if not (abs(p_.y - WT.y) < 33 and p_.x > E.x):                                # keep the hero walkway (parapets) clear
            ptsF.append(p_ - inward * 0.55 + V((0, 0, 0.0))); rotsF.append(yaw + rngc.uniform(-0.35, 0.35))
            for r_ in (2.4, 4.6):
                ptsB.append(p_ - inward * r_ + t_ * rngc.uniform(-0.3, 0.3)); rotsB.append(yaw + rngc.uniform(-0.3, 0.3))
        s_ += 0.72
CROWD_WALLF = crowd_object('CrowdWallFront', ptsF, rotsF, CR['CROWD_W'], rngc)
CROWD_WALLB = crowd_object('CrowdWallBack', ptsB, rotsB, CR['CROWD_N'], rngc)
for o_ in (CROWD_WALLF, CROWD_WALLB): show_ranges(o_, [(4490, 5000)])
# camera anchor for the wall-crowd shot: the east wall ~650 m south of the walkway
WC_IN = WC_OUT = None
for i in range(nW):
    a_, b_ = W_IN[i], W_IN[(i + 1) % nW]
    yq = E.y - 650.0
    if (a_.y - yq) * (b_.y - yq) <= 0 and abs(b_.y - a_.y) > 1e-6 and a_.x > E.x:
        t_ = (yq - a_.y) / (b_.y - a_.y); WC_IN = a_.lerp(b_, t_); WC_OUT = W_OUT[i].lerp(W_OUT[(i + 1) % nW], t_)
        WC_T = (b_ - a_).normalized()
WC_INW = (WC_IN - WC_OUT); WC_INW.z = 0; WC_INW.normalize()
if WC_T.y < 0: WC_T = -WC_T
print('WALL_CAM', WC_IN, WC_INW, WC_T)
