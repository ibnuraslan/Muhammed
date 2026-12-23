"""Post-fix: faces whose baked colour disagrees with the source GLB vertex colour (bake ray hit the wrong surface,
e.g. red specks in the cream sleeve band) take the UV of the nearest agreeing neighbour face.
args: rig.blend out.blend PREFIX src_co.npy src_col.npy objects(comma) [thr]"""
import bpy, sys, numpy as np, time
from collections import deque
from mathutils import Vector
from mathutils.kdtree import KDTree
a = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT, P = a[:3]; sco = np.load(a[3]); scol = np.load(a[4]); OBJS = a[5].split(','); THR = float(a[6]) if len(a) > 6 else 0.33
bpy.ops.wm.open_mainfile(filepath=SRC)
T = time.time()
arm = bpy.data.objects[P + '_Rig']; S = arm['model_scale']; Z0 = arm['model_zmin']
step = 2; kd = KDTree(len(sco[::step]))
for i, p in enumerate(sco[::step]): kd.insert(p, i)
kd.balance(); cols = scol[::step]
print('kd built %.0fs' % (time.time() - T), flush=True)
img = next(i for i in bpy.data.images if i.name.startswith(P + '_color'))
W, H = img.size; px = np.empty(W * H * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(H, W, 4)[:, :, :3]
for on in OBJS:
    ob = bpy.data.objects[P + '_' + on]; me = ob.data
    kb = me.shape_keys.key_blocks[0] if me.shape_keys else None
    n = len(me.vertices); vco = np.empty(n * 3); (kb.data if kb else me.vertices).foreach_get('co', vco); vco = vco.reshape(-1, 3)
    nf = len(me.polygons); lt = np.array([p.loop_total for p in me.polygons]); lp = np.repeat(np.arange(nf), lt)
    lv = np.empty(len(me.loops), np.int64); me.loops.foreach_get('vertex_index', lv)
    fc = np.zeros((nf, 3)); np.add.at(fc, lp, vco[lv]); fc /= lt[:, None]
    uv = np.empty(len(me.loops) * 2); me.uv_layers['CastUV'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
    fu = np.zeros((nf, 2)); np.add.at(fu, lp, uv); fu /= lt[:, None]
    tex = px[np.clip((fu[:, 1] * H).astype(int), 0, H - 1), np.clip((fu[:, 0] * W).astype(int), 0, W - 1)]
    mc = np.stack([fc[:, 0] / S, fc[:, 1] / S, fc[:, 2] / S + Z0], 1)
    src = np.array([cols[kd.find(p)[1]] for p in mc])
    # compare in the same space as the bake (image pixels as stored); average the source over 4 neighbours for stability
    bad = np.linalg.norm(tex - src, axis=1) > THR
    # face adjacency through shared edges
    ek = {}
    for f in me.polygons:
        for e in f.edge_keys: ek.setdefault(e, []).append(f.index)
    adj = [[] for _ in range(nf)]
    for fs in ek.values():
        for i in fs:
            adj[i] += [j for j in fs if j != i]
    src_of = {}; q = deque()
    for f in np.nonzero(bad)[0]:
        for g in adj[f]:
            if not bad[g]: src_of[f] = g; q.append(f); break
    while q:
        f = q.popleft()
        for g in adj[f]:
            if bad[g] and g not in src_of: src_of[g] = src_of[f]; q.append(g)
    starts = np.concatenate([[0], np.cumsum(lt)[:-1]])
    for f, g in src_of.items():
        uv[starts[f]:starts[f] + lt[f]] = fu[g]
    me.uv_layers['CastUV'].data.foreach_set('uv', uv.ravel()); me.update()
    print(on, 'faces', nf, 'bad', int(bad.sum()), 'fixed', len(src_of), '%.0fs' % (time.time() - T), flush=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('saved', OUT)
