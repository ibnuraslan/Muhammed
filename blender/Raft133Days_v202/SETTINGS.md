# SETTINGS: Raft133Days_v202 (C23 "He Survived 133 Days At Sea By Turning Everything Into Bait")

| Setting | Value |
|---|---|
| File | `Raft133Days_v202_60fps.blend` (everything packed incl. the VO strip; opens with factory startup, no external libraries) |
| Resolution | 1080 × 1920, 100 % |
| Frame rate | 60 fps |
| **Frame range** | **1 – 2330** (38.83 s; VO speech ends at 38.26 s ≈ f2297) |
| Engine | Cycles, CPU or GPU |
| Samples | 96, adaptive (threshold 0.02), OpenImageDenoise |
| Light paths | max 6, diffuse 3, glossy 3, transparent 12 |
| Motion blur | on, shutter 0.5 (the sea objects have object motion blur off: render time) |
| Colour | AgX, look "AgX - Medium High Contrast", exposure 0 |
| Compositor | on (highlight outlines/fills by object index, fog glow on emissives, S-curve, vignette); compositor device CPU |
| Output | PNG 8-bit RGB → `//render/Raft133Days_v202_####.png` |
| Camera | `FilmCam` (one camera, keyed every frame) |

## Measured render time
- Final settings, 1080×1920, 96 spp adaptive, frame 1301 (tin close-up, raft, sea, MAIN): **8 min 24 s on a 4-core cloud CPU** (with a video
  encode running in parallel). Full film 2330 frames ≈ 300–330 CPU-hours at that rate (a GPU farm node is typically 10–30× faster).
  The frame was compared with the preview frame: same image (sampling noise only).
- Preview (540×960, 5 spp + OIDN, light paths 3/1/1/2, motion blur): ≈14 s per frame per 2-thread worker, 2 workers.

## Audio and captions (not inside the render)
The VO is in the sequencer for sync reference only. The finished mix (VO + 93 SFX cues on visible actions, no looping bed, peak −6 dBFS) is built by
`scripts/mix_sfx.py`; captions in the client's fixed style plus the one-line CC-BY credit (0.008×H, white 55 %, last 2 s only) by `scripts/captions.py`,
composited by `scripts/assemble_preview.sh`. For the final: render the PNG frames, then run `assemble_preview.sh` at 1440 or 1080 width.

## Preview settings (what the preview MP4 was rendered with)
540 × 960, every 2nd frame (30 fps), 5 spp + OIDN, light paths 3/1/1/2, motion blur on (`scripts/queue_render.py`).
