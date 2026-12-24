# WTF-021_v201 — RENDER READY (preview split render)

Preview build is final. Packed file: `WTF-021_v201_60fps.blend` (91 MB, everything packed incl. the VO; verified with
`--factory-startup`: no libraries, no missing images/sounds, camera FilmCam, 1080×1920, 60 fps, frames 1–2070).

**Total film range: 1–2070** (34.5 s). The preview renders the ODD film frames only (= 30 fps): 1035 preview frames.

## How to render a range (helper sessions)
```
cd blender/WTF-021_v201
./render_range.sh START END          # -> segments/seg_START_END.mkv (lossless FFV1, 30 fps)
```
It runs two 2-thread Blender workers (`scripts/preview_render.py`, 540×960, 8 spp + OIDN, the exact preview settings),
then encodes the JPEG frames to a lossless segment. Blender path: `$BLENDER` or `/opt/blender/blender-5.2.2-linux-x64/blender`.
Push only `segments/seg_START_END.mkv` to branch `claude/wtf-021-v201` (not the frame folders).

## Suggested split (4 equal ranges)
| Range | Film frames | Preview frames | Who |
|---|---|---|---|
| 1a | 1 – 259 | 130 | **this build session** |
| 1b | 261 – 518 | 129 | this build session (after 1a) |
| 2 | 519 – 1036 | 259 | helper |
| 3 | 1037 – 1554 | 259 | helper |
| 4 | 1555 – 2070 | 258 | helper |

## Expected speed
Measured on the 4-core cloud CPU from the packed file: 16.9 s per preview frame at 4 threads (f1061); with two 2-thread
workers ≈ 10–12 s per preview frame of wall time → **≈ 45–50 min per range**.
