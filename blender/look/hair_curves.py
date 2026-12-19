"""Real 3D hair for a (static) Tripo character: Blender Hair Curves for head hair, eyebrows,
eyelashes and stubble, and the painted brows / stubble removed from the skin albedo.

  blender -b char_static.blend --python blender/look/hair_curves.py -- out.blend [--prefix Hero] [--density 1.0]
(run after tripo_static.prepare; zack_look.upgrade can run before or after)

* Head hair: roots sampled by area on the Tripo hair shell, 1 cm under the surface, combed along
  the shell away from the crown with a little gravity, 3-6 cm long; then the Essentials
  "Clump Hair Curves" and "Curl Hair Curves" node groups as modifiers (short black curls).
  The Tripo hair mesh stays as a dark matte under-layer, shrunk 1.5 % toward the skull, so no
  scalp shows between strands.
* Eyebrows: the painted brow faces are split out of the hair shell back to skin; short strands
  grow along the brow, laid flat, pointing outward (and up at the inner end).
* Lashes: an ellipse fitted to each eye opening (eye faces); upper 80 / lower 45 per eye.
* Stubble: 1.5-2.5 mm strands on the jaw, chin and upper lip (lips excluded).
* Albedo: brow texels replaced by forehead tone; stubble texels lifted to cheek tone (skin
  material only gets the cleaned copy).
Material: Principled Hair BSDF (Chiang, melanin), roughness 0.35, radial roughness 0.3.
"""
import bpy, sys, os, math, random
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zack_look as ZL

HAIR = dict(
    head_count=100000, head_len=(0.028, 0.050), head_pts=12, head_root_depth=0.007, head_lift=0.004,
    head_radius=(0.00006, 0.00003), curl_radius=0.0025, curl_freq=10.0, clump_factor=0.75, clump_guide=0.012,
    brow_count=4800, brow_len=(0.006, 0.011), brow_radius=(0.000045, 0.000018),
    lash_upper=100, lash_lower=50, lash_len=(0.0075, 0.0038), lash_radius=(0.00012, 0.00003),
    stubble_count=11000, stubble_len=(0.0007, 0.0014), stubble_radius=(0.000022, 0.000012),
    melanin=0.97, melanin_red=0.15, rough=0.35, radial=0.30,
    under_shrink=0.985,
)

def log(*a): print('[hair_curves]', *a, flush=True)

# ------------------------------------------------------------------ helpers
def mesh_arrays(o):
    me = o.data; mw = np.array(o.matrix_world)
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    co = co @ mw[:3, :3].T + mw[:3, 3]
    me.calc_loop_triangles()
    tris = np.empty(len(me.loop_triangles) * 3, np.int64); me.loop_triangles.foreach_get('vertices', tris); tris = tris.reshape(-1, 3)
    tpoly = np.empty(len(me.loop_triangles), np.int64); me.loop_triangles.foreach_get('polygon_index', tpoly)
    tloops = np.empty(len(me.loop_triangles) * 3, np.int64); me.loop_triangles.foreach_get('loops', tloops); tloops = tloops.reshape(-1, 3)
    mi = np.empty(len(me.polygons), np.int64); me.polygons.foreach_get('material_index', mi)
    return co, tris, tpoly, tloops, mi

def sample_tris(co, tris, sel, n, rnd):
    t = tris[sel]; a, b, c = co[t[:, 0]], co[t[:, 1]], co[t[:, 2]]
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2
    idx = rnd.choice(len(t), n, p=area / area.sum())
    r1 = np.sqrt(rnd.random(n)); r2 = rnd.random(n)
    p = (1 - r1)[:, None] * a[idx] + (r1 * (1 - r2))[:, None] * b[idx] + (r1 * r2)[:, None] * c[idx]
    nrm = np.cross(b[idx] - a[idx], c[idx] - a[idx]); nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
    return p, nrm, np.where(sel)[0][idx]

def face_coords(fr, p):
    rel = p - np.array(fr['E']); d = fr['d']
    return rel @ np.array(fr['S']) / d, rel @ np.array(fr['U']) / d, rel @ np.array(fr['F']) / d

def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)

