# SETTINGS: C28 RealWinnie_v201

| Setting | Value |
|---|---|
| File | `RealWinnie_v201_60fps.blend` (all textures, fonts and the VO packed) |
| Resolution | 1080 × 1920, 100 % |
| Frame rate | 60 fps |
| Frame range | **1–2760** (46.0 s; VO 0.00–44.28 s starts at frame 1, loop tail after the last word) |
| Camera | `FilmCam` (scene camera, one continuous camera) |
| Engine | Cycles, CPU or GPU; 64 samples max, adaptive threshold 0.04, OpenImageDenoise |
| Light paths | max 6, diffuse 3, glossy 3, transmission 6, transparent 12, caustics off |
| Simplify | texture limit 2048 px; persistent data on; motion blur off |
| Colour | AgX, look Punchy, exposure +0.35; compositor: outlines (object index), fog glow, grade curve, saturation 1.1 |
| Output | PNG RGB 8-bit, `//render/RealWinnie_####.png` |
| Audio | VO strip in the sequencer at frame 1 (sync reference). Final mix = VO + `review/sfx_mix.wav` (SFX on visible actions) |
| Logo frames | DA KRAS FILMS stencil on the dock crate f895–985 (sharp, unobstructed); ink stamp on the page f2646–2760 |
| Credit line (final video) | from (end − 10 s) to (end − 5 s): f2161–2460 at 60 fps, small, under the captions (see CREDITS.md) |
