# SETTINGS: SmootBridge_v206 (C29 "A College Student Became A Unit Of Measurement")

| Setting | Value |
|---|---|
| File | `SmootBridge_v206_60fps.blend` (90 MB, everything packed incl. the VO; no external libraries) |
| Resolution | 1080 × 1920, 100 % |
| Frame rate | 60 fps |
| **Frame range** | **1 – 2820** (47.0 s; VO speech ends at 45.8 s ≈ f2748, the action + logo tail runs to f2820 and loops to f1) |
| Engine | Cycles, CPU or GPU |
| Samples | 96, adaptive (threshold 0.02), OpenImageDenoise |
| Light paths | max 6, diffuse 3, glossy 3, transparent 12, caustics off |
| Motion blur | on, shutter 0.5, position START (camera keys are CONSTANT on the last frame of every set-up: no blur across a jump) |
| Colour | AgX, look "AgX - Medium High Contrast", exposure −0.6 |
| Compositor | on: highlight outlines/fills by object index, Fog Glow on emissives, S-curve, saturation 1.0; compositor device CPU |
| Output | PNG 8-bit RGB → `//render/SmootBridge_v206_####.png` |
| Camera | `FilmCam` (one camera, keyed every frame); the HUD counters are children of the camera |

## Render notes
- The rig animation is baked: keys on every odd frame (LINEAR); even frames interpolate. The 30 fps preview renders the odd frames.
- Measured render time (final settings, 1080×1920, 4-core cloud CPU): f41 270 s, f1421 275 s, f2797 416 s → about 4.5–7 min a
  frame on CPU (≈ 250 CPU-hours for 2820 frames; a GPU farm node is typically 10–30× faster).
- Preview (540×960, 5 spp + OIDN, motion blur): 13–20 s a frame per 2-thread worker.

## Audio and captions (not inside the render)
- The VO is in the sequencer for sync reference. The finished mix (VO + 109 CC0 SFX cues + traffic bed) is built by
  `scripts/mix_sfx.py`; captions (client's fixed style) by `scripts/captions.py`; both composited by `scripts/assemble_preview.sh`, which also lays the one-line CC-BY credit (`scripts/credit.py`, run it for the output width first) over the final shot only (from t 45.0 s (the last 2 s)). No logo card, no end card.
  For the final: render the PNG frames, then run `assemble_preview.sh` at 1440 or 1080 width with the same captions and mix.

## Logo
- DA KRAS FILMS label on the paint can: S10 f1100–1130 (can close-up with the brush dip, label facing the camera) and again at the stack base
  S17/S19 (f2290–2402, f2730–2820, smaller, beside MAIN).
