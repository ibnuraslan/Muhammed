# SETTINGS: ESC-001_v201 "Print Every Email Sent in One Day"

| Setting | Value |
|---|---|
| File | `ESC-001_v201_60fps.blend` (93 MB, everything packed incl. the client VO; opens with `--factory-startup`) |
| Resolution | 1080 × 1920, 100 % |
| Frame rate | 60 fps |
| **Frame range** | **1 – 3374** (56.22 s; the client VO is 55.33 s, the last word ends at 55.00 s ≈ f3301; 1.2 s loop tail) |
| Engine | Cycles, CPU or GPU |
| Samples | 96, adaptive (threshold 0.03), OpenImageDenoise |
| Light paths | max 6, diffuse 3, glossy 3, transmission 6, transparent 12; caustics off |
| Motion blur | on, shutter 0.5 (camera keyed every frame as quaternions; whips are real camera pans) |
| Colour | AgX, look "Medium High Contrast", exposure +0.55 |
| Compositor | on (highlight outlines by object index, fog glow, S-curve, saturation 1.12, vignette); device CPU |
| Output | PNG 8-bit RGB → `//render/ESC001_####.png` |
| Camera | `FilmCam` (one camera) |

## Audio and captions (not inside the render)
The VO strip is in the sequencer for sync. The finished mix (VO + 95 CC0 SFX cues on visible sources + a low room tone) is
`scripts/mix_sfx.py`; captions (client fixed style) + the 5 s CC-BY credit line: `scripts/captions.py`; composite with
`scripts/assemble_preview.sh` at 540 or 1440 width.

## Measured render time
Preview (540×960, 6 spp + OIDN, motion blur, compositor): ≈ 24 s per frame per 2-thread worker on the 4-core cloud CPU.
Final settings were not rendered here (no paid render). Expect several CPU-minutes per 1080×1920 frame; a GPU node is 10–30× faster.

## Logo (DA KRAS FILMS)
On the trailer roll door (upper half, with "MAX 20 t"): ≈ 13.9–15.4 s (VO time) when the door rolls down and he pats it;
on the logo box on the desk (B03) and the ream wrappers on every pallet.
