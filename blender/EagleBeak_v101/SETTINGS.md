# EagleBeak_v101: farm render sheet

| Item | Value |
|---|---|
| File | `EagleBeak_v101_60fps.blend`: compressed, every image packed; opens in factory-startup Blender 5.2.2 with no add-ons |
| Engine | Cycles (CPU or GPU), 128 samples + denoise |
| Resolution | 1080 × 1920 at 100 % |
| Frame rate | 60 fps |
| Frame range | **1–2521**, step 1 (42.0 s, timed from the script at 2.5 words/s; no VO yet) |
| Camera | One camera `Cam`, hard cuts baked into its keys (f259, 781, 1057, 1207, 1315, 1915), no markers |
| Motion blur | On, shutter 0.5 |
| Colour | AgX, look "Punchy", mild S-curve (Use Curves); compositor grade: saturation × 1.3 (CPU compositor) |
| Output | PNG sequence to `//render/EagleBeak_v101_####.png` |
| Audio | none yet; retime to the VO with `blender/pipeline/retime_to_vo.py` and `EagleBeak_v101.anchors.json` |

## Test frames before the full job
- **61**: the bullet clips the beak tip (sky)
- **360**: the meat slips out of the broken beak
- **700**: Adam and Mia behind the exam table
- **900**: putty pressed on the stump (gloved hands)
- **1280**: the replacement tip printing
- **1720**: the printed tip seated on the beak
- **2300**: she eats the fish outdoors
