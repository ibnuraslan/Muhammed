# CantBlink_v001: farm render sheet (DRAFT — blocking timing, not yet synced to the client VO)

| Item | Value |
|---|---|
| File | `CantBlink_v001_60fps.blend` (delivered only after the VO retime and a PASS review) |
| Engine | Cycles, CPU or GPU; adaptive sampling, max 64 samples, threshold 0.04, OpenImageDenoise |
| Resolution | 1080 × 1920 at 100 % |
| Frame rate | 60 fps |
| Frame range | **1–2984** at blocking timing (2.4 words/s from 0.3 s); changes when retimed to the VO |
| Camera | One camera (`Cam`); location changes only inside full-frame wipes (ceiling light → OR lamp, anatomy macro, iris push-ins) |
| Motion blur | On, shutter 0.35 (quality bar) |
| Colour | AgX, look "Punchy" |
| Output | PNG sequence to `//render/CantBlink_####.png` |

## Logo frames
DA KRAS FILMS on the back of the laptop lid and on the mug, beat 9 (≈ frames 2700–2984).
