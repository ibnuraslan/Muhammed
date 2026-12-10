# PoolDrainTrap_v002: farm render sheet

| Item | Value |
|---|---|
| File | `PoolDrainTrap_v002_60fps.blend` (56 MB): compressed, every image and the VO packed; opens in factory-startup Blender 5.2.2 with no add-ons |
| Engine | Cycles, CPU or GPU |
| Samples | 8 max, adaptive (threshold 0.1, min 6), OpenImageDenoise |
| Light paths | max 4, diffuse 2, glossy 1, transmission 4, transparent 8; **persistent data OFF** (needed: characters, the oxygen mask and the kiosk logo switch visibility per frame) |
| Resolution | 1080 × 1920 at 100 % |
| Frame rate | 60 fps |
| Frame range | **1–2011**, step 1 (33.5 s, built to the client VO) |
| Camera | One camera, `CAM_Film`, no markers, no cuts |
| Motion blur | On, shutter 0.25 |
| Colour | AgX, look "Punchy"; an underwater grade in the compositor (keyed, CPU compositor) |
| Output | PNG sequence, written to `//render/PoolDrainTrap_v002_####.png` |
| Audio | `PoolDrainTrap_v002_VO.mp3` (the client's C10 VO) is packed as a sound strip **starting at frame 31** (0.5 s of the open before the first word). When you encode, put the mp3 at 0.5 s. The optional SFX bed `review/sfx_mix.wav` starts at frame 1 (`review/vo_sfx_mix.wav` = VO + SFX, already aligned). |

## Logo
DA KRAS FILMS:
- **Towel-kiosk sign by the pool:** in full and sharp at frames ~88–205 (about 2 s).
- **Mom's tee in the ending:** large and readable at frames ~1906–2011 (about 1.75 s).

## Test frames before the full job
- **200**: the goggles slipping off (underwater, the heaviest frame, 105 s on a 4-core CPU)
- **1050**: the adults holding him under water
- **1990**: the ending with the logo
