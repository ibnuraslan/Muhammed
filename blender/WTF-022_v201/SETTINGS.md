# SETTINGS: WTF-022_v201 "The Ball Spinning 138 Million Times a Minute"

| Setting | Value |
|---|---|
| File | `WTF-022_v201_60fps.blend` (48 MB, everything packed incl. the VO; opens with `--factory-startup`, no external files) |
| Resolution | 1080 × 1920, 100 % |
| Frame rate | 60 fps |
| **Frame range** | **1 – 2100** (35.0 s; VO speech ends at 33.66 s ≈ f2021, the camera and MAIN keep moving to f2100) |
| Engine | Cycles, CPU or GPU |
| Samples | 64, adaptive (threshold 0.03), OpenImageDenoise |
| Light paths | max 6, diffuse 3, glossy 3, transmission 6, transparent 16, caustics off |
| Motion blur | off |
| Colour | AgX, look "AgX - Punchy", exposure 0 |
| Compositor | not used (no outlines) |
| Output | PNG 8-bit RGB → `//render/WTF022_####.png` |
| Camera | `FilmCam` (one camera, keyed every frame; set-up changes on lens dives and whips) |

## Audio and captions (not inside the render)
- The VO strip is in the sequencer for sync. The finished mix (VO + synthesised SFX, peak -6 dBFS) is built by
  `scripts/mix_sfx.py`; captions (client's fixed style, 30 chunks) by `scripts/captions.py`; `scripts/assemble.sh` puts the
  rendered frames, captions and mix together. No credit line is needed (all assets CC0 / own work).

## Logo
- DA KRAS FILMS plate on the chamber stand, readable full and sharp f237–357 (2.0 s), plus a partial view f359–391.
