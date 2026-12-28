# SETTINGS: HighwayHouse_v201 (C32 "They Built A Highway Around His House")

| Setting | Value |
|---|---|
| File | `HighwayHouse_v201_60fps.blend` (≈94 MB, everything packed incl. the VO; opens with factory startup, no external libraries) |
| Resolution | 1080 × 1920, 100 % |
| Frame rate | 60 fps |
| **Frame range** | **1 – 2543** (42.38 s; the client VO is 42.37 s, the last word ends at 41.86 s ≈ f2513) |
| Engine | Cycles, CPU or GPU |
| Samples | 96, adaptive (threshold 0.02), OpenImageDenoise |
| Light paths | max 6, diffuse 3, glossy 3, transparent 12 |
| Motion blur | on, shutter 0.5, position START (camera held on every cut frame, so no frame mixes two set-ups) |
| Colour | AgX, look "AgX - Medium High Contrast", exposure +0.85 |
| Compositor | on (highlight outlines by object index, fog glow on emissives, S-curve, saturation 1.08, vignette); compositor device CPU |
| Output | PNG 8-bit RGB → `//render/HighwayHouse_####.png` |
| Camera | `FilmCam` (one camera, keyed every frame as quaternions) |

## Measured render time
- Preview (540×960, 6 spp + OIDN, motion blur, compositor): 20–30 s per frame per 2-thread worker on the 4-core cloud CPU
  (≈12 s/frame with two workers).
- Final settings were not rendered here (no paid or GPU render). At 4× the pixels and 16× the samples of the preview,
  expect roughly 5–8 CPU-minutes per frame on this CPU; a GPU farm node is typically 10–30× faster.

## Audio and captions (not inside the render)
- Sequencer: channel 1 = the VO (unchanged), channel 2 = `SFX_audiofix` (packed FLAC SFX stem, already at its final level).
  VO + SFX = the delivered audio. The mix (VO + 52 CC0 SFX cues on visible actions + a traffic bed under the traffic shots;
  audiofix Dec 24: whoosh swishes removed, all SFX −6 dB) is built by `scripts/mix_sfx.py SFX VO OUT.wav STEM.wav audiofix`; captions (client's fixed style) and the CC-BY credit (Dec 28 rule: one small line, last 2 s only, no logo or end card) by
  `scripts/captions.py`; composited by `scripts/assemble_preview.sh`. For the final: render the PNG frames, then run
  `assemble_preview.sh` at 1440 or 1080 width with the same captions and mix.

## Test frames (packed file vs preview)
- f81, f651, f1401, f1761, f2021, f2465 re-rendered from the packed file (factory startup) at 540×960: RMSE 0.7–2.0 % against the preview
  (sampling noise + texture recompression only).

## Logo
- DA KRAS FILMS text on both truck trailers (hook truck on the night deck f1–121, kitchen truck passing the window ≈f1700–1830). At these framings it is not readable; no dedicated logo shot.
