# SETTINGS: WTF007_v207 (WTF-007 "A Live Worm Was Crawling Under Her Eye")

| Setting | Value |
|---|---|
| File | `WTF007_v207_60fps.blend` (everything packed incl. the VO strip; opens with `--factory-startup`, no libraries, no missing images) |
| Resolution | 1080 × 1920, 100 % |
| Frame rate | 60 fps |
| **Frame range** | **1 – 1800** (30.0 s; the VO's last word "mirror" ends at 29.60 s ≈ f1777) |
| Engine | Cycles, CPU or GPU |
| Samples | 64, adaptive (threshold 0.03), OpenImageDenoise |
| Light paths | max 6, diffuse 3, glossy 3, transparent 12, caustics off; SSS method Burley |
| Motion blur | off (plan: every frame sharp) |
| Colour | AgX, look "AgX - Medium High Contrast", exposure −1.75 |
| Compositor | on (highlight outlines by object index: eye f150, mirror f246, worm f344/f714/f776/f925, fly f1078, skin f1196; S-curve, saturation 1.25); compositor device CPU |
| Output | PNG 8-bit RGB → `//render/WTF007_####.png` |
| Camera | `FilmCam` (one camera, keyed every frame; hard reframes are held keys) |
| Logo | DA KRAS FILMS on the clinic wall screen: readable f470–499 and f1431–1534 (two-shots) |

## Audio and captions (not inside the render)
- v205: NO end card. The CC-BY credit is one small line (0.008×H, white 55 %) over the last 2 s (28.0–30.0 s): scripts/credit_v205.py + scripts/assemble_v205.sh.
- The VO is in the sequencer for sync reference only. The finished mix (VO + 56 CC0 SFX cues on visible actions + a quiet room
  tone bed) is `scripts/mix_sfx.py`; captions in the client's fixed style are `scripts/captions.py`; the CC-BY credit line
  (end−10 s … end−5 s only) is `scripts/credit_overlay.py`; `scripts/assemble_preview.sh` composites them.
- For the final: render the PNG frames, then run `assemble_preview.sh` at width 1440 (or 1080) with the same captions and mix.

## Preview
- `WTF007_v207_preview.mp4`: 540×960, 30 fps (every 2nd film frame), 5 spp + OIDN, no motion blur, VO + SFX + captions + credit.
- Measured preview cost on this 4-core cloud CPU: ~10–15 s per frame per 2-thread worker (2 workers ≈ 5–7 s/frame).
- Final-quality frame time (1080×1920, delivered settings, 3 CPU threads under load): f1 440.7 s, f901 467.6 s, f1700 479.9 s (README "Render cost").
