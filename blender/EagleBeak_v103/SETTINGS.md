# EagleBeak_v103: farm render sheet

| Item | Value |
|---|---|
| File | `EagleBeak_v103_60fps.blend`: compressed, every image and the VO packed; Blender 5.2.2, no add-ons needed |
| Engine | Cycles (CPU or GPU), 128 samples + denoise |
| Resolution | 1080 × 1920 at 100 % |
| Frame rate | 60 fps |
| Frame range | **1–1735**, step 1 (28.9 s, built directly on the client VO, no retime) |
| Camera | One camera `Cam`, hard cuts baked into its keys at 170, 300, 425, 515, 764, 865, 965, 1160, 1389, 1549 |
| Motion blur | On, shutter 0.5, shutter position **Start** (no ghost of the previous shot on cut frames) |
| Colour | View transform **Standard** (deliberate). The AgX + Punchy look, the S-curve and saturation ×1.3 are done in the compositor (`Grade_v102 (same node group as v102)`) on the 3D render only, then the approved sky gradient (#5CCFF5 top → #0E8FCF bottom) is composited behind it at exact display values (film transparent). **Compositing must stay on.** |
| Output | PNG sequence to `//render/EagleBeak_v103_####.png` |
| Stamp | off |
| Audio | VO packed as strip `VO` (frame 1) |

## Test frames before the full job
- **29**: the bullet shatters the beak front (sky gradient)
- **250**: the meat slides out of the broken beak and falls
- **1**: wide opening, the eagle on the branch against the gradient, tree behind
- **560**: the gloved hand presses the putty ball onto the broken front
- **610**: both gloved index fingers smooth the putty back over the stump
- **820**: CAD screen, model centred
- **1243**: the printed tip seated on the stump
- **1300**: dental glue along the seam
- **1389**: the river: rocks, water, far bank
- **1580**: she tears a strip of trout between the mandibles