def make_curves(name, strands, radii, mat, collection):
    """strands: (N, K, 3) array; radii: (K,) root->tip radius profile (or (N,K))."""
    N, K, _ = strands.shape
    cv = bpy.data.hair_curves.new(name)
    cv.add_curves([K] * N)
    cv.position_data.foreach_set('vector', strands.reshape(-1).astype(np.float32))
    rad = cv.attributes.get('radius') or cv.attributes.new('radius', 'FLOAT', 'POINT')
    r = np.broadcast_to(radii, (N, K)).reshape(-1).astype(np.float32)
    rad.data.foreach_set('value', r)
    ob = bpy.data.objects.new(name, cv); collection.objects.link(ob)
    cv.materials.append(mat)
    log(name, N, 'strands x', K, 'pts')
    return ob

def hair_material(name, melanin, red, rough, radial, random_color=0.1):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    h = nt.nodes.new('ShaderNodeBsdfHairPrincipled')
    try: h.parametrization = 'MELANIN'
    except Exception: pass
    for k, v in (('Melanin', melanin), ('Melanin Redness', red), ('Roughness', rough), ('Radial Roughness', radial),
                 ('Coat', 0.0), ('Random Color', random_color), ('Random Roughness', 0.15), ('IOR', 1.55)):
        if k in h.inputs: h.inputs[k].default_value = v
    nt.links.new(h.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    return m

def add_gn(ob, group_name, values):
    p = os.path.join(bpy.utils.resource_path('LOCAL'), 'datafiles', 'assets', 'nodes', 'procedural_hair_node_assets.blend')
    if group_name not in bpy.data.node_groups:
        with bpy.data.libraries.load(p) as (src, dst): dst.node_groups = [group_name]
    g = bpy.data.node_groups[group_name]
    md = ob.modifiers.new(group_name, 'NODES'); md.node_group = g
    for it in g.interface.items_tree:
        if getattr(it, 'in_out', '') == 'INPUT' and it.name in values:
            try: md[it.identifier] = values[it.name]                       # <= 5.1
            except TypeError: getattr(md.properties.inputs, it.identifier).value = values[it.name]   # 5.2+
    return md

# ------------------------------------------------------------------ parts
def _cap_field(co, hc, nth=72, nph=36, pct=12, inset=0.002):
    """Smooth inner radius of the hair volume as a function of direction (no sculpt relief)."""
    r = co - hc; rl = np.linalg.norm(r, axis=1); d = r / rl[:, None]
    th = np.arctan2(d[:, 1], d[:, 0]); ph = np.arcsin(np.clip(d[:, 2], -1, 1))
    it = np.clip(((th + math.pi) / (2 * math.pi) * nth).astype(int), 0, nth - 1)
    ip = np.clip(((ph + math.pi / 2) / math.pi * nph).astype(int), 0, nph - 1)
    g = np.full((nph, nth), np.nan)
    key = ip * nth + it
    order = np.argsort(key); ks = key[order]; rs = rl[order]
    bounds = np.flatnonzero(np.diff(ks)) + 1
    for grp_k, grp_r in zip(np.split(ks, bounds), np.split(rs, bounds)):
        g.flat[grp_k[0]] = np.percentile(grp_r, pct)
    fill = np.nanmedian(g)
    for _ in range(40):                                   # grow into empty bins
        m = np.isnan(g)
        if not m.any(): break
        nb = np.stack([np.roll(g, 1, 0), np.roll(g, -1, 0), np.roll(g, 1, 1), np.roll(g, -1, 1)])
        with np.errstate(all='ignore'): mv = np.nanmean(nb, 0)
        g[m] = mv[m]
    g[np.isnan(g)] = fill
    for _ in range(3):                                    # smooth (wrap in theta)
        g = (g + np.roll(g, 1, 1) + np.roll(g, -1, 1) + np.vstack([g[:1], g[:-1]]) + np.vstack([g[1:], g[-1:]])) / 5
    g = g - inset
    def rcap(dirs):
        dirs = np.atleast_2d(dirs)
        th = np.arctan2(dirs[:, 1], dirs[:, 0]); ph = np.arcsin(np.clip(dirs[:, 2], -1, 1))
        x = (th + math.pi) / (2 * math.pi) * nth - 0.5; y = (ph + math.pi / 2) / math.pi * nph - 0.5
        x0 = np.floor(x).astype(int); y0 = np.clip(np.floor(y).astype(int), 0, nph - 1); fx = x - x0; fy = np.clip(y - y0, 0, 1)
        x0 %= nth; x1 = (x0 + 1) % nth; y1 = np.clip(y0 + 1, 0, nph - 1)
        return (g[y0, x0] * (1 - fx) + g[y0, x1] * fx) * (1 - fy) + (g[y1, x0] * (1 - fx) + g[y1, x1] * fx) * fy
    return rcap

def head_hair(P, fr, rnd, col, mat, density):
    """Strands fill the whole hair volume: roots on a smooth scalp cap (the Tripo shell's inner
    radius field, no sculpt relief), each strand rises to its own layer between cap and shell
    surface and then follows the shell shape away from the crown."""
    hair = bpy.data.objects[f'{P}_Hair']
    co, tris, tpoly, _, _ = mesh_arrays(hair)
    hc = np.array(fr['head_center'])
    rcap = _cap_field(co, hc)
    cen = co[tris].mean(1); nrm = unit(np.cross(co[tris[:, 1]] - co[tris[:, 0]], co[tris[:, 2]] - co[tris[:, 0]]))
    outward = ((cen - hc) * nrm).sum(1) > 0
    s, u, f = face_coords(fr, cen)
    notbrow = ~((u < 1.05) & (f > -0.6))
    n = int(HAIR['head_count'] * density)
    p, nr, _ = sample_tris(co, tris, outward & notbrow, n, rnd)
    crown = hc + np.array(fr['U']) * 0.10 - np.array(fr['F']) * 0.03
    K = HAIR['head_pts']
    L = rnd.uniform(*HAIR['head_len'], n)
    layer = rnd.random(n) ** 0.6                          # 0 = scalp, 1 = outer surface (more strands outside)
    bvh = BVHTree.FromPolygons([tuple(v) for v in co], [tuple(tt) for tt in tris])
    hcv = Vector(hc); crown_v = Vector(crown)
    pts = np.zeros((n, K, 3))
    for i in range(n):
        q = Vector(p[i]); nn = Vector(nr[i])
        if nn.dot(q - hcv) < 0: nn = -nn
        dq = (q - hcv).normalized(); rin = float(rcap(np.array(dq))[0])
        pts[i, 0] = hcv + dq * rin                          # root on the cap
        step = L[i] / (K - 1)
        for j in range(1, K):
            fl = q - crown_v; fl.z -= 0.35 * fl.length
            fl = fl - nn * fl.dot(nn)
            if fl.length < 1e-6: fl = Vector((0, 0, -1))
            q2 = q + fl.normalized() * step
            hit = bvh.find_nearest(q2)
            if hit[0] is not None:
                n2 = hit[1] if hit[1].dot(q2 - hcv) > 0 else -hit[1]
                q, nn = hit[0], n2
            else:
                q = q2
            dq = (q - hcv); rout = dq.length; dq = dq / rout
            rin = float(rcap(np.array(dq))[0])
            rise = min(1.0, j / (0.3 * (K - 1)))            # first 30 % climbs from the cap to the layer
            r = rin + (max(rout, rin + 0.001) - rin) * layer[i] * rise + 0.0006
            pts[i, j] = hcv + dq * r
    rad = np.linspace(*HAIR['head_radius'], K)
    ob = make_curves(f'{P}_HairCurves', pts, rad, mat, col)
    add_gn(ob, 'Clump Hair Curves', {'Factor': HAIR['clump_factor'], 'Shape': 0.4, 'Tip Spread': 0.002,
                                     'Guide Distance': HAIR['clump_guide'], 'Preserve Length': True, 'Seed': 3})
    add_gn(ob, 'Curl Hair Curves', {'Factor': 1.0, 'Radius': HAIR['curl_radius'], 'Frequency': HAIR['curl_freq'],
                                    'Curl Start': 0.15, 'Factor Start': 0.3, 'Factor End': 1.0, 'Random Offset': 1.0,
                                    'Guide Distance': HAIR['clump_guide'], 'Subdivision': 2, 'Seed': 5})
    # scalp cap: the Tripo shell vertices moved onto the smooth inner field (no visible relief)
    me = hair.data
    v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
    dv = unit(v - hc); v = hc + dv * (rcap(dv) - 0.0005)[:, None]
    me.vertices.foreach_set('co', v.ravel()); me.update()
    hair.name = f'{P}_ScalpCap'
    um = bpy.data.materials.new(f'{P}_ScalpCap'); um.use_nodes = True
    b = um.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0.02, 0.014, 0.011, 1)
    b.inputs['Roughness'].default_value = 0.9; b.inputs['Specular IOR Level'].default_value = 0.05
    me.materials.clear(); me.materials.append(um)
    return ob

