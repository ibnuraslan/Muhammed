# SETTINGS: MimePolice_v201 (C31 "A City Replaced Traffic Police With Mimes")

| Setting | Value |
|---|---|
| File | `MimePolice_v201_60fps.blend` — one packed file (all textures + the VO inside; opens with factory startup, no external libraries). Stored in git as two parts, see "Reassemble" |
| Resolution | 1080 × 1920, 100 % |
| Frame rate | 60 fps |
| **Frame range** | **1 – 2700** (45.0 s; the VO's last word "half." ends at 43.98 s ≈ f2640, then the bow) |
| Engine | Cycles, CPU or GPU |
| Samples | 96, adaptive (threshold 0.02), OpenImageDenoise |
| Light paths | max 6, diffuse 3, glossy 3, transparent 12 |
| Motion blur | on, shutter 0.5, position START (camera keys held before every reframe: no blur across a cut) |
| Colour | AgX, look "AgX - Medium High Contrast", exposure 0 |
| Compositor | on (highlight outlines/fills by object index, fog glow on emissives, S-curve, saturation 1.06, vignette); compositor device CPU |
| Output | PNG 8-bit RGB → `//render/MimePolice_####.png` |
| Camera | `FilmCam` (one camera, keyed every frame) |

## Reassemble the .blend (git stores files under 100 MB)
```
cat MimePolice_v201_60fps.blend.part_aa MimePolice_v201_60fps.blend.part_ab > MimePolice_v201_60fps.blend
sha256sum MimePolice_v201_60fps.blend   # must match MimePolice_v201_60fps.blend.sha256
```
(Windows: `copy /b MimePolice_v201_60fps.blend.part_aa + MimePolice_v201_60fps.blend.part_ab MimePolice_v201_60fps.blend`)

## Audio and captions (not inside the render)
The VO is in the sequencer for sync reference. The finished mix (VO + 132 visible-source CC0 SFX cues + a low street bed) is
built by `scripts/mix_sfx.py`; captions (client's fixed style) + the 5 s CC-BY credit line by `scripts/captions.py`,
composited by `scripts/assemble_preview.sh`. For the final: render the PNG frames, then run `assemble_preview.sh` with the
1440 (2K) captions and the same mix.
