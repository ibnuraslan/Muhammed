# FIC-005 v201: render settings

- File: `FIC-005_v201_60fps.blend` (all textures packed, factory-startup safe, no scripts needed).
- Resolution 1080×1920 at 100%, **60 fps**, **frames 1–3570** (59.5 s). Scene camera: `FilmCam` (one camera; short whip joins).
- Cycles CPU, 64 samples, adaptive threshold 0.04, OpenImageDenoise; bounces 6 (diffuse 3, glossy 3, transmission 6,
  transparent 12); caustics off; persistent data on; motion blur off; texture limit 2048.
- Look: AgX, "Punchy", exposure +0.15.
- Output: PNG RGB 8-bit to `//render/FIC005_####.png`.
- **VO: not recorded yet.** The film is timed from the script (2.7 words/s + 0.4 s per sentence break, VO from 0.30 s,
  last word 58.24 s); `TIMING.json` + `words_script.json` hold the beats. When the VO arrives it gets retimed before any render.
- Logo: DA KRAS FILMS banners on the hall's entrance wall, sharp and full at f118–226 (S1 pull-back) and again in the S1 wide.
- Measured speed: 540×960 preview, 4 spp + OIDN: 7–10 s/frame on 4 CPU threads. Full-res farm timing: see README "Render check".
