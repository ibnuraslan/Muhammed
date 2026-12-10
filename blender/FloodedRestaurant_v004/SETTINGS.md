# FloodedRestaurant_v004: farm render sheet

| Item | Value |
|---|---|
| File | `FloodedRestaurant_v004_60fps.blend` (48 MB, compressed; every image and the VO packed; opens in factory-startup Blender 5.2.2 with no add-ons) |
| Engine | Cycles, CPU or GPU |
| Samples | 14 max, adaptive (threshold 0.08, min 4), OpenImageDenoise |
| Light paths | max 4, diffuse 1, glossy 1, transmission 4, transparent 8, caustics off; volume step rate 4; persistent data on |
| Resolution | 1080 × 1920 at 100 % |
| Frame rate | 60 fps |
| Frame range | **1–2260**, step 1 (37.7 s: the client VO, 34.9 s of speech, then he walks out to the door and the river wide holds 1.5 s; the last 90 frames are a silent hold past the VO) |
| Camera | One camera, `CAM_Film`, no markers, no cuts |
| Motion blur | On, shutter 0.1 (opens on the frame) |
| Colour | AgX, look "Punchy" |
| Output | PNG sequence, `//render/FloodedRestaurant_v004_####.png` |
| Audio | `FloodedRestaurant_v004_VO.mp3` is packed as a sound strip from frame 1; `review/sfx_mix.wav` (SFX only, 36.17 s) also starts at frame 1. |

## Logo
DA KRAS FILMS, white on the navy sign board on the restaurant's roof edge: readable at about frames 557–641 (exterior reveal, 1.4 s) and in full at the end, frames ~2150–2260 (the wide holds 2170–2260, 1.5 s), with the owner standing at his front door. Hidden during the cross-section.

## Test frames before the full job
- **150**: the owner with the hose, clean water rising (101 s incl. first-frame sync)
- **1300**: the cross-section close-up (85 s)
- **2100**: the end, the sign (34 s)
