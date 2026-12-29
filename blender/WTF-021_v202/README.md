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

