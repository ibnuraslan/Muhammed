# SETTINGS: FIC-003_v202_60fps.blend (RenderStreet)

| Setting | Value |
|---|---|
| Engine | Cycles, CPU (no GPU features used) |
| Resolution | 1080 x 1920 (100%) |
| Frame rate | 60 fps |
| **Frame range** | **1 - 3144** (52.40 s; built to the client VO) |
| Samples | 96, adaptive (threshold 0.02), OpenImageDenoise |
| Bounces | max 6 (diffuse 3, glossy 3, transmission 6, transparent 16); caustics off |
| Motion blur | on, shutter 0.35 |
| Colour management | AgX, look "Medium High Contrast" |
| Output | PNG 8-bit RGB sequence, `//render/FIC-003_####.png` |
| Compositor | not used |
| Packed | every texture/image packed; no external files; opens with factory startup |
| Camera | `FilmCam` (the only camera; 19 shots baked per frame, hard cuts between shots) |

**VO:** built to the client VO (`blender/director/vo/FIC-003_VO.mp3`, 49.55 s, packed as the sequencer strip `VO`). The
script-timed build was retimed with a cut-aware warp (`scripts/retime_fic.py`, anchors in `scripts/timemap.py` = first spoken word of each beat).
