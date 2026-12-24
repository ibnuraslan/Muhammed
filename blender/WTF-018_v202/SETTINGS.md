# SETTINGS: WTF-018_v202 (RenderStreet)
- File `WTF-018_v202_60fps.blend` (md5 1b34e2d963623a77fd113609be3e2e7e), scene camera `CAM` (hard cuts only at the 3 set changes, each under a bubble wipe).
- 1080×1920 @ 100 %, 60 fps, **frames 1–1765**, PNG RGB 8-bit to `//render/WTF018_`.
- Cycles CPU, 96 spp max, adaptive 0.03, OIDN; bounces 6 (diffuse 3, glossy 3, transparent 32); motion blur 0.5; caustics off.
- Measured preview speed (540×960, 4 spp, 4 CPU threads): 7–16 s/frame.
- VO packed as a sound strip at frame 1. Logo: DA KRAS FILMS on the boat hull, clear of the tablet clamp (in full in S1 f1–78 and S3 f998–~1100).
- Post (not in the .blend): per-set grade + captions + end card (logo + CC-BY line, 27.4 s–end) via `scripts/assemble.sh`; SFX mix `timing/mix.wav` (peak −6.3 dBFS).
