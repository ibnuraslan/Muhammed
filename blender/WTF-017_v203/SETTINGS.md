# SETTINGS: WTF-017_v203 "The Man Hidden Inside a Roman Jar for 1,600 Years"

| Setting | Value |
|---|---|
| File | `WTF-017_v203_60fps.blend` (31.9 MB, everything packed incl. the client VO; opens with `--factory-startup`) |
| Resolution | 1080 × 1920, 100 % |
| Frame rate | 60 fps |
| **Frame range** | **1 – 2140** (35.67 s; the client VO is 35.40 s, the last word ends at 35.10 s ≈ f2107; the last frame repeats frame 1's composition for the loop) |
| Engine | Cycles, CPU or GPU |
| Samples | 64, adaptive (threshold 0.03), OpenImageDenoise |
| Light paths | max 6, diffuse 3, glossy 3, transmission 6, transparent 12; caustics off |
| Motion blur | on, shutter 0.3 (camera keyed every frame as quaternions) |
| Colour | AgX, look "Punchy", exposure +0.55; CPU compositor grade (saturation 1.12, contrast +24, brightness +3) |
| Output | PNG 8-bit RGB → `//render/WTF017_####.png` |
| Camera | `FilmCam` (one camera, one continuous move) |

## Audio and captions (not inside the render)
The VO strip is in the sequencer for sync. The finished mix (VO + CC0 SFX cues on visible actions, peak −6.6 dBFS, no room tone or
bed) is `scripts/mix_sfx.py sfx/ WTF017_VO.mp3 mix.wav`; captions (client fixed style) + the 2 s CC-BY end card after the film:
`scripts/captions.py WTF017_VO.words.json caps/ 35.667`; composite with `scripts/assemble_segments.sh` at 540 or 1440 width.

## Measured render time
Preview (540×960, 6 spp + OIDN, motion blur 0.3): ≈ 17.5 s per frame per 2-thread worker on the 4-core cloud CPU
(≈ 8.8 s/frame with 2 workers); ≈ 12 s/frame for one 3-thread worker.
Final settings were not rendered here (no paid render). Expect a few CPU-minutes per 1080×1920 frame; a GPU node is 10–30× faster.

## Logo (DA KRAS FILMS)
Stencilled on the wooden finds crate on the trench rim behind MAIN: readable in the hook and S2–S3 (≈ f1–440) and S5 (f800–1000).
