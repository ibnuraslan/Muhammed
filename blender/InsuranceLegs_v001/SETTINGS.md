# InsuranceLegs_v001: farm render sheet (blocking timeline; retime to the client VO before any render)

| Item | Value |
|---|---|
| File | `InsuranceLegs_v001_60fps.blend`: compressed, every image packed. **Not pushed yet**: it is pushed only after the VO retime and a PASS. |
| Engine | Cycles |
| Samples | 20 max, adaptive (threshold 0.06, min 6), OpenImageDenoise |
| Light paths | max 4, diffuse 2, glossy 2, transmission 4, transparent 8, caustics off; persistent data on; volume step rate 4 |
| Resolution | 1080 × 1920 at 100 % |
| Frame rate | 60 fps |
| Frame range | **1–2855** (blocked at 2.4 words/s; changes with the VO retime) |
| Camera | One camera, `CAM_Film`, no markers, no cuts, continuous travel between all sets |
| Motion blur | On for the camera and props (shutter 0.15), off on character meshes |
| Colour | AgX, look "Punchy" |
| Output | PNG sequence to `//render/InsuranceLegs_v001_####.png` |

## Logo
DA KRAS FILMS on the motorcycle's red top case: the back face at about f545–600, then the side with the rider at about f640–720. Also on the agent's mug in the office.

## Test frames
- **150**: the ER gurney
- **680**: the ride, with the logo
- **1800**: the garage, the cooler and the clock
- **2545**: the FRAUD slam
