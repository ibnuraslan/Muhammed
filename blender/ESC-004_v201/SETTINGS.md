# SETTINGS: ESC-004_v201 ("Fill a Moon pit with every cigarette filter": script text; see the title note in STATUS.md)

| Setting | Value |
|---|---|
| File | `ESC-004_v201_60fps.blend` (everything packed; opens with factory startup, no external libraries) |
| Resolution | 1080 × 1920, 100 % |
| Frame rate | 60 fps |
| **Frame range** | **1 – 6889** (114.80 s; script-timed speech ends 113.04 s = f6783, logo tail to f6889) |
| Engine | Cycles, CPU or GPU |
| Samples | 96, adaptive (threshold 0.02), OpenImageDenoise |
| Light paths | max 6, diffuse 3, glossy 3, transmission 6, transparent 12; caustics off |
| Motion blur | on, shutter 0.5, position START (camera keys are constant across the 8 set jumps, so no frame blurs across a jump) |
| Colour | AgX, look "AgX - Punchy", exposure +0.6 |
| Output | PNG 8-bit RGB → `//render/ESC004_####.png` |
| Camera | `FilmCam` (one camera, keyed every frame; HUD counters are parented to it) |

## Timing / VO
No VO yet. The film is timed from the script (2.7 words/s + 0.4 s per sentence break, `TIMING.md`, `words.json`).
When `blender/director/vo/ESC-004_VO.mp3` lands: transcribe, build anchors per sentence, run
`blender/pipeline/retime_to_vo.py`, then `fix_scene_time.py` (the film uses no Scene Time nodes; all GN values are keyed).

## Audio and captions (not inside the render)
SFX mix: `scripts/mix_sfx.py` (visible-source cues, CC0). Captions: `scripts/captions.py` (client's fixed style).
Composite with `scripts/assemble_preview.sh` after rendering the PNG frames.
