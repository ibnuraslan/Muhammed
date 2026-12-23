"""Which actors are visible per frame (any body vertex sample in the camera frustum, unhidden).
blender -b film.blend --python who_in_frame.py -- OUT.json STEP OFFSET"""
import bpy, sys, json
from bpy_extras.object_utils import world_to_camera_view
a = sys.argv[sys.argv.index('--') + 1:]; out, step, off = a[0], int(a[1]), int(a[2])
sc = bpy.context.scene; cam = sc.camera
bodies = [o for o in bpy.data.objects if o.name.endswith('_Body') and o.type == 'MESH' and o.data.shape_keys]
res = {}
for f in range(sc.frame_start + off, sc.frame_end + 1, step):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); vis = []
    for b in bodies:
        if b.hide_render: continue
        ev = b.evaluated_get(dg); me = ev.to_mesh(); mw = b.matrix_world
        ok = False
        for i in range(0, len(me.vertices), 40):
            v = me.vertices[i]
            c = world_to_camera_view(sc, cam, mw @ v.co)
            if c.z > 0 and -0.02 <= c.x <= 1.02 and -0.02 <= c.y <= 1.02: ok = True; break
        ev.to_mesh_clear()
        if ok: vis.append(b.name.replace('_Body', ''))
    res[f] = vis
json.dump(res, open(out, 'w'))
print('WHO_DONE', len(res))
