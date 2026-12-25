# FIC-004 v204: render settings (RenderStreet)

| Setting | Value |
|---|---|
| File | `FIC-004_v204_60fps.blend` (all textures, fonts and the VO packed; opens with factory startup) |
| Resolution | 1080 × 1920 (9:16), 100 % |
| Frame rate | 60 fps |
| **Frame range** | **1 – 3216** (53.6 s: VO 0.00–52.08 s + 1.5 s logo tail) |
| Engine | Cycles, CPU or GPU |
| Samples | 96, adaptive (threshold 0.02), OpenImageDenoise |
| Light paths | max 6, diffuse 3, glossy 3, transmission 6, transparent 12; caustics off |
| Motion blur | on, shutter 0.5 |
| Colour | AgX, look "AgX - Punchy"; compositor grade on (saturation, contrast curve, memory/dream teal grade, bloom/flare transitions, vignette) |
| Output | PNG 8-bit RGB, `//render/FIC-004_####.png` |
| Audio | VO strip `FIC-004_v204_VO.mp3` in the sequencer (sync reference). The final mix with SFX is `review/FIC-004_v204_mix.wav`. |

Captions and the 5 s CC-BY credit line are burned into the preview only (fixed client style, `scripts/captions.py`). Add them to the final render in the edit with the same PNG overlays (`review/captions/`).
