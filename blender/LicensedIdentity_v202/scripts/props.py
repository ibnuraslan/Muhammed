"""In-house hero props with known axes: local X = width, Y = long axis (up the screen), Z = screen normal.
Phone, tablet, licence card, passport (two hinged covers), handheld face scanner (lens ring), each with UI planes."""
import bpy, bmesh, math
from mathutils import Vector, Matrix
from hlib import srgb, mat_basic, link_to, bevel_all
from set_office import img_mat

def _slab(name, w, l, t, mat, coll_, bev=0.004, seg=4):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.active_object; o.name = name; o.scale = (w, l, t)
    bpy.ops.object.transform_apply(scale=True); link_to(o, coll_); o.data.materials.append(mat)
    b = o.modifiers.new('Bevel', 'BEVEL'); b.width = bev; b.segments = seg; b.limit_method = 'ANGLE'
    for p in o.data.polygons: p.use_smooth = True
    return o

def _screen_plane(name, w, l, z, img, coll_, emit=2.0, atlas_rows=1):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    v = [bm.verts.new((x * w / 2, y * l / 2, z)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    f = bm.faces.new(v); uv = bm.loops.layers.uv.new()
    for lp, (u, vv) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uv].uv = (u, vv / atlas_rows + (atlas_rows - 1) / atlas_rows)
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); coll_.objects.link(o)
    m = img_mat(name + '_m', img, emit=emit, rough=0.06); o.data.materials.append(m)
    if atlas_rows > 1:   # mapping node for keyed atlas offsets (row k: location.y = -k/rows)
        N = m.node_tree.nodes; L = m.node_tree.links; t = N['IMG']
        tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.name = 'ATLAS'
        L.new(tc.outputs['UV'], mp.inputs['Vector']); L.new(mp.outputs[0], t.inputs['Vector'])
    return o

def set_atlas(screen_obj, frame, row, rows):
    mp = screen_obj.data.materials[0].node_tree.nodes['ATLAS']
    mp.inputs['Location'].default_value = (0, -row / rows, 0)
    mp.inputs['Location'].keyframe_insert('default_value', frame=frame)
    fc_owner = screen_obj.data.materials[0].node_tree
    if fc_owner.animation_data and fc_owner.animation_data.action:
        from hlib import iter_fcurves
        for fc in iter_fcurves(fc_owner.animation_data.action):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

def swap_image(screen_obj, frame, img_path):
    """screen image swaps are done with a Mix between two textures keyed CONSTANT; simplest: duplicate planes keyed visible."""
    raise NotImplementedError

def phone(name, coll_, img, rows=1):
    body = mat_basic(name + '_Alu', '#2B2E33', rough=0.28, metal=0.9); glass = mat_basic(name + '_Glass', '#050607', rough=0.05)
    o = _slab(name, 0.072, 0.152, 0.0082, body, coll_, 0.0035)
    g = _slab(name + '_Front', 0.0712, 0.1512, 0.0006, glass, coll_, 0.0015); g.parent = o; g.location = (0, 0, 0.0041)
    cam = _slab(name + '_CamBump', 0.026, 0.028, 0.0016, body, coll_, 0.003); cam.parent = o; cam.location = (-0.018, 0.055, -0.0049)
    for k, (x, y) in enumerate(((-0.024, 0.061), (-0.012, 0.049))):
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.0042, depth=0.002); l = bpy.context.active_object; l.name = f'{name}_Lens{k}'
        link_to(l, coll_); l.data.materials.append(glass); l.parent = o; l.location = (x, y, -0.0058)
    scr = _screen_plane(name + '_Screen', 0.066, 0.143, 0.00448, img, coll_, 2.2, rows); scr.parent = o
    return o, scr

def tablet(name, coll_, img):
    body = mat_basic(name + '_Alu', '#BFC3C7', rough=0.3, metal=1.0); glass = mat_basic(name + '_Glass', '#060708', rough=0.05)
    o = _slab(name, 0.18, 0.25, 0.0065, body, coll_, 0.006)
    g = _slab(name + '_Front', 0.179, 0.249, 0.0006, glass, coll_, 0.003); g.parent = o; g.location = (0, 0, 0.0033)
    scr = _screen_plane(name + '_Screen', 0.168, 0.232, 0.00365, img, coll_, 1.8); scr.parent = o
    return o, scr

