# SETTINGS: ESC-004_v207 ("Fill a Moon pit with every cigarette filter": script text; see the title note in STATUS.md)

| Setting | Value |
|---|---|
| File | `ESC-004_v207_60fps.blend` (38.9 MB, everything packed incl. the client VO; opens with factory startup, no external libraries) |
| Resolution | 1080 × 1920, 100 % |
| Frame rate | 60 fps |
| **Frame range** | **1 – 6037** (100.6 s; client VO speech ends 98.84 s = f5932, logo tail to f6037) |
| Engine | Cycles, CPU or GPU |
| Samples | 96, adaptive (threshold 0.02), OpenImageDenoise |
| Light paths | max 6, diffuse 3, glossy 3, transmission 6, transparent 12; caustics off |
| Motion blur | on, shutter 0.5, position START (camera keys are constant across the 8 set jumps, so no frame blurs across a jump) |
| Colour | AgX, look "AgX - Punchy", exposure +0.6 |
| Output | PNG 8-bit RGB → `//render/ESC004_####.png` |
| Camera | `FilmCam` (one camera, keyed every frame; HUD counters are parented to it) |

## Timing / VO
Retimed to the client VO (`ESC-004_v207_VO.mp3`, 99.24 s): script words aligned to the VO transcript (`vo.words.json`),
31 sentence anchors (`ESC-004.anchors.json`), `blender/pipeline/retime_to_vo.py` (all keys warped; no Scene Time nodes).
The VO strip is in the sequencer for sync reference.

## Audio and captions (not inside the render)
SFX mix: `scripts/mix_sfx.py` (visible-source cues, CC0). Captions: `scripts/captions.py` (client's fixed style).
Composite with `scripts/assemble_all.py` (v206: no end card; the one-line CC-BY credit `ESC-004_v207_credit_1080.png` is laid over the last 2 s of the final shot).
