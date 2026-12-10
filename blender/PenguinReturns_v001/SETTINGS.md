# PenguinReturns_v001: farm render sheet

| Item | Value |
|---|---|
| File | `PenguinReturns_v001_60fps.blend`: compressed and every image packed. It opens in factory-startup Blender 5.2.2 with no add-ons. |
| Engine | Cycles on CPU or GPU: 16 samples, adaptive threshold 0.08 (min 4), OpenImageDenoise, max bounces 3 |
| Resolution | 1080 × 1920 at 100 % |
| Frame rate | 60 fps |
| Frame range | **1–1873**, step 1. That is 31.2 s, synced to the voiceover (29.7 s) plus a 1 s end hold. |
| Camera | One camera, no markers. Clean cuts are baked into the keys. DOF is on, with a keyed focus pull. |
| Motion blur | On (shutter 0.5) |
| Colour | AgX, look "AgX - Punchy" |
| Output | PNG sequence, written to `//render/PenguinReturns_v001_60fps_####.png` |
| Audio | `PenguinReturns_v001_VO.mp3` is packed as a sound strip from frame 1. When you encode at 60 fps, add the VO mp3 and `review/sfx_mix.wav`, both at frame 1. |

## Test frames before the full job
- **1**: the oil-black penguin on the surf rock (macro, DOF)
- **940**: the sunset time-lapse on his face
- **1873**: the ending, with him kneeling and the penguin
