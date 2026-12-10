# NukeUnderFleet_v003: farm render sheet

| Item | Value |
|---|---|
| File | `NukeUnderFleet_v003_60fps.blend`: compressed, every image packed; opens in factory-startup Blender 5.2.2 with no add-ons |
| Engine | Cycles, CPU or GPU |
| Resolution | 1080 × 1920 at 100 % |
| Frame rate | 60 fps |
| Frame range | **1–2274**, step 1 (37.9 s; synced to the voiceover) |
| Camera | One camera, `CAM_Film`: one continuous move, no cuts, no markers |
| Samples | 10 adaptive (noise threshold 0.12, min 4), OpenImageDenoise, persistent data on |
| Light paths | Max bounces 3, diffuse 1, glossy 1, transmission 2, transparent 12 |
| Motion blur | On, shutter 0.25 (switched off on the FX cloud instances for render time) |
| Colour | AgX, look "Punchy" |
| Output | PNG sequence, written to `//render/NukeUnderFleet_v003_####.png` |
| Audio | `NukeUnderFleet_v003_VO.mp3` is packed as a sound strip from frame 1. Add the mp3 at frame 1 when you encode at 60 fps. Optional sound-effects bed: `review/vo_sfx_mix.wav` (VO + SFX, same length). |

## Test frames before the full job
- **1**: the bomb hanging under LSM-60 (under water)
- **520**: the sailors on deck (faces, hands, hats)
- **1300**: the column and the cap (the heaviest frame)
- **2200**: the ending ripples and the "60" fragment
