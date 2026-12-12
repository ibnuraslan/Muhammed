# FloatingCrosswalk v001: set helpers (exec'd after lib_build.py and design.py)
import bpy, bmesh, math, os
from mathutils import Vector, Matrix

def coll(name):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c)
    return c

def link_to(o, c):
    for cc in list(o.users_collection): cc.objects.unlink(o)
    c.objects.link(o)

def img_mat(name, diff, nor=None, rough=None, scale=1.0, tint=(1, 1, 1), bump=0.3, rough_min=0.45, mapping="UV"):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs["Object" if mapping == "OBJ" else "UV"], mp.inputs["Vector"])
    ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(diff, check_existing=True)
    nt.links.new(mp.outputs["Vector"], ti.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs["Factor"].default_value = 1.0
    mx.inputs["B"].default_value = (*tint, 1)
    nt.links.new(ti.outputs["Color"], mx.inputs["A"]); nt.links.new(mx.outputs["Result"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = max(rough_min, 0.7)
    if nor:
        tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = bpy.data.images.load(nor, check_existing=True); tn.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(mp.outputs["Vector"], tn.inputs["Vector"])
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = bump
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], p.inputs["Normal"])
    return m

def plane(name, x0, x1, y0, y1, z, material, uv_scale=1.0):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, (x, y) in enumerate([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]): uv.data[i].uv = (x * uv_scale, y * uv_scale)
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); me.materials.append(material)
    return o

def slab(name, x0, x1, y0, y1, z0, z1, material, uv_scale=1.0, bevel=0.0):
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]]
    for f in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]: bm.faces.new([v[i] for i in f])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); me.materials.append(material)
    # box-ish UVs from world xy (top) / xz,yz (sides)
    uv = me.uv_layers.new()
    for poly in me.polygons:
        n = poly.normal
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            if abs(n.z) > 0.5: uv.data[li].uv = (co.x * uv_scale, co.y * uv_scale)
            elif abs(n.x) > 0.5: uv.data[li].uv = (co.y * uv_scale, co.z * uv_scale)
            else: uv.data[li].uv = (co.x * uv_scale, co.z * uv_scale)
    if bevel:
        b = o.modifiers.new("bev", 'BEVEL'); b.width = bevel; b.segments = 2; b.limit_method = 'ANGLE'
    return o

def import_glb(path, name, coll_=None):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    return new

def bbox_world(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs if o.type == 'MESH' for c in o.bound_box]
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    return mn, mx

def asset(path, name, length=None, height=None, front="-x", up="z", keep=None, drop=None, join=True):
    """import a glb as one (or several) meshes under an empty `name`; asset-local frame: front +Y, ground z=0, centred.
    Returns (root_empty, [meshes])."""
    new = import_glb(path, name)
    meshes = [o for o in new if o.type == 'MESH' and (keep is None or keep(o)) and not (drop and drop(o))]
    for o in meshes:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    for o in new:
        if o not in meshes: bpy.data.objects.remove(o, do_unlink=True)
    # rotate so front -> +Y
    rot = {"-x": -90, "+x": 90, "-y": 180, "+y": 0}[front]
    R = Matrix.Rotation(math.radians(rot), 4, 'Z')
    if up == "y": R = R @ Matrix.Rotation(math.radians(90), 4, 'X')
    for o in meshes: o.matrix_world = R @ o.matrix_world
    mn, mx = bbox_world(meshes)
    s = 1.0
    if length: s = length / (mx.y - mn.y)
    elif height: s = height / (mx.z - mn.z)
    T = Matrix.Scale(s, 4) @ Matrix.Translation(-Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z)))
    for o in meshes: o.matrix_world = T @ o.matrix_world
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    root = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(root); root.empty_display_size = 0.5
    for o in meshes:
        o.parent = root; o.name = name + "_" + o.name[:40]
        for p in o.data.polygons: p.use_smooth = p.use_smooth
    return root, meshes

def logo_decal(name, parent, center_local, normal_local, up_local, width, white=False):
    """flat logo plane on a surface (asset-local coords), alpha texture, 2 mm off the surface"""
    path = os.path.join(BRAND, "DaKrasFilms_logo_white.png" if white else "DaKrasFilms_logo_dark.png")
    im = bpy.data.images.load(path, check_existing=True)
    asp = im.size[1] / im.size[0]
    w, h = width / 2, width * asp / 2
    me = bpy.data.meshes.new(name); me.from_pydata([(-w, -h, 0), (w, -h, 0), (w, h, 0), (-w, h, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[i].uv = c
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    m = bpy.data.materials.new(name + "_mat"); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = im; ti.extension = 'CLIP'
    nt.links.new(ti.outputs["Color"], p.inputs["Base Color"]); nt.links.new(ti.outputs["Alpha"], p.inputs["Alpha"])
    p.inputs["Roughness"].default_value = 0.5
    try: m.surface_render_method = 'DITHERED'
    except Exception: pass
    me.materials.append(m)
    n = Vector(normal_local).normalized(); u = Vector(up_local); u = (u - n * u.dot(n)).normalized(); x = u.cross(n)
    M = Matrix((x, u, n)).transposed().to_4x4(); M.translation = Vector(center_local) + n * 0.003
    o.parent = parent; o.matrix_parent_inverse = Matrix.Identity(4); o.matrix_basis = M
    return o
