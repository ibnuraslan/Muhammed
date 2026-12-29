# FIC-005 v202: render settings

- File: `FIC-005_v202_60fps.blend` (all textures packed, factory-startup safe, no scripts needed).
- Resolution 1080×1920 at 100%, **60 fps**, **frames 1–3138** (52.3 s, synced to the client VO). Scene camera: `FilmCam` (one camera; clean hard-cut joins).
- Cycles CPU, 64 samples, adaptive threshold 0.04, OpenImageDenoise; bounces 6 (diffuse 3, glossy 3, transmission 6,
  transparent 12); caustics off; persistent data on; motion blur off; texture limit 2048.
- Look: AgX, "Punchy", exposure +0.15.
- Output: PNG RGB 8-bit to `//render/FIC005_####.png`.
- VO: `FIC-005_v202_VO.mp3` (client recording, 51.49 s) is in the sequencer from frame 1; the film is retimed to it (`anchors_vo.json`).
- No logo or end card (director, Dec 28). The hall banners read the fictional museum name "MUSEUM OF TOMORROW". The ending holds on the curator's face with the camera moving.
- Measured speed: 540×960 preview, 4 spp + OIDN: 7–10 s/frame on 4 CPU threads. Full-res farm timing: see README "Render check".
