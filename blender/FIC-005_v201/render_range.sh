#!/bin/bash
# render_range.sh START END [BLENDER]  ->  segments/seg_START_END.mkv (lossless FFV1, 540x960, 30 fps = the odd film frames)
# Exact preview settings of FIC-005 v201: 540x960, Cycles 4 spp (no adaptive) + OpenImageDenoise, bounces 4/2/2, texture limit 1024.
set -e
S=$1; E=$2; B=${3:-blender}; H=$(cd "$(dirname "$0")" && pwd)
OUT=$H/segments/frames_${S}_${E}; mkdir -p $OUT
cat > $OUT/_rr.py <<'PY'
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]; out, s, e = a[0], int(a[1]), int(a[2])
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
cy = sc.cycles; cy.samples = 4; cy.use_adaptive_sampling = False; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.texture_limit_render = '1024'
r.use_persistent_data = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'
for f in range(s if s % 2 else s + 1, e + 1, 2):
    p = f'{out}/f_{f:04d}.png'
    if os.path.exists(p): continue
    t = time.time(); sc.frame_set(f); r.filepath = p; bpy.ops.render.render(write_still=True); print(f'FRAME {f} {time.time()-t:.1f}s', flush=True)
PY
$B -b $H/FIC-005_v201_60fps.blend -t 0 --python $OUT/_rr.py -- $OUT $S $E
ffmpeg -v error -y -framerate 30 -pattern_type glob -i "$OUT/f_*.png" -c:v ffv1 -level 3 -pix_fmt rgb24 $H/segments/seg_${S}_${E}.mkv
echo "SEGMENT $H/segments/seg_${S}_${E}.mkv ($(ls $OUT/f_*.png | wc -l) frames)"
