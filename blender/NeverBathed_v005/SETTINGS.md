# NeverBathed_v005: render settings

| Setting | Value |
|---|---|
| File | `NeverBathed_v005_60fps.blend` (all textures and the VO packed, 46 MB) |
| Resolution | 1080 × 1920 (vertical), 100 % |
| Frame rate | 60 fps |
| Frame range | **1 – 1728** (28.8 s; same VO timing as v003, VO speech 0.00–28.28 s) |
| Engine | Cycles, CPU or GPU, 24 samples max, adaptive threshold 0.05, OIDN denoise (albedo + normal) |
| Light paths | max 6, diffuse 3, glossy 3, transmission 6, transparent 12, caustics off; persistent data on |
| Simplify | subdivision 2, texture limit 2048 |
| Colour | AgX, look "AgX - Punchy", exposure −1.3 (keyed to white for the two 0.17 s flashes at 218–227 and 1617–1626) |
| Motion blur / DOF | off / off |
| Camera | **one** camera `CAM`, no camera markers (markers are beat labels only) |
| Output | PNG sequence to `//render/NeverBathed_v005_` (the VO is in the sequencer at frame 1 for an MP4 mux) |

## Measured render time (this exact file, `--factory-startup -t 4`, 4 CPU cores, 1080×1920)
| Frame | Shot | Seconds |
|---|---|---|
| 1 | young hermit at the trough | 77.3 |
| 264 | old hermit portrait (hair, beard) | 55.4 |
| 488 | villager by the logo crates | 70.6 |
| 864 | dung cakes, hermit smoking behind | 41.9 |
| **1158** | **beard singe close-up (worst)** | **77.4** |
| 1584 | bath | 65.8 |
| 1728 | dusk at the pit (last frame) | 49.8 |

## Logo frames
- DA KRAS FILMS (white) on the crate stack in 3b: frames ~458–517.
- DA KRAS FILMS (white) on the lane crate stack, flat-on to the camera: frames ~1224–1345 (about 2 s, full and sharp).
