"""Gloves vs bodies: glove vertices more than DEPTH under another character's skin (any region) on frames where both are in
the camera frustum.  blender -b film.blend --python glove_check.py -- OUT.json STEP"""
import bpy, sys, json
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
a = sys.argv[sys.argv.index('--') + 1:]; OUT, STEP = a[0], int(a[1]); DEPTH = 0.015
sc = bpy.context.scene; cam = sc.camera
PAIRS = [('GloveS_R', 'Young_Body'), ('GloveS_L', 'Young_Body'), ('GloveY_R', 'Young_Body'), ('GloveY_L', 'Young_Body'),
         ('GloveS_R', 'Second_Body'), ('GloveS_L', 'Second_Body'), ('GloveY_R', 'Second_Body'), ('GloveY_L', 'Second_Body'),
         ('GloveS_L', 'Main_Body'), ('GloveS_R', 'GloveY_L'), ('GloveS_R', 'GloveY_R'), ('GloveS_L', 'GloveY_L'), ('GloveS_L', 'GloveY_R')]
def inview(p):
    c = world_to_camera_view(sc, cam, p); return c.z > 0 and 0 <= c.x <= 1 and 0 <= c.y <= 1
hits = {}
for f in range(sc.frame_start, sc.frame_end + 1, STEP):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); cache = {}
    def geo(n):
        if n not in cache:
            o = bpy.data.objects[n]
            if o.hide_render: cache[n] = None
            else:
                e = o.evaluated_get(dg); m = e.to_mesh(); vs = [o.matrix_world @ v.co for v in m.vertices]
                cache[n] = (vs, BVHTree.FromPolygons(vs, [tuple(p.vertices) for p in m.polygons])); e.to_mesh_clear()
        return cache[n]
    res = {}
    for g, b in PAIRS:
        G = geo(g); Bd = geo(b)
        if not G or not Bd: continue
        n = 0; vis = False
        for v in G[0][::4]:
            loc, nrm, idx, d = Bd[1].find_nearest(v, 0.08)
            if loc is not None and (v - loc).dot(nrm) < -DEPTH:
                n += 1; vis = vis or inview(v)
        if n > 2 and vis: res[f'{g}>{b}'] = n
    if res: hits[f] = res
    print('GC', f, res, flush=True)
json.dump(hits, open(OUT, 'w'), indent=1); print('GLOVE_DONE', len(hits))