def split_brows(P, fr):
    """Move the painted-brow faces out of the hair shell into their own skin object."""
    hair = bpy.data.objects[f'{P}_Hair']; me = hair.data
    c = np.empty(len(me.polygons) * 3); me.polygons.foreach_get('center', c); c = c.reshape(-1, 3)
    s, u, f = face_coords(fr, c)
    body = bpy.data.objects[f'{P}_Body']; bco, btris, _, _, _ = mesh_arrays(body)
    bbvh = BVHTree.FromPolygons([tuple(v) for v in bco], [tuple(t) for t in btris])
    cand = (u < 1.0) & (u > 0.15) & (np.abs(s) < 1.35) & (f > -0.6)
    near = np.zeros(len(c), bool)
    for i in np.where(cand)[0]:
        h = bbvh.find_nearest(Vector(c[i]), 0.006)
        near[i] = h[0] is not None
    brow = cand & near                                   # the painted brow strip, not the temple curls
    if brow.sum() == 0: return None
    skin = bpy.data.materials[f'{P}_Skin']
    if skin.name not in me.materials: me.materials.append(skin)
    si = list(me.materials).index(skin)
    mi = np.empty(len(me.polygons), np.int64); me.polygons.foreach_get('material_index', mi)
    mi[brow] = si; me.polygons.foreach_set('material_index', mi.astype(np.int32)); me.update()
    bpy.ops.object.select_all(action='DESELECT'); hair.select_set(True); bpy.context.view_layer.objects.active = hair
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT')
    hair.active_material_index = si; bpy.ops.object.material_slot_select()
    bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
    new = [o for o in bpy.context.selected_objects if o != hair][0]
    new.name = f'{P}_BrowBase'; new.data.name = new.name
    for o in (hair, new):
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.material_slot_remove_unused()
    try: new.add_rest_position_attribute = True
    except AttributeError: pass
    # flatten the sculpted brow ridge onto the skin (+0.3 mm) so only strands make the brow
    v = np.empty(len(new.data.vertices) * 3); new.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
    for i in range(len(v)):
        h = bbvh.find_nearest(Vector(v[i]), 0.015)
        if h[0] is not None:
            nn = h[1] if h[1].dot(Vector(fr['F'])) > 0 else -h[1]
            v[i] = np.array(h[0] + nn * 0.0003)
    new.data.vertices.foreach_set('co', v.ravel()); new.data.update()
    log('brow faces split out of the hair shell:', int(brow.sum()))
    return new

