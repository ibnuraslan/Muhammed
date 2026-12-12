# FloatingCrosswalk_v002: farm render sheet

| Item | Value |
|---|---|
| File | `FloatingCrosswalk_v002_60fps.blend` (94.0 MB, md5 6c43c265b2b130fe6fc6b0003c59e7bb): compressed, every image and the VO packed; opens in factory-startup Blender 5.2.2 with no add-ons |
| Engine | Cycles, CPU or GPU |
| Samples | 10 max, adaptive (threshold 0.1, min 4), OpenImageDenoise |
| Light paths | max 3, diffuse 2, glossy 1, transmission 3, transparent 8, caustics off; persistent data on |
| Resolution | 1080 × 1920 at 100 % |
| Frame rate | 60 fps |
| Frame range | **1–2146**, step 1 (35.8 s, built to the client's VO) |
| Camera | One camera, `FilmCam`, no markers, no cuts (lens animated 17–135 mm, depth of field on) |
| Motion blur | On, shutter 0.2 |
| Colour | AgX, look "Punchy" |
| Output | PNG sequence, written to `//render/FloatingCrosswalk_v002_####.png` |
| Audio | `FloatingCrosswalk_v002_VO.mp3` is packed as a sound strip from frame 1. Add the mp3 at frame 1 when you encode at 60 fps. The SFX bed (CC0, about 12 dB under the VO) is `review/sfx_mix.wav`, also from frame 1. |

## Logo
DA KRAS FILMS on the rear doors of the painters' white van:
- **Frames 246–326 (about 1.3 s):** large and sharp behind painter 1.
- **Frames 1050–1240 (about 3 s):** readable at full resolution behind the floating blocks as the camera arrives at the driver's eye (see test frame 1100).

A second decal on the van's street-side panel shows only in passing.

## Test frames (rendered from this exact file with `--factory-startup`, 4-core CPU)
| Frame | Shot | Time |
|---|---|---|
| 300 | Painter 1 rolling a stripe, van logo behind | 54 s |
| 640 | The near-orthographic top view: the oncoming car drives across the paint | 41 s |
| 1100 | Arriving at the driver's eye: the paint reads as solid floating blocks | 30 s |
| 2120 | The ending: the red car's tyres roll over the flat paint | 48 s |

Worst measured: 54 s per frame (budget 120 s). No black, pink or missing-texture pixels; texture check CLEAN.
