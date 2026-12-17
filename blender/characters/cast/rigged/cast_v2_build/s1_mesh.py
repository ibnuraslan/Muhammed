"""Stage 1 (cast v2): import Tripo textured GLB, weld, transfer part labels from the Tripo parts GLB, weighted decimate.
args: main.glb parts.glb out.blend PREFIX ratio"""
import bpy, sys, bmesh, time, numpy as np
from mathutils.kdtree import KDTree
a = sys.argv[sys.argv.index('--') + 1:]
GLB, PARTS, OUT, P = a[0], a[1], a[2], a[3]; RATIO = float(a[4])
T = time.time()
def log(*x): print('[s1 %.0fs]' % (time.time() - T), *x, flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
hi = [o for o in bpy.data.objects if o.type == 'MESH'][0]; hi.name = P + '_HI'
for o in list(bpy.data.objects):
    if o is not hi: bpy.data.objects.remove(o)
# apply transform
hi.data.transform(hi.matrix_world); hi.matrix_world.identity()
bm = bmesh.new(); bm.from_mesh(hi.data); n0 = len(bm.verts)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.to_mesh(hi.data); bm.free()
log('weld', n0, '->', len(hi.data.vertices))
try: hi.data.attributes.remove(hi.data.attributes['custom_normal'])
except Exception as e: pass
hi.data.shade_smooth()
# ---- parts
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=PARTS)
parts = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
pc = []; pl = []
for o in parts:
    idx = int(o.name.split('_')[-1])
    m = o.data; c = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', c); c = c.reshape(-1, 3)
    mw = np.array(o.matrix_world); c = c @ mw[:3, :3].T + mw[:3, 3]
    pc.append(c); pl.append(np.full(len(c), idx))
pc = np.vstack(pc); pl = np.concatenate(pl)
hc = np.empty(len(hi.data.vertices) * 3); hi.data.vertices.foreach_get('co', hc); hc = hc.reshape(-1, 3)
off = hc.min(0) - pc.min(0); off2 = hc.max(0) - pc.max(0)
log('parts offset', off, off2)
pc = pc + (off + off2) / 2
for o in parts: bpy.data.objects.remove(o)
step = 3  # subsample parts for the tree
kd = KDTree(len(pc[::step]))
for i, p in enumerate(pc[::step]): kd.insert(p, i)
kd.balance(); plab = pl[::step]
log('kd built', len(pc[::step]))
lab = np.empty(len(hc), np.int32); dmax = 0
for i in range(len(hc)):
    p, j, d = kd.find(hc[i]); lab[i] = plab[j]
    if d > dmax: dmax = d
log('labels done, max dist', dmax, np.bincount(lab))
at = hi.data.attributes.new('part', 'INT', 'POINT'); at.data.foreach_set('value', lab)
np.save(OUT.replace('.blend', '_partsamples.npy'), np.hstack([pc[::step], plab[:, None]]))
# ---- decimate copy: region budgets, one region unlocked per pass (locked weight 1 + invert = untouched)
lo = hi.copy(); lo.data = hi.data.copy(); lo.name = P + '_Body'; bpy.context.scene.collection.objects.link(lo)
BUD = [(set(int(t) for t in grp.split('+')) if grp != 'rest' else None, int(cnt)) for grp, cnt in (x.split(':') for x in a[5].split(','))]
named = set().union(*[g for g, c in BUD if g is not None])
bpy.context.view_layer.objects.active = lo
for grp, target in BUD:
    ll = np.empty(len(lo.data.vertices), np.int32); lo.data.attributes['part'].data.foreach_get('value', ll)
    unl = np.isin(ll, list(grp)) if grp is not None else ~np.isin(ll, list(named))
    nu = int(unl.sum()); ntot = len(ll)
    if nu <= target: continue
    g = lo.vertex_groups.new(name='lock'); g.add(np.nonzero(~unl)[0].tolist(), 1.0, 'REPLACE')
    m = lo.modifiers.new('Dec', 'DECIMATE'); m.ratio = (ntot - nu + target) / ntot
    m.vertex_group = 'lock'; m.vertex_group_factor = 10.0; m.invert_vertex_group = True
    bpy.ops.object.modifier_apply(modifier='Dec'); lo.vertex_groups.remove(lo.vertex_groups['lock'])
    ll = np.empty(len(lo.data.vertices), np.int32); lo.data.attributes['part'].data.foreach_get('value', ll)
    log('pass', grp, 'target', target, '-> total', len(ll), 'per part', np.bincount(ll))
log('LOWVERTS', len(lo.data.vertices), 'faces', len(lo.data.polygons))
hi.hide_render = True
bpy.ops.wm.save_as_mainfile(filepath=OUT)
log('saved')