def brows(P, fr, rnd, col, mat, base):
    co, tris, _, _, _ = mesh_arrays(base)
    n = HAIR['brow_count']
    p, nr, _ = sample_tris(co, tris, np.ones(len(tris), bool), n, rnd)
    nr = np.where((nr @ np.array(fr['F']))[:, None] < 0, -nr, nr)
    s, u, f = face_coords(fr, p)
    S = np.array(fr['S']); U = np.array(fr['U'])
    side = np.sign(s)[:, None]
    inner = np.clip(1 - np.abs(s) / 0.55, 0, 1)[:, None]              # inner end grows upward
    d = side * S * (1 - inner) + U * (0.35 + 0.8 * inner)
    d = d + rnd.normal(0, 0.12, d.shape); d -= (d * nr).sum(1, keepdims=True) * nr; d = unit(d)
    K = 5; t = np.linspace(0, 1, K); L = rnd.uniform(*HAIR['brow_len'], n)
    pts = p[:, None, :] - nr[:, None, :] * 0.0004 + d[:, None, :] * (L[:, None] * t)[..., None] \
        + nr[:, None, :] * (0.0012 * np.sin(t * math.pi * 0.8) * L[:, None] / 0.008)[..., None]
    return make_curves(f'{P}_BrowCurves', pts, np.linspace(*HAIR['brow_radius'], K), mat, col)

