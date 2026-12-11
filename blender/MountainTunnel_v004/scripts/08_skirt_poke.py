"""Hide the wife's hip/thigh skin where it pokes through the long skirt (seen in the preview at 5b, f846-886).
blender -b --factory-startup in.blend --python 08_skirt_poke.py -- out.blend [f0=721] [f1=1501] [step=2]

The skirt (Wife.long_skirt) is drawn over the legs with shrinkwrap, then subdivided twice at render, which pulls it
inward, so in long strides the upper-thigh skin comes out through the cloth. Per frame (skirt at render subdivision,
body unmasked so vertex indices are the base mesh), a body vertex above the knee is POKING when it lies outside the
skirt tube (horizontal-ray parity, 2 of 3 rays) and within 4 cm of the cloth. The union over all skirt frames,
grown by one edge ring, goes into vertex group v004_skirt_poke, hidden by an inverted Mask at the end of the stack.
Those vertices are always under the skirt, so hiding them only lets the skirt show where the skin broke through.
"""
import bpy, sys, math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index("--") + 1:]
OUT = a[0]; F0 = int(a[1]) if len(a) > 1 else 721; F1 = int(a[2]) if len(a) > 2 else 1501; ST = int(a[3]) if len(a) > 3 else 2
sc = bpy.context.scene
body = bpy.data.objects["Wife.body"]; skirt = bpy.data.objects["Wife.long_skirt"]
masks = [m for m in body.modifiers if m.type in ("MASK", "SUBSURF")]
saved = [(m, m.show_viewport) for m in masks]
for m in masks: m.show_viewport = False
sub = skirt.modifiers["Sub"]; sol = skirt.modifiers["Solid"]
sv = (sub.levels, sol.show_viewport); sub.levels = sub.render_levels; sol.show_viewport = False
nb = len(body.data.vertices)
poke = set(); dirs = [V((math.cos(t), math.sin(t), 0.0)) for t in (0.3, 2.4, 4.5)]
for f in range(F0, F1 + 1, ST):
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    se = skirt.evaluated_get(dg); sm = se.to_mesh()
    Ms = se.matrix_world
    verts = [Ms @ v.co for v in sm.vertices]; polys = [tuple(p.vertices) for p in sm.polygons]
    se.to_mesh_clear()
    tree = BVHTree.FromPolygons(verts, polys)
    zmin = min(v.z for v in verts); zmax = max(v.z for v in verts)
    be = body.evaluated_get(dg); bm = be.to_mesh(); Mb = be.matrix_world
    assert len(bm.vertices) == nb, (len(bm.vertices), nb)
    n = 0
    for i, v in enumerate(bm.vertices):
        p = Mb @ v.co
        if p.z < zmin + 0.40 or p.z > zmax - 0.02:
            continue
        loc, nor, idx, d = tree.find_nearest(p, 0.04)
        if loc is None:
            continue
        odd = 0
        for dv in dirs:
            c, o = 0, p.copy()
            for _ in range(8):
                hit = tree.ray_cast(o + dv * 1e-4, dv, 2.0)
                if hit[0] is None: break
                c += 1; o = hit[0]
            odd += c % 2
        if odd < 2:
            if i not in poke: n += 1
            poke.add(i)
    be.to_mesh_clear()
    if n: print("POKE", f, "new", n, "total", len(poke), flush=True)
for m, s in saved: m.show_viewport = s
sub.levels, sol.show_viewport = sv
# grow one ring
adj = {}
for e in body.data.edges:
    x, y = e.vertices; adj.setdefault(x, []).append(y); adj.setdefault(y, []).append(x)
grown = set(poke)
for i in poke: grown.update(adj.get(i, []))
vg = body.vertex_groups.get("v004_skirt_poke") or body.vertex_groups.new(name="v004_skirt_poke")
vg.add(sorted(grown), 1.0, "REPLACE")
m = body.modifiers.get("v004_skirt_poke") or body.modifiers.new("v004_skirt_poke", "MASK")
m.vertex_group = "v004_skirt_poke"; m.invert_vertex_group = True
print("SKIRT_POKE", len(poke), "grown", len(grown), "of", nb)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
