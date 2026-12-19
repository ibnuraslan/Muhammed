# SETTINGS: LicensedIdentity v101

| Setting | Value |
|---|---|
| File | `LicensedIdentity_v101_60fps.blend` (everything packed, VO strip packed) |
| Resolution | 1080 × 1920, 100 % |
| Frame rate | 60 fps |
| **Frame range** | **1 – 6113** (101.88 s, matches the client VO `LicensedIdentity_v101_VO.mp3`) |
| Camera | `CAM` (one camera, Track To `CAM_tgt`, level horizon). 8 camera teleports are hidden inside 4-frame white portal flashes on screens: f 329, 713, 1656, 1811, 1961, 2162, 2510, 5964 |
| Engine | Cycles, CPU or GPU |
| Samples | 64 max, adaptive sampling, noise threshold 0.04 |
| Denoiser | OpenImageDenoise |
| Light paths | max 6, diffuse 3, glossy 3, transmission 6, transparent 12, caustics off |
| Performance | Persistent Data on; Simplify: texture limit 2048 px, subdivision render level 1 |
| Colour | View transform **Standard**, look **Medium High Contrast**, exposure −0.25 |
| Output | PNG, `//frames/LicensedIdentity_v101_####.png` |
| Captions | NOT in the render. Burn them afterwards in the fixed style with `scripts/captions.py` (Montserrat ExtraBold, lowercase, 2–4 words, px = H×0.034, text top at y = H×0.765), timings in `captions.json` / `beats.json` |

**Why Standard and not AgX Punchy:** the client sky colour #2CD3D9 is outside AgX's output gamut (its red channel never drops
below ~147). Standard + Medium High Contrast reproduces #2CD3D9 (edges) and #B8D8E0 (glow) exactly; the world is calibrated
for it (camera rays only; lighting comes from a soft white ambient).

**Per-set culling:** every set object carries render-visibility keys so only the set the camera is in renders (booth, office,
street, apartment, bank, rally). This is intentional; do not "unhide all".

Measured render time: see README "Render check".
