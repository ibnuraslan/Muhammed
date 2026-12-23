# SETTINGS: FIC-003_v201_60fps.blend (RenderStreet)

| Setting | Value |
|---|---|
| Engine | Cycles, CPU (no GPU features used) |
| Resolution | 1080 x 1920 (100%) |
| Frame rate | 60 fps |
| **Frame range** | **1 - 3331** (55.50 s; script timing, see note) |
| Samples | 96, adaptive (threshold 0.02), OpenImageDenoise |
| Bounces | max 6 (diffuse 3, glossy 3, transmission 6, transparent 16); caustics off |
| Motion blur | on, shutter 0.35 |
| Colour management | AgX, look "Medium High Contrast" |
| Output | PNG 8-bit RGB sequence, `//render/FIC-003_####.png` |
| Compositor | not used |
| Packed | every texture/image packed; no external files; opens with factory startup |
| Camera | `FilmCam` (the only camera; 19 shots baked per frame, hard cuts between shots) |

**VO note:** the client's VO has not been recorded yet. The film is timed from the script (2.7 words/s + 0.4 s per sentence
break, plan beat table). When `blender/director/vo/FIC-003_VO.mp3` lands, the film is retimed to it (`pipeline/retime_to_vo.py`
with the plan anchors, then `fix_scene_time.py`) and this frame range will change. Do not render the final before that.
