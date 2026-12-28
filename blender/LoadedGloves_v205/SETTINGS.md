# SETTINGS: LoadedGloves_v201 (C33 "They Removed The Padding From His Boxing Gloves")

| Setting | Value |
|---|---|
| File | `LoadedGloves_v201_60fps.blend` (91.7 MB, everything packed incl. the VO; opens with factory startup, no external libraries) |
| Resolution | 1080 × 1920, 100 % |
| Frame rate | 60 fps |
| **Frame range** | **1 – 2825** (47.07 s; VO speech ends at 46.62 s ≈ f2798) |
| Engine | Cycles, CPU or GPU |
| Samples | 96, adaptive (threshold 0.02), OpenImageDenoise |
| Light paths | max 6, diffuse 3, glossy 3, transparent 12 |
| Motion blur | on, shutter 0.5, position START (camera keys held before every hard reframe, so no frame mixes two set-ups) |
| Colour | AgX, look "AgX - Medium High Contrast", exposure -0.35 |
| Compositor | on (highlight outlines by object index, vision blur S11, fog glow, S-curve, saturation 1.06, vignette); compositor device CPU |
| Output | PNG 8-bit RGB → `//render/LoadedGloves_####.png` |
| Camera | `FilmCam` (one camera, keyed every frame) |

## Audio and captions (not inside the render)
- The VO is in the sequencer for sync reference. The finished mix (VO + 44 CC0 SFX cues + crowd bed where the crowd is in frame)
  is built by `scripts/mix_sfx.py`; captions (client's fixed style) by `scripts/captions.py`; the CC-BY credit line
  (37.07–42.07 s) by `scripts/credit_line.py`; composited by `scripts/assemble_preview.sh`.
  For the final: render the PNG frames, then run `assemble_preview.sh` at 1440 or 1080 width with the same captions and mix.

## Measured render time
- Preview (540×960, 6 spp + OIDN, motion blur): 25–38 s per frame per 2-thread worker on a 4-core cloud CPU (2 workers ≈ 13–15 s/frame overall).
- Final settings (1080×1920, 96 spp adaptive) were not timed on this CPU; from C27's measured ratio expect roughly 6–8 min/frame on 4 CPU cores
  (2825 frames ≈ 300 CPU-hours); a GPU farm node is typically 10–30× faster.
