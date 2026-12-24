#!/bin/bash
# SUR-001_v202 clean re-render (persistent data off by default here: PERSIST=0).
# usage: render_range.sh START END   (film frames at 60 fps; renders every 2nd frame starting at an odd frame -> 30 fps preview)
# output: segments/seg_START_END.mkv (ffv1 lossless, 540x960, 30 fps) next to this script.
# Settings = the preview settings used by the build session: 540x960, Cycles 6 spp + OpenImageDenoise, max bounces 4 (diffuse 2,
# glossy 2, transparent 8), motion blur 0.5 (start), persistent data on, JPEG q95 frames -> ffv1.
set -e
A=$1; Z=$2; HERE="$(cd "$(dirname "$0")" && pwd)"
BL=${BLENDER:-/opt/blender/blender-5.2.2-linux-x64/blender}
T=${THREADS:-0}; PERSIST=${PERSIST:-0}   # PERSIST=0 for clean re-renders (persistent data can leave stale shading, seen as black areas)
[ $((A % 2)) -eq 0 ] && A=$((A + 1))
OUT="$HERE/segments/frames_${A}_${Z}"; mkdir -p "$OUT"
"$BL" -b --factory-startup "$HERE/SUR-001_v202_60fps.blend" -t $T --python-expr "
import bpy, os, time
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
sc.cycles.samples = 6; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 8
r.use_persistent_data = ($PERSIST == 1); r.use_motion_blur = True; r.motion_blur_shutter = 0.5; r.motion_blur_position = 'START'
r.use_compositing = False   # segments stay ungraded; assemble_segments.sh applies the grade emulation
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 95
for f in range($A, $Z + 1, 2):
    p = '$OUT/f_%04d.jpg' % f
    if os.path.exists(p): continue
    sc.frame_set(f); r.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True); print('FRAME', f, round(time.time() - t, 1), flush=True)
"
mkdir -p "$HERE/segments"
ffmpeg -v error -y -framerate 30 -pattern_type glob -i "$OUT/f_*.jpg" -c:v ffv1 -level 3 -pix_fmt yuv420p "$HERE/segments/seg_${A}_${Z}.mkv"
echo "SEGMENT $HERE/segments/seg_${A}_${Z}.mkv ($(ls $OUT/f_*.jpg | wc -l) frames)"
