# LicensedIdentity v202: render settings

These settings are saved in the packed .blend (`./join_blend.sh` → `LicensedIdentity_v202.blend`); nothing needs to be set by hand.

| Setting | Value |
|---|---|
| Frames | 1–6113 (60 fps, 101.88 s) |
| Resolution | 1080 × 1920, 100 % |
| Engine | Cycles, CPU or GPU |
| Samples | 96, adaptive (threshold 0.03), OpenImageDenoise |
| Bounces | max 6 (diffuse 3, glossy 3, transmission 6, transparent 12) |
| Motion blur | on, shutter 0.5 |
| Simplify | texture limit 2048 |
| Compositor | on (the grade lives here), CPU |
| Output | PNG RGB 8-bit, `//render/LicensedIdentity_####.png` |
| Sound | VO in the sequencer, for sync only; the final mix with SFX is in the MP4s |

## Measured time per frame
Container: 4 CPU threads, 15 GB memory. Files opened with `--factory-startup`.

| Test frame | Set | Settings | Time / frame |
|---|---|---|---|
| f200 | booth | final, as saved | 4 min 38 s |
| f1131 | street / café | final, as saved | 10 min 37 s |
| f3169 | office | final, as saved | **out of memory at ~14 GB** (killed) |
| f3169 | office | 96 spp, 1080×1920, textures 2048, other sets hidden (`scripts/render_frames.py`), 4 bounces | 10 min 26 s |

- **Memory:** office frames need more than 15 GB with every set loaded. Use render nodes with **≥32 GB**.
  On a smaller machine, render with `scripts/render_frames.py`: it keeps only the active set visible, at the same look.
- CPU estimate for the whole film: 6113 frames × ~9 min ≈ 900 CPU-hours on 4 threads. GPU nodes are many times faster.
- The watched preview was rendered from the same file at 540×960, 6 spp + OIDN, 4 bounces, odd frames (30 fps):
  - 11–36 s per frame here;
  - `render_range.sh` reproduces it.
