"""Hide the wife's hip/thigh skin where it pokes through the long skirt (seen in the preview at 5b, f846-886).
blender -b --factory-startup in.blend --python 08_skirt_poke.py -- out.blend [f0=721] [f1=1501] [step=2]\n(or -- out.blend reuse : re-apply the hiding from an existing v004_skirt_poke group without scanning)

The skirt (Wife.long_skirt) is drawn over the legs with shrinkwrap, then subdivided twice at render, which pulls it
inward, so in long strides the upper-thigh skin comes out through the cloth. Per frame (skirt at render subdivision,
body unmasked so vertex indices are the base mesh), a hip/thigh body vertex (dominant bone pelvis/upperleg/spine05/root) above the knee is POKING when it lies outside the
skirt tube (horizontal-ray parity, 2 of 3 rays) and within 4 cm of the cloth. The union over all skirt frames,
grown by one edge ring, goes into vertex group v004_skirt_poke; its faces get a fully transparent material.
Those vertices are always under the skirt, so hiding them only lets the skirt show where the skin broke through.
"""
import bpy, sys, math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index("--") + 1:]
OUT = a[0]; REUSE = len(a) > 1 and a[1] == "reuse"
if REUSE: a = a[:1]
F0 = int(a[1]) if len(a) > 1 else 721; F1 = int(a[2]) if len(a) > 2 else 1501; ST = int(a[3]) if len(a) > 3 else 2
sc = bpy.context.scene
body = bpy.data.objects["Wife.body"]; skirt = bpy.data.objects["Wife.long_skirt"]

def hide_faces(group):
    """Faces whose vertices are all in the group get a fully transparent material. The geometry stays, because the
    skirt's shrinkwrap modifiers (DrapeOnLegs, DrapeIn, KeepOut) drape the cloth onto this body mesh: masking the
    vertices instead changes the drape and opens holes."""
    old = body.modifiers.get("v004_skirt_poke")
    if old: body.modifiers.remove(old)
    mat = bpy.data.materials.get("v004_HiddenSkin") or bpy.data.materials.new("v004_HiddenSkin")
    mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tr.outputs[0], out.inputs["Surface"])
    if mat.name not in [s.material.name for s in body.material_slots if s.material]:
        body.data.materials.append(mat)
    mi = [s.material.name for s in body.material_slots].index(mat.name)
    n = 0
    for f in body.data.polygons:
        if all(v in group for v in f.vertices):
            f.material_index = mi; n += 1
    print("HIDDEN_FACES", n, flush=True)

if REUSE:
    gi = body.vertex_groups["v004_skirt_poke"].index
    hide_faces({v.index for v in body.data.vertices if any(g.group == gi for g in v.groups)})
    bpy.ops.wm.save_as_mainfile(filepath=OUT); raise SystemExit

masks = [m for m in body.modifiers if m.type in ("MASK", "SUBSURF")]
saved = [(m, m.show_viewport) for m in masks]
for m in masks: m.show_viewport = False
sub = skirt.modifiers["Sub"]; sol = skirt.modifiers["Solid"]
sv = (sub.levels, sol.show_viewport); sub.levels = sub.render_levels; sol.show_viewport = False
nb = len(body.data.vertices)
# only hip/thigh skin (dominant bone), never the hands or arms that hang beside the skirt
LEGS = {"root", "spine05", "pelvis.L", "pelvis.R", "upperleg01.L", "upperleg01.R", "upperleg02.L", "upperleg02.R"}
gname = {g.index: g.name for g in body.vertex_groups}
BONES = {b.name for b in bpy.data.objects["Wife"].data.bones}
allowed = set()
for v in body.data.vertices:
    gs = [(g.weight, gname[g.group]) for g in v.groups if gname[g.group] in BONES]
    if gs and max(gs)[1] in LEGS:
        allowed.add(v.index)
print("ALLOWED", len(allowed), flush=True)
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
        if i not in allowed:
            continue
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
for i in poke: grown.update(j for j in adj.get(i, []) if j in allowed)
vg = body.vertex_groups.get("v004_skirt_poke") or body.vertex_groups.new(name="v004_skirt_poke")
vg.add(sorted(grown), 1.0, "REPLACE")
hide_faces(grown)
print("SKIRT_POKE", len(poke), "grown", len(grown), "of", nb)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
