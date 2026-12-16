"""Shared helpers for the HighwayHouse build (Blender 5.2, headless)."""
import bpy, bmesh, math, os, glob, mathutils
from bpy_extras import anim_utils

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PH = os.path.join(ROOT, "assets", "ph")
TRIPO = os.path.join(ROOT, "assets", "tripo")
FPS = 60
V = mathutils.Vector

# ---------------------------------------------------------------- timeline
def F(t):
    """VO seconds -> film frame (plan convention frame = round(t*60)+1)."""
    return int(round(t * FPS)) + 1

# ---------------------------------------------------------------- collections
def coll(name, parent=None):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(c)
    return c

def link(o, c):
    for uc in list(o.users_collection):
        uc.objects.unlink(o)
    c.objects.link(o)
    return o

# ---------------------------------------------------------------- animation
def fcurves(idblock):
    ad = idblock.animation_data
    if not ad or not ad.action:
        return []
    cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
    return cb.fcurves if cb else []

def key(obj, path, frame, value=None, index=-1, interp=None):
    if value is not None:
        if index >= 0:
            getattr(obj, path)[index] = value
        else:
            setattr(obj, path, value)
    obj.keyframe_insert(path, frame=frame, index=index)
    if interp:
        for fc in fcurves(obj):
            if fc.data_path == path:
                for kp in fc.keyframe_points:
                    if abs(kp.co.x - frame) < 0.01:
                        kp.interpolation = interp

def set_interp(idblock, interp="LINEAR", path=None):
    for fc in fcurves(idblock):
        if path is None or fc.data_path == path:
            for kp in fc.keyframe_points:
                kp.interpolation = interp

def vis(obj, frame, show):
    """Key hide_viewport AND hide_render together (LESSONS 2.14)."""
    obj.hide_viewport = not show
    obj.hide_render = not show
    obj.keyframe_insert("hide_viewport", frame=frame)
    obj.keyframe_insert("hide_render", frame=frame)
    for fc in fcurves(obj):
        if fc.data_path in ("hide_viewport", "hide_render"):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"

def vis_ranges(obj, ranges, f_end=2700):
    """Visible only inside [(f0,f1),...]."""
    vis(obj, 0, False)
    for a, b in ranges:
        vis(obj, a, True)
        vis(obj, b + 1, False)

def smooth01(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)

def bake(target, path, fn, frames, index=-1):
    """Key target.path = fn(f) on every frame in frames (LINEAR)."""
    for f in frames:
        v = fn(f)
        if index >= 0:
            getattr(target, path)[index] = v
        else:
            setattr(target, path, v)
        target.keyframe_insert(path, frame=f, index=index)
    for fc in fcurves(target):
        if fc.data_path == path:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"

# ---------------------------------------------------------------- materials
def ph_material(asset_id, scale=1.0, name=None):
    """Append the Poly Haven texture material from its .blend and set its UV scale."""
    name = name or asset_id
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    blend = glob.glob(os.path.join(PH, asset_id, "*.blend"))[0]
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.materials = list(src.materials)
    m = dst.materials[0]
    m.name = name
    for n in m.node_tree.nodes:
        if n.type == "MAPPING":
            n.inputs["Scale"].default_value = (scale, scale, scale)
        if n.type == "DISPLACEMENT":
            # bump only: cheaper and safe on big meshes
            n.inputs["Scale"].default_value = 0.0
    out = [n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL"][0]
    for l in list(out.inputs["Displacement"].links):
        m.node_tree.links.remove(l)
    m.displacement_method = "BUMP"
    return m

def ph_tint(mat, rgb, fac=1.0):
    """Multiply the base colour of a PH material by rgb."""
    nt = mat.node_tree
    bsdf = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"][0]
    inp = bsdf.inputs["Base Color"]
    if not inp.links:
        inp.default_value = (*rgb, 1)
        return mat
    src = inp.links[0].from_socket
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = fac
    nt.links.new(src, mix.inputs["A"]); mix.inputs["B"].default_value = (*rgb, 1)
    nt.links.new(mix.outputs["Result"], inp)
    return mat

def simple_mat(name, rgb, rough=0.5, metal=0.0, emit=None, estr=0.0, alpha=1.0, spec=0.5):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = estr
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    return m

def emit_mat(name, rgb, strength):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*rgb, 1); e.inputs[1].default_value = strength
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o.inputs[0])
    return m

def image_mat(name, path, rough=0.6, emit=0.0, alpha=False):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path, check_existing=True)
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    if alpha:
        nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = rough
    if emit:
        nt.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    return m