def card(name, coll_, img):
    o = _slab(name, 0.0856, 0.054, 0.0009, mat_basic(name + '_Edge', '#DDE6EE', rough=0.4), coll_, 0.0003, 2)
    face = _screen_plane(name + '_Face', 0.0852, 0.0536, 0.00047, img, coll_, 0.15); face.parent = o
    return o, face

def passport(name, coll_, cover_img, page_img):
    """open booklet: two halves hinged on local Y axis at x=0; left half rotates via ['open'] driver (0 closed, 1 flat)."""
    cov = img_mat(name + '_Cover', cover_img, 0.0, 0.6)
    root = bpy.data.objects.new(name, None); coll_.objects.link(root); root.empty_display_size = 0.05
    halves = []
    for side in (1, -1):
        h = _slab(f'{name}_Half{side}', 0.088, 0.125, 0.0035, cov, coll_, 0.0012, 2); h.parent = root
        for v in h.data.vertices: v.co.x += side * 0.044
        halves.append(h)
    page = _screen_plane(name + '_Page', 0.172, 0.119, 0.0019, page_img, coll_, 0.12); page.parent = root
    root['open'] = 1.0
    return root, halves, page

def scanner(name, coll_):
    """handheld face scanner: grip handle (local -Y), a head ring of 8 mini lenses facing +Z, cyan emitter ring."""
    blk = mat_basic(name + '_Body', '#1C1E22', rough=0.35, metal=0.4); glass = mat_basic(name + '_Lens', '#08090A', rough=0.04)
    root = _slab(name, 0.04, 0.13, 0.034, blk, coll_, 0.008)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.055, minor_radius=0.013, major_segments=48, minor_segments=12); ring = bpy.context.active_object
    ring.name = name + '_Ring'; link_to(ring, coll_); ring.data.materials.append(blk); ring.parent = root; ring.location = (0, 0.12, 0)
    for k in range(8):
        a = k / 8 * 2 * math.pi
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.007, depth=0.008); l = bpy.context.active_object; l.name = f'{name}_MiniLens{k}'
        link_to(l, coll_); l.data.materials.append(glass); l.parent = root; l.location = (0.055 * math.cos(a), 0.12 + 0.055 * math.sin(a), 0.012)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.041, minor_radius=0.0025, major_segments=48, minor_segments=6); em = bpy.context.active_object
    em.name = name + '_Emit'; link_to(em, coll_); em.parent = root; em.location = (0, 0.12, 0.009)
    m = bpy.data.materials.new(name + '_EmitM'); m.use_nodes = True; P = m.node_tree.nodes['Principled BSDF']
    P.inputs['Emission Color'].default_value = (*srgb('#2CD3D9'), 1); P.inputs['Emission Strength'].default_value = 12.0; em.data.materials.append(m)
    return root, em

def screen_multi(name, w, l, z, imgs, coll_, emit=2.0):
    """screen plane whose image is chosen by the object property ['state'] (keyed CONSTANT): one texture per state, so a
    render texture limit never squashes a tall atlas. Each state image is a separate texture node, mixed by compare(state, k)."""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    v = [bm.verts.new((x * w / 2, y * l / 2, z)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    f = bm.faces.new(v); uv = bm.loops.layers.uv.new()
    for lp, (u, vv) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uv].uv = (u, vv)
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); coll_.objects.link(o); o['state'] = 0.0
    m = bpy.data.materials.new(name + '_m'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    at = N.new('ShaderNodeAttribute'); at.attribute_type = 'OBJECT'; at.attribute_name = '["state"]'
    cur = None
    for k, p in enumerate(imgs):
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p, check_existing=True)
        if cur is None: cur = t.outputs['Color']; continue
        cmp = N.new('ShaderNodeMath'); cmp.operation = 'COMPARE'; cmp.inputs[1].default_value = k; cmp.inputs[2].default_value = 0.25
        L.new(at.outputs['Fac'], cmp.inputs[0])
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(cmp.outputs[0], mx.inputs['Factor']); L.new(cur, mx.inputs[6]); L.new(t.outputs['Color'], mx.inputs[7])
        cur = mx.outputs[2]
    L.new(cur, P.inputs['Base Color']); L.new(cur, P.inputs['Emission Color']); P.inputs['Emission Strength'].default_value = emit
    P.inputs['Roughness'].default_value = 0.06
    o.data.materials.append(m)
    return o

def set_state(o, frame, k, rows=None):
    o['state'] = float(k); o.keyframe_insert('["state"]', frame=frame)
    from hlib import iter_fcurves
    for fc in iter_fcurves(o.animation_data.action):
        if fc.data_path == '["state"]':
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
