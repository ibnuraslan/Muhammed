# BulletHitTwice_v003: farm render sheet

| Item | Value |
|---|---|
| File | `BulletHitTwice_v003_60fps.blend` (45 MB, md5 9356973e32306f99e046eb78b603dc91): compressed, every image and the VO packed; opens in factory-startup Blender 5.2.2 with no add-ons |
| Engine | Cycles, CPU or GPU. 9 samples, adaptive (threshold 0.08, min 4), OpenImageDenoise, persistent data on |
| Resolution | 1080 × 1920 at 100 % |
| Frame rate | 60 fps |
| Frame range | **1–2320**, step 1 (38.7 s; synced to the client voiceover) |
| Camera | One camera (`CAM_Film`), no markers. The one cut (to the newspaper room, f1804) is baked into the keys under a white flash. DOF is on. |
| Motion blur | On (shutter 0.3) |
| Colour | AgX, look "AgX - Punchy" |
| Output | PNG sequence, written to `//render/BulletHitTwice_v003_####.png` |
| Audio | `BulletHitTwice_v003_VO.mp3` is packed as a sound strip from frame 1. Add the mp3 at frame 1 when you encode at 60 fps. The SFX bed is `review/sfx_mix.wav` (48 kHz, from frame 1, 12 dB under the VO). |

## Test frames before the full job
- **50**: the bullet past his temple (macro)
- **1015**: the DA KRAS FILMS crate logo, him at the bundle behind it
- **1285**: the blast over his shoulder (the slowest frame: 90 s on a 4-core CPU)
- **1612**: the smash to black (expected: black)
- **1630**: the aftermath, the thin smoke column rising off the stump
- **2200**: the reader and the red-string "?"
