"""Set C anatomy: skull + brain (CC-BY models) cut parasagittally through the right eye, the knife along the entry axis,
an artery (internal carotid -> middle cerebral) beside the tip, branch vessels, the skull window (bone flap) and device
objects. build(sc0, assets) -> dict of objects. Group root 'SEC' faces +X (face), patient's right toward -Y (camera)."""
import bpy, bmesh, math, os
from mathutils import Vector as V, Matrix, Euler
from slib import *

def _import(path, coll_):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new: link_to(o, coll_)
    ms = [o for o in new if o.type == 'MESH']
    for o in ms:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    for o in new:
        if o.type != 'MESH': bpy.data.objects.remove(o)
    if len(ms) > 1:
        with bpy.context.temp_override(active_object=ms[0], selected_editable_objects=ms, selected_objects=ms):
            bpy.ops.object.join()
    o = ms[0]; o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4)
    return o

def _bounds(o):
    vs = [v.co for v in o.data.vertices]
    mn = V([min(v[i] for v in vs) for i in range(3)]); mx = V([max(v[i] for v in vs) for i in range(3)]); return mn, mx

def tube(name, pts, r, coll_, mat, res=16):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 6
    cu.use_fill_caps = True
    sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
    sp.order_u = 4; sp.use_endpoint_u = True; sp.resolution_u = res
    o = bpy.data.objects.new(name, cu); coll_.objects.link(o); cu.materials.append(mat); return o

