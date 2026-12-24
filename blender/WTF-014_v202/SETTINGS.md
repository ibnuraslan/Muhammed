# WTF-014_v202 render settings (RenderStreet)
- File: `WTF-014_v202_60fps.blend` (all textures, the logo, screen graphics and the VO packed; opens with `--factory-startup`).
- Scene camera: `FilmCam` (one continuous camera). Resolution 1080x1920 @ 100%, **60 fps, frames 1-2230** (37.17 s; the VO is 34.51 s, then a 2 s end card).
- Cycles: 64 samples max, adaptive threshold 0.03, OpenImageDenoise; bounces 6 / diffuse 3 / glossy 3 / transmission 6 / **transparent 24**
  (the monitor stacks 16 graphic layers: do not lower it); caustics off; persistent data on; Simplify subdivision 2.
- Colour: AgX, look "AgX - Punchy", exposure -0.75, plus a light compositor grade (Hue/Sat 1.3, contrast 18). **Compositor device: CPU.**
- Output: PNG to `//render/f_` (change to your farm output path). VO strip in the sequencer (packed).
- Logo frames: DA KRAS FILMS on the gantry front (f60-200) and on the monitor bezel (in view f318-1100 and most screen shots after).
- Preview settings (not for the farm): `scripts/render_range.py` (540x960, odd frames, 3 spp, no motion blur).
- Post overlays (NOT in the .blend render): captions and the 2 s credit end card (film 35.18-37.17 s) are composited in `scripts/assemble.sh`
  (`captions.py`, `endcard.py`). Add them in the edit after the farm render.
