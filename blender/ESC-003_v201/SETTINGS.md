# ESC-003 v201: render settings (RenderStreet)

| Setting | Value |
|---|---|
| File | `ESC-003_v201_60fps.blend` (all textures packed) |
| Resolution | 1080 x 1920, 100 % |
| Frame rate | 60 fps |
| Frame range | **1 - 5916** (98.6 s; provisional script timing, no VO yet) |
| Engine | Cycles, CPU or GPU |
| Samples | 64, adaptive (threshold 0.03), OpenImageDenoise |
| Light paths | max 6 bounces (diffuse 3, glossy 3, transmission 6, transparent 12), caustics off |
| Motion blur | on, shutter 0.35 |
| Colour | AgX, look "Punchy", exposure +0.35 |
| Compositor | on, CPU device (highlight outlines by object index) |
| Output | PNG RGB 8-bit to `//render/ESC003_####.png` |
| Audio | sound strip in the sequencer for sync (scratch SFX until the client's VO; replace with the VO) |

Logo (DA KRAS FILMS): wall-top sign plate f1560-1650 (~1.5 s, sharp at f1600-1650), boat tube decal f2150-5916 (readable in S7-S11).
Measured render time per test frame: see README "Render check".
