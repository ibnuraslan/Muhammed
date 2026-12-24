# WTF-011_v202: render settings
- File: `WTF-011_v202_60fps.blend` = `cat WTF-011_v202_60fps.blend.part0 WTF-011_v202_60fps.blend.part1` (check with the .sha256). 177.9 MB, all packed.
- Resolution 1080x1920 at 100 %, 60 fps, **frames 1-2172** (36.2 s: VO 0.00-34.18 s plus a 2 s moving tail on the logo box).
- Cycles CPU/GPU, 64 samples max, adaptive threshold 0.04, OpenImageDenoise, bounces 6/3/3, transmission 6, transparent 12, caustics off,
  persistent data, motion blur 0.5, compositor on (highlight outlines + glare + grade). Output PNG to `//render/WTF-011_####.png`.
- Camera: one continuous camera `FilmCam` (no cuts). VO strip packed (sound only).
- Logo: DA KRAS FILMS print on the moving box in the den, frames ~2058-2172 (readable, ~1.9 s), also visible in the den wide shots.
- Measured preview speed: ~7.5 s/frame at 540x960, 3 spp, 4 CPU threads.
