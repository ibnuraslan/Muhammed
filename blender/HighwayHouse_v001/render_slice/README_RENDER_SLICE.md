# C32 "They Built A Highway Around His House" — RENDER_SLICE package (10-way 1080p60 final)

Self-contained: the packed film blend (all textures, HDRIs, rigs and the VO packed inside), slice scripts and the VO.
Free in-container CPU renders only. Do not submit paid render jobs.

## Contents
- `HighwayHouse_v001_60fps.blend`: 1080×1920, 60 fps, frames 1–2543, Cycles, one camera. Stored as `…blend.part_*`
  chunks; `render_slice.sh` joins them and checks `blend.md5` on first run.
- `render_slice.py` / `render_slice.sh`: render slice K of N (default N=10, 48 spp adaptive, OIDN) into `frames/`.
  Restartable: finished frames are skipped, and zero-byte placeholders from a killed run are re-rendered.
- `assemble.sh`: once all 2543 frames exist → `HighwayHouse_1080x1920_60fps.mp4` with the VO padded to 42.4 s, the +25%
  saturation grade (post, because the 5.2 compositor needs a GPU) and an md5.
- `C32_VO.mp3`: the voiceover (42.37 s).

## Run (10 sessions, one slice each)
```
cd blender/HighwayHouse_v001/render_slice
./render_slice.sh K          # K = 1..10   (frames: K=1 → 1–255, K=2 → 256–510, …, K=10 → 2296–2543)
```
Each session pushes only its own `frames/f_NNNN.png`, or they are copied to one machine. Then run `./assemble.sh`.

## Notes
- Blender 5.2.2 (`/opt/blender/blender-5.2.2-linux-x64/blender`, override with `BLENDER=`).
- Peak RAM per render is about 6–8 GB. Run one slice per container.
- The audio is VO only. `../audio/C32_VO_SFX.wav` is the VO + SFX mix if the director wants SFX in the final.