def build(SC0, AS, coll_, knife_mesh):
    SKH = 0.80                                  # skull height in metres (oversized stage model)
    sk = _import(os.path.join(AS, 'sf', 'skull.glb'), coll_); sk.name = 'Sec_Skull'
    mn, mx = _bounds(sk); s = SKH / (mx.z - mn.z); c = (mn + mx) / 2
    sk.data.transform(Matrix.Translation(-V((c.x, c.y, mn.z)))); sk.data.transform(Matrix.Scale(s, 4))
    mn, mx = _bounds(sk)                         # skull: z 0..0.8, faces -Y, right = -X
    W, D = mx.x - mn.x, mx.y - mn.y
    br = _import(os.path.join(AS, 'sf', 'brain.glb'), coll_); br.name = 'Sec_Brain'
    bmn, bmx = _bounds(br); bc = (bmn + bmx) / 2
    br.data.transform(Matrix.Translation(-bc))
    br.data.transform(Matrix.Diagonal(V((W * 0.80 / (bmx.x - bmn.x), D * 0.74 / (bmx.y - bmn.y), SKH * 0.50 / (bmx.z - bmn.z), 1.0))))
    br.data.transform(Matrix.Translation(V((0, mn.y + D * 0.54, SKH * 0.64))))
    # eye/orbit centre (right = -X), entry axis: back (+Y), 15 deg up, 10 deg medial (+X)
    eye = V((-W * 0.17, mn.y + D * 0.08, SKH * 0.50))
    d = V((0.0, math.cos(math.radians(24)), math.sin(math.radians(24)))).normalized()   # drawn in the section plane
    # materials: clean cream bone, glossy pink brain, cut caps
    bone = mat_basic('Sec_Bone', '#F1E3C6', 0.45, coat=0.25)
    brainm = mat_basic('Sec_BrainMat', '#F2A7A6', 0.35, coat=0.45)
    capb = mat_basic('Sec_BrainCap', '#F7C8BE', 0.5, coat=0.2)
    capk = mat_basic('Sec_BoneCap', '#E9D2A6', 0.6)
    for o, m in ((sk, bone), (br, brainm)):
        o.data.materials.clear(); o.data.materials.append(m)
        for p in o.data.polygons: p.use_smooth = True
    # cranial cavity (the plastic skull model is solid): an ellipsoid round the brain, subtracted before the section cut
    bmn2, bmx2 = _bounds(br); bc2 = (bmn2 + bmx2) / 2; bd = (bmx2 - bmn2)
    print('SKULL', tuple(mn), tuple(mx), 'BRAIN', tuple(bmn2), tuple(bmx2))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, segments=64, ring_count=32, location=bc2)
    cav = bpy.context.active_object; cav.scale = (bd.x * 1.02, bd.y * 1.02, bd.z * 1.03); link_to(cav, coll_)
    b = sk.modifiers.new('Cav', 'BOOLEAN'); b.object = cav; b.operation = 'DIFFERENCE'; b.solver = 'EXACT'; b.use_hole_tolerant = True
    with bpy.context.temp_override(object=sk, active_object=sk):
        bpy.ops.object.modifier_apply(modifier='Cav')
    bpy.data.objects.remove(cav)
    # parasagittal section through the entry point: bisect + fill (remove x < cut, the patient's right, toward the camera)
    cut_x = eye.x + 0.004
    for o, capm in ((sk, capk), (br, capb)):
        o.data.materials.append(capm)
        bm = bmesh.new(); bm.from_mesh(o.data)
        r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(cut_x, 0, 0), plane_no=(1, 0, 0), clear_inner=True)
        cut_edges = [e for e in r['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
        try:
            f = bmesh.ops.triangle_fill(bm, edges=cut_edges, use_beauty=True)
            for fc_ in f['geom']:
                if isinstance(fc_, bmesh.types.BMFace): fc_.material_index = 1; fc_.smooth = False
        except Exception as ex: print('FILLFAIL', o.name, ex)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        if o is br: cutpts = [(v.co.y, v.co.z) for v in bm.verts if abs(v.co.x - cut_x) < 1e-4]
        bm.to_mesh(o.data); bm.free()
    # brain section cap: convex hull of the cut outline, grey-matter rim + white-matter core (two flat layers)
    def hull(pts):
        pts = sorted(set(pts)); lo = []; up = []
        cr = lambda o_, a_, b_: (a_[0] - o_[0]) * (b_[1] - o_[1]) - (a_[1] - o_[1]) * (b_[0] - o_[0])
        for p_ in pts:
            while len(lo) >= 2 and cr(lo[-2], lo[-1], p_) <= 0: lo.pop()
            lo.append(p_)
        for p_ in reversed(pts):
            while len(up) >= 2 and cr(up[-2], up[-1], p_) <= 0: up.pop()
            up.append(p_)
        return lo[:-1] + up[:-1]
    hp = hull(cutpts); cy_ = sum(p_[0] for p_ in hp) / len(hp); cz_ = sum(p_[1] for p_ in hp) / len(hp)
    grey = mat_basic('Sec_GreyMatter', '#E98F8C', 0.45, coat=0.3); white = mat_basic('Sec_WhiteMatter', '#FBE3DA', 0.5, coat=0.2)
    caps = []
    for nm, k, dx, m in (('Sec_BrainCapGrey', 0.985, 0.0008, grey), ('Sec_BrainCapWhite', 0.80, 0.0016, white)):
        bm = bmesh.new()
        vs = [bm.verts.new((cut_x - dx, cy_ + (y - cy_) * k, cz_ + (z - cz_) * k)) for y, z in hp]
        bm.faces.new(vs); bmesh.ops.triangulate(bm, faces=bm.faces[:])
        me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free(); co = bpy.data.objects.new(nm, me); coll_.objects.link(co)
        me.materials.append(m); caps.append(co)
    # skull window (bone flap): the frontal bone above the orbit, split off as its own object
    flap_c = eye + V((0.0, 0.03, 0.16))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.085, depth=0.5, location=flap_c, vertices=48)
    fc = bpy.context.active_object; fc.rotation_euler = (math.radians(70), 0, 0); link_to(fc, coll_)
    flap = sk.copy(); flap.data = sk.data.copy(); flap.name = 'Sec_Flap'; coll_.objects.link(flap)
    for o, op in ((flap, 'INTERSECT'), (sk, 'DIFFERENCE')):
        b = o.modifiers.new('W', 'BOOLEAN'); b.object = fc; b.operation = op; b.solver = 'EXACT'; b.use_hole_tolerant = True
        with bpy.context.temp_override(object=o, active_object=o):
            bpy.ops.object.modifier_apply(modifier='W')
    bpy.data.objects.remove(fc)
    # knife: same mesh data as the film knife, scaled to the stage head (x SKH/0.22 of a real head)
    ks = SKH / 0.23
    kn = bpy.data.objects.new('Sec_Knife', knife_mesh.data); coll_.objects.link(kn)
    kpv = bpy.data.objects.new('Sec_KnifePivot', None); coll_.objects.link(kpv)
    kpv.matrix_world = d.to_track_quat('Y', 'Z').to_matrix().to_4x4(); kpv.location = eye - d * 0.035 * ks + V((-0.010, 0, 0))
    kpv.scale = (ks,) * 3; kn.parent = kpv
    tip = eye + d * (0.165 - 0.035) * ks
    # artery: internal carotid rising from the skull base, curving forward beside the tip, branching (MCA)
    red = mat_basic('Sec_Artery', '#E3262B', 0.25, coat=0.6, emit=0.0)
    blue = mat_basic('Sec_Vein', '#2F66D6', 0.3, coat=0.5)
    off = V((-0.012 - (tip.x - cut_x), 0.02, -0.035))
    a0 = tip + off
    art = tube('Sec_ArteryMain', [a0 + V((0, 0.10, -0.24)), a0 + V((0, 0.06, -0.16)), a0 + V((0, 0.02, -0.08)),
                                  a0 + V((0, 0.0, -0.02)), a0 + V((0, -0.01, 0.02)), a0 + V((0, -0.05, 0.07))], 0.012, coll_, red)
    br1 = tube('Sec_ArteryBr1', [a0 + V((0, -0.01, 0.02)), a0 + V((0, 0.04, 0.07)), a0 + V((0, 0.07, 0.11))], 0.007, coll_, red)
    br2 = tube('Sec_ArteryBr2', [a0 + V((0, -0.05, 0.07)), a0 + V((0, -0.09, 0.10)), a0 + V((0, -0.12, 0.13))], 0.006, coll_, red)
    vn = tube('Sec_Vein1', [a0 + V((0.002, 0.16, -0.22)), a0 + V((0.002, 0.13, -0.12)), a0 + V((0.002, 0.12, -0.02)), a0 + V((0.002, 0.18, 0.08))], 0.008, coll_, blue)
    root = bpy.data.objects.new('SEC', None); coll_.objects.link(root)
    bpy.data.objects.remove(vn); vn = None
    parts = [sk, br, flap, kpv, art, br1, br2] + caps
    for o in parts: o.parent = root
    root.location = SC0; root.rotation_euler = (0, 0, math.radians(90))
    return dict(caps=caps, root=root, skull=sk, brain=br, flap=flap, knife=kn, knife_pivot=kpv, artery=art, br1=br1, br2=br2, vein=vn,
                eye=eye, d=d, tip=tip, art0=a0, flap_c=flap_c, ks=ks, SKH=SKH)
