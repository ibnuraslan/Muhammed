# SETTINGS: C26 MosquitoPrinter_v101

- File: `MosquitoPrinter_v101_60fps.blend` (built by `scripts/build.py`; rebuild: `blender -b --factory-startup --python scripts/build.py -- MosquitoPrinter_v101_60fps.blend`, needs the asset folder in `C26_ASSETS`, see README)
- Resolution 1080 × 1920, 100 %, **60 fps**, frames **1–2928** (48.8 s). Timed from the script (no VO yet): see `TIMING.md`.
- Engine Cycles (CPU/GPU), 96 samples adaptive (0.03), OIDN denoise, motion blur 0.5, bounces 8 (diffuse 3, glossy 4, transmission 6).
- Colour: AgX, look AgX - Punchy. Compositor group `C26_Grade`: saturation ×1.35, S-curve, bloom glare, and the keyed `Flash` (light-wipes at f228, f1140, f1320).
- One camera: `FilmCam` (Track To `CamTarget`). DOF off (no blurry macros).
- Output: PNG sequence (set the farm's output path).
