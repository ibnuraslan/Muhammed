"""FIC-004 v205 (client rule Dec 28): no 'DA KRAS FILMS' title anywhere -> the etched logo on the LETHE room glass is removed.
Prints the film frames where it was in the camera view (to re-render only those).  blender -b v204.blend --python fix_v205.py -- OUT.blend"""
import bpy, sys
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector as V
OUT = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene; cam = sc.camera; lg = bpy.data.objects['DaKrasEtch']
seen = []
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f)
    if lg.hide_render: continue
    pts = [w2c(sc, cam, lg.matrix_world @ V(c)) for c in lg.bound_box]
    if any(p.z > 0 for p in pts) and max(p.x for p in pts) > 0 and min(p.x for p in pts) < 1 and max(p.y for p in pts) > 0 and min(p.y for p in pts) < 1:
        seen.append(f)
rng = []
for f in seen:
    if rng and f - rng[-1][1] <= 2: rng[-1][1] = f
    else: rng.append([f, f])
print('LOGO_SEEN', rng)
bpy.data.objects.remove(lg)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print('SAVED')
