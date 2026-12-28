# ESC-002_v204: "Turn One Year of Steel Into a 1 cm Wire" (v203 + client credit rule of Dec 28)

**Status: built, ending watched by the build session (the rest is the watched v203 picture). ON HOLD until the director re-reviews. Nothing sent to the client.**
Source version `blender/ESC-002_v203/` is untouched.

## What changed from v203
| Client rule (Dec 28, blender/briefs/MASTER_CHECKLIST.md "Credits") | v204 |
|---|---|
| No logo card, end card, white box or "DA KRAS FILMS" title | the 2 s credit end card is removed: the film ends on the final action shot (MAIN beside the spool, arm out, "meter piece left"); 45.7 s, no black tail |
| CC-BY credit = ONE small line over the last 2 s of the final shot | `scripts/credit_line.py`: one line, font 0.008×H (15 px at 1920; 20 px in the 2K), white 55 % opacity, soft shadow, 60 px (at 1920) above the bottom edge, shown 43.7–45.7 s |

Picture, .blend, segments, captions and mix are identical to v203 (the end card was only ever added at assembly, never rendered), so no re-render was needed.
`ESC-002_v204_60fps.blend` = the v203 file (md5 e1ee2976d85bda7c056639a717e31964).

## Files
- `ESC-002_v204_60fps.blend` (packed, frames 1–2742, see SETTINGS.md), `ESC-002_v204_preview.mp4` (540×960 30 fps, VO + SFX + captions + credit line, 45.7 s), `ESC-002_v204_2K.mp4` (1440×2560, 79 MB).
- `ESC-002_v204_VO.mp3`, `segments/`, `CREDITS.md`, `STATUS.md`, `scripts/` (assemble_final.sh: no end card, credit overlay; captions.py: end card removed; credit_line.py new).

## Checks
| Check | Result |
|---|---|
| No end card / logo card / title card | PASS: last frame is the action shot |
| Credit line: one line, 0.008×H, 55 % white, soft shadow, ~60 px from the bottom, last 2 s only | PASS (checked on frames at 43.0 s: absent; 44.2 s and the last frame: present) |
| Audio peak / 4 kHz high-pass mean (checklist) | −6.5 dBFS / −42.3 dB (limit −40 dB) |
| Physical logic (checklist) | the cart is driven with MAIN visible at the wheel (and in the 0:26.5 reaction cut); no water, nothing floating except MAIN in the stylised space beats |
| Rest of the film | unchanged v203 picture, watched start to finish for v203 (see ../ESC-002_v203/README.md) |

## Open question for the director
The DA KRAS FILMS decal printed on the spool flange (an in-scene prop, required by the earlier brief) is still visible in the final shot.
It is not a card or a title, so v204 keeps it. If the new rule covers the prop decal too, removing it means re-rendering the frames where it shows (≈19–22 s and 40–45.7 s).
