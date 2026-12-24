# WTF-010_v202 render settings (RenderStreet)
- File: `WTF-010_v202_60fps.blend` (all textures, the logo and the VO packed; opens with `--factory-startup`).
- Scene camera: `FilmCam` (one continuous camera). Resolution 1080x1920 @ 100%, **60 fps, frames 1-2085** (34.75 s; the VO is 34.59 s).
- Cycles: 64 samples max, adaptive threshold 0.03, OpenImageDenoise; bounces 6 / diffuse 3 / glossy 3 / transmission 6 / transparent 12;
  caustics off; persistent data on; motion blur on (shutter 0.35); Simplify subdivision 2.
- Colour: AgX, look "AgX - Punchy", exposure -0.7, plus a light compositor grade (Hue/Sat 1.25, contrast 22). **Compositor device: CPU.**
- Output: PNG RGB to `//render/f_` (change to your farm output path). VO strip in the sequencer (packed).
- Logo frames: the DA KRAS FILMS logo on the stimulator box reads square to camera f1643-1700, and again in the ending f1990-2085.
- Preview settings (not for the farm): `scripts/render_range.py` (540x960, odd frames, 3 spp, no motion blur).
