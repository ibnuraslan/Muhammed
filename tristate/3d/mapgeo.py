"""3D map slabs from us-atlas 3.x states-10m TopoJSON (ISC licence; derived from US Census public-domain boundaries).
Projection: equirectangular around (lon0, lat0) with cos(lat0) scaling; 1 Blender unit = SCALE km."""
import os, json, math
import bpy, bmesh
from mathutils import Vector as V
import tk as T

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "graphics", "data", "us_states_10m.topo.json")
LON0, LAT0, KM = -85.0, 34.0, 50.0       # 1 unit = 50 km
PLACES = {"NOBLE, GA": (-85.29, 34.71), "CHATTANOOGA": (-85.31, 35.05), "CLEVELAND, TN": (-84.88, 35.16),
          "ATLANTA": (-84.39, 33.75), "LAFAYETTE, GA": (-85.28, 34.70), "BIRMINGHAM": (-86.80, 33.52)}


def xy(lon, lat):
    k = 111.32 / KM
    return ((lon - LON0) * k * math.cos(math.radians(LAT0)), (lat - LAT0) * k)


def _arcs(topo):
    sx, sy = topo["transform"]["scale"]; tx, ty = topo["transform"]["translate"]
    out = []
    for arc in topo["arcs"]:
        x = y = 0; pts = []
        for dx, dy in arc:
            x += dx; y += dy; pts.append((x * sx + tx, y * sy + ty))
        out.append(pts)
    return out


def _ring(arcs, idx):
    pts = []
    for i in idx:
        a = arcs[i] if i >= 0 else arcs[~i][::-1]
        pts += a[1:] if pts else a
    return pts


def states(names, hi=(), thick=0.25, hi_lift=0.25):
    topo = json.load(open(DATA)); arcs = _arcs(topo)
    geoms = topo["objects"]["states"]["geometries"]
    mat_lo = T.mat("map_state", (0.3, 0.32, 0.36), 0.6)
    mat_hi = T.mat("map_hi", (0.6, 0.45, 0.2), 0.5)
    edge = T.mat("map_edge", (0.8, 0.78, 0.7), 0.4, emit=(1.0, 0.85, 0.6), estr=0.4)
    objs = {}
    for g in geoms:
        nm = g["properties"]["name"]
        if nm not in names:
            continue
        polys = g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]
        bm = bmesh.new()
        for poly in polys:
            ring = _ring(arcs, poly[0])
            if len(ring) < 4:
                continue
            vs = [bm.verts.new((*xy(lon, lat), 0)) for lon, lat in ring[:-1]]
            try:
                f = bm.faces.new(vs)
            except ValueError:
                continue
            r = bmesh.ops.extrude_face_region(bm, geom=[f])
            z = thick + (hi_lift if nm in hi else 0)
            for v in [e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)]:
                v.co.z = z
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new("state_" + nm, me); T.link(o)
        me.materials.append(mat_hi if nm in hi else mat_lo)
        b = o.modifiers.new("bev", "BEVEL"); b.width = 0.03; b.segments = 2; b.limit_method = 'ANGLE'
        objs[nm] = o
    T.world((0.012, 0.014, 0.018), 1.0)
    return objs


def pin(name, lonlat=None, h=1.4, z0=0.5):
    x, y = xy(*(lonlat or PLACES[name]))
    hot = T.mat("pin_yel", T.YEL, 0.4, emit=T.YEL, estr=3.0)
    T.cyl("pin_stem_" + name, (x, y, z0 + h / 2), 0.05, h, hot, verts=12)
    T.sphere("pin_head_" + name, (x, y, z0 + h), 0.3, hot)
    T.point("pin_glow_" + name, (x, y, z0 + h + 0.3), 30, (0.9, 1.0, 0.3), soft=0.2)
    return V((x, y, z0))


# ------------------------------------------------------------------------------------------------ relief map
TILES = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"   # AWS Terrain Tiles (public)


def _tile(z, x, y):
    import urllib.request
    d = os.path.join(os.environ.get("SCRATCH", "/tmp"), "tri_cache", "terrain"); os.makedirs(d, exist_ok=True)
    p = os.path.join(d, f"{z}_{x}_{y}.png")
    if not os.path.exists(p):
        urllib.request.urlretrieve(TILES.format(z=z, x=x, y=y), p)
    return p


