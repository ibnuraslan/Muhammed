# InsuranceLegs_v001: farm render sheet (retimed to the client VO `InsuranceLegs_v001_VO.mp3`)

| Item | Value |
|---|---|
| File | `InsuranceLegs_v001_60fps.blend`: compressed, every image packed (md5 `f66e63022ed654dc8af2852633a0100e`). VO packed as a sound strip at frame 1. Retime map: `vo_anchors.json` (also `blender/briefs/sync/C14.anchors.json`). |
| Engine | Cycles |
| Samples | 20 max, adaptive (threshold 0.06, min 6), OpenImageDenoise |
| Light paths | max 4, diffuse 2, glossy 2, transmission 4, transparent 8, caustics off; persistent data on; volume step rate 4 |
| Resolution | 1080 × 1920 at 100 % |
| Frame rate | 60 fps |
| Frame range | **1–2371** (39.5 s: VO 38.6 s, last word ends 38.3 s, then a 1.2 s hold on Rick's face) |
| Camera | One camera, `CAM_Film`, no markers, no cuts, continuous travel between all sets |
| Motion blur | On for the camera and props (shutter 0.15), off on character meshes |
| Colour | AgX, look "Punchy" |
| Output | PNG sequence to `//render/InsuranceLegs_v001_####.png` |

## Logo
DA KRAS FILMS on the motorcycle's red top case: the back face at about f419–466, then the side with the rider at about f500–569 (2.5 s in all). Also on the agent's mug in the office (about f1951–2057).

## Test frames
- **112**: the ER gurney
- **371**: the swoop out of the ER window onto the bike
- **534**: the ride, with the logo
- **1100**: Dr. Hale over-the-shoulder on the thermometer
- **1510**: the garage, the cooler and the clock
- **2158**: the FRAUD slam
