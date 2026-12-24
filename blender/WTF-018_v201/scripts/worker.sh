#!/bin/bash
# worker.sh QUEUE_DIR : claims chunk files "A B DIR" from QUEUE_DIR (mkdir lock) and renders them with render_range.sh's exact settings.
HERE="$(cd "$(dirname "$0")/.." && pwd)"; Q=$1; BL=${BLENDER:-/opt/blender/blender-5.2.2-linux-x64/blender}; T=${THREADS:-2}
for c in $(ls $Q/*.chunk | sort -V); do
  mkdir "$c.lock" 2>/dev/null || continue
  read A Z OUT < $c; mkdir -p "$OUT"
  "$BL" -b --factory-startup "$HERE/WTF-018_v201_60fps.blend" -t $T --python-expr "
import bpy, os, time
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
sc.cycles.samples = 4; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 4; sc.cycles.transparent_max_bounces = 16
r.use_persistent_data = True; r.use_motion_blur = False
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 95
for f in range($A, $Z + 1, 2):
    p = '$OUT/f_%04d.jpg' % f
    if os.path.exists(p): continue
    sc.frame_set(f); r.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True); print('FRAME', f, round(time.time() - t, 1), flush=True)
" 2>&1 | grep FRAME
  touch "$c.done"
done
echo WORKER_DONE
