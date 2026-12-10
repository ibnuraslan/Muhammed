# BulletHitTwice_v002: farm render sheet

| Item | Value |
|---|---|
| File | `BulletHitTwice_v002_60fps.blend` (35 MB): compressed, every image and the VO packed; opens in factory-startup Blender 5.2.2 with no add-ons |
| Engine | Cycles, CPU or GPU. 9 samples, adaptive (threshold 0.08, min 4), OpenImageDenoise, persistent data on |
| Resolution | 1080 × 1920 at 100 % |
| Frame rate | 60 fps |
| Frame range | **1–2320**, step 1 (38.7 s; synced to the client voiceover) |
| Camera | One camera (`CAM_Film`), no markers. The one cut (to the newspaper room, f1804) is baked into the keys under a white flash. DOF is on. |
| Motion blur | On (shutter 0.3) |
| Colour | AgX, look "AgX - Punchy" |
| Output | PNG sequence, written to `//render/BulletHitTwice_v002_####.png` |
| Audio | `BulletHitTwice_v002_VO.mp3` is packed as a sound strip from frame 1. Add the mp3 at frame 1 when you encode at 60 fps. The SFX bed is `review/sfx_mix.wav` (48 kHz, from frame 1, 12 dB under the VO). |

## Test frames before the full job
- **50**: the bullet past his temple (macro)
- **1015**: the DA KRAS FILMS crate logo
- **1340**: the push through the fire to the bullet (the slowest frame: 109 s on a 4-core CPU)
- **1612**: the smash to black (expected: black)
- **1950**: the 1905 newspaper / the "?" board
