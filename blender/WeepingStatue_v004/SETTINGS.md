# Render settings (RenderStreet)
- File: `WeepingStatue_v004_60fps.blend`, scene camera `CAM` (one camera object; the cuts are keyed jumps, as in v003).
- **Frame range: 1–1724** (28.72 s at 60 fps; the VO ends at 28.22 s). Same range and same VO frames as v003.
- 1080 × 1920, 100 %, 60 fps (fps_base 1.0).
- Cycles, CPU or GPU: **16 samples**, adaptive threshold 0.05, OpenImageDenoise (albedo + normal). Motion blur off.
  (16 rather than ~64: the 120 s per-frame budget wins; on this clean look it is visually identical to 48, RMSE 1.1 %.)
- Light paths: max 4, diffuse 2, glossy 2, transmission 4, transparent 8, volume 0, caustics off. Persistent data on.
  Simplify: subdivision 2, texture limit 2048.
- Colour: AgX, look "AgX - Punchy", exposure +0.15.
- Output: PNG (RGB) sequence to `//render/WeepingStatue_v004_####.png`. The VO is packed as a sound strip at frame 1.
- Everything is packed (textures + sound); no linked libraries.
- Measured full-resolution test frames (this cloud machine, CPU only, 4 cores): worst 90.1 s (frame 1), 11 frames
  56–90 s; table in README "Render check".
- Logo frames: DA KRAS FILMS on the case, S15–S18; reads in full at 1616–1724.
