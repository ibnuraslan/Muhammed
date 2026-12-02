"""Romand storyboard v2: detailed sets from real assets (rassets) for the P1 redo.
Look: the approved style_yellow_v3 test: a lit subject filling the frame, a warm pool of light, the set falling
off into black; neutral clayified textures tinted by amber light; pale-clay mannequins with a cool key + warm rim."""
import math, random
import bpy
from mathutils import Vector
import rk, rprops as PR, rassets as RA
from rk import box, M

_TEX = {}


def tex(aid, scale=1.0, k=1.0, name=None):
    key = (aid, scale, k, name)
    if key in _TEX and _TEX[key].name in bpy.data.materials:
        return _TEX[key]
    import ph
    m = ph.texture(aid, scale=scale, res="1k", name=name or f"t_{aid}_{scale}_{k}")
    RA.clayify(m, k)
    _TEX[key] = m
    return m


def ground(name, size, m, center=(0, 0), z=0.0, fade=None):
    g = box(name, (center[0], center[1], z - 0.1), (size[0], size[1], 0.2), m)
    if fade:
        rk.fade_to_void([m], center, fade[0], fade[1])
    return g


def scatter(aid, n, region, rng, h=None, scale=(0.8, 1.2), avoid=(), name="sc", min_d=0.0):
    """Place n copies of a Poly Haven model in region (x0, x1, y0, y1), skipping `avoid` circles (x, y, r)."""
    out = []
    tries = 0
    while len(out) < n and tries < n * 30:
        tries += 1
        x = rng.uniform(region[0], region[1]); y = rng.uniform(region[2], region[3])
        if any((x - a[0]) ** 2 + (y - a[1]) ** 2 < a[2] ** 2 for a in avoid):
            continue
        s = rng.uniform(*scale)
        out.append(RA.ph(aid, (x, y, 0), rng.uniform(0, 360), scale=s, name=f"{name}{len(out)}"))
    return out


def near_meshes(pv, radius=1.2):
    """Meshes whose world bounding box comes within radius of the figure (for seat_fit)."""
    bpy.context.view_layer.update()
    c = pv.matrix_world.translation
    figs = {o.name for p in rk.STATE["figs"] for o in p.children_recursive}
    out = []
    for o in bpy.context.scene.objects:
        if o.type != 'MESH' or o.hide_render or o.name in figs or o.name.startswith("_") or not o.visible_shadow:
            continue
        if any(u.name == "_asset_src" for u in o.users_collection):
            continue
        pts = [o.matrix_world @ Vector(v) for v in o.bound_box]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts))); hi = Vector((max(p.x for p in pts), max(p.y for p in pts)))
        dx = max(lo.x - c.x, 0, c.x - hi.x); dy = max(lo.y - c.y, 0, c.y - hi.y)
        if (dx * dx + dy * dy) ** 0.5 < radius:
            out.append(o)
    return out


def seat(name, seat_xyz, heading, kind="man", pose="sit", seed=0, extra=()):
    """A seated figure: hip on seat_xyz, then resolved against everything around it until nothing intersects."""
    import ranim
    f = rk.person(name, (0, 0, 0), heading, pose, kind, extra=extra, seed=seed, hip_at=Vector(seat_xyz) + Vector((0, 0, 0.1)))
    ranim.seat_fit(f, objs=near_meshes(f["pivot"], 1.0), max_steps=160)
    return f


def chair_seat(chair_group, h=0.47, back_off=0.06):
    """World point of a PH chair's seat (centre, a little forward of the back), for seat()."""
    lo, hi = RA.box_of(chair_group)
    c = (lo + hi) / 2
    return Vector((c.x, c.y, lo.z + h))


# ----------------------------------------------------------------------------------------------------- lighting
def lights(center, extent, fill=1.0, pool=None, pool_e=1.0, fig_target=None, key=1.0, rim=1.0, key_from=(-2.5, -4, 4),
           rim_from=(1.8, 2.0, 2.4), moon=1.0):
    """Amber world fill + low moon (rk.look) + an optional warm overhead pool on the subject (the look-test lamp)."""
    rk.look(center=center, extent=extent, fill=140 * fill, moon=160 * moon, key=420 * key, rim=380 * rim,
            key_from=key_from, rim_from=rim_from, fig_target=fig_target)
    if pool is not None:
        p = Vector(pool)
        rk.spot("pool", p + Vector((0.3, -0.4, 5.5)), p, 2600 * pool_e, (1.0, 0.62, 0.2), size_deg=50, blend=0.8)


