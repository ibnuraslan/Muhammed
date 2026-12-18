"""Dense traffic for the "cars passed beside him all day and night" beat (director, Dec 18): f1400-1646 the east road
behind the yard carries a vehicle every ~0.37 s per lane on all four lanes; the sparse base traffic is hidden for the beat.
blender -b film.blend --python 07c_traffic.py -- OUT.blend"""
import bpy, sys, os, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from lib_anim import copy_asset, add_wheel_driver, curve_length
def wheels_of(objs):
    out = []
    for n, o in objs.items():
        if '_wheel_' in n.lower():
            out.append((o, max(o.dimensions.y, o.dimensions.z) / 2.0))
    return out
OUT = sys.argv[sys.argv.index('--') + 1]
rnd = random.Random(1418)
F0, F1 = 1404, 1646
C_TRAF = bpy.data.collections['TRAFFIC']

def hide_keys(o, spans):
    """spans: list of (frame, hidden)"""
    for f, h in spans:
        o.hide_render = h; o.hide_viewport = h
        o.keyframe_insert('hide_render', frame=f); o.keyframe_insert('hide_viewport', frame=f)
    for fc in iter_fcurves(o.animation_data.action):
        if 'hide' in fc.data_path:
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

# base traffic off during the beat (camera is mid-whip at F0 and inside the house at F1)
for o in [x for x in bpy.data.objects if x.name.startswith('TR') and x.name[2:4].isdigit()]:
    hide_keys(o, [(F0, True)])
    # restore whatever the base keys said after the beat: re-key the value it had at F1+1
    fc = next((c for c in iter_fcurves(o.animation_data.action) if c.data_path == 'hide_render'), None)
    if fc is not None:
        keys = sorted((k.co.x, k.co.y) for k in fc.keyframe_points if k.co.x != F0)
        v = True
        for x, y in keys:
            if x <= F1 + 1: v = bool(y)
        hide_keys(o, [(F1 + 1, v)])

def s_near(lane, p):
    pts = [lane.matrix_world @ Vector(q.co[:3]) for q in lane.data.splines[0].points]
    best, bd, acc = 0.0, 1e9, 0.0
    for i in range(len(pts) - 1):
        seg = pts[i + 1] - pts[i]; t = max(0, min(1, (p - pts[i]).dot(seg) / max(seg.length_squared, 1e-9)))
        d = (pts[i] + seg * t - p).length
        if d < bd: bd, best = d, acc + seg.length * t
        acc += seg.length
    return best

ASSETS = ['CAR_SEDAN_A', 'CAR_HATCH', 'CAR_SUV', 'TRUCK', 'CAR_SEDAN_B', 'CAR_HATCH', 'CAR_SEDAN_A', 'CAR_SUV']
n = 0
for li, lname in enumerate(('LANE_SA0', 'LANE_SA1', 'LANE_NA0', 'LANE_NA1')):
    lane = bpy.data.objects[lname]; L = curve_length(lane)
    s0 = s_near(lane, Vector((27.0, 15.0, 3.1)))          # stretch seen behind the yard
    fp = F0 - 30 + li * 7
    while fp < F1 + 40:
        asset = ASSETS[(n + li) % len(ASSETS)]
        if bpy.data.collections.get(asset) is None: asset = 'CAR_SEDAN_A'
        v = rnd.uniform(15.0, 21.0) * (0.8 if asset == 'TRUCK' else 1.0)
        span = 90.0                                          # metres either side of the visible stretch
        fa = fp - span / v * 60.0; fb = fp + span / v * 60.0
        root, objs = copy_asset(asset, f'TX{n:02d}_{asset}', C_TRAF)
        if root is None: fp += 22; continue
        con = root.constraints.new('FOLLOW_PATH'); con.name = 'Path'; con.target = lane
        con.use_curve_follow = True; con.use_fixed_location = True; con.forward_axis = 'FORWARD_Y'; con.up_axis = 'UP_Z'
        root.location = (0, 0, 0)
        for f, s_ in ((fa, s0 - span), (fb, s0 + span)):
            con.offset_factor = max(0.0, min(1.0, s_ / L)); root.keyframe_insert('constraints["Path"].offset_factor', frame=f)
        for fc in iter_fcurves(root.animation_data.action):
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'
            fc.extrapolation = 'CONSTANT'
        on, off = max(F0, int(fa)), min(F1 + 1, int(fb) + 1)
        for o in [root] + list(objs.values()):
            hide_keys(o, [(1, True), (on, False), (off, True)])
        for w, r in wheels_of(objs):
            add_wheel_driver(w, root, L, r, axis=0, sign=-1.0)
        n += 1
        blen = 19.0 if asset == 'TRUCK' else 5.2              # vehicle length + safe gap -> no overlap in lane
        fp += int((blen + rnd.uniform(5.0, 9.0)) / v * 60.0) + 1
print('TRAFFIC_DENSE', n)

# night falls while he watches the traffic: move the dusk ramp (world NIGHT, sun, fill, lamps) ~55 frames earlier
SHIFT = -55
def shift_keys(idb):
    ad = getattr(idb, 'animation_data', None)
    if not ad or not ad.action: return 0
    n_ = 0
    for fc in iter_fcurves(ad.action):
        for k in fc.keyframe_points:
            if 1570 <= k.co.x <= 1640:
                k.co.x += SHIFT; k.handle_left.x += SHIFT; k.handle_right.x += SHIFT; n_ += 1
    return n_
ns = shift_keys(bpy.context.scene.world) + shift_keys(bpy.context.scene.world.node_tree)
for o in bpy.data.objects:
    if o.type == 'LIGHT': ns += shift_keys(o) + shift_keys(o.data)
for m in bpy.data.materials:
    if m.node_tree: ns += shift_keys(m.node_tree)
print('NIGHT_SHIFTED keys', ns)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('TRAFFIC_OK')
