"""Camera clearance: distance from the camera to the head mesh and to the hair curves on every frame.
blender -b film.blend --python clearance_check.py -- [min_dist=0.012]"""
import bpy, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mind = float(a[0]) if a else 0.012
sc = bpy.context.scene; cam = sc.camera
H = bpy.data.objects['Head']; me = H.data
bvh = BVHTree.FromPolygons([v.co for v in me.vertices], [p.vertices[:] for p in me.polygons])
_hd = bpy.data.objects['Hair'].data
hp = [Vector(p.vector) for p, r in zip(_hd.attributes['position'].data, _hd.attributes['radius'].data) if r.value > 0]
kd = KDTree(len(hp))
for i, p in enumerate(hp): kd.insert(p, i)
kd.balance()
for o in bpy.data.objects:
    if o not in (cam, bpy.data.objects.get('CamTgt')):
        for m in o.modifiers: m.show_viewport = False
bad = []
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f); p = cam.matrix_world.translation
    dh = bvh.find_nearest(p)[3]; dhair = kd.find(p)[2]
    if dh < mind or dhair < mind: bad.append((f, round(dh, 4), round(dhair, 4)))
print('CLEAR frames under %.3f: %d' % (mind, len(bad)))
runs = []
for f, a_, b_ in bad:
    if runs and f == runs[-1][1] + 1: runs[-1][1] = f; runs[-1][2] = min(runs[-1][2], a_); runs[-1][3] = min(runs[-1][3], b_)
    else: runs.append([f, f, a_, b_])
for r in runs: print('CLEAR run', r)