def lashes(P, fr, rnd, col, mat):
    body = bpy.data.objects[f'{P}_Body']
    co, tris, tpoly, _, mi = mesh_arrays(body)
    em = bpy.data.materials.get(f'{P}_EyeSurface')
    names = [m.name for m in body.data.materials]
    if bpy.context.scene.get('zack_eyes'):
        s = u = f = None
    else:
        if not em or em.name not in names: log('no eye faces, lashes skipped'); return None
        ei = names.index(em.name); eyeT = mi[tpoly] == ei
        cen = co[tris[eyeT]].mean(1); s, u, f = face_coords(fr, cen)
    bvh = BVHTree.FromPolygons([tuple(v) for v in co], [tuple(t) for t in tris])
    S = np.array(fr['S']); U = np.array(fr['U']); F = np.array(fr['F']); E = np.array(fr['E']); dd = fr['d']
    allpts = []
    stored = bpy.context.scene.get('zack_eyes')
    for sg in (1, -1):
        if stored:                                       # eyes3d: symmetric measured openings
            k = stored['L' if sg > 0 else 'R']; cs, cu, a, b, cf = k['cs'], k['cu'], k.get('a_cut', k['a']), k['b'], k['cf']
            bt, bb_ = k.get('b_top', b), k.get('b_bot', b)
        else:
            m = (s * sg) > 0.05
            if m.sum() < 10: continue
            cs, cu = np.median(s[m]), np.median(u[m]); a = max(np.percentile(np.abs(s[m] - cs), 98), 0.18); b = max(np.percentile(np.abs(u[m] - cu), 98), 0.07)
            cf = np.percentile(f[m], 90)
            bt = bb_ = b
        for upper, cnt, Lm in ((True, HAIR['lash_upper'], HAIR['lash_len'][0]), (False, HAIR['lash_lower'], HAIR['lash_len'][1])):
            ang = np.linspace(0.12, math.pi - 0.12, cnt) if upper else np.linspace(math.pi + 0.25, 2 * math.pi - 0.25, cnt)
            ang = ang + rnd.normal(0, 0.01, cnt)
            for k, th in enumerate(ang):
                ss = cs + a * 1.04 * math.cos(th); uu = cu + (bt * 1.10 if upper else bb_ * 1.05) * math.sin(th)   # on the cut lid edge
                guess = E + S * ss * dd + U * uu * dd + F * (cf + 0.05) * dd
                hit = bvh.find_nearest(Vector(guess))
                if hit[0] is None: continue
                root = np.array(hit[0]); n_ = np.array(hit[1]); n_ = n_ if n_ @ F > 0 else -n_
                edge = abs(math.cos(th))                                   # shorter at the corners
                L = Lm * (1 - 0.45 * edge ** 2) * rnd.uniform(0.85, 1.1)
                up = U if upper else -U
                lat = S * sg * math.cos(th) * 0.35
                K = 6; pts = []
                for j in range(K):
                    t = j / (K - 1)
                    dirv = unit(F * (1.25 - 0.5 * t) + up * ((0.10 + 0.75 * t) if upper else (0.05 + 0.40 * t)) + lat * t)
                    pts.append(root + n_ * 0.0002 + F * 0.0004 + dirv * L * t)   # start just outside the lid, sweep forward then up
                allpts.append(pts)
    if not allpts: return None
    return make_curves(f'{P}_LashCurves', np.array(allpts), np.linspace(*HAIR['lash_radius'], 6), mat, col)

def stubble_region(fr, p):
    s, u, f = face_coords(fr, p)
    n = fr['nose'] - fr['E']; nu = n.dot(fr['U']) / fr['d']
    low = np.sqrt((s / 1.05) ** 2 + ((u - nu * 1.85) / (abs(nu) * 1.0)) ** 2) < 0.92
    lips = np.sqrt((s / 0.46) ** 2 + ((u - nu * 1.45) / 0.14) ** 2) < 1.0
    under_nose = (u < nu * 1.08)
    return low & ~lips & under_nose & (f > -1.2)

