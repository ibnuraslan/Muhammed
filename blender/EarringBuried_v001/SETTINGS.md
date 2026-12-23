# EarringBuried v001: render settings (RenderStreet)

- File: `EarringBuried_v001_60fps.blend` (all textures packed; opens with `--factory-startup`; no scripts or drivers needed)
- Engine: Cycles (CPU or GPU), camera `Cam` (scene camera), one continuous camera
- Resolution: **1080 x 1920, 100 %**, **60 fps**
- **Frame range: 1-1448** (24.11 s), retimed to the client VO (packed VO strip on channel 1); see TIMING.md
- Output: `//render/EarringBuried_####.png` (PNG, RGB 8-bit)
- Samples: 96 max, adaptive threshold 0.03, OpenImageDenoise; light paths 8 / diffuse 3 / glossy 4 / transmission 6 / transparent 12; caustics off
- Motion blur on (shutter 0.5); depth of field on (focus object `CamTgt`, animated f-stop 16 side / 32 rear macro)
- Colour: AgX, look "Medium High Contrast", exposure -0.3; compositor (CPU): fog-glow on emissive outlines, RGB curve, 22 % desaturation, soft vignette
- Persistent data on. Geometry Nodes evaluate the rig, the section cut (Manifold boolean) and the fat lobules every frame: no bakes or caches required
- VO strip packed (vo/EarringBuried_VO.mp3). Captions are NOT in the .blend; they are burned only into the preview (fixed caption style)
