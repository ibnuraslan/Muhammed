# WarDogCharge_v003: farm render sheet

| Item | Value |
|---|---|
| File | `WarDogCharge_v003_60fps.blend` (84 MB): compressed, every image and the VO packed; opens in factory-startup Blender 5.2.2 with no add-ons |
| Engine | Cycles, CPU or GPU, 18 samples (keyframed: 14 for f360–720, 12 for f1480–1527), adaptive threshold 0.06, OpenImageDenoise |
| Light paths | max bounces 4 / diffuse 2 / glossy 2 / transmission 4 / transparent 8 |
| Resolution | 1080 × 1920 at 100 % |
| Frame rate | 60 fps |
| Frame range | **1–1760**, step 1 (29.3 s; built to the 28.6 s voiceover) |
| Camera | One camera (`CAM_Film`), one continuous move, no cuts, no markers |
| Motion blur | On, shutter 0.25 |
| Colour | AgX, look "Punchy" |
| Output | PNG sequence, written to `//render/WarDogCharge_v003_####.png` |
| Audio | `WarDogCharge_v003_VO.mp3` is packed as a sound strip at frame 1. Add the mp3 at frame 1 when you encode at 60 fps. |
| Logo | DA KRAS FILMS banner reads from f1571 to the end |

## Render check (PASS, Dec 14 2026)
Rendered from this exact package in factory-startup Blender 5.2.2, CPU only (4 cores, no GPU), full resolution:
libraries 0, unpacked images 0, VO packed, VO strip at frame 1, drivers 0, text blocks 0, one camera, texture check 71 images / 0 bad.

| Frame | What | CPU time |
|---|---|---|
| 1 | the leash, the handler | 73 s |
| 271 / 300 | the charge across the field | 91 / 103 s |
| 376 / 385 | round his left side, the nest ahead | 78 / 75 s |
| 460 / 481 / 486 / 496 | the leap and the landing in the nest | 87 / 102 / 83 / 107 s |
| 600 / 640 | B5: the attack, the gunner flinches | 90 / 90 s |
| 706 | the crew surrenders | 80 s |
| 870 | the runner bolts | 106 s |
| 1045 / 1056 / 1096 | the runner cornered; he gets up | 94 / 87 / 99 s |
| 1244 / 1256 / 1264 / 1276 / 1290 | B10: crane over the dog and the kneeling prisoner | 86 / 84 / 86 / 88 / 87 s |
| 1300 / 1350 / 1440 | B10–B11: the graze, standing guard | 94 / 78 / 78 s |
| 1500 | the eye macro | 81 s |
| 1637 / 1750 | the medal; salutes under the banner | 103 / 76 s |

Every frame is under 120 s on CPU. The frames at 376, 385, 486, 600, 640, 706, 1244–1290 and 1500 were timed on this exact package (md5 below). The others were timed on the previous build, whose content in those ranges is identical. That build rendered f460–496 at 18 spp; this package renders them at 14, which is faster.

## Test frames before the full job
- **600**: the dog rears at the gunner (B5)
- **1290**: the dog guarding the kneeling prisoner
- **1500**: the eye macro
- **1637**: the medal pinning