def stubble(P, fr, rnd, col, mat, density):
    body = bpy.data.objects[f'{P}_Body']
    co, tris, tpoly, _, mi = mesh_arrays(body)
    names = [m.name for m in body.data.materials]; si = names.index(f'{P}_Skin')
    cen = co[tris].mean(1)
    sel = (mi[tpoly] == si) & stubble_region(fr, cen)
    if sel.sum() == 0: return None
    n = int(HAIR['stubble_count'] * density)
    p, nr, _ = sample_tris(co, tris, sel, n, rnd)
    nr = np.where(((p - np.array(fr['head_center'])) * nr).sum(1, keepdims=True) < 0, -nr, nr)
    d = unit(nr * 0.55 - np.array(fr['U']) * 0.8 + rnd.normal(0, 0.2, nr.shape))
    K = 3; t = np.linspace(0, 1, K); L = rnd.uniform(*HAIR['stubble_len'], n)
    pts = p[:, None, :] - nr[:, None, :] * 0.0002 + d[:, None, :] * (L[:, None] * t)[..., None]
    return make_curves(f'{P}_StubbleCurves', pts, np.linspace(*HAIR['stubble_radius'], K), mat, col)

# ------------------------------------------------------------------ albedo paint-out
def _box_blur(a, r):
    for ax in (0, 1):
        c = np.cumsum(np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in range(a.ndim)], mode='edge'), axis=ax)
        a = (np.take(c, range(2 * r + 1, c.shape[ax]), axis=ax) - np.take(c, range(0, c.shape[ax] - 2 * r - 1), axis=ax)) / (2 * r + 1)
    return a

def _raster_mask(uvtris, W, H, scale=4):
    w, h = W // scale, H // scale
    m = np.zeros((h, w), np.float32)
    for tri in uvtris:
        x = tri[:, 0] * w; y = tri[:, 1] * h
        x0, x1 = int(max(np.floor(x.min()), 0)), int(min(np.ceil(x.max()), w - 1))
        y0, y1 = int(max(np.floor(y.min()), 0)), int(min(np.ceil(y.max()), h - 1))
        if x1 < x0 or y1 < y0: continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        (ax, ay), (bx, by), (cx, cy) = zip(x, y)
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-12: m[y0:y1 + 1, x0:x1 + 1] = np.maximum(m[y0:y1 + 1, x0:x1 + 1], 1); continue
        l1 = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / den
        l2 = ((cy - ay) * (gx - cx) + (ax - cx) * (gy - cy)) / den
        inside = (l1 >= -0.05) & (l2 >= -0.05) & (1 - l1 - l2 >= -0.05)
        m[y0:y1 + 1, x0:x1 + 1][inside] = 1
    m = np.repeat(np.repeat(m, scale, 0), scale, 1)[:H, :W]
    return m

