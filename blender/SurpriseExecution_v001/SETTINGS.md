# SETTINGS: SurpriseExecution_v001 (C24)

| Setting | Value |
|---|---|
| Frame range | **1–3810** (63.5 s at 60 fps). Blocked at 2.4 words/s; it is retimed when the client VO arrives. |
| Resolution | 1080 × 1920 at 100 % |
| Frame rate | 60 fps (fps_base 1.0) |
| Camera | one camera, `CAM_Film`, with no camera markers |
| Engine | Cycles, 64 max samples, adaptive threshold 0.04, OpenImageDenoise, persistent data on |
| Light paths | max 6, diffuse 3, glossy 3, transmission 6, transparent 16, volume 0, caustics off |
| Motion blur | on, shutter 0.5 |
| Colour | AgX, Punchy look |
| Simplify | subdivision render 2, texture limit 2048 |
| Output | PNG, `//render/SurpriseExecution_v001_####.png` |
| VO | none yet: the client VO strip goes at frame 1 after the retime |

## Logo frames
- **Brass nameplate on the judge's desk:** frames 25–116, sharp and readable (1.5 s). It is also visible at 250–290.
- **Mug on the cell shelf:** frames 690–760 and 1290–1340 (small, secondary).

## Render time
To be measured on the packed file (see the README "Render check").
