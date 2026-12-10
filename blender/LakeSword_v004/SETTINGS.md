# LakeSword_v004: farm render sheet

Read back from `LakeSword_v004_60fps.blend` with `pipeline/package_for_farm.py` (Blender 5.2.2, no add-ons): no problems reported.

| Item | Value |
|---|---|
| File | `LakeSword_v004_60fps.blend` (56 MB): compressed, every image and the VO packed, a normal git file (no LFS) |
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
| Output | PNG sequence, `//render/LakeSword_v004_####.png` |
| Audio | `LakeSword_v004_VO.mp3` is packed as the sound strip `VO` at frame 1. Add the mp3 at frame 1 when you encode at 60 fps. |
| Sims and caches | None. No drivers, no linked libraries, no Scene Time nodes, no particles. Ripples, splash rings and fire flicker are keyed values. |

## Measured frame times (1080 × 1920, this file, 4-core Xeon 2.1 GHz CPU, factory startup)
| Frame | Shot | Seconds |
|---|---|---|
| 1 | 02 | 96.6 |
| 49 | 02 | 94.7 |
| 159 | 03a | 92.7 |
| 290 | 04 | 91.2 |
| 405 | 05 | 97.7 |
| 523 | 06 | 95.2 |
| 652 | 07 | 87.9 |
| 738 | 08 | 78.1 |
| 800 | 09 | 96.8 |
| 900 | 10 | 89.0 |
| 1014 | 11 | 94.4 |
| 1139 | 12 | 85.8 |
| 1254 | 13 | 98.5 |
| 1372 | 14 | 86.9 |
| 1500 | 15 | 89.6 |
| 1590 | 16 | 94.8 |
| 1696 | 17 | 82.0 |
| 1801 | 18 | 80.1 |
| 1826 | 18 | 79.2 |

Worst 98.5 s (f1254), limit 120 s. Before v004's speed pass the same machine took 294–437 s per frame.

## Test frames before the full job
- **300**: the girl's hand on the hilt under the water (shot 04).
- **520**: the girl holding the sword upright (06).
- **900**: the museum with the logo banner (10).
- **1380**: dad and the girl by the sword on the shore, the crust turned to leather (14).
- **1590**: the warrior at the fire (16).
- **1700**: the sword lying in the shallows beside the warrior (17).
