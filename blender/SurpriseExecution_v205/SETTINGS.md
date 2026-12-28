# SurpriseExecution_v205: render settings (RenderStreet)

| Setting | Value |
|---|---|
| File | `SurpriseExecution_v205_60fps.blend` (all textures packed, compressed) |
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

## End card (v205, 2 s, post-production)
- `scripts/end_card.py LAST_FRAME OUT_DIR 60 3271` makes 60 frames at 30 fps after the last film frame. The last frame softly blurs
  and brightens, and a white card fades in with the Da Kras Films logo and the CC-BY credit line
  ("3d models (cc by): rynnytry, kuutti siitonen, silver shield, loïc"). The credit appears ONLY on this card.
- For the final: render frames 1–3270, run `end_card.py` on the last final-res frame (use N=120 and step 1 at 60 fps), append its
  frames, and pad the mix by 2 s.

## CC-BY credit line (v205; client + MASTER_CHECKLIST, Dec 28 2026). NO logo card, NO end card
- The film ends on its final action shot (f3231–3270: push-in on MAIN's face). There is no logo card, end card or title.
- The CC-BY credit is ONE small line over the LAST 2 s only (52.5–54.5 s): "3d models (cc by): rynnytry, kuutti siitonen,
  silver shield, loïc", Montserrat ExtraBold, font ≈ 0.008×H (15 px at 1920), white at 55 % opacity, soft shadow, ~60 px
  (0.03125×H) above the bottom edge. Post-production like the captions: `scripts/credit_line.py` makes the transparent overlays
  (`credit_540/1080/1440.png`; copies of the 1080 and 1440 ones are in `checks/`), `scripts/assemble_final.sh` lays them over the
  last 2 s.
- For the final: render frames 1–3270, then `assemble_final.sh FRAMES CAPS CREDIT mix.wav OUT.mp4 1080` (frames at 1080 wide).
