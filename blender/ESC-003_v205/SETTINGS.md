# ESC-003 v205: render settings (RenderStreet)

| Setting | Value |
|---|---|
| File | `ESC-003_v205_60fps.blend` (all textures packed) |
| Resolution | 1080 x 1920, 100 % |
| Frame rate | 60 fps |
| Frame range | **1 - 4843** (80.7 s, timed to the client VO; VO strip at f19) |
| Engine | Cycles, CPU or GPU |
| Samples | 64, adaptive (threshold 0.03), OpenImageDenoise |
| Light paths | max 6 bounces (diffuse 3, glossy 3, transmission 6, transparent 12), caustics off |
| Motion blur | on, shutter 0.35 |
| Colour | AgX, look "Punchy", exposure +0.35 |
| Compositor | on, CPU device (highlight outlines by object index) |
| Output | PNG RGB 8-bit to `//render/ESC003_####.png` |
| Audio | sound strip in the sequencer for sync (scratch SFX until the client's VO; replace with the VO) |

Logo (DA KRAS FILMS): wall-top sign plate (approach f1420-1500, large and sharp f1440-1495), boat-tube decal (readable through S7-S11, one-sided).
Measured full-res test frames (4-core CPU): f1 292 s, f2422 620 s, f4843 248 s (see README "Render check").

## Finishing grade (apply in the edit, like the captions and VO)
`grade/ESC-003_v205_finish.cube` (33^3, display-referred sRGB in/out): sigmoidal contrast 5.5 around 0.42 + vibrance 0.12.
The watched preview and the 2K have it applied before the captions (ffmpeg `lut3d`). Apply the same LUT to the RenderStreet PNGs in
the editor (Premiere/Resolve/CapCut all read .cube). With it the film passes style_check 5/5; without it 3/5 (the fixed aqua sky is pale).
Edit timeline: film frames 1-4843 (80.7 s), no end card. One small CC-BY credit line over the last 2 s (see README). Audio peak -6.2 dBFS.
