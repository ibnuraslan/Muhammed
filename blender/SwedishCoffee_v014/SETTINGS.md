# SwedishCoffee_v014: farm render sheet

| Item | Value |
|---|---|
| File | `SwedishCoffee_v014_60fps.blend`, 87 MB, compressed. Everything is packed, including the VO. No linked libraries, no drivers, no Python. Character and prop textures are 1024 px (normal and roughness maps 512 px); the logo is at full size. Stored as a regular git file (no LFS). |
| Blender | 5.2.2 |
| Engine | Cycles, device saved as CPU (GPU also works; no special features are used) |
| Resolution | 1080 × 1920 at 100 % |
| Frame rate | 60 fps (fps_base 1.0) |
| Frame range | **1–1995**, step 1 (33.25 s), built to the client's VO (the v012 sync). No retime needed. |
| Camera | One camera, `CAM_Film`, keyed on every frame: **one continuous move, no cuts, no camera markers**. DOF is off. |
| Samples | 24 max, adaptive (min 8, threshold 0.05), OpenImageDenoise |
| Light paths | Max 4, diffuse 2, glossy 2, transmission 4, transparent 8, volume 0, caustics off. Persistent data on. Simplify: subdivision 2, texture limit 2048. |
| Motion blur | Off |
| Colour | AgX, look "AgX - Punchy", exposure 0 |
| Output | PNG, RGB, 8-bit, to `//render/SwedishCoffee_v014_####.png` |
| Audio | `SwedishCoffee_v014_VO.mp3` packed as the sound strip `VO` at frame 1. The same mp3 sits next to the .blend for encoding. |
| Caches and sims | None: no simulations, particles or baked data. All motion is keyframes. Smoke and steam are meshes with keyed opacity, not volumes. |
| Animated visibility | Constant `hide_render` + `hide_viewport` keys swap the room's dressing: CHAMBER f560–1299, CHAPEL f1300–1436, BALL f1437–1559, BED f1560–1995. The square (EXT) renders at f1–735 and f1560–1995. Each swap happens inside the warm flame flash (f1295–1305) or while the camera frames the shared chandelier. Do not use any "render visible only" override. |
| Add-ons | None needed. MPFB2 was used only to build the characters. |

## Measured render time (full resolution, 4-core CPU, no GPU)
f20 100.1 s, f900 97.5 s, f1700 112.8 s. Expect it to be much faster on the farm's GPUs.

## Suggested test frames before the full job
f20 (scaffold and balcony), f450 (king and steam skull), f870 (red twin drinking), f1200 (doctors and twins), f1500 (king falling at the ball), f1600 (deathbed), f1950 (stall, logo and toast).