def paint_out(P, fr, brow_obj):
    skin = bpy.data.materials[f'{P}_Skin']; tex = skin.node_tree.nodes['TEX_color']; img = tex.image
    W, H = img.size
    px = np.empty(W * H * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(H, W, 4)
    rgb = px[..., :3].copy()
    def uv_tris(o, sel_fn):
        co, tris, tpoly, tloops, mi = mesh_arrays(o)
        uv = np.empty(len(o.data.loops) * 2); o.data.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
        cen = co[tris].mean(1); sel = sel_fn(cen, mi[tpoly], o)
        return uv[tloops[sel]] % 1.0, cen[sel]
    body = bpy.data.objects[f'{P}_Body']; si = [m.name for m in body.data.materials].index(f'{P}_Skin')
    def tone(sel_fn):
        t, _ = uv_tris(body, sel_fn)
        c = t.mean(1); xi = np.clip((c[:, 0] * W).astype(int), 0, W - 1); yi = np.clip((c[:, 1] * H).astype(int), 0, H - 1)
        return np.median(rgb[yi, xi], axis=0)
    def fsel(lo, hi, smax):
        def fn(cen, mi, o):
            s, u, f = face_coords(fr, cen); return (mi == si) & (u > lo) & (u < hi) & (np.abs(s) < smax) & (f > -0.8)
        return fn
    forehead = tone(fsel(1.0, 1.5, 0.8))
    n = fr['nose'] - fr['E']; nu = n.dot(fr['U']) / fr['d']
    cheek = tone(lambda cen, mi, o: (mi == si) & (np.abs(face_coords(fr, cen)[0]) > 0.55) & (np.abs(face_coords(fr, cen)[0]) < 1.0)
                 & (face_coords(fr, cen)[1] < nu * 0.6) & (face_coords(fr, cen)[1] > nu * 1.1) & (face_coords(fr, cen)[2] > -0.8))
    log('tones forehead', np.round(forehead, 3).tolist(), 'cheek', np.round(cheek, 3).tolist())
    L = rgb @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    # brows -> forehead tone, keeping a little of the original fine luminance texture
    if brow_obj is not None:
        bt, _ = uv_tris(brow_obj, lambda cen, mi, o: np.ones(len(cen), bool))
        mb = (_box_blur(_raster_mask(bt, W, H), 10) > 0.02).astype(np.float32) if len(bt) else np.zeros((H, W), np.float32)
        mb = _box_blur(mb, 4)                               # dilated + feathered: clears the warm rim
        hp = L / np.maximum(_box_blur(L, 12), 1e-3)
        fill = forehead[None, None, :] * np.clip(0.94 + 0.12 * (hp[..., None] - 1), 0.85, 1.1)
        rgb = rgb * (1 - mb[..., None]) + fill * mb[..., None]
    # stubble -> lift toward cheek tone, keep shading detail
    st, _ = uv_tris(body, lambda cen, mi, o: (mi == si) & stubble_region(fr, cen))
    if len(st):
        ms = _box_blur(_raster_mask(st, W, H), 10)
        Lb = _box_blur(L, 16)
        lifted = rgb * (float(cheek @ np.array([0.2126, 0.7152, 0.0722])) / np.maximum(Lb, 1e-3))[..., None]
        fill = lifted * 0.5 + cheek[None, None, :] * 0.5
        rgb = rgb * (1 - 0.85 * ms[..., None]) + fill * 0.85 * ms[..., None]
    out = px.copy(); out[..., :3] = np.clip(rgb, 0, 1)
    new = bpy.data.images.new(img.name + '_clean', W, H, alpha=True)
    new.pixels.foreach_set(out.ravel())
    import tempfile
    tmp = os.path.join(tempfile.mkdtemp(), new.name + '.png')
    new.filepath_raw = tmp; new.file_format = 'PNG'; new.save(); bpy.data.images.remove(new)
    new = bpy.data.images.load(tmp); new.colorspace_settings.name = img.colorspace_settings.name; new.pack()
    tex.image = new
    log('albedo cleaned (brows, stubble) ->', new.name)

# ------------------------------------------------------------------ entry
def build(prefix=None, density=1.0, seed=11):
    P = prefix or ZL.detect_prefix()
    fr = ZL.face_frame(P); rnd = np.random.default_rng(seed)
    col = bpy.data.collections.get('HairCurves') or bpy.data.collections.new('HairCurves')
    if col.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(col)
    m_head = hair_material(f'{P}_HairStrands', HAIR['melanin'], HAIR['melanin_red'], HAIR['rough'], HAIR['radial'])
    m_brow = hair_material(f'{P}_BrowStrands', 0.985, 0.05, 0.45, 0.40, 0.05)
    m_lash = hair_material(f'{P}_LashStrands', 0.99, 0.05, 0.55, 0.55, 0.0)   # rough: no white glints
    m_stub = hair_material(f'{P}_StubbleStrands', 0.95, 0.15, 0.45, 0.35)
    base = split_brows(P, fr)
    head_hair(P, fr, rnd, col, m_head, density)
    if base: brows(P, fr, rnd, col, m_brow, base)
    lashes(P, fr, rnd, col, m_lash)
    stubble(P, fr, rnd, col, m_stub, density)
    paint_out(P, fr, base)
    # procedural stubble shading in the skin shader is now redundant (real strands)
    ZL.LOOK['stubble'] = 0.0; ZL.LOOK['stubble_dots'] = 0.0
    bpy.context.scene['zack_hair_curves'] = 'v1'
    return P

if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    out = argv[0] if argv and not argv[0].startswith('--') else None
    def opt(k, d): return type(d)(argv[argv.index(k) + 1]) if k in argv else d
    build(opt('--prefix', '') or None, opt('--density', 1.0))
    if out:
        bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=out, compress=True); log('saved', out)
