# SETTINGS: LicensedIdentity v101

| Setting | Value |
|---|---|
| File | `LicensedIdentity_v101_60fps.blend` (everything packed, VO strip packed) |
| Resolution | 1080 × 1920, 100 % |
| Frame rate | 60 fps |
| **Frame range** | **1 – 6113** (101.88 s, matches the client VO `LicensedIdentity_v101_VO.mp3`) |
| Camera | `CAM` (one camera, Track To `CAM_tgt`, level horizon). 8 camera teleports are hidden inside 4-frame bright portal dissolves (peak 55 %, never a fully white frame): f 329, 713, 1656, 1811, 1961, 2162, 2510, 5964 |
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

**Render check (the packed file, opened with `--factory-startup`, 1080×1920, 64 spp, CPU 4 threads, no GPU):**
frame 1700 (apartment, sofa + laptop) 180 s · frame 5950 (tablet close-up) 71 s. A GPU farm node is many times faster.
0 unpacked images, 0 linked libraries, VO strip packed.

**Post passes baked into this file:** desk clamp (no fingers through the desk), card fit (S16 license grip), step fix (foot slides),
clip fix (hands out of bodies), focus follow (depth of field follows the camera target on every frame, f/5.6–f/16).
