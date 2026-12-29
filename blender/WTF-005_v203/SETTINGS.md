# SETTINGS: WTF-005_v203 (RenderStreet)
- File: `WTF-005_v203_60fps.blend` (everything packed incl. the VO; opens with `--factory-startup`, no libraries)
- **Frame range: 1–1740 @ 60 fps** (29.0 s; no logo, no end card; the CC-BY line is a small post overlay over the last 2 s)
- Resolution 1080×1920, 100 %; Cycles CPU/GPU, 96 spp adaptive (threshold 0.03) + OpenImageDenoise
- Bounces: max 6, diffuse 3, glossy 3, **transparent 32** (the nested translucent Volvox shells need it; lower values show black spots)
- Motion blur 0.5 (start); colour AgX, look AgX - Punchy, exposure 0
- Output: PNG 8-bit RGB to `//render/WTF005_####.png`
- One camera (`Cam`), hard cuts at the shot boundaries (constant keys on the last frame of each shot, so no blur smears across a cut)
