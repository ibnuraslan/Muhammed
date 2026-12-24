# SETTINGS: WTF-018_v201 (RenderStreet)
- File `WTF-018_v201_60fps.blend` (md5 f3b14294fa252ced8c2f363f90a5e3c1), scene camera `CAM` (one camera; hard cuts only at the 3 set changes, each under a bubble wipe).
- 1080×1920 @ 100 %, 60 fps, **frames 1–1765**, PNG RGB 8-bit to `//render/WTF018_`.
- Cycles CPU, 96 spp max, adaptive 0.03, OIDN; bounces 6 (diffuse 3, glossy 3, transparent 32); motion blur 0.5; caustics off.
- VO packed as a sound strip at frame 1. Logo: DA KRAS FILMS on the boat hull (S1 f1–84, S3 f998–1303).
- Post (not in the .blend): captions + end card (logo + CC-BY line, 27.4 s–end) via `scripts/assemble_segments.sh`; SFX mix `timing/mix.wav` (peak −6.4 dBFS).
