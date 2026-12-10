# VenomMan_v003: farm render sheet

| Item | Value |
|---|---|
| File | `VenomMan_v003_60fps.blend`: compressed, every image and the voiceover packed; opens in factory-startup Blender 5.2.2 with no add-ons |
| Engine | Cycles, CPU or GPU (14 adaptive samples, 10 keyed on the blood cuts; OpenImageDenoise). Please keep the file's own sample keys |
| Resolution | 1080 × 1920 at 100 % |
| Frame rate | 60 fps |
| Frame range | **1–2300**, step 1 (38.3 s; built to the client voiceover) |
| Camera | One camera (`CAM_Film`). The 13 scene changes sit inside short flash cards (9 frames each, 3 of them fully white); no markers |
| Motion blur | On (shutter 0.15; 0.5 on the rattlesnake's strike only) |
| Colour | AgX, look "Punchy" |
| Output | PNG sequence, written to `//render/VenomMan_v003_####.png` |
| Audio | `VenomMan_v003_VO.mp3` is packed as a sound strip from frame 1. Add the mp3 at frame 1 when you encode at 60 fps. `review/sfx_mix.wav` is an optional SFX bed (synthesised, CC0, about 18 dB under the VO, frame 1 = 0 s). |

## Test frames before the full job
- **20**: the cobra, mouth open, at the lens
- **1800**: a blood cut (the slowest frames: about 80 s on a 4-core CPU)
- **1420**: the mamba and cobra bodies at his feet
- **1636**: the rattlesnake's strike on the forearm
- **2290**: the ending at the map
