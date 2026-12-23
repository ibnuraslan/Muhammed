# SETTINGS: ConcreteDrain_v201 (C22)

| Setting | Value |
|---|---|
| File | `ConcreteDrain_v201_60fps.blend` (all textures + VO packed) |
| Engine | Cycles, CPU (no GPU features needed) |
| Resolution | 1080 × 1920 (100 %), vertical |
| Frame rate | 60 fps |
| **Frame range** | **1 – 2455** (VO 40.91 s; last word "blocked" ends at f2432; 0.4 s tail) |
| Samples | 96, adaptive (threshold 0.02), OpenImageDenoise |
| Bounces | max 6 · diffuse 3 · glossy 3 · transmission 4 · transparent 16 |
| Motion blur | on, shutter 0.5 (start) |
| Colour | AgX, look "Medium High Contrast", exposure +0.3; compositor grade + outline devices (keep compositing ON) |
| Output | PNG 8-bit RGB, `//render/ConcreteDrain_####.png` |
| Camera | one camera `FilmCam` (hard reframes are constant keys) |
| Audio | VO strip in the sequencer for sync reference only; the final mix (VO + SFX) is in the preview MP4 |

Captions and the 5 s CC-BY credit line are NOT in the .blend: they are added in the edit (exact style and timings in
`scripts/captions.py`, `scripts/credit_line.py`, `scripts/assemble_preview.sh`).
