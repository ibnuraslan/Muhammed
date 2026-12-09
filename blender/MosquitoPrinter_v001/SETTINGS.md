# SETTINGS: C26 MosquitoPrinter v001

- File: `MosquitoPrinter_v001_60fps.blend` (all textures packed)
- Resolution 1080×1920 at 100%, 60 fps, **frames 1–2878** (48.0 s). Blocked at 2.4 words/s; the frame range will be updated after the VO retime.
- Engine: Cycles CPU/GPU, adaptive sampling (max 64, threshold 0.04, min 8), OpenImageDenoise
- Light paths: max 6, diffuse 3, glossy 3, transmission 8, transparent 12, volume 0, caustics off. Persistent data on.
- Motion blur on (shutter 0.45). DOF on (focus object `CamAim`).
- Colour: AgX, look Punchy
- Output: PNG to `//render/MosquitoPrinter_v001_`
- One camera: `Cam` (Track To `CamAim`, world up)
- Logo frames: ~1460–1560 (printer cross-bar, B07/B08) and ~2750–2878 (end wide, B12)
- Units: 1 Blender unit = 1 mm of the real objects (the whole lab is built at true proportions)
