# ESC-005_v201 render settings (RenderStreet)

| Setting | Value |
|---|---|
| File | `ESC-005_v201_60fps.blend` (all textures packed, factory-startup clean: see README "Render check") |
| Resolution | 1080 × 1920, 100 % |
| Frame rate | 60 fps |
| Frame range | **1 – 4270** (script timing, 71.2 s; retime when the VO lands, see TIMING.md) |
| Engine | Cycles, CPU/GPU, adaptive sampling (max 64, threshold 0.04), OpenImageDenoise |
| Light paths | max 6, diffuse 3, glossy 3, transmission 6, transparent 12, caustics off |
| Simplify | texture limit 2048 |
| Colour | AgX, look "Medium High Contrast", exposure −1.0, compositor NL-K grade (curves, sat 1.15, vignette) |
| Motion blur | off |
| Output | PNG RGB 8-bit, `//render/ESC005_####.png` |
| Camera | one camera (`Camera`), keyed every frame |
| Audio | VO strip in the sequencer once the client VO exists (none yet) |

Logo frames (DA KRAS FILMS): chest print f1–216 (frontal, hook), tower-base plaque f150–230, chest again f2330–2429
and f2440–2490 (concourse button), f3950–4270 (final).

Measured render time per 1080×1920 frame: see README (test frames rendered on the packed file).
