# LakeSword_v005: farm render sheet

Read back from `LakeSword_v005_60fps.blend` with `pipeline/package_for_farm.py` (Blender 5.2.2, no add-ons): no problems reported.

| Item | Value |
|---|---|
| File | `LakeSword_v005_60fps.blend` (56 MB): compressed, every image and the VO packed, a normal git file (no LFS) |
| Blender | 5.2.2 |
| Engine | Cycles. Saved as CPU; GPU is fine. |
| Resolution | 1080 × 1920 at 100 % |
| Frame rate | 60 fps (fps_base 1.0) |
| Frame range | **1–1826**, step 1 (30.4 s, synced to the voiceover; identical to v003) |
| Camera | One camera, `CAM_Film`, keyed every frame (lens, focus and f-stop too, f/8–f/11); no camera markers |
| Samples | 24, adaptive (noise threshold 0.05), OpenImageDenoise with albedo + normal passes |
| Light paths | max 6, diffuse 3, glossy 3, transmission 6, transparent 8; caustics off; light tree off |
| Simplify / data | texture limit 2048, persistent data on |
| Motion blur | Off (the animated look) |
| Colour | AgX, look "AgX - Punchy", exposure +0.1 |
| Output | PNG sequence, `//render/LakeSword_v005_####.png` |
| Audio | `LakeSword_v005_VO.mp3` is packed as the sound strip `VO` at frame 1. Add the mp3 at frame 1 when you encode at 60 fps. |
| Sims and caches | None. No drivers, no linked libraries, no Scene Time nodes, no particles. Ripples, splash rings and fire flicker are keyed values. |

## Measured frame times (1080 × 1920, this file, 4-core Xeon 2.1 GHz CPU, factory startup)
| Frame | Seconds |
|---|---|
| 1 | 75.3 |
| 290 | 65.4 |
| 380 | 70.8 |
| 430 | 68.4 |
| 900 | 65.7 |
| 1254 | 74.5 |
| 1590 | 83.1 |
| 1696 | 73.7 |

Worst 83.1 s (f1590). Same render settings as v004, whose 19-frame check measured worst 98.5 s. Limit 120 s.

## Test frames before the full job
- **300**: the girl's hand on the hilt under the water (shot 04).
- **520**: the girl holding the sword upright (06).
- **900**: the museum with the logo banner (10).
- **1380**: dad and the girl by the sword on the shore, the crust turned to leather (14).
- **1590**: the warrior at the fire (16).
- **1700**: the sword lying in the shallows beside the warrior (17).
