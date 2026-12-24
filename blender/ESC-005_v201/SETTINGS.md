# ESC-005_v201 render settings (RenderStreet)

| Setting | Value |
|---|---|
| File | `ESC-005_v201_60fps.blend` (all textures packed, factory-startup clean: see README "Render check") |
| Resolution | 1080 × 1920, 100 % |
| Frame rate | 60 fps |
| Frame range | **1 – 3647** (60.8 s, retimed to the client VO, see TIMING.md / ESC-005_v201.anchors.json) |
| Engine | Cycles, CPU/GPU, adaptive sampling (max 64, threshold 0.04), OpenImageDenoise |
| Light paths | max 6, diffuse 3, glossy 3, transmission 6, transparent 64 (oak leaf cards need it), caustics off |
| Simplify | texture limit 2048 |
| Colour | AgX, look "Medium High Contrast", exposure −1.0, compositor NL-K grade (curves, sat 1.15, vignette) |
| Motion blur | off |
| Output | PNG RGB 8-bit, `//render/ESC005_####.png` |
| Camera | one camera (`Camera.001`, the scene camera), keyed; v5–v7 add small delta_location fixes |
| Audio | VO strip `VO` in the sequencer (ESC-005_VO.mp3, packed, f1–3633); SFX are mixed in the delivered MP4s |

Logo frames (DA KRAS FILMS, retimed): chest print f1–186 (frontal, hook), tower-base plaque f129–198, chest again
f2074–2187 and f2200–2251 (concourse button), f3376–3647 (final).

Measured render time per 1080×1920 frame (packed v11, factory-startup, 4-core CPU, no GPU): f1 266 s, f1824 320 s,
f3647 284 s. Faster on GPU nodes. See README "Render check".
