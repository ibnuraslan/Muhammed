# PopeShot_v013: farm render sheet

| Item | Value |
|---|---|
| File | `PopeShot_v013_60fps.blend`, 86 MB, compressed. Everything is packed, VO included. No linked libraries, drivers or Python. Regular git file. |
| Blender | 5.2.2 |
| Engine | Cycles. The device is saved as CPU; GPU works too. |
| Resolution | 1080 × 1920 at 100 % |
| Frame rate | 60 fps (fps_base 1.0) |
| Frame range | **1–1475**, step 1 (24.6 s), built to the client's VO |
| Camera | One camera, `CAM_Film`, keyed on every frame, with no camera markers. The 7 set changes (f233, 441, 557, 698, 1057, 1263, 1401) happen inside a short warm full-frame flash (FlashCard in front of the lens). |
| Samples | 20 max, adaptive (minimum 10, threshold 0.05), OIDN denoise (albedo + normal) |
| Light paths | Max 4, diffuse 2, glossy 2, transmission 4, transparent 10. Caustics off. Persistent data on. Simplify: subdivision 1, texture limit 2048. |
| Motion blur | Off |
| Colour | AgX, look Punchy |
| Output | PNG RGB 8-bit to `//render/PopeShot_v013_####.png` |
| Audio | `PopeShot_v013_VO.mp3` is packed as the strip `VO` at frame 1. Add the same mp3 at frame 1 when encoding at 60 fps. |
| Animated visibility | Constant `hide_render` + `hide_viewport` keys only: the bullet, the muzzle flash, the pistol, the pigeons, and the Pope's robes (off only in the theatre). Do not use any "render visible only" override. |
| Caches and sims | None. The ECG trace and the bullet paths are keyed node values and curve bevel factors; nothing reads the scene clock. |

## Test frames before the full job
- **20**: the square, the gunman over the shoulder, the Pope waving in the vehicle
- **327**: the bullet path in the abdomen (explainer)
- **470**: the collapse, with the aide's hand on his shoulder
- **640**: the theatre (surgeon, the Pope under the drape, the ECG)
- **800**: the cell, his hand on the man's shoulder
- **1190**: the macro of the bullet set in the crown
- **1460**: the ending, the Pope before the crowned statue

## Measured render time (4-core CPU, no GPU, full resolution)
| Frame | Render time |
|---|---|
| f20 | 93 s |
| f740 | 98 s |
| f1440 | 84 s |