# ---------------------------------------------------------------- meshes
def mesh_obj(name, verts, faces, c=None, mat=None, uvs=None, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    if uvs is not None:
        uv = me.uv_layers.new(name="UVMap")
        for poly in me.polygons:
            for li, vi in zip(poly.loop_indices, poly.vertices):
                uv.data[li].uv = uvs[vi]
    me.validate()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    (c or bpy.context.scene.collection).objects.link(o)
    if mat:
        o.data.materials.append(mat)
    return o

def box(name, size, loc, c=None, mat=None, rot=(0, 0, 0), bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = V((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    (c or bpy.context.scene.collection).objects.link(o)
    o.location = loc; o.rotation_euler = rot
    if mat:
        o.data.materials.append(mat)
    if bevel:
        m = o.modifiers.new("bev", "BEVEL"); m.width = bevel; m.segments = 2
    # box-projected UVs in metres
    uvl = me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        n = p.normal
        for li, vi in zip(p.loop_indices, p.vertices):
            co = me.vertices[vi].co
            if abs(n.z) > 0.5:
                uvl.data[li].uv = (co.x, co.y)
            elif abs(n.x) > 0.5:
                uvl.data[li].uv = (co.y, co.z)
            else:
                uvl.data[li].uv = (co.x, co.z)
    return o

def append_ph_model(asset_id, c, name=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    """Append all objects of a Poly Haven model .blend, parent them to an empty, return the empty."""
    blend = glob.glob(os.path.join(PH, asset_id, "*.blend"))[0]
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.objects = list(src.objects)
    # repair images whose path points outside the asset folder (some PH blends do)
    tex = glob.glob(os.path.join(PH, asset_id, "textures", "*"))
    alias = {"basecolor": "diff", "normal": "nor_gl", "roughness": "rough", "metallic": "metal", "ao": "ao"}
    for o in dst.objects:
        if o is None or o.type != "MESH":
            continue
        for ms in o.material_slots:
            if not ms.material or not ms.material.node_tree:
                continue
            for n in ms.material.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image and n.image.source == "FILE" and not os.path.exists(bpy.path.abspath(n.image.filepath)):
                    stem = os.path.splitext(os.path.basename(n.image.filepath))[0].split("_")[-1].lower()
                    want = alias.get(stem, stem)
                    cand = [t for t in tex if "_" + want + "_" in os.path.basename(t)]
                    if cand:
                        n.image = bpy.data.images.load(cand[0], check_existing=True)
                        if want != "diff":
                            n.image.colorspace_settings.name = "Non-Color"
                    else:
                        n.mute = True
    root = bpy.data.objects.new(name or asset_id, None)
    c.objects.link(root)
    for o in dst.objects:
        if o is None:
            continue
        c.objects.link(o)
        if o.parent is None:
            o.parent = root
    root.location = loc; root.rotation_euler = rot; root.scale = (scale,) * 3
    return root

def instance_of(root, name, c, loc, rot=(0, 0, 0), scale=1.0):
    """Linked duplicate of a model hierarchy (shares mesh data)."""
    new_root = bpy.data.objects.new(name, None); c.objects.link(new_root)
    def dup(o, parent):
        n = o.copy()  # linked mesh data
        c.objects.link(n); n.parent = parent
        for ch in o.children:
            dup(ch, n)
    for ch in root.children:
        dup(ch, new_root)
    new_root.location = loc; new_root.rotation_euler = rot; new_root.scale = (scale,) * 3
    return new_root

def import_glb(path, c, name):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        link(o, c)
    meshes = [o for o in new if o.type == "MESH"]
    if len(meshes) == 1 and not any(o.type == "ARMATURE" for o in new):
        m = meshes[0]; m.name = name
        for o in new:
            if o is not m and o.type == "EMPTY":
                # bake parent transform then drop the empty
                mw = m.matrix_world.copy(); m.parent = None; m.matrix_world = mw
                bpy.data.objects.remove(o)
        return m
    return new

def bbox_world(objs):
    mn = V((1e9,) * 3); mx = V((-1e9,) * 3)
    for o in objs:
        if o.type != "MESH":
            continue
        for cc in o.bound_box:
            w = o.matrix_world @ V(cc)
            mn = V(map(min, mn, w)); mx = V(map(max, mx, w))
    return mn, mx


def lighten_shared(root=None, cap=25000, objs=None):
    """Memory: bake modifiers (geometry nodes, weighted normals) into ONE shared mesh and decimate heavy meshes, so
    linked duplicates share a single light mesh in Cycles (the style build OOM'd at 14 GB without this).
    Pass a hierarchy root, or objs= to process every user of each mesh at once."""
    if objs is None:
        objs = [o for o in [root] + list(root.children_recursive) if o.type == 'MESH']
    by_mesh = {}
    for o in objs:
        if o.type == 'MESH' and (o.modifiers or len(o.data.polygons) > cap) and all(m.type in ('NODES', 'WEIGHTED_NORMAL', 'BEVEL', 'DECIMATE') for m in o.modifiers):
            by_mesh.setdefault(o.data.name, []).append(o)
    for name, users in by_mesh.items():
        o = users[0]
        n = len(o.data.polygons)
        if n > cap:
            d = o.modifiers.new("Lite", 'DECIMATE'); d.ratio = max(0.02, cap / n)
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=False, depsgraph=dg)
        for u in [x for x in bpy.data.objects if x.type == 'MESH' and x.data.name == name]:
            u.modifiers.clear(); u.data = me

def fix_unweighted(body):
    """Vertices with no bone weights stay at the rest pose while the character moves, which stretches faces into a
    long line across the frame (official, still 02). Copy weights from the nearest weighted vertex."""
    from mathutils.kdtree import KDTree
    vs = body.data.vertices
    weighted = [v for v in vs if any(g.weight > 1e-4 for g in v.groups)]
    bad = [v for v in vs if not any(g.weight > 1e-4 for g in v.groups)]
    if not bad:
        return 0
    kd = KDTree(len(weighted))
    for i, v in enumerate(weighted):
        kd.insert(v.co, i)
    kd.balance()
    vg = body.vertex_groups
    for v in bad:
        _, j, _ = kd.find(v.co)
        for g in weighted[j].groups:
            if g.weight > 1e-4:
                vg[g.group].add([v.index], g.weight, "REPLACE")
    print("fix_unweighted", body.name, len(bad))
    return len(bad)
