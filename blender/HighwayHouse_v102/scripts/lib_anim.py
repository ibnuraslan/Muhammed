"""Animation helpers for HighwayHouse v102: asset copies, path vehicles with distance-driven wheels,
traffic, monotone camera, road progress."""
import bpy, math
from mathutils import Vector, Matrix
from lib import *

DECK_Z = 2.9 + 0.14

def curve_length(cobj):
    sp = cobj.data.splines[0]
    pts = [cobj.matrix_world @ Vector(p.co[:3]) for p in sp.points]
    return sum((pts[i + 1] - pts[i]).length for i in range(len(pts) - 1))

def copy_asset(coll_name, new_name, target_coll, src_lib=None):
    """Duplicate every object of an asset collection under one new root empty. Returns (root, objs)."""
    src = bpy.data.collections.get(coll_name)
    if src is None:
        print('MISSING ASSET', coll_name); return None, {}
    root = bpy.data.objects.new(new_name, None); target_coll.objects.link(root); root.empty_display_size = 1.0
    mp = {}
    for o in src.all_objects:
        c = o.copy()
        if c.animation_data and c.animation_data.action:
            c.animation_data.action = c.animation_data.action  # shared action is fine
        target_coll.objects.link(c); mp[o] = c
        c.name = new_name + '__' + o.name
    for o, c in mp.items():
        if o.parent in mp:
            c.parent = mp[o.parent]; c.matrix_parent_inverse = o.matrix_parent_inverse.copy()
        else:
            c.parent = root; c.matrix_parent_inverse = Matrix.Identity(4)
            c.matrix_basis = o.matrix_world.copy()
    # remap object references (armature modifiers, constraints) from the source objects to their copies
    for o, c in mp.items():
        for md in c.modifiers:
            if hasattr(md, 'object') and md.object in mp: md.object = mp[md.object]
        for cn in c.constraints:
            if hasattr(cn, 'target') and cn.target in mp: cn.target = mp[cn.target]
    return root, {c.name.split('__', 1)[1]: c for c in mp.values()}

def wheel_objects(objs, coll_name):
    return [o for n, o in objs.items() if '_wheel_' in n.lower() or 'wheel' in n.lower() and n.lower().startswith(coll_name.lower())]

def add_wheel_driver(wheel, root, path_len, radius, axis=0, sign=1.0):
    """wheel rotation = sign * distance / radius, distance = offset_factor * path_len (simple expression, no autorun)."""
    if radius <= 0: return
    fc = wheel.driver_add('rotation_euler', axis); d = fc.driver; d.type = 'SCRIPTED'
    v = d.variables.new(); v.name = 'p'; v.type = 'SINGLE_PROP'
    v.targets[0].id_type = 'OBJECT'; v.targets[0].id = root
    v.targets[0].data_path = 'constraints["Path"].offset_factor'
    d.expression = ('' if sign > 0 else '-') + 'p*%.4f' % (path_len / radius)

def add_wheel_driver_loc(wheel, root, radius, axis=0, sign=1.0, along='y'):
    """for roots moved by plain location keys (no path): rotation = sign*loc/radius"""
    fc = wheel.driver_add('rotation_euler', axis); d = fc.driver; d.type = 'SCRIPTED'
    v = d.variables.new(); v.name = 'q'; v.type = 'TRANSFORMS'
    v.targets[0].id = root; v.targets[0].transform_type = 'LOC_' + along.upper(); v.targets[0].transform_space = 'WORLD_SPACE'
    d.expression = ('-' if sign < 0 else '') + 'q/%.4f' % radius

def follow_path(root, curve, lateral=0.0, z=DECK_Z, forward='FORWARD_Y'):
    c = root.constraints.new('FOLLOW_PATH'); c.name = 'Path'; c.target = curve
    c.use_curve_follow = True; c.use_fixed_location = True; c.forward_axis = forward; c.up_axis = 'UP_Z'
    root.location = (lateral, 0, z)
    curve.data.use_path = True; curve.data.path_duration = 1
    return c

def key_offset(root, frame, fac, interp='BEZIER'):
    c = root.constraints['Path']; c.offset_factor = max(0.0, min(1.0, fac))
    root.keyframe_insert('constraints["Path"].offset_factor', frame=frame)
    for fc in iter_fcurves(root.animation_data.action):
        if 'offset_factor' in fc.data_path:
            for k in fc.keyframe_points:
                if int(round(k.co.x)) == frame: k.interpolation = interp

def lane_path(name, pts, offset, z, coll_):
    """polyline offset to the right of travel direction by `offset` m"""
    out = []
    for i, p in enumerate(pts):
        a = pts[max(i - 1, 0)]; b = pts[min(i + 1, len(pts) - 1)]
        t = (b - a); t.z = 0; t.normalize()
        right = Vector((t.y, -t.x, 0.0))
        out.append(Vector((p.x, p.y, p.z)) + right * offset)
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    sp = cu.splines.new('POLY'); sp.points.add(len(out) - 1)
    for i, p in enumerate(out): sp.points[i].co = (p.x, p.y, z + p.z, 1)
    o = bpy.data.objects.new(name, cu); coll_.objects.link(o); o.hide_render = True
    cu.use_path = True; cu.path_duration = 1
    return o

def look_euler(loc, tgt, roll=0.0):
    d = (Vector(tgt) - Vector(loc))
    q = d.to_track_quat('-Z', 'Y')
    e = q.to_euler('XYZ')
    if roll:
        e.y += 0  # roll is applied around view axis below
    return e

def camera_from_keys(cam, keys, f0=1, f1=2574):
    """keys: list of (frame, (x,y,z), (tx,ty,tz), lens). Monotone cubic per channel, keyed every frame (level horizon)."""
    keys = sorted(keys, key=lambda k: k[0])
    kl = [k for k in keys if k[1] is not None]          # target-only keys (loc None) steer the aim, e.g. a level pan
    fr = [k[0] for k in kl]; frt = [k[0] for k in keys]
    ch = [pchip(fr, [k[1][i] for k in kl]) for i in range(3)]
    ct = [pchip(frt, [k[2][i] for k in keys]) for i in range(3)]
    cl = pchip(fr, [k[3] for k in kl])
    prev = None
    for f in range(f0, f1 + 1):
        loc = Vector([c(f) for c in ch]); tgt = Vector([c(f) for c in ct])
        e = look_euler(loc, tgt)
        if prev is not None:
            e.make_compatible(prev)
        prev = e
        cam.location = loc; cam.rotation_euler = e; cam.data.lens = cl(f)
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
        cam.data.keyframe_insert('lens', frame=f)
    for idb in (cam, cam.data):
        for fc in iter_fcurves(idb.animation_data.action):
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'

def road_key(o, frame, prog, interp='BEZIER'):
    gn_key(o, 'Progress', frame, prog)
    for fc in iter_fcurves(o.animation_data.action):
        if fc.data_path.endswith('.value'):
            for k in fc.keyframe_points:
                if int(round(k.co.x)) == frame: k.interpolation = interp
