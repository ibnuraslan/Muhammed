# SETTINGS: WTF-022_v203 "The Ball Spinning 138 Million Times a Minute"

| Setting | Value |
|---|---|
| File | `WTF-022_v203_60fps.blend` (46 MB, everything packed incl. the VO; opens with `--factory-startup`, no external files) |
| Resolution | 1080 × 1920, 100 % |
| Frame rate | 60 fps |
| **Frame range** | **1 – 2100** (35.0 s; VO speech ends at 33.66 s ≈ f2021, the camera and MAIN keep moving to f2100) |
| Engine | Cycles, CPU or GPU |
| Samples | 64, adaptive (threshold 0.03), OpenImageDenoise |
| Light paths | max 6, diffuse 3, glossy 3, transmission 6, transparent 16, caustics off |
| Motion blur | off |
| Colour | AgX, look "AgX - Punchy", exposure 0 |
| Compositor | on, CPU device: one AlphaOver puts the packed `credit_line.png` (one small credit line) over the render from f1980–1998 (fade in) to f2100. Nothing else |
| Output | PNG 8-bit RGB → `//render/WTF022_####.png` |
| Camera | `FilmCam` (one camera, keyed every frame; set-up changes on lens dives and whips) |

## Audio and captions (not inside the render)
- The VO strip is in the sequencer for sync. The finished mix (VO + synthesised SFX, peak -6 dBFS) is built by
  `scripts/mix_sfx.py`; captions (client's fixed style, 30 chunks) by `scripts/captions.py`; `scripts/assemble.sh` puts the
  rendered frames, captions and mix together. No credit line is needed (all assets CC0 / own work).

## Logo
- DA KRAS FILMS plate on the chamber stand, readable full and sharp f237–357 (2.0 s), plus a partial view f359–391.

## Measured render time
- Final settings, 1080×1920, 64 spp adaptive, frame 1301 (lab, MAIN + chamber + hologram), from the packed file with
  `--factory-startup`: **8 min 38 s on 2 CPU threads** of a 4-core cloud machine shared with other jobs, 757 MB RAM.
  Frame checked: clean (no black, empty or pink areas). A GPU farm node is typically 10–30× faster.
- Preview (540×960, 8 spp + OIDN): ~13–15 s per frame per 2-thread worker for lab shots, ~5 s for macro shots.
