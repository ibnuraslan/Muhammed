# HighwayHouse_v101: farm render sheet

| Item | Value |
|---|---|
| File | `HighwayHouse_v101_60fps.blend`: compressed, every image and the sound packed; opens in factory-startup Blender 5.2.2 with no add-ons |
| Engine | Cycles, CPU or GPU, 128 samples (adaptive, threshold 0.02) + OpenImageDenoise |
| Resolution | 1080 × 1920 at 100 % |
| Frame rate | 60 fps |
| Frame range | **1–2574**, step 1 (42.9 s: the client voiceover plus a 0.5 s held tail) |
| Cameras | 10 cameras switched by timeline markers S1–S10 (hard cuts). Render the scene as is; the markers pick the camera. |
| Motion blur | On, shutter 0.4 |
| Colour | AgX, look "AgX - Very High Contrast", exposure +0.15 (passes `style/style_check.py` 5/5). No compositor (it needs a GPU headless). |
| Output | PNG sequence, written to `//render/HighwayHouse_v101_####.png` |
| Audio | `HighwayHouse_v101_MIX.mp3` (voiceover + synced SFX from the studio CC0 library, 42.9 s) is packed as a sound strip from frame 1. `HighwayHouse_v101_VO.mp3` is the clean voiceover. Mux the mix at frame 1 when you encode at 60 fps. |
| Caches / sims | None. Traffic, construction, rattles and the falling frame are keyframed. |

## Test frames before the full job
- **90**: the opening drone dive (house marooned in the traffic ring)
- **400**: the $200,000 cheque in Benny's hand, Leo behind it
- **700**: the construction time-lapse (embankment rising round the house)
- **1000**: Leo crouch-walking through the concrete pipe
- **1760**: the kitchen, DA KRAS FILMS truck in the window
- **2250**: the packed car driving away
