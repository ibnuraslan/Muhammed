# LoveCanal v004: render settings (RenderStreet)

- File: `LoveCanal_v004_60fps.blend` (every texture and the VO packed, no linked libraries)
- Resolution 1080 × 1920, 100 %, **60 fps**
- **Frame range 1 – 1966** (32.75 s; unchanged from v003, the client VO ends at 32.26 s)
- Engine Cycles (CPU), max 64 samples, adaptive threshold 0.05, OpenImageDenoise (albedo + normal), motion blur off
- Light paths: max 6, diffuse 3, glossy 3, transmission 6, transparent 16, caustics off; Persistent Data on; Simplify texture limit 2048
- Colour: AgX, look "AgX - Punchy", exposure +0.15 (no keyed exposure)
- One camera (`Camera`), hard cuts keyed on the camera (no camera markers)
- Output `//render/LoveCanal_v004_` PNG
- Audio: the client VO is a sound strip from frame 1 (packed) for previews. The farm renders image frames only.
- Measured render time (1080×1920, this file, 4 CPU threads): see README "Render check".
