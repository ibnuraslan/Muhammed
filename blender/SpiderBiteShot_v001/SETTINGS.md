# SpiderBiteShot_v001: render settings (RenderStreet)

| Setting | Value |
|---|---|
| File | `SpiderBiteShot_v001_60fps.blend` (81 MB, everything packed, opens with `--factory-startup`) |
| Camera | `CAM_Film`, the only camera, with no markers |
| Resolution | 1080 × 1920 at 100 % |
| Frame rate | 60 fps (fps_base 1.0) |
| **Frame range** | **1–2083** (34.7 s, timed to the client's C19 VO; the VO strip starts at frame 1) |
| Output | PNG, `//render/SpiderBiteShot_v001_####.png` |
| Engine | Cycles with 14 adaptive samples (threshold 0.08) and OIDN; motion blur on (shutter 0.5) |
| Look | AgX Punchy, persistent data on |

## Test frames
Full resolution, rendered with the file's own settings on a 4-core CPU with no GPU:

| Frame | Time | Content |
|---|---|---|
| 250 | 99 s | the brush on the spider (macro) |
| 1100 | 96 s | the spider on the actor's hand |
| 1950 | 107 s | the director and the assistant clapping |

## Logo frames
The DA KRAS FILMS logo reads at about f730–805 (the flight case in the ladder wide) and f1640–1720 (the director's chair back).
