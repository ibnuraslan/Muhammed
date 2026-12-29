# WTF-021_v202 "Levitating Objects With Sound" (director full audit + client rules of Dec 28)

**Status: final preview watched start to finish by the build session (all 1035 preview frames on caption pages).
NOT client-approved — director review first. Nothing has been sent to the client.**

Source version: WTF-021_v201 (untouched). Changes are listed point by point in STATUS.md. Files: `WTF-021_v202_60fps.blend`
(packed, 1080×1920, 60 fps, frames 1–2070, VO + SFX strips), `WTF-021_v202_preview.mp4` (540×960), `WTF-021_v202_2K.mp4`,
`WTF-021_v202_VO.mp3`, `segments/` (split render, near-lossless H.264), `scripts/` (rebuild: textures → set → film → package → verify).

## Director audit → fix
| # | Audit point | Fix |
|---|---|---|
| 1 | Hair grey/silver | Hair albedo ×0.22, low sheen/specular: reads near-black in every shot |
| 2 | Logo on the laptop lid | Removed (and the array label is plain); no logo card or end card |
| 3 | Overexposed | −1.62 EV: mean luma 105.6, p2 18 (real blacks), 0 % clipping |
| 4 | Bead far from the array | The bead never leaves the space above the array; 2.6 cm; neon outline when named ("ball", "object", "objects") |
| 5 | 5.5–7 s staring at camera | Open palms near the bead (13 cm, on his side of it) as it drifts; he looks at it |
| 6 | Bead beside his shoulder at the obstacle | Bead 10 cm directly behind (above) the block, over the array; rings widen around the block and close above it |
| 7 | Rings as highlights | Waves subtle, only on the waves lines; no pulse rings; highlights = neon outline of the subject's own silhouette |
| 8 | Static ending | Push-in on MAIN with the bead drifting; credit = one small line (0.008×H, 55 % white) over the last 2 s |

## Checks (on the delivered preview / packed file)
| Check | Result |
|---|---|
| Watched every one of the 1035 preview frames of the final cut (16 caption pages) + every range during the build | done; faults fixed by targeted re-renders (STATUS.md) |
| style_check.py | PASS 5/5 |
| Grade (1035 frames) | mean luma 105.3, p2 18.1, clip 0 %, colourfulness 67.5 |
| Audio | peak −7.0 dBFS, 4 kHz high-pass mean −43.1 dB, SFX only on visible actions |
| Packed file, factory startup | no libraries, nothing missing; camera, 1080×1920, 60 fps, frames 1–2070, VO + SFX strips |
| Credit | one line, 0.008×H, white 55 %, soft shadow, ~60 px from the bottom, last 2 s only; no end card, no logo |

## Known limits (honest list for the director)
1. Ruler crane 21.8–22.9 s: MAIN is at the frame edge/off screen for ~1 s (the ruler + bead at 40 cm is the beat; camera moving).
2. Two fast whips (≈13.6 s and ≈15.3 s) have 1–2 transitional preview frames where his head is outside the frame.
3. The hero macro over the transducers runs ≈1.4 s (9.4–10.8 s), camera gliding throughout.
4. The beam is a stylised device (40 kHz is invisible and inaudible).
5. Hair: near-black now, but the rig's sculpted hair still reads slightly sculpted in full-res close-ups.