def lamp(name, loc, energy=60.0, r=0.12, bulb=True):
    """A practical warm bulb you can see (emissive sphere) that also lights the set."""
    P = M()
    if bulb:
        rk.sphere(name + "_bulb", loc, r, P["lamp"])
    rk.point(name, loc, energy, (1.0, 0.6, 0.2), soft=r)


# ----------------------------------------------------------------------------------------------------- FOREST road
def forest(seed=3, size=(30, 22), density=170, car_at=(0.0, -0.8), car_rz=0.0, car_kw=None, clear=(), under=150):
    """Gravel forest road along X at y = 0 (4 m wide), real firs + bare trees both sides, ferns/shrubs/logs under
    them, the Peugeot 405 on the road. clear: extra (x, y, r) circles kept free of trees (for actors)."""
    rng = random.Random(seed)
    ground("forest_floor", size, tex("forest_leaves_02", 0.5, 0.55), z=-0.006, fade=(7.0, 12.0))
    road = ground("road", (size[0], 4.2), tex("gravel_road", 0.45, 0.8), z=0.0, fade=None)
    rk.fade_to_void([road.data.materials[0]], (0, 0), 7.0, 12.5)
    keep = [(car_at[0], car_at[1], 3.4)] + list(clear)
    for i in range(density):
        x = rng.uniform(-size[0] / 2, size[0] / 2)
        side = 1 if rng.random() < 0.62 else -1
        y = side * (3.0 + rng.random() ** 1.6 * (size[1] / 2 - 3.0))     # denser close to the road: a wall of trunks
        if any((x - a[0]) ** 2 + (y - a[1]) ** 2 < a[2] ** 2 for a in keep):
            continue
        if rng.random() < 0.6:
            PR.pine(f"pine{i}", (x, y, 0), rng.uniform(6.0, 9.0), seed=i)
        else:
            PR.bare_tree(f"btree{i}", (x, y, 0), rng.uniform(5.5, 8.0), seed=i)
    # undergrowth: ferns and shrubs along the verges, a few logs and stumps
    av = keep + [(x, 0, 2.3) for x in range(-16, 17, 2)]
    scatter("fern_02", under, (-size[0] / 2, size[0] / 2, -size[1] / 2, size[1] / 2), rng, scale=(1.0, 1.8), avoid=av, name="fern")
    scatter("shrub_02", under // 3, (-size[0] / 2, size[0] / 2, -size[1] / 2, size[1] / 2), rng, scale=(0.7, 1.1), avoid=av, name="shrub")
    scatter("dead_tree_trunk", 4, (-size[0] / 2, size[0] / 2, 3.5, size[1] / 2), rng, scale=(0.8, 1.0), avoid=av, name="log")
    scatter("tree_stump_01", 6, (-size[0] / 2, size[0] / 2, -size[1] / 2, size[1] / 2), rng, avoid=av, name="stump")
    car = PR.car405("car", (car_at[0], car_at[1], 0), car_rz, **(car_kw or {}))
    # warm backlight from deep in the woods: trunks read as silhouettes with an amber rim
    rk.area("forest_rim", (0, size[1] * 0.7, 8.0), (0, -1.0, 2.0), 12.0, 7000.0, (1.0, 0.55, 0.12), size_y=3.0)
    rk.area("forest_rim_low", (-size[0] * 0.45, size[1] * 0.55, 3.0), (0, 0, 2.5), 8.0, 4000.0, (1.0, 0.5, 0.1), size_y=2.0)
    rk.area("forest_rim_r", (size[0] * 0.5, size[1] * 0.35, 4.0), (0, 0, 2.5), 8.0, 3000.0, (1.0, 0.55, 0.12), size_y=2.0)
    return dict(car=car)


# ----------------------------------------------------------------------------------------------------- houses
def house_ext(key, loc=(0, 0, 0), rz=0.0, size=None, height=None, ground_tex="sparse_grass", gscale=0.4, gk=0.7,
              gsize=(40, 30), fade=(9, 16), snow=False, trees=12, seed=5, drive=None, shrubs=10, keep=()):
    rng = random.Random(seed)
    g = ground(key + "_ground", gsize, tex("snow_02" if snow else ground_tex, gscale, 0.95 if snow else gk), center=loc[:2], fade=fade)
    h = RA.sf(key, loc, rz, size=size, height=height, name=key)
    for o in h.children:          # matte the window glass: no mirror reflections of the actors reading as people inside
        for m in o.data.materials:
            if m and "glass" in m.name.lower() and m.use_nodes:
                pb = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
                if pb:
                    pb.inputs['Roughness'].default_value = 0.85
                    if 'Specular IOR Level' in pb.inputs:
                        pb.inputs['Specular IOR Level'].default_value = 0.1
    lo, hi = RA.box_of(h)
    pad = [((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, max(hi.x - lo.x, hi.y - lo.y) * 0.62)] + list(keep)
    if drive:
        ground(key + "_drive", drive[1], tex("gravel_concrete", 0.5, 0.75), center=drive[0], z=0.006)
    R = (gsize[0] / 2 - 1, gsize[1] / 2 - 1)
    for i in range(trees):
        for _ in range(30):
            x = loc[0] + rng.uniform(-R[0], R[0]); y = loc[1] + rng.uniform(-R[1] * 0.2, R[1])
            if not any((x - a[0]) ** 2 + (y - a[1]) ** 2 < a[2] ** 2 for a in pad):
                break
        if snow or rng.random() < 0.5:
            PR.bare_tree(f"{key}_tree{i}", (x, y, 0), rng.uniform(7, 10), seed=200 + i)
        else:
            PR.pine(f"{key}_pine{i}", (x, y, 0), rng.uniform(7, 11), seed=300 + i)
    if shrubs:
        scatter("shrub_04" if not snow else "shrub_02", shrubs,
                (lo.x - 3, hi.x + 3, lo.y - 3, hi.y + 3), rng, scale=(0.8, 1.3),
                avoid=[((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, max(hi.x - lo.x, hi.y - lo.y) * 0.5)] + list(keep), name=key + "_shrub")
    return dict(house=h, lo=lo, hi=hi)


# ----------------------------------------------------------------------------------------------------- interiors
def room(name, w, d, h=2.7, floor="herringbone_parquet", fscale=0.6, wall="painted_plaster_wall", wscale=0.5,
         walls=("back", "left"), center=(0, 0), wk=0.85, fk=0.6, window=None):
    """Cut-away diorama room: floor + the walls named (back = +Y, left = -X, right = +X). Open toward the camera."""
    cx, cy = center
    fm = tex(floor, fscale, fk); wm = tex(wall, wscale, wk)
    ground(name + "_floor", (w + 0.3, d + 0.3), fm, center=center, z=0.0)
    t = 0.15
    if "back" in walls:
        box(name + "_wall_back", (cx, cy + d / 2 + t / 2, h / 2), (w + 2 * t, t, h), wm)
    if "left" in walls:
        box(name + "_wall_left", (cx - w / 2 - t / 2, cy, h / 2), (t, d, h), wm)
    if "right" in walls:
        box(name + "_wall_right", (cx + w / 2 + t / 2, cy, h / 2), (t, d, h), wm)
    # skirting board along the walls
    P = M()
    if "back" in walls:
        box(name + "_skirt_b", (cx, cy + d / 2 - 0.01, 0.05), (w, 0.02, 0.1), P["wood"])
    rk.fade_to_void([fm, wm], center, max(w, d) * 0.55, max(w, d) * 0.95)
    return dict(fm=fm, wm=wm)


def window_glow(name, c, w, h, normal="y", energy=8.0):
    """A warm lit window pane (emissive) with a soft area light spilling out of it."""
    P = M()
    sz = (w, 0.03, h) if normal == "y" else (0.03, w, h)
    box(name, c, sz, P["win"])


# ----------------------------------------------------------------------------------------------------- furniture helpers
_FRONT = {}


def _front_angle(aid):
    """Which way a Poly Haven seat faces in its own frame: the back (verts high up) is behind; front is opposite.
    Returns the source-frame angle (rad) of the front direction."""
    if aid in _FRONT:
        return _FRONT[aid]
    import numpy as np
    objs, lo, hi = RA.SRC["ph_" + aid]
    pts = []
    for o in objs:
        mw = o.matrix_world
        pts += [tuple(mw @ v.co) for v in o.data.vertices]
    a = np.array(pts); z0 = a[:, 2].min(); h = a[:, 2].max() - z0
    cxy = (a[:, :2].min(0) + a[:, :2].max(0)) / 2
    top = a[a[:, 2] > z0 + 0.7 * h][:, :2].mean(0) - cxy
    ang = math.atan2(-top[1], -top[0])
    _FRONT[aid] = ang
    return ang


def seat_obj(aid, at, heading, name=None, scale=1.0):
    """Place a chair/sofa/armchair so its front faces `heading` (figure convention: 0 faces -Y, 90 faces +X)."""
    import ph as PH
    RA._load("ph_" + aid, PH.fetch_model(aid, "1k"))
    fa = _front_angle(aid)
    want = math.atan2(-math.cos(math.radians(heading)), math.sin(math.radians(heading)))
    return RA.ph(aid, at, math.degrees(want - fa), scale=scale, name=name)


def seat_point(g, heading, depth=0.06, h=None):
    """Seat centre of a placed chair/sofa: mid-footprint, nudged forward; at the given seat height (or 0.46 m)."""
    lo, hi = RA.box_of(g)
    c = (lo + hi) / 2
    d = Vector((math.sin(math.radians(heading)), -math.cos(math.radians(heading)), 0))
    return Vector((c.x, c.y, lo.z + (h if h is not None else 0.46))) + d * depth


def sit_on(name, g, heading, kind="man", pose="sit", seed=0, h=None, extra=(), depth=0.06):
    return seat(name, seat_point(g, heading, depth, h), heading, kind, pose, seed, extra)


def hot_envelope(name, loc, rz=0.0):
    """The money: a thick envelope in Seldom yellow (#E3FF00, emissive) - the one hot highlight."""
    P = M()
    return box(name, loc, (0.24, 0.12, 0.05), P["hot"], rot=(0, 0, math.radians(rz)), bevel=0.01)


def bistro_table(name, loc, r=0.36, h=0.74, rect=None):
    """A plain table at a natural sitting height (0.74 m): round bistro top on a pedestal, or rect=(w, d) on 4 legs."""
    P = M(); x, y = loc[0], loc[1]
    parts = []
    if rect:
        w, d = rect
        parts.append(box(name + "_top", (x, y, h - 0.02), (w, d, 0.04), P["wood"], bevel=0.005))
        for sx in (-1, 1):
            for sy in (-1, 1):
                parts.append(box(f"{name}_leg{sx}{sy}", (x + sx * (w / 2 - 0.05), y + sy * (d / 2 - 0.05), (h - 0.04) / 2), (0.05, 0.05, h - 0.04), P["wood"]))
    else:
        parts.append(rk.cyl(name + "_top", (x, y, h - 0.03), (x, y, h), r, P["wood"], 48))
        parts.append(rk.cyl(name + "_post", (x, y, 0.02), (x, y, h - 0.03), 0.035, P["steel"], 16))
        parts.append(rk.cyl(name + "_foot", (x, y, 0.0), (x, y, 0.02), 0.24, P["steel"], 32))
    return parts


def flags(name, loc, n=6, gap=1.6, h=8.0, rz=0.0, seed=3):
    """A row of steel flagpoles with cloth flags rippling in the wind (plain, no emblems or logos)."""
    import bmesh
    P = M(); rng = random.Random(seed); parts = []
    cloth = rk.mat(name + "_cloth", (0.62, 0.6, 0.56), 0.9)
    for i in range(n):
        x = (i - (n - 1) / 2) * gap
        parts.append(rk.cyl(f"{name}_pole{i}", (x, 0, 0), (x, 0, h), 0.04, P["steel"], 16))
        parts.append(rk.sphere(f"{name}_finial{i}", (x, 0, h + 0.05), 0.06, P["steel"]))
        me = bpy.data.meshes.new(f"{name}_flag{i}"); bm = bmesh.new()
        W_, H_, nx, nz = 1.5, 1.0, 16, 6
        vs = [[bm.verts.new((x + 0.05 + W_ * u / nx, 0.18 * (u / nx) * math.sin(u / nx * 7.0 + rng.uniform(0, 6)),
                             h - 0.08 - H_ * v / nz - 0.12 * (u / nx) ** 2)) for v in range(nz + 1)] for u in range(nx + 1)]
        for u in range(nx):
            for v in range(nz):
                bm.faces.new((vs[u][v], vs[u + 1][v], vs[u + 1][v + 1], vs[u][v + 1]))
        bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(f"{name}_flag{i}", me); bpy.context.scene.collection.objects.link(o)
        me.materials.append(cloth); o.modifiers.new("sol", "SOLIDIFY").thickness = 0.01
        for p_ in me.polygons:
            p_.use_smooth = True
        parts.append(o)
    return rk.group(name, parts, loc, math.radians(rz))
