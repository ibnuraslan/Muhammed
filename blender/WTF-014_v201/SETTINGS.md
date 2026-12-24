# WTF-014_v201 render settings (RenderStreet)
- File: `WTF-014_v201_60fps.blend` (all textures, the logo, screen graphics and the VO packed; opens with `--factory-startup`).
- Scene camera: `FilmCam` (one continuous camera). Resolution 1080x1920 @ 100%, **60 fps, frames 1-2110** (35.15 s; the VO is 34.51 s).
- Cycles: 64 samples max, adaptive threshold 0.03, OpenImageDenoise; bounces 6 / diffuse 3 / glossy 3 / transmission 6 / **transparent 24**
  (the monitor stacks 16 graphic layers: do not lower it); caustics off; persistent data on; Simplify subdivision 2.
- Colour: AgX, look "AgX - Punchy", exposure -0.75, plus a light compositor grade (Hue/Sat 1.3, contrast 18). **Compositor device: CPU.**
- Output: PNG to `//render/f_` (change to your farm output path). VO strip in the sequencer (packed).
- Logo frames: DA KRAS FILMS on the gantry front (f60-200) and on the monitor bezel (in view f318-1100 and most screen shots after).
- Preview settings (not for the farm): `scripts/render_range.py` (540x960, odd frames, 3 spp, no motion blur).
