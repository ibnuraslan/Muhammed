# WTF-019_v201 settings
- File: `WTF-019_v201_60fps.blend` (all packed, incl. the VO strip). Scene camera `Camera` (one continuous move, Track To `CamTarget`).
- **Frame range 1-1855 @ 60 fps** (30.9 s: VO 0.00-28.62 s + a 2 s moving end card 28.9-30.9 s). 1080x1920, 100 %.
- Cycles: 64 samples, adaptive 0.04, OpenImageDenoise; bounces 6 / diffuse 3 / glossy 3 / transmission 6 / transparent 12; caustics off;
  persistent data on; texture limit 2048. AgX Punchy, exposure 0. Output PNG `//render/WTF-019_`.
- Underwater look: shader-level fog (node group `UWFog`, keyed switch `UW`, off from f1216 = 20.25 s when the camera breaks the surface)
  and a keyed world gradient (aqua water / aqua cloudless sky). No volumetrics.
- Preview (this delivery): 540x960, every 2nd frame (30 fps), Cycles 8 spp + OIDN, bounces 4/2/2, transmission 4 (`render_range.sh`).
- Logo (DA KRAS FILMS, white, painted on the starboard hull under MAIN): reads in full 25.9-27.9 s and in the 20.5-24.7 s ship shots.
- Measured full-res render time: 84-121 s/frame on 4 CPU threads (frames 1, 928, 1855).
- Post: captions (fixed style, captions.py), CC-BY credit line ONLY on the 2 s end card (28.9-30.9 s), mix peak -6.0 dBFS (sfx.py). No grade needed (style_check 4/5 ungraded).
