"""Asset loaders: Poly Haven .blend models and Sketchfab GLBs -> one baked library mesh per asset (hidden in LIB),
placed in sets as linked duplicates (Cycles instances share geometry)."""
import bpy, os, glob, math
from mathutils import Vector, Matrix, Euler
from hlib import coll, link_to, import_glb, bake_root, srgb

ASSETS = os.environ.get('FIC_ASSETS', '/tmp/claude-0/s/620512714115/scratchpad/assets')
PH = os.path.join(ASSETS, 'ph'); SF = os.path.join(ASSETS, 'sfm')
CREDITS = []
_cache = {}

def lib():
    c = coll('LIB')
    return c

def _norm(ob, size, axis, ground=True, center=True):
    """scale ob so its bbox along axis == size (axis 'max' = largest dim), origin at bottom centre"""
    me = ob.data
    xs = [v.co for v in me.vertices]
    mn = Vector([min(p[i] for p in xs) for i in range(3)]); mx = Vector([max(p[i] for p in xs) for i in range(3)])
    dim = mx - mn
    s = 1.0 if not size else size / (max(dim) if axis == 'max' else dim['xyz'.index(axis)])
    c = (mn + mx) / 2
    off = Vector((c.x if center else 0, c.y if center else 0, mn.z if ground else c.z))
    me.transform(Matrix.Translation(-off)); me.transform(Matrix.Scale(s, 4))
    ob.location = (0, 0, 0); ob.rotation_euler = (0, 0, 0); ob.scale = (1, 1, 1)
    return ob

def ph(aid, size=None, axis='max', join=True):
    """Poly Haven model -> joined library mesh (or list of objects if join=False)."""
    key = ('ph', aid, size, axis, join)
    if key in _cache: return _cache[key]
    d = os.path.join(PH, aid); bl = sorted(glob.glob(os.path.join(d, '*.blend')))
    if not bl: raise FileNotFoundError(aid)
    with bpy.data.libraries.load(bl[0], link=False) as (src, dst):
        dst.objects = list(src.objects)
    obs = [o for o in dst.objects if o is not None]
    L = lib()
    for o in obs: L.objects.link(o)
    meshes = [o for o in obs if o.type == 'MESH']
    for o in obs:
        if o.type != 'MESH' and o.name in bpy.data.objects: bpy.data.objects.remove(o, do_unlink=True)
    if not join:
        _cache[key] = meshes; return meshes
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw; o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if len(meshes) > 1: bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active; ob.name = 'LIB_' + aid
    _norm(ob, size, axis)
    CREDITS.append(('ph', aid))
    _cache[key] = ob; return ob

def glb(name, size=None, axis='max', decimate=None):
    key = ('sf', name, size, axis)
    if key in _cache: return _cache[key]
    L = lib()
    root, meshes = import_glb(os.path.join(SF, name + '.glb'), L, 'IMP_' + name)
    ob = bake_root(root, L, 'LIB_' + name)
    if decimate and len(ob.data.polygons) > decimate:
        m = ob.modifiers.new('Dec', 'DECIMATE'); m.ratio = decimate / len(ob.data.polygons)
        bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_apply(modifier='Dec')
    _norm(ob, size, axis)
    CREDITS.append(('sf', name))
    _cache[key] = ob; return ob

def place(src, coll_, loc, rot=(0, 0, 0), scale=1.0, name=None, deg=True):
    o = src.copy(); o.name = name or src.name.replace('LIB_', '')
    coll_.objects.link(o)
    o.location = loc
    o.rotation_euler = Euler([math.radians(a) for a in rot]) if deg else Euler(rot)
    o.scale = (scale, scale, scale) if isinstance(scale, (int, float)) else scale
    o.hide_render = False; o.hide_viewport = False
    return o

def aim(o, target, up='Z', track='-Z'):
    d = Vector(target) - o.location
    o.rotation_euler = d.to_track_quat(track, up).to_euler()
    return o

def hide_lib():
    L = lib()
    for o in L.objects: o.hide_render = True
    lc = bpy.context.view_layer.layer_collection.children.get('LIB')
    if lc: lc.exclude = True
