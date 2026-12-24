# SETTINGS: C28 RealWinnie_v201

| Setting | Value |
|---|---|
| File | `RealWinnie_v201_60fps_v4.blend` (all textures, fonts and the VO packed), 93.2 MB, md5 0a2ddf430da2b44cf422d8bcc6b7fbb2 (build v33) |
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
| Logo frames | DA KRAS FILMS stencil flat on the dock crate's face f895–960 (sharp, in the foreground with MAIN, Winnie and the soldiers); ink stamp on the page f2646–2760 (end card kept whole in frame to the last frame) |
| Set switches | keyed scene property `setid` (CONSTANT) drives the world HDRI mix and the sun; simple-expression drivers only (no auto-run needed) |
| Credit line (final video) | ONLY on the end card (director rule Dec 24): 44.2–46.0 s = f2653–2760 at 60 fps (1.8 s), small, under the captions (see CREDITS.md); never mid-film |
