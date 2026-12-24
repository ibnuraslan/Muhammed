# SETTINGS: CantBlink_v201 (C25 "She Was Born Without The Ability To Blink")

| Setting | Value |
|---|---|
| File | `CantBlink_v201_60fps.blend` (everything packed incl. the VO strip; opens with factory startup, no external libraries) |
| Resolution | 1080 × 1920, 100 % |
| Frame rate | 60 fps |
| **Frame range** | **1 – 2290** (38.17 s; the VO's last word "instead" ends at 37.52 s ≈ f2252, then the loop tail) |
| Engine | Cycles, CPU or GPU |
| Samples | 96, adaptive (threshold 0.02), OpenImageDenoise |
| Light paths | max 6, diffuse 3, glossy 3, transparent 16 |
| Motion blur | on, shutter 0.5, position START (no blur across camera cuts) |
| Colour | AgX, look "AgX - Medium High Contrast", exposure −1.75 |
| Compositor | on (lime outlines by object index on the sling coil / plaster, fog glow on emissives, S-curve, saturation 1.3, vignette); compositor device CPU |
| Output | PNG 8-bit RGB → `//render/CantBlink_####.png` |
| Camera | `FilmCam` (one camera, keyed every frame; hard cuts are held keys) |

## Audio and captions (not inside the render)
- The VO is in the sequencer for sync reference only. The finished mix (VO + 67 CC0 SFX cues on visible actions + room tone /
  school walla beds) is `scripts/mix_sfx.py`; captions in the client's fixed style are `scripts/captions.py`; the CC-BY credit
  line (end−10 s … end−5 s only) is `scripts/credit_overlay.py`; `scripts/assemble_preview.sh` composites all of them.
- **End card (2 s, post):** `scripts/end_card.py` makes 60 preview frames (f2291–2409 at 30 fps) from the last film frame: soft blur
  plus a white card with the Da Kras Films logo and the CC-BY credit line. The credit line appears ONLY there (assemble with
  `CREDIT=none`; the mix is padded by 2 s). For the final, run `end_card.py` on the last final-res frame and append its frames.
- For the final: render the PNG frames, then run `assemble_preview.sh` at width 1440 (or 1080) with the same captions and mix.

## Preview
- `CantBlink_v201_preview.mp4`: 540×960, 30 fps (every 2nd film frame), 6 spp + OIDN, motion blur, VO + SFX + captions + credit.
- Measured preview cost on this 4-core cloud CPU: 25–33 s per frame per 2-thread worker.
- Final-quality frame time (packed file, CPU, 3 threads): 1055 s for f1201. See README.
