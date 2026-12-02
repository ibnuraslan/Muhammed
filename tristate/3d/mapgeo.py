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
    mat_lo = T.mat("map_state", (0.16, 0.17, 0.19), 0.6)
    mat_hi = T.mat("map_hi", (0.55, 0.42, 0.22), 0.5)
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
    T.cyl("pin_stem_" + name, (x, y, z0 + h / 2), 0.03, h, hot, verts=12)
    T.sphere("pin_head_" + name, (x, y, z0 + h), 0.16, hot)
    T.point("pin_glow_" + name, (x, y, z0 + h + 0.3), 30, (0.9, 1.0, 0.3), soft=0.2)
    return V((x, y, z0))
