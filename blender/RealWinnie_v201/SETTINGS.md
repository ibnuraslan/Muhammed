# SETTINGS: C28 RealWinnie_v201

| Setting | Value |
|---|---|
| File | `RealWinnie_v201_60fps_v5.blend` (all textures, fonts and the VO packed), 92.0 MB, md5 e42a80ff223fdd7170431bc2d6d3b2cd (film build v40, package v41) |
| Resolution | 1080 × 1920, 100 % |
| Frame rate | 60 fps |
| Frame range | **1–2760** (46.0 s; VO 0.00–44.28 s starts at frame 1, loop tail after the last word) |
| Camera | `FilmCam` (scene camera, one continuous camera) |
| Engine | Cycles, CPU or GPU; 48 samples max, adaptive threshold 0.05, OpenImageDenoise |
| Light paths | max 6, diffuse 3, glossy 3, transmission 6, transparent 8, caustics off |
| Simplify | texture limit 2048 px; persistent data on; motion blur off |
| Colour | AgX, look Punchy, exposure +0.35, view curve mapping (display S-curve 0/0 0.2/0.17 0.5/0.53 0.8/0.86 1/1); compositor: outlines (object index), steam wipes, fog glow, grade curve, saturation 1.1 |
| Output | PNG RGB 8-bit, `//render/RealWinnie_####.png` |
| Post grade (final assembly) | apply to the rendered PNG sequence, together with VO/SFX/captions: ffmpeg `curves=all='0/0 0.12/0.10 0.45/0.54 0.8/0.89 1/1'` (display-space contrast/brightness lift; exactly what the preview and 2K carry; style gate PASS 5/5 with it). Blender's view curve acts before the view transform, so this cannot be baked into the .blend exactly |
| Audio | VO strip in the sequencer at frame 1 (sync reference). Final mix = VO + `review/sfx_mix.wav` (SFX on visible actions) |
| Logo frames | NONE (client rule Dec 28: no logo card, end card, white box or title, ever; crate stencil and page stamp removed) |
| Set switches | keyed scene property `setid` (CONSTANT) drives the world HDRI mix and the sun; simple-expression drivers only (no auto-run needed) |
| Credit line (final video) | ONE small line over the last 2 s of the final shot only: 44.0–46.0 s = f2641–2760, white 55 % opacity, soft shadow, ~60 px from the bottom (fontsize ≈0.008×H); never mid-film, never two lines |
