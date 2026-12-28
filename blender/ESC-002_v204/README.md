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

## Audit against the further client rules of Dec 28 (highlights, story order): no change needed
**Highlights: no circles or rings around things.** v204 has no highlight rings or circles. The glowing shapes are the subject itself, not a highlight around it:
the 346 m wire laid round the pitch (0:25.8–0:27.7, "wrap it around an entire football field"), the two chain loops round the equator
(0:36–0:40, "enough to circle earth twice"), the falling/rising wire pieces and the skyward chain. `FlagRing` is the physical clip that
holds the wire on the corner flag (a prop). No rim or outline glow is used, so there is no stray outline either.

**Story order: every shot matches the VO at that moment.** Checked shot by shot against the caption timings:
| VO (caption start) | On screen |
|---|---|
| 0.0 take all the steel produced around the world / 2.2 in one year | MAIN at the pour lever, ladle pour, "1 YEAR OF STEEL" |
| 3.5 melt it down / 4.4 and stretch it / 5.0 into a wire only / 6.0 one centimeter thick | molten trough; MAIN at the die; the 1 cm wire close-up |
| 7.9 you'd end up with / 8.6 roughly three billion / 9.9 kilometers of wire | wire run from the mill into space; Earth + km counter (MAIN in front) |
| 11.6 but instead of making / 12.6 one giant line | the line reaches out across space, MAIN points along it |
| 14.3 cut it into / 14.7 equal pieces / 15.4 and give one piece / 16.5 to every person / 17.4 on earth | ÷ 8.1 billion; the line breaks into beads that rain onto Earth; towns below |
| 18.5 each person would get / 19.4 around 360 meters / 21.0 of steel wire | MAIN at the spool in the stadium, "360 m EACH" |
| 22.3 that's enough for / 23.0 every single person / 24.0 on the planet / 24.6 to take their own piece | cart + pitch; aerial of towns and pitches; MAIN at the flag with his piece |
| 25.8 and wrap it around / 26.8 an entire / 27.5 football field | the wire lights up round the pitch, MAIN drives the lap, "346 m", then "360 m > 346 m IT FITS" |
| 28.9 now take just / 29.5 one centimeter / 30.5 from every person's wire | MAIN at the cutter, the 1 cm piece, MAIN throws it up |
| 31.8 and connect those / 32.7 tiny pieces together | pieces fly up and join into the skyward chain; MAIN points at it |
| 34.3 that alone would / 35.3 stretch for more than / 36.1 80,000 kilometers | space: counter 0 → 80,000 km as the chain wraps Earth (MAIN traces it) |
| 38.0 enough to circle / 38.6 earth twice | ×1 then ×2 AROUND EARTH |
| 39.9 and everyone would / 40.7 still have almost / 41.7 their entire 360 / 43.2 meter piece left | MAIN beside his spool; "360 m LEFT", "359.99 m STILL LEFT"; final shot |
Nothing appears before the VO introduces it. (The stadium is the setting from 0:17; the "÷ 8.1 billion" label lands 0.3 s before "cut it into", on the same sentence.)

## Open question for the director
The DA KRAS FILMS decal printed on the spool flange (an in-scene prop, required by the earlier brief) is still visible in the final shot.
It is not a card or a title, so v204 keeps it. If the rule covers the prop decal too, removing it means re-rendering the frames where it shows (≈19–22 s and 40–45.7 s).
