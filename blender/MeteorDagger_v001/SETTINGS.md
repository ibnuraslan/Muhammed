# MeteorDagger_v001: farm render sheet

| Item | Value |
|---|---|
| File | `MeteorDagger_v001_60fps.blend`: compressed, every image and the VO packed; opens in factory-startup Blender 5.2.2 with no add-ons |
| Engine | Cycles, CPU or GPU; 12 samples, adaptive (0.08), OIDN denoise, persistent data on |
| Resolution | 1080 × 1920 at 100 % |
| Frame rate | 60 fps |
| Frame range | **1–2010**, step 1 (33.5 s; synced to the voiceover) |
| Camera | One camera (`CAM_Film`), with clean cuts baked into its keys and no markers |
| Motion blur | On, shutter 0.3 |
| Colour | AgX, look "Punchy" |
| Output | PNG sequence, written to `//render/MeteorDagger_v001_####.png` |
| Audio | `MeteorDagger_v001_VO.mp3` is packed as a sound strip from frame 1; mix `review/sfx_mix.wav` under it at frame 1 when you encode |
| Logo | DA KRAS FILMS, in-scene on the scanner case: full and unobstructed for frames **981–1111** (2.2 s) |

## Test frames before the full job
- **61**: the tomb (shroud, gold mask)
- **1001**: the logo hold in the lab
- **1440**: the smith watching the meteorite fall
- **1604**: the zoom into the impact fireball (heaviest shot, about 95 s on 4 CPU cores)
- **1940**: the night ending with a shooting star
