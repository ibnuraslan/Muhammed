# SETTINGS: MosquitoPrinter_v202 (C26 "They Built A 3D Printer Using Part Of A Mosquito")

| Setting | Value |
|---|---|
| File | `MosquitoPrinter_v202_60fps.blend` (all textures packed, compressed) |
| Engine | Cycles, CPU or GPU (OptiX/CUDA fine), OIDN denoiser |
| Resolution | 1080 × 1920 (9:16), 100 % |
| Frame rate | 60 fps |
| **Frame range** | **1 – 2190** (36.5 s; the VO ends at f2154, the last 0.6 s holds the DA KRAS FILMS plate) |
| Samples | 96, adaptive (threshold 0.02), OIDN denoise on |
| Light paths | max 6, diffuse 3, glossy 3, transmission 6, transparent 12, caustics off |
| Motion blur | on, shutter 0.5, position START (never mixes two set-ups at a hard cut) |
| Colour | AgX, look **High Contrast**, exposure **−1.0**; compositor: highlight rims/fills, Fog Glow, S-curve, saturation 0.92, vignette (compositing ON) |
| Output | PNG RGB 8-bit, `//render/MosquitoPrinter_####.png` |
| Audio | sequencer strip = `MosquitoPrinter_v202_mix.mp3` (VO 1:1 + SFX, peak −3.7 dBFS); the clean VO is `MosquitoPrinter_v202_VO.mp3` (padded to 36.5 s) |
| Camera | one camera `FilmCam`, 31 set-ups with hard cuts (keyed every frame) |

Do not change the frame range: the captions, SFX and the credit-line timing (26.5–31.5 s) are built on 1–2190 at 60 fps.

Packing: all textures packed (93 MB). Set/prop texture maps are 1K in the package (MAIN/WOMAN 4K colour kept), the world HDRI is 1K
(ambient only). The packed file was rendered with --factory-startup and matches the watched preview (checks/packed_vs_preview.jpg).
