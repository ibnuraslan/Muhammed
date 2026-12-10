# Shared fingertip-contact measurement for finger_scan.py and 12_finger_fix.py (exec'd).
# Tips: distal-phalanx vertices (weight > 0.5 in finger<k>-3.<side>) of the evaluated body, subdivision and masks off.
# Signed distance per target:
#   garments  : inside when a ray from the wearer's nearest skin point (hands excluded), through the tip, meets the cloth
#               beyond the tip (robust at cuffs, hems and other open edges); outward = skin -> cloth
#   bodies    : MPFB skin normals (consistent outward)
#   props/sets: ray parity on three axes (robust to flipped normals)
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
CONTACT, OKMAX = 0.006, 0.003
SKIP = ("glasswater", "eye", "teeth", "tongue", "eyebrow", "eyelash", "high-poly", "short0", "long0", "bob0", "hair", "ponytail")
sc = bpy.context.scene
RIGS = {o.name: o for o in bpy.data.objects if o.type == 'ARMATURE' and any(c.name.endswith(".body") for c in o.children)}
BODY = {n: next(c for c in r.children if c.name.endswith(".body")) for n, r in RIGS.items()}
_SAVED = []
for b in BODY.values():
    for m in b.modifiers:
        if m.type in ('SUBSURF', 'MASK') and m.show_viewport: m.show_viewport = False; _SAVED.append(m)
for r in RIGS.values():
    for c in r.children:
        if c.type == 'MESH':
            for m in c.modifiers:
                if m.type == 'SUBSURF' and m.show_viewport: m.show_viewport = False; _SAVED.append(m)
def restore_modifiers():
    for m in _SAVED: m.show_viewport = True
HANDV = {}
for n, r in RIGS.items():
    b = BODY[n]; hg = {g.index for g in b.vertex_groups if g.name.startswith(("finger", "wrist", "metacarpal"))}
    HANDV[n] = {v.index for v in b.data.vertices if any(g.group in hg and g.weight > 0.2 for g in v.groups)}
TIPG = {n: {BODY[n].vertex_groups[f"finger{k}-3.{s}"].index: (s, k) for s in "LR" for k in range(1, 6)} for n in RIGS}
def _coll_hidden(o):
    """True when every collection holding the object is excluded from rendering (e.g. the LIB template collection)"""
    cs = o.users_collection
    return bool(cs) and all(c.hide_render for c in cs)
CANDS = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render and not _coll_hidden(o) and not any(k in o.name.lower() for k in SKIP)]

def parked(o):
    p = o.matrix_world.translation; return abs(p.y) > 2000 or p.z < -100 or abs(p.x) > 4000
def owner_rig(o):
    p = o
    while p.parent: p = p.parent
    return p if p.type == 'ARMATURE' else None
def wbb(o):
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return Vector([min(p[i] for p in bb) for i in range(3)]), Vector([max(p[i] for p in bb) for i in range(3)])
def parity_inside(bv, p):
    votes = 0
    for dv in (Vector((0, 0, 1)), Vector((1, 0, 0)), Vector((0, 1, 0))):
        n = 0; o = p.copy()
        for _ in range(64):
            h = bv.ray_cast(o, dv, 100.0)
            if h[0] is None: break
            n += 1; o = h[0] + dv * 1e-5
        votes += n % 2
    return votes >= 2
def bvh_of(o, dg, cache, skin_of=None):
    key = ("S:" if skin_of else "") + o.name
    if key not in cache:
        oe = o.evaluated_get(dg); m = oe.to_mesh(); hv = HANDV[skin_of] if skin_of else None
        vs = [o.matrix_world @ v.co for v in m.vertices]
        ps = [tuple(p.vertices) for p in m.polygons if not (hv and any(i in hv for i in p.vertices))]
        cache[key] = BVHTree.FromPolygons(vs, ps, all_triangles=False, epsilon=0.0) if ps else None
        oe.to_mesh_clear()
    return cache[key]
