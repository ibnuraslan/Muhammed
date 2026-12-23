# SETTINGS: FortyFruitTree_v201 (C27 "He Grew 40 Different Fruits On One Tree")

| Setting | Value |
|---|---|
| File | `FortyFruitTree_v201_60fps.blend` (71 MB, everything packed incl. the VO; opens with factory startup, no external libraries) |
| Resolution | 1080 × 1920, 100 % |
| Frame rate | 60 fps |
| **Frame range** | **1 – 2345** (39.08 s; VO speech ends at 38.5 s ≈ f2311) |
| Engine | Cycles, CPU or GPU |
| Samples | 96, adaptive (threshold 0.02), OpenImageDenoise |
| Light paths | max 6, diffuse 3, glossy 3, transparent 12 |
| Motion blur | on, shutter 0.5, position START (no blur across camera jumps) |
| Colour | AgX, look "AgX - Medium High Contrast", exposure +1.1 |
| Compositor | on (highlight outlines/fills by object index, fog glow, S-curve, saturation 1.05, vignette); compositor device CPU |
| Output | PNG 8-bit RGB → `//render/FortyFruitTree_####.png` |
| Camera | `FilmCam` (one camera, keyed every frame) |

## Measured render time
- Final settings, 1080×1920, 96 spp adaptive, frame 1301 (canopy, character + 280 fruits): **7 min 07 s on a 4-core cloud CPU, 1.1 GB RAM**. Full film 2345 frames ≈ 278 CPU-hours at that rate (a GPU farm node is typically 10–30× faster). Test frame checked: clean.
- Preview (540×960, 6 spp + OIDN, motion blur): 23–37 s per frame per 2-thread worker on the same CPU.

## Audio and captions (not inside the render)
- The VO is in the sequencer for sync reference. The finished mix (VO + 69 CC0 SFX cues + leaf bed) is built by
  `scripts/mix_sfx.py`; captions (client's fixed style) by `scripts/captions.py`, composited by `scripts/assemble_preview.sh`.
  For the final: render the PNG frames, then run `assemble_preview.sh` at 1440 or 1080 width with the same captions and mix.

## Test frames
- 41 (knife T-cut hook), 621 (cross-section vein fusion), 1301 (canopy burst), 2241 ("40" payoff): re-rendered from the packed
  file at 540×960 and compared with the preview: RMSE 1.2–4.2 % (sampling noise + texture recompression only).

## Logo
- DA KRAS FILMS stamp on the fruit crate, readable f2161–~2240 (≈1.3 s full, crate in frame to ~f2280).
