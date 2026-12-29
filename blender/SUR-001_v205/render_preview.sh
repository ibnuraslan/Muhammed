#!/bin/bash
# SUR-001_v205 preview render: every 2nd film frame (odd frames, 30 fps) of START..END at 540x960, Cycles 6 spp + OIDN,
# persistent data OFF, compositor ON for the outline highlights but the grade nodes MUTED (assemble_segments.sh applies
# the fitted grade emulation, so the preview matches the graded farm render). Output: segments/frames_all/f_####.jpg
# then segments/seg_1_3745.mkv (ffv1). usage: ./render_preview.sh [START=1] [END=3745]
set -e
A=${1:-1}; Z=${2:-3745}; HERE="$(cd "$(dirname "$0")" && pwd)"
BL=${BLENDER:-/opt/blender/blender-5.2.2-linux-x64/blender}
OUT="$HERE/segments/frames_all"; mkdir -p "$OUT"
"$BL" -b --factory-startup "$HERE/SUR-001_v205_60fps.blend" --python-expr "
import bpy, os, time
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
sc.cycles.samples = 6; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 8
r.use_persistent_data = False; r.use_motion_blur = True; r.motion_blur_shutter = 0.5; r.motion_blur_position = 'START'
r.use_compositing = True
for n in sc.compositing_node_group.nodes:
    if n.bl_idname in ('CompositorNodeHueSat', 'CompositorNodeBrightContrast'): n.mute = True
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 95
a = $A + (1 - $A % 2)
for f in range(a, $Z + 1, 2):
    p = '$OUT/f_%04d.jpg' % f
    if os.path.exists(p): continue
    sc.frame_set(f); r.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True); print('FRAME', f, round(time.time() - t, 1), flush=True)
"
ffmpeg -v error -y -framerate 30 -pattern_type glob -i "$OUT/f_*.jpg" -c:v ffv1 -level 3 -pix_fmt yuv420p "$HERE/segments/seg_1_3745.mkv"
echo "SEGMENT done $(ls $OUT/f_*.jpg | wc -l) frames"
