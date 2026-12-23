"""Remove stray hair labels (dark garment shading mis-labelled as hair): keep only the large mesh-connected hair face
components, relabel the rest by neighbour majority. Also used for any 'stray' small islands of the given parts.
args: in.blend out.blend PREFIX hair_id [min_frac]"""
import bpy, bmesh, sys, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT, P, HID = a[0], a[1], a[2], int(a[3]); MINF = float(a[4]) if len(a) > 4 else 0.03
bpy.ops.wm.open_mainfile(filepath=SRC)
lo = bpy.data.objects[P + '_Body']; me = lo.data
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
pl = bm.faces.layers.int['part']
lab = np.array([f[pl] for f in bm.faces])
adj = [[g.index for e in f.edges for g in e.link_faces if g is not f] for f in bm.faces]
hair = np.nonzero(lab == HID)[0]; comp = -np.ones(len(lab), int); sizes = []
for s0 in hair:
    if comp[s0] >= 0: continue
    st = [s0]; comp[s0] = len(sizes); n = 0
    while st:
        x = st.pop(); n += 1
        for y in adj[x]:
            if lab[y] == HID and comp[y] < 0: comp[y] = len(sizes); st.append(y)
    sizes.append(n)
sizes = np.array(sizes); keep = sizes >= MINF * len(hair)
stray = (lab == HID) & ~keep[np.maximum(comp, 0)]
print('hair faces', len(hair), 'components', len(sizes), 'kept', int(keep.sum()), 'sizes', sorted(sizes.tolist(), reverse=True)[:6], 'stray faces', int(stray.sum()))
lab2 = lab.copy(); lab2[stray] = -1
for it in range(200):
    todo = np.nonzero(lab2 < 0)[0]
    if not len(todo): break
    for i in todo:
        nb = [lab2[j] for j in adj[i] if lab2[j] >= 0]
        if nb: lab2[i] = np.bincount(nb).argmax()
left = lab2 < 0
if left.any():   # isolated islands with no labelled neighbour: nearest labelled face centre
    from mathutils.kdtree import KDTree
    cen = np.array([f.calc_center_median()[:] for f in bm.faces]); ok = np.nonzero(~left)[0]
    kd = KDTree(len(ok))
    for k_, i in enumerate(ok): kd.insert(cen[i], k_)
    kd.balance()
    for i in np.nonzero(left)[0]: lab2[i] = lab2[ok[kd.find(cen[i])[1]]]
    print('isolated stray faces by nearest', int(left.sum()))
assert (lab2 >= 0).all()
for f in bm.faces: f[pl] = int(lab2[f.index])
bm.to_mesh(me); bm.free()
# vertex labels if present
if 'vpart' in me.attributes:
    n = len(me.vertices); pv = np.empty(len(me.loops), np.int64); me.loops.foreach_get('vertex_index', pv)
    lp = np.repeat(lab2, [p.loop_total for p in me.polygons]); cnt = np.zeros((n, lab2.max() + 1)); np.add.at(cnt, (pv, lp), 1)
    me.attributes['vpart'].data.foreach_set('value', cnt.argmax(1).astype(np.int32))
print('relabelled', np.bincount(lab2[stray][lab2[stray] >= 0]).tolist() if stray.any() else [])
bpy.ops.wm.save_as_mainfile(filepath=OUT)
