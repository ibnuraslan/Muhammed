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
    # raise/lower the HIPS at the seated leg keys of this shot (not the root: standing frames and the sit-down stay on the floor)
    for k in seated_keys(act, stance_frames):
        act.LG[k]['_d'] = act.LG[k]['_d'] - dz
    return f'SEATFIT {act.name} f{f} seat {seat:.3f} pelvis {pv.z:.3f} dz {dz:+.3f} turned {turn and bdir.length > 0} moved {d.length:.3f} knee {kd:.2f} front {front:.2f} kshift {knee_shift:.3f}'

def seated_keys(act, stance_frames):
    f_lo = min(stance_frames); nxt = [x[0] for x in act.ST if x[0] > f_lo]; f_hi = min(nxt) if nxt else 10 ** 6
    return [k for k in act.LG if f_lo <= k < f_hi and act.LG[k].get('_k') in ('sit', 'stool')]
def _floor_under(p, skip):
    sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); o = Vector((p.x, p.y, p.z + 0.6))
    for _ in range(12):
        hit, loc, nrm, idx, ob, mx = sc.ray_cast(dg, o, Vector((0, 0, -1)), distance=3.0)
        if not hit: return None
        if ob.name not in skip and nrm.z > 0.7 and loc.z < p.z + 0.25: return loc.z
        o = loc - Vector((0, 0, 0.002))
    return None
def _feet_low(rig, f):
    bpy.context.scene.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); low = {}
    fb = {s: rig.matrix_world @ rig.pose.bones[P + s + 'Foot'].head for s in ('Left', 'Right')}
    for c in rig.children_recursive:
        if c.type != 'MESH' or c.hide_render: continue
        e = c.evaluated_get(dg); me = e.to_mesh(); mw = e.matrix_world
        for v in me.vertices:
            q = mw @ v.co
            for s_, a in fb.items():
                if (q.xy - a.xy).length < 0.16 and q.z < a.z + 0.02 and (s_ not in low or q.z < low[s_].z): low[s_] = q.copy()
        e.to_mesh_clear()
    return low
def feet_fit(act, f, seat_objs, stance_frames):
    """feet on the floor: re-angle the thighs (shin kept vertical) so the lowest sole vertex meets the floor under it.
    Call after fit() + finalize(); then finalize() again."""
    skip = {c.name for c in act.rig.children_recursive} | {o.name for o in seat_objs} | {c.name for o in seat_objs for c in o.children_recursive}
    low = _feet_low(act.rig, f); out = []
    keys = seated_keys(act, stance_frames)
    if not keys or not low: return f'FEETFIT {act.name} f{f} skipped'
    for s_, side in (('Left', 0), ('Right', 1)):
        if s_ not in low: continue
        fl = _floor_under(low[s_], skip)
        if fl is None: out.append(f'{s_[0]} nofloor'); continue
        h = low[s_].z - fl                       # >0 floating, <0 into the floor
        for k in keys:
            ul = act.LG[k][s_ + 'UpLeg'][0]; lg = act.LG[k][s_ + 'Leg'][0]
            c = max(-0.35, min(0.95, math.cos(math.radians(ul)) + h / 0.45)); ul2 = math.degrees(math.acos(c))
            act.LG[k][s_ + 'UpLeg'] = (ul2, 0, 0); act.LG[k][s_ + 'Leg'] = (lg - (ul2 - ul), 0, 0)
        out.append(f'{s_[0]} floor {fl:.3f} sole {low[s_].z:.3f} h {h:+.3f}')
    return f'FEETFIT {act.name} f{f} ' + ' '.join(out)
