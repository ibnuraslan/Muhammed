# SETTINGS: C28 RealWinnie_v201

| Setting | Value |
|---|---|
| File | `RealWinnie_v201_60fps.blend` (all textures, fonts and the VO packed), 94.1 MB, md5 ef3594d64000e61cbc76c664151cc78d (build v20) |
| Resolution | 1080 × 1920, 100 % |
| Frame rate | 60 fps |
| Frame range | **1–2760** (46.0 s; VO 0.00–44.28 s starts at frame 1, loop tail after the last word) |
| Camera | `FilmCam` (scene camera, one continuous camera) |
| Engine | Cycles, CPU or GPU; 48 samples max, adaptive threshold 0.05, OpenImageDenoise |
| Light paths | max 6, diffuse 3, glossy 3, transmission 6, transparent 8, caustics off |
| Simplify | texture limit 2048 px; persistent data on; motion blur off |
| Colour | AgX, look Punchy, exposure +0.35, view curve mapping (display S-curve 0/0 0.2/0.17 0.5/0.53 0.8/0.86 1/1); compositor: outlines (object index), steam wipes, fog glow, grade curve, saturation 1.1 |
| Output | PNG RGB 8-bit, `//render/RealWinnie_####.png` |
| Audio | VO strip in the sequencer at frame 1 (sync reference). Final mix = VO + `review/sfx_mix.wav` (SFX on visible actions) |
| Logo frames | DA KRAS FILMS stencil on the dock crate f895–985 (sharp, unobstructed); ink stamp on the page f2646–2760 (end card kept whole in frame to the last frame) |
| Set switches | keyed scene property `setid` (CONSTANT) drives the world HDRI mix and the sun; simple-expression drivers only (no auto-run needed) |
| Credit line (final video) | from (end − 10 s) to (end − 5 s): f2161–2460 at 60 fps, small, under the captions (see CREDITS.md) |
