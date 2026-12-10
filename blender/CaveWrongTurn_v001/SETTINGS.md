# CaveWrongTurn_v001: farm render sheet

| Item | Value |
|---|---|
| File | `CaveWrongTurn_v001_60fps.blend` (36 MB, compressed, md5 eadad193…). All images and the VO are packed, there are no linked libraries, and it opens in Blender 5.2.2 with no add-ons. |
| Engine | Cycles, CPU or GPU. 16 samples, adaptive threshold 0.08, OpenImageDenoise. |
| Bounces | max 3 (diffuse 2, glossy 1, transmission 3, transparent 6). Caustics off, Persistent Data on. |
| Resolution | 1080 × 1920 at 100 % |
| Frame rate | 60 fps |
| Frame range | **1–2173**, step 1 (36.2 s, built to the client VO) |
| Camera | `CAM_Film`: one continuous camera, no cuts |
| Motion blur | On, shutter 0.3 |
| Colour | AgX, look "Punchy" |
| Output | PNG sequence, `//render/CaveWrongTurn_v001_####.png` |
| Audio | `CaveWrongTurn_v001_VO.mp3` is packed as sound strip `VO` from frame 1. When you encode at 60 fps, add the VO at frame 1 and `review/sfx_mix.wav` (SFX only, frame-1 aligned) under it. |
| Measured render time | 115 s (f1), 109 s (f300), 33 s (f760), 59 s (f1640), 26 s (f2173) per frame, on a 4-core CPU with no GPU |

## Beats (VO frames, `beats.json`)
| Beat | Frame | Beat | Frame |
|---|---|---|---|
| B1 | 1 | B7 | 1349 |
| B2 | 331 | B8 | 1559 |
| B3 | 468 | B9 | 1737 |
| B4 | 819 | B10 | 1887 |
| B5 | 977 | B11 | 2076 |
| B6 | 1134 | end | 2173 |

## Logo frames
DA KRAS FILMS appears on the rescuers' navy equipment case in the pocket. It is readable full-frame from f1576 to f1706 (more than 2 s). It is hidden from f1899, before the death beat.

## Test frames before the full job
- **1**: the opening face in the tunnel
- **300**: the tunnel crawl (the slowest stretch)
- **760**: the cross-section map
- **1640**: the rescuers hauling, logo case
- **2173**: the final wide