_ARMG = ("upperarm", "lowerarm", "wrist", "finger", "metacarpal", "hand", "clavicle", "shoulder")
def bvh_nosleeve(o, side, dg, cache):
    """own garment without this arm's sleeve (a hand is never 'inside' its own sleeve)"""
    key = "N" + side + ":" + o.name
    if key not in cache:
        gi = {g.index for g in o.vertex_groups if g.name.startswith(_ARMG) and g.name.endswith("." + side)}
        arm = {v.index for v in o.data.vertices if any(g.group in gi and g.weight > 0.3 for g in v.groups)}
        oe = o.evaluated_get(dg); m = oe.to_mesh()
        vs = [o.matrix_world @ v.co for v in m.vertices]
        ps = [tuple(p.vertices) for p in m.polygons if not any(i in arm for i in p.vertices)] if len(m.vertices) == len(o.data.vertices) else [tuple(p.vertices) for p in m.polygons]
        cache[key] = BVHTree.FromPolygons(vs, ps, all_triangles=False, epsilon=0.0) if ps else None
        oe.to_mesh_clear()
    return cache[key]
def tips_of(rn, dg):
    b = BODY[rn]; be = b.evaluated_get(dg); me = be.to_mesh(); mw = b.matrix_world; gi = TIPG[rn]; tips = {}
    for v in me.vertices:
        for g in v.groups:
            if g.weight > 0.5 and g.group in gi: tips.setdefault(gi[g.group], []).append(mw @ v.co)
    be.to_mesh_clear(); return tips

def measure(rn, side, dg, cache, tips=None):
    """{finger: (sd, outward normal, target name)} for fingers within CONTACT of a surface or inside one"""
    tips = tips or tips_of(rn, dg)
    T = {k: l for (s, k), l in tips.items() if s == side}
    pts = [p for l in T.values() for p in l]
    if not pts: return {}
    mn = Vector([min(p[i] for p in pts) - 0.03 for i in range(3)]); mx = Vector([max(p[i] for p in pts) + 0.03 for i in range(3)])
    res = {}
    for o in CANDS:
        if o == BODY[rn]: continue
        orr = owner_rig(o)
        if (orr is not None and parked(orr)) or (orr is None and parked(o)): continue
        omn, omx = wbb(o)
        if any(omx[i] < mn[i] or omn[i] > mx[i] for i in range(3)): continue
        bv = bvh_nosleeve(o, side, dg, cache) if (orr is not None and orr.name == rn) else bvh_of(o, dg, cache)
        if bv is None: continue
        is_body = orr is not None and o == BODY.get(orr.name)
        skin = bvh_of(BODY[orr.name], dg, cache, skin_of=orr.name) if (orr is not None and not is_body and orr.name in BODY) else None
        for k, l in T.items():
            for p in l:
                h = bv.find_nearest(p, 0.08)
                if h[0] is None: continue
                loc, nrm, _, d = h
                if skin is not None:
                    q = skin.find_nearest(p, 0.4)
                    if q[0] is None: continue
                    dv = p - q[0]; L = dv.length
                    dn = dv.normalized() if L > 1e-5 else q[1]
                    rh = bv.ray_cast(q[0] + dn * 1e-5, dn, 0.4)
                    ins = rh[0] is not None and rh[3] > L
                    out = (loc - q[0]); out = out.normalized() if out.length > 1e-5 else dn
                    sd = -d if ins else d; nrm = out
                elif is_body:
                    sd = d if (p - loc).dot(nrm) >= 0 else -d
                else:
                    ins = parity_inside(bv, p); sd = -d if ins else d
                    if (p - loc).length > 1e-6: nrm = (p - loc).normalized() * (-1 if ins else 1)
                if sd > CONTACT: continue
                if k not in res or sd < res[k][0]: res[k] = (sd, nrm.copy(), o.name)
    return res
def status(sd): return "INSIDE" if sd < 0 else ("OK" if sd <= OKMAX else "GAP")
