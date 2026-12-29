# SETTINGS: MosquitoPrinter_v205 (C26 "They Built A 3D Printer Using Part Of A Mosquito")

| Setting | Value |
|---|---|
| File | `MosquitoPrinter_v205_60fps.blend` (all textures packed, compressed) |
| Engine | Cycles, CPU or GPU (OptiX/CUDA fine), OIDN denoiser |
| Resolution | 1080 × 1920 (9:16), 100 % |
| Frame rate | 60 fps |
| **Frame range** | **1 – 2220** (37.0 s; the VO ends at f2154; no end card: the film ends on the final push-in on MAIN and WOMAN at the printer, with one small CC-BY credit line composited over f2101–2220) |
| Samples | 96, adaptive (threshold 0.02), OIDN denoise on |
| Light paths | max 6, diffuse 3, glossy 3, transmission 6, transparent 12, caustics off |
| Motion blur | on, shutter 0.5, position START (never mixes two set-ups at a hard cut) |
| Colour | AgX, look **High Contrast**, exposure **−1.0**; compositor: highlight rims/fills, neon outline highlights (no rings), the credit-line layer (`textures/credit_line.png`, kept as PNG with alpha), Fog Glow, S-curve, saturation 0.92, vignette (compositing ON) |
| Output | PNG RGB 8-bit, `//render/MosquitoPrinter_####.png` |
| Audio | sequencer strip = `MosquitoPrinter_v205_mix.mp3` (VO 1:1 + SFX, peak −6.5 dBFS); the clean VO is `MosquitoPrinter_v205_VO.mp3` (padded to 37.0 s) |
| Camera | one camera `FilmCam`, 39 set-ups with hard cuts (keyed every frame) |

Do not change the frame range: the captions, SFX and the end card are built on 1–2310 at 60 fps.

Packing: all textures packed (93 MB). Set/prop texture maps are 1K in the package (MAIN/WOMAN 4K colour kept), the world HDRI is 1K
(ambient only). The packed file was rendered with --factory-startup and matches the watched preview (checks/packed_vs_preview.jpg).