def _elev_sampler(lon0, lon1, lat0, lat1, z=7):
    import numpy as np
    from PIL import Image
    def gx(lon):
        return (np.asarray(lon, float) + 180) / 360 * 2 ** z * 256
    def gy(lat):
        r = np.radians(np.asarray(lat, float)); return (1 - np.log(np.tan(r) + 1 / np.cos(r)) / np.pi) / 2 * 2 ** z * 256
    x0, x1 = int(gx(lon0) // 256), int(gx(lon1) // 256); y0, y1 = int(gy(lat1) // 256), int(gy(lat0) // 256)
    mos = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256), np.float32)
    for tx in range(x0, x1 + 1):
        for ty in range(y0, y1 + 1):
            a = np.asarray(Image.open(_tile(z, tx, ty)).convert("RGB"), np.float32)
            h = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
            mos[(ty - y0) * 256:(ty - y0 + 1) * 256, (tx - x0) * 256:(tx - x0 + 1) * 256] = h
    def f(lon, lat):
        px = gx(lon) - x0 * 256; py = gy(lat) - y0 * 256
        px = np.clip(px, 0, mos.shape[1] - 1).astype(int); py = np.clip(py, 0, mos.shape[0] - 1).astype(int)
        return np.maximum(mos[py, px], 0)
    return f


def relief(lon0=-88.6, lon1=-82.2, lat0=32.3, lat1=36.9, n=320, exag=0.0009, hi=("Georgia",)):
    """Terrain relief (AWS Terrain Tiles, z7) for the region, coloured per state from us-atlas boundaries: the
    highlighted state warm amber, the others blue-grey, light state borders; dark outside the states."""
    import numpy as np
    from PIL import Image, ImageDraw
    f = _elev_sampler(lon0, lon1, lat0, lat1)
    xa, ya = xy(lon0, lat0); xb, yb = xy(lon1, lat1)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=n, y_subdivisions=n, size=1)
    g = bpy.context.active_object; g.name = "relief"
    co = np.array([v.co[:] for v in g.data.vertices])
    u = co[:, 0] + 0.5; v_ = co[:, 1] + 0.5
    lon = lon0 + u * (lon1 - lon0); lat = lat0 + v_ * (lat1 - lat0)
    h = f(lon, lat)
    X = xa + u * (xb - xa); Y = ya + v_ * (yb - ya); Z = 0.25 + h * exag
    for vv, x_, y_, z_ in zip(g.data.vertices, X, Y, Z):
        vv.co = (x_, y_, z_)
    g.data.update()
    for p in g.data.polygons:
        p.use_smooth = True
    # state colour map
    W_ = 2048
    im = Image.new("RGB", (W_, W_), (14, 16, 20)); d = ImageDraw.Draw(im)
    topo = json.load(open(DATA)); arcs = _arcs(topo)
    to_px = lambda lo, la: ((lo - lon0) / (lon1 - lon0) * W_, (1 - (la - lat0) / (lat1 - lat0)) * W_)
    rings = []
    for gm in topo["objects"]["states"]["geometries"]:
        nm = gm["properties"]["name"]
        polys = gm["arcs"] if gm["type"] == "MultiPolygon" else [gm["arcs"]]
        for poly in polys:
            ring = [to_px(lo, la) for lo, la in _ring(arcs, poly[0])]
            if len(ring) > 3:
                d.polygon(ring, fill=(176, 122, 52) if nm in hi else (62, 70, 84)); rings.append(ring)
    for ring in rings:
        d.line(ring + [ring[0]], fill=(232, 226, 210), width=4)
    p = os.path.join(os.environ.get("SCRATCH", "/tmp"), "tri_cache", "map_states.png"); im.save(p)
    m = bpy.data.materials.new("relief_mat"); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; pb = N["Principled BSDF"]
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(p); t.extension = 'EXTEND'
    L.new(t.outputs['Color'], pb.inputs['Base Color']); pb.inputs['Roughness'].default_value = 0.75
    g.data.materials.append(m)
    T.world((0.02, 0.022, 0.028), 1.0)
    return g
