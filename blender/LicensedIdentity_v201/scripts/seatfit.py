"""SEATING RULE (client, Dec 23 2026): pelvis on the seat, back never inside the backrest, seat front = sitter's facing.
measure(obj) -> seat top z, seat centre (world), back direction (from the tall backrest verts); fit() turns the seat so its front
faces the sitter, slides it so the seat centre is under the pelvis, and moves the sitter's root in z so the buttocks rest on
the seat. Returns a report line per fit."""
import bpy, math
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree
P = 'mixamorig:'
def _mesh_world(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); me = e.to_mesh()
    vs = [o.matrix_world @ v.co for v in me.vertices]; fs = [tuple(p.vertices) for p in me.polygons]; e.to_mesh_clear(); return vs, fs
def measure(o, objs=None):
    objs = objs or [o]
    vs, fs = [], []
    for ob in objs:
        v_, f_ = _mesh_world(ob); off = len(vs); vs += v_; fs += [tuple(i + off for i in f) for f in f_]
    mn = Vector([min(v[i] for v in vs) for i in range(3)]); mx = Vector([max(v[i] for v in vs) for i in range(3)])
    c = (mn + mx) / 2; t = BVHTree.FromPolygons(vs, fs)
    hit = t.ray_cast(Vector((c.x, c.y, mx.z + 0.5)), Vector((0, 0, -1)))
    # seat: cast a small grid, take the most common high-but-not-top surface
    zs = []
    for dx in (-0.06, 0, 0.06):
        for dy in (-0.06, 0, 0.06):
            h = t.ray_cast(Vector((c.x + dx, c.y + dy, mx.z + 0.5)), Vector((0, 0, -1)))
            if h[0] is not None: zs.append(h[0].z)
    zs.sort(); seat = zs[len(zs) // 2] if zs else c.z
    if seat > mn.z + 0.8 * (mx.z - mn.z):     # the centre ray hit a backrest top or a canopy: take the next surface down
        seat = max([z for z in zs if z < mn.z + 0.7 * (mx.z - mn.z)] or [seat])
    back = [v for v in vs if v.z > seat + 0.22]
    bdir = Vector((0, 0, 0))
    if back:
        bc = sum(back, Vector()) / len(back); bdir = Vector((bc.x - c.x, bc.y - c.y, 0))
    if bdir.length < 0.03: bdir = Vector((0, 0, 0))
    else: bdir.normalize()
    return seat, Vector((c.x, c.y, seat)), bdir
def pelvis(rig, f):
    bpy.context.scene.frame_set(f); return rig.matrix_world @ rig.pose.bones[P + 'Hips'].head
def lowest_body(rig, f, cen, r):
    bpy.context.scene.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); low = None
    for c in rig.children_recursive:
        if c.type != 'MESH' or c.hide_render: continue
        e = c.evaluated_get(dg); me = e.to_mesh(); mw = e.matrix_world
        for v in me.vertices:
            p = mw @ v.co
            if (p.x - cen.x) ** 2 + (p.y - cen.y) ** 2 < r * r and p.z > cen.z - 0.25 and (low is None or p.z < low): low = p.z
        e.to_mesh_clear()
    return low
def fit(act, f, seat_objs, stance_frames, buttock=0.10, back_off=0.03, turn=True):
    """seat_objs[0] is the movable root (all of seat_objs move together); stance_frames: the actor's stance keys to shift in z."""
    root = seat_objs[0]
    seat, cen, bdir = measure(root, seat_objs)
    fwd = act.WD(f, (1, 0, 0)); fwd.z = 0; fwd.normalize()
    if turn and bdir.length > 0:
        want = -fwd                                    # the backrest is behind the sitter
        a = math.atan2(want.y, want.x) - math.atan2(bdir.y, bdir.x)
        piv = cen.copy()
        for o in seat_objs:
            if o.parent in seat_objs: continue
            M = Matrix.Translation(piv) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation(-piv)
            o.matrix_world = M @ o.matrix_world
        bpy.context.view_layer.update(); seat, cen, bdir = measure(root, seat_objs)
    pv = pelvis(act.rig, f)
    tgt = pv - fwd * back_off * 0                       # seat centre under the pelvis (pelvis slightly forward of centre is natural)
    d = Vector((pv.x - cen.x, pv.y - cen.y, 0)) + fwd * -back_off
    for o in seat_objs:
        if o.parent in seat_objs: continue
        o.location += d
    bpy.context.view_layer.update(); seat, cen, bdir = measure(root, seat_objs)
    # knee rule: the seat's front edge stays >= 7 cm behind the knees, so the shins hang in front of the seat, never through it
    bpy.context.scene.frame_set(f)
    kd = min(fwd.dot(act.rig.matrix_world @ act.rig.pose.bones[P + s_ + 'Leg'].head - pv) for s_ in ('Left', 'Right'))
    vs_ = []
    for ob in seat_objs: vs_ += _mesh_world(ob)[0]
    front = max([fwd.dot(v - pv) for v in vs_ if seat - 0.15 < v.z < seat + 0.04] or [0])
    knee_shift = max(0.0, front - (kd - 0.07))
    if knee_shift > 0:
        for o in seat_objs:
            if o.parent in seat_objs: continue
            o.location -= fwd * knee_shift
        bpy.context.view_layer.update(); seat, cen, bdir = measure(root, seat_objs)
    low = lowest_body(act.rig, f, Vector((pv.x, pv.y, seat)), 0.20)          # measured skin/cloth under the pelvis, not a fixed bone offset
    dz = (seat + 0.006 - low) if low is not None else (seat + buttock) - pv.z
    # shift the actor's root z at its stance keys for this seated shot
    newST = []
    for (sf, x, y, z, yaw) in act.ST:
        if sf in stance_frames: z += dz
        newST.append((sf, x, y, z, yaw))
    act.ST = newST
    return f'SEATFIT {act.name} f{f} seat {seat:.3f} pelvis {pv.z:.3f} dz {dz:+.3f} turned {turn and bdir.length > 0} moved {d.length:.3f} knee {kd:.2f} front {front:.2f} kshift {knee_shift:.3f}'
