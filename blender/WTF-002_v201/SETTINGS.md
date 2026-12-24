# SETTINGS: WTF-002_v201 "Scientists Turned Cockroaches Into Paramedics"

| Setting | Value |
|---|---|
| File | `WTF-002_v201_60fps.blend` (76.6 MB, everything packed incl. the client VO; opens with `--factory-startup`) |
| Resolution | 1080 × 1920, 100 % |
| Frame rate | 60 fps |
| **Frame range** | **1 – 2590** (43.17 s; the client VO is 43.0 s, the last word ends at 42.68 s ≈ f2562; the last frame repeats frame 1's composition for the loop) |
| Engine | Cycles, CPU or GPU |
| Samples | 64, adaptive (threshold 0.03), OpenImageDenoise |
| Light paths | max 6, diffuse 3, glossy 3, transmission 6, transparent 12; caustics off |
| Motion blur | on, shutter 0.3 (camera keyed every frame as quaternions) |
| Colour | AgX, look "Punchy", exposure +0.6 |
| Output | PNG 8-bit RGB → `//render/WTF002_####.png` |
| Camera | `FilmCam` (one camera, one continuous move) |

## Audio and captions (not inside the render)
The VO strip is in the sequencer for sync. The finished mix (VO + CC0 SFX cues on visible actions, peak −7.5 dBFS, no room tone) is
`scripts/mix_sfx.py`; captions (client fixed style) + the 2 s CC-BY end card after the film: `scripts/captions.py`; composite with
`scripts/assemble_segments.sh` at 540 or 1440 width.

## Measured render time
Preview (540×960, 6 spp + OIDN, motion blur 0.3): 16–22 s per frame per 2-thread worker on the 4-core cloud CPU (≈ 10 s/frame with 2 workers).
Final settings were not rendered here (no paid render). Expect a few CPU-minutes per 1080×1920 frame; a GPU node is 10–30× faster.

## Logo (DA KRAS FILMS)
On the dark logo board in front of the controller stand at the lab bench: readable ≈ f940–1109 (15.7–18.5 s), full and sharp
at f1000–1090; also in frame during the lab wides (f880–940, f1790–1830).
