# LoveCanal v005: render settings (RenderStreet)

- File: `LoveCanal_v005_60fps.blend` (every texture and the VO packed, no linked libraries)
- Resolution 1080 × 1920, 100 %, **60 fps**
- **Frame range 1 – 1966** (32.75 s; unchanged from v003, the client VO ends at 32.26 s)
- Engine Cycles (CPU), max 16 samples, adaptive threshold 0.1 (min 4), OpenImageDenoise (albedo + normal), motion blur off
- Light paths: max 6, diffuse 2, glossy 2, transmission 4, transparent 8, caustics off, light tree off; Persistent Data on; Simplify texture limit 2048
- Characters are visible only in their own shots (keyed hide_render/hide_viewport)
- Colour: AgX, look "AgX - Punchy", exposure +0.15 (no keyed exposure)
- One camera (`Camera`), hard cuts keyed on the camera (no camera markers)
- Output `//render/LoveCanal_v005_` PNG
- Audio: the client VO is a sound strip from frame 1 (packed) for previews. The farm renders image frames only.
- Measured render time (1080×1920, this file, 4 CPU threads, cold start): worst 74.6 s (frame 376), others 31.1–60.6 s. See README "Render check".
- Logo frames: 1608–1700 (S19, truck box; 93 frames = 1.55 s)
