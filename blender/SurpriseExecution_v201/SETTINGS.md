# SurpriseExecution_v201: render settings (RenderStreet)

| Setting | Value |
|---|---|
| File | `SurpriseExecution_v201_60fps.blend` (all textures packed, compressed) |
| Engine | Cycles, CPU or GPU |
| Resolution | 1080 × 1920 (100%) |
| Frame rate | 60 fps |
| **Frame range** | **1 – 3270** (54.5 s; the VO ends at f3245) |
| Samples | 96, adaptive (threshold 0.02), OpenImageDenoise |
| Light paths | max 6, diffuse 3, glossy 3, transparent 16 |
| Motion blur | on, shutter 0.5, position Start (the camera holds on the last frame of every set-up, so no frame mixes two set-ups) |
| Colour | AgX, look "AgX - Medium High Contrast", exposure −0.45 |
| Compositor | on (CPU): highlight outlines by object index, Fog Glow on emissives, RGB curve, saturation 1.05, vignette. Sizes are tuned for 1080 wide. |
| Output | PNG RGB 8-bit, `//render/SurpriseExecution_####.png` |
| Sound | the client VO is in the sequencer for sync reference (the SFX mix is preview-only) |
| Particles | embers (cards THU/WED/TUE/MON) and the stamp puff are particle systems: render from frame 1 (no frame skipping) so their caches stay consistent, or bake them first |
