"""Decode TopoJSON (world-atlas / us-atlas) into simplified lon/lat rings: data/<out>.json {name: [[ring], ...]}."""
import json, sys
from shapely.geometry import Polygon
def decode(path, obj, out, tol):
    d = json.load(open(path)); sc, tr = d["transform"]["scale"], d["transform"]["translate"]
    arcs = []
    for a in d["arcs"]:
        x = y = 0; pts = []
        for dx, dy in a:
            x += dx; y += dy; pts.append((x * sc[0] + tr[0], y * sc[1] + tr[1]))
        arcs.append(pts)
    def ring(ix):
        pts = []
        for i in ix:
            seg = arcs[i] if i >= 0 else list(reversed(arcs[~i]))
            pts += seg if not pts else seg[1:]
        return pts
    res = {}
    for g in d["objects"][obj]["geometries"]:
        nm = g.get("properties", {}).get("name", g.get("id"))
        polys = g["arcs"] if g["type"] == "MultiPolygon" else ([g["arcs"]] if g["type"] == "Polygon" else [])
        rr = []
        for p in polys:
            r = ring(p[0])
            if len(r) < 4: continue
            P = Polygon(r).simplify(tol)
            if P.is_empty or P.area < tol * tol * 4: continue
            if P.geom_type == "Polygon":
                rr.append([list(c) for c in P.exterior.coords])
        res[nm] = rr
    json.dump(res, open(out, "w"))
    print(out, len(res))
decode("data/countries-50m.json", "countries", "data/world_rings.json", 0.08)
decode("data/states-10m.json", "states", "data/us_rings.json", 0.02)
