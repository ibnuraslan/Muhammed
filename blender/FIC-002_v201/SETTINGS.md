# SETTINGS: FIC-002_v201
- File: `FIC-002_v201_60fps.blend` (all textures packed). Scene `Scene`, camera `FilmCam` (one camera).
- Resolution 1080×1920 @ 100%, 60 fps, **frames 1–3510** (58.49 s: provisional VO 0–56.49 s + 2.0 s moving tail).
- Timing is PROVISIONAL (no client VO yet): 2.7 words/s + 0.4 s per sentence break (TIMING.md). Retime to the client VO with
  `blender/pipeline/retime_to_vo.py` before any final render, then update this frame range.
- Cycles: 64 samples max, adaptive threshold 0.04, OIDN (albedo + normal), bounces 6 / diffuse 3 / glossy 3 / transmission 6 /
  transparent 12, caustics off, persistent data on, simplify subdivision 2, motion blur 0.5 shutter.
- Colour: AgX, look Punchy, exposure 0.2; compositor: 11 outline devices (object index), fog glow, grade curve, saturation 1.10.
- Output: PNG RGB to `//render/FIC-002_####.png`.
- Logo (DA KRAS FILMS): menu cover f1–95, receipt header f3060–3230.
