# SETTINGS: PillSkier_v202 (C30 "He Accidentally Took 30 Meth Pills During A War")

| Setting | Value |
|---|---|
| File | `PillSkier_v202_60fps.blend` (94.8 MB, everything packed incl. the VO; opens with factory startup, no external libraries) |
| Resolution | 1080 × 1920, 100 % |
| Frame rate | 60 fps |
| **Frame range** | **1 – 2820** (47.0 s; VO speech ends at 46.46 s = f2789) |
| Engine | Cycles, CPU or GPU |
| Samples | 96, adaptive (threshold 0.02), OpenImageDenoise |
| Light paths | max 6, diffuse 3, glossy 3, transparent 12; caustics off |
| Motion blur | on, shutter 0.5, position START; camera keys held (CONSTANT) on the frame before every reframe, so no blur across a jump |
| Simplify | camera culling + distance culling on the forest instances |
| Colour | AgX, look "AgX - Medium High Contrast", exposure 0.0 (keyed +0.55 through the moonlit night, f1874–1960) |
| Compositor | on (fog glow on emissives, S-curve, vignette); compositor device CPU |
| Output | PNG 8-bit RGB → `//render/PillSkier_####.png` |
| Camera | `FilmCam` (one camera, keyed every frame; DOF focus empty `CamFocus`) |

## Audio and captions (not inside the render)
The VO is in the sequencer for sync reference. The finished mix (VO + CC0 SFX cues on visible actions + wind bed) is built by
`scripts/mix_sfx.py`; captions (client's fixed style) and the 5 s CC-BY credit line (37–42 s) by `scripts/captions.py`, composited by
`scripts/assemble_preview.sh`. For the final: render the PNG frames, then run `assemble_preview.sh` at 1440 or 1080 width with the same mix.

## Logo
- DA KRAS FILMS stencil on the supply crate: fully readable f57–149 (1.53 s).
- DA KRAS FILMS on the ski-plane fuselage (both sides): f2745–2820.

## Measured render time
- Preview (540×960, 4–6 spp + OIDN, motion blur): 20–40 s per frame per 2-thread worker on a 4-core cloud CPU (~13 s/frame overall).
- Final settings test frames at 1080×1920: see README "Render check".
