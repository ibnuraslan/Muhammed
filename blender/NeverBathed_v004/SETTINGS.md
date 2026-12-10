# NeverBathed_v004: render settings

| Setting | Value |
|---|---|
| File | `NeverBathed_v004_60fps.blend` (all textures and the VO packed, 41 MB) |
| Resolution | 1080 × 1920 (vertical), 100 % |
| Frame rate | 60 fps |
| Frame range | **1 – 1728** (28.8 s; same VO timing as v003, VO speech 0.00–28.28 s) |
| Engine | Cycles, CPU or GPU, 24 samples max, adaptive threshold 0.05, OIDN denoise (albedo + normal) |
| Light paths | max 6, diffuse 3, glossy 3, transmission 6, transparent 12, caustics off; persistent data on |
| Simplify | subdivision 2, texture limit 2048 |
| Colour | AgX, look "AgX - Punchy", exposure −1.3 (keyed to white for the two 0.17 s flashes at 218–227 and 1617–1626) |
| Motion blur / DOF | off / off |
| Camera | **one** camera `CAM`, no camera markers (markers are beat labels only) |
| Output | PNG sequence to `//render/NeverBathed_v004_` (the VO is in the sequencer at frame 1 for an MP4 mux) |

## Measured render time (`--factory-startup -t 4`, 4 CPU cores, 1080×1920)
Frames 1, 864, 1158 and 1728 were re-measured on this exact file (78.3, 44.9, 89.5, 47.8 s); the others were measured on the
package just before the last review fixes (blanket colour, a hidden grass tuft, ground edges), which do not touch those shots.

| Frame | Shot | Seconds |
|---|---|---|
| 1 | young hermit at the trough | 78.3 |
| 264 | old hermit portrait (hair, beard) | 60.7 |
| 488 | villager by the logo crates | 67.0 |
| 710 | lying in the pit | 56.4 |
| 864 | dung cakes, hermit smoking behind | 44.9 |
| **1158** | **beard singe close-up (worst)** | **90.6** (89.5 on this exact file) |
| 1300 | lane walk, logo crate | 41.0 |
| 1584 | bath | 62.1 |
| 1728 | dusk at the pit (last frame) | 47.8 |

## Logo frames
- DA KRAS FILMS (white) on the crate stack in 3b: frames ~458–517.
- DA KRAS FILMS (white) on the lane crate stack, flat-on to the camera: frames ~1224–1345 (about 2 s, full and sharp).
