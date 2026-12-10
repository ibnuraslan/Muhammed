# RaisedByDogs_v002: farm render sheet

| Item | Value |
|---|---|
| File | `RaisedByDogs_v002_60fps.blend`: compressed (53 MB). Every image and sound is packed, and it opens in factory-startup Blender 5.2.2 with no add-ons. |
| Engine | Cycles, CPU or GPU |
| Samples | 12 max, adaptive (threshold 0.1, min 4), OpenImageDenoise |
| Light paths | max 3, diffuse 2, glossy 1, transmission 3, transparent 6; persistent data on |
| Resolution | 1080 × 1920 at 100 % |
| Frame rate | 60 fps |
| Frame range | **1–2357**, step 1 (39.3 s, timed to the voiceover) |
| Camera | One camera, `Cam`, no markers. The two scene changes are hidden in white flashes at f369 and f2039. |
| Motion blur | On (shutter 0.3) |
| Colour | AgX, look "Punchy" |
| Output | PNG sequence, written to `//render/RaisedByDogs_v002_####.png` |
| Audio | `RaisedByDogs_v002_VO.mp3` is packed as the VO strip from frame 1 (channel 1). A subtle SFX bed is on channel 2. Add the mp3 at frame 1 when you encode at 60 fps. |

## Logo
DA KRAS FILMS, on the van's driver door: large and sharp at frames ~1556–1660 (1.7 s).

## Test frames before the full job
| Frame | Scene | Local time per frame (4 CPU threads) |
|---|---|---|
| 640 | in the kennel at night | 85 s |
| 1240 | eating from the bowl, day | 65 s |
| 1990 | the rescuer kneels and offers his hand | 81 s |
