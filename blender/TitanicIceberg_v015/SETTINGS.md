# TitanicIceberg_v015: farm render sheet

| Item | Value |
|---|---|
| File | `TitanicIceberg_v015_60fps.blend`, 83 MB, compressed. Everything is packed, including the VO. There are no linked libraries, no drivers, no Python and no text blocks. Textures are at most 1024 px (2048 px for character diffuse, hair and the photo print). It is stored as a regular git file (no LFS). |
| Blender | 5.2.2 |
| Engine | Cycles. The device is saved as CPU; GPU also works. |
| Resolution | 1080 × 1920 at 100 % |
| Frame rate | 60 fps (fps_base 1.0) |
| Frame range | **1–1464**, step 1 (24.4 s). Built to the client's VO (the v014 recording) from the start, so there is no retime. |
| Camera | One camera, `CAM_Film`, keyed on every frame, in one continuous move with no camera markers. It has two hidden swaps inside the move: at f818, the night scrape becomes the darkroom print under a short spark-glow flash; at f1292, the push into the photo enlargement becomes the same view live. DOF is off. |
| Samples | 20 max, 10 min, adaptive, noise threshold 0.06 |
| Denoising | On (OpenImageDenoise, albedo + normal) |
| Light paths | Max 4, diffuse 2, glossy 2, transmission 4, transparent 8, volume 0. Caustics off. Persistent data on. Simplify: subdivision 2, texture limit 2048. |
| Motion blur | Off (animated look) |
| Colour | AgX, look "Punchy". Exposure is keyed: 0 by day, +0.9 at night, and up to +4.5 for the 10-frame spark-glow flash at f808–827. |
| Output | PNG, RGB, 8-bit, to `//render/TitanicIceberg_v015_####.png` |
| Audio | `TitanicIceberg_v015_VO.mp3` (23.95 s) is packed as the sound strip `VO` at frame 1. The same mp3 sits next to the .blend for encoding at 60 fps. |
| Effects and caches | The Ocean modifier's time is keyed linearly (no driver). The scrape sparks are one particle system on `FX_SparkEmitter`, frames 764–817, deterministic, with no bake needed. Everything else is keyframes. Nothing reads the scene clock. The berg's red paint is an object property `["reveal"]`, keyed. |
| Animated visibility | `hide_render` and `hide_viewport` are keyed together: the steamship, deck and debris are off for f665–817; the liner and emitter are on only for f665–817; the steamship is off again from f1292. Do not use any "render visible only" override. |
| Add-ons | None needed. MPFB2 was used only to build the characters. |

## Measured render time (exact file, `blender --factory-startup -b`, 4-core CPU, no GPU, 1080 × 1920)
| Frame | What | Seconds |
|---|---|---|
| 40 | the photographer at the rail with the logo board | 83.9 |
| 780 | the night scrape: the liner, the berg, sparks and ice | 113.6 |
| 975 | the office with the two experts | 73.7 |

## Test frames before the full job
- **40**: the deck and the logo board
- **400**: the red paint on the iceberg cliff
- **780**: the night scrape with sparks
- **870**: the darkroom face under the safelight
- **1150**: the model's red band and the photo streak at the same height
- **1460**: the ending orbit