def _cross(rig, f, seat_objs, meshes=None):
    bpy.context.scene.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); vs, fs = [], []
    for ob in seat_objs:
        for m in [ob] * (ob.type == 'MESH') + [c for c in ob.children_recursive if c.type == 'MESH']:
            e = m.evaluated_get(dg); me = e.to_mesh(); off = len(vs)
            vs += [e.matrix_world @ v.co for v in me.vertices]; fs += [tuple(i + off for i in p.vertices) for p in me.polygons]; e.to_mesh_clear()
    if not fs: return 0
    t = BVHTree.FromPolygons(vs, fs); n = 0
    lo = Vector([min(v[i] for v in vs) for i in range(3)]) - Vector((0.03,) * 3); hi = Vector([max(v[i] for v in vs) for i in range(3)]) + Vector((0.03,) * 3)
    for c in (meshes if meshes is not None else rig.children_recursive):
        if c.type != 'MESH' or c.hide_render: continue
        e = c.evaluated_get(dg); me = e.to_mesh(); pw = [e.matrix_world @ v.co for v in me.vertices]
        inb = [all(lo[k] <= q[k] <= hi[k] for k in range(3)) for q in pw]
        for a, b in (tuple(x.vertices) for x in me.edges):
            if not (inb[a] or inb[b]): continue
            d = pw[b] - pw[a]; L = d.length
            if L > 1e-6 and t.ray_cast(pw[a], d / L, L)[0] is not None: n += 1
        e.to_mesh_clear()
    return n
def clear(act, f, seat_objs, frames, step=0.02, max_shift=0.24):
    """slide the seat straight back (away from the sitter's facing) until no body edge crosses it on the sample frames."""
    fwd = act.WD(f, (1, 0, 0)); fwd.z = 0; fwd.normalize(); moved = 0.0
    n0 = n = sum(_cross(act.rig, g, seat_objs) for g in frames)
    while n > 0 and moved < max_shift:
        for o in seat_objs:
            if o.parent in seat_objs: continue
            o.location -= fwd * step
        moved += step; bpy.context.view_layer.update(); n = sum(_cross(act.rig, g, seat_objs) for g in frames)
    return f'SEATCLEAR {act.name} f{f} crossings {n0} -> {n} seat back {moved:.2f}'

def clear_static(meshes, seat, fwd, f, step=0.02, max_shift=0.24):
    """static sitter (baked extra): move the chair along the sitter's facing (back first, i.e. -fwd) until 0 crossings."""
    n0 = n = _cross(None, f, [seat], meshes); best = (n, 0.0); moved = 0.0
    for sgn in (-1, 1):
        moved = 0.0
        while n > 0 and moved < max_shift:
            seat.location += fwd * (step * sgn); moved += step; bpy.context.view_layer.update(); n = _cross(None, f, [seat], meshes)
        if n == 0: return f'SEATCLEAR static {seat.name} {n0} -> 0 shift {sgn * moved:+.2f}'
        seat.location -= fwd * (sgn * moved); bpy.context.view_layer.update(); n = n0
    return f'SEATCLEAR static {seat.name} {n0} -> FAIL'

def feet_h(act, f, seat_objs):
    """mean height of the soles above the floor under them (None if no floor found)."""
    skip = {c.name for c in act.rig.children_recursive} | {o.name for o in seat_objs} | {c.name for o in seat_objs for c in o.children_recursive}
    low = _feet_low(act.rig, f); hs = []
    for q in low.values():
        fl = _floor_under(q, skip)
        if fl is not None: hs.append(q.z - fl)
    return sum(hs) / len(hs) if hs else None
def lower_gaslift(act, f, seat_objs, stance_frames, turn):
    """gas-lift office chair: lower the seat (z-scale about the floor) by the sitter's foot float so the feet reach the floor
    with level thighs; then re-fit the contact. Returns a report line."""
    h = feet_h(act, f, seat_objs)
    if h is None or h < 0.01: return f'GASLIFT {act.name} f{f} none (h {h})'
    seat, cen, bdir = measure(seat_objs[0], seat_objs)
    fl = min(v.z for o in seat_objs for v in _mesh_world(o)[0])
    k = max(0.75, (seat - fl - h) / (seat - fl))
    for o in seat_objs:
        if o.parent in seat_objs: continue
        o.scale.z *= k; o.location.z = fl + (o.location.z - fl) * k
    bpy.context.view_layer.update()
    r = fit(act, f, seat_objs, stance_frames, turn=False)
    return f'GASLIFT {act.name} f{f} feet float {h:.3f} seat x{k:.3f} | ' + r
