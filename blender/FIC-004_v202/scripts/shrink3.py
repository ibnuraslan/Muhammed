"""Thin the background tree: keep the trunk (largest island) and a random 35% of the leaf-card islands.
blender -b in.blend --python shrink3.py -- OUT.blend"""
import bpy, bmesh, sys, os, random
OUT = sys.argv[sys.argv.index('--') + 1]
r = random.Random(3)
for me in [m for m in bpy.data.meshes if m.name.startswith('tree_small_02')]:
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    seen = set(); islands = []
    for f in bm.faces:
        if f.index in seen: continue
        stack = [f]; isl = []; seen.add(f.index)
        while stack:
            g = stack.pop(); isl.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen: seen.add(h.index); stack.append(h)
        islands.append(isl)
    islands.sort(key=len, reverse=True); kill = []
    for isl in islands[1:]:
        if len(isl) < 400 and r.random() > 0.35: kill += isl
    n0 = len(bm.verts); bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(me); bm.free()
    print('thin', me.name, n0, '->', len(me.vertices), 'islands', len(islands))
bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print('SHRUNK3', round(os.path.getsize(OUT) / 1e6, 1), 'MB')
