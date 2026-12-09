# C17 — The Gorilla Remembered Him After Five Years — scene plan (blocking v1)

Spec: 1080×1920, 60 fps, Cycles, ONE continuous camera (PCHIP path, Track To, level horizon), 3180 frames (53.0 s).
Timing: blocked at 2.4 words/s from 0.3 s (beat starts S1 f19, S2 f569, S3 f844, S4 f1219, S5 f1469, S6 f1969, S7 f2394, S8 f2744, end f3180). Each beat is keyed in its own block for a per-beat retime when the VO arrives.
Board: `review/blocking_board.jpg` (24 blocking stills at 270×480, frame numbers in the captions order:
60,105,180,260,350,520,600,700 / 760,850,1000,1150,1300,1380,1500,1600 / 1700,1850,2050,2250,2600,2880,3060,3180).

## Location (one world, so the camera never cuts)
A jungle clearing with a wooden field-station porch on its west side and a wall of giant tropical leaves to the north.
Poly Haven CC0 plants (calathea, fern, anthurium, pachira, island tree), mud-and-leaves PBR ground, PBR planks, sunny HDRI.
Reunion spot (0,0); the silverback's lane bursts out of the leaf wall at (0,11); the release gap at (7.5,10).

## Cast
- Keeper (young, plaid shirt + jeans) — flashback. Keeper (5 years older, denim shirt, greying) — present. MPFB2, SSS skin, loose MakeHuman garments.
- Gorillas: one sculpt ("Free Gorilla", Filip, CC-BY) rigged by us (armature + IK hands/feet, knuckle-walk and gallop engine with planted contacts) at 5 sizes: silverback, the cold-open silverback, newborn, juvenile (5 yrs), female, kid. Fur (particle hair) + silver saddle come in the polish pass.

## Beats (image · camera · action)
| # | Frames | VO | Image | Camera | Action |
|---|---|---|---|---|---|
| 0 | 1–135 | "He raised the gorilla…" | COLD OPEN: the silverback bursts through leaves and gallops straight at the lens | ground-level (40 cm) rushing backward, 24 mm; speed ramp to 0.25× as the face fills the frame, then a whip-pan left to the porch | leaves explode, dirt kicked by the knuckles |
| 1a | 135–330 | "…from the time it was born…" | newborn gorilla on the young keeper's lap drinking from a bottle he holds | macro on the baby's mouth/eyes (f/2.8, focus on the eye), slides up to his smiling face | baby sucks, blinks, grips; keeper smiles down |
| 1b | 330–470 | "…spent the next five years caring…" | pull back: the porch, the keeper and the logo crate | dolly back + orbit | breathing, head tilt; LOGO (DA KRAS FILMS on the green supply crate) readable 300–420 |
| 1c | 470–569 | "…almost like family." | time-lapse: the sun sweeps over the canopy; down to the keeper walking the jungle path with the juvenile riding on his back | tilt up to the canopy, crane over, down to a side tracking shot | juvenile's hands on his shoulders, walking with arm swing |
| 2 | 569–844 | "Eventually, the gorilla had to be released back into the wild." | the juvenile drops off his back and knuckle-walks into the leaf wall, looks back once; his sad face | side track → low behind the juvenile looking back at him → THROUGH-OBJECT: follow it through the gap in the leaf wall | small wave, sad brows |
| 3 | 844–1219 | "Five years passed… called out for him." | out of the leaves, crane above the canopy (time-lapse sun = five years), drop into the clearing: the older keeper walks in and calls | crane up 13 m, descend, end on a macro of his calling face | hand raised beside his mouth (not touching), mouth open, brows up |
| 4 | 1219–1469 | "A gorilla suddenly appeared and started running straight toward him." | the leaf wall explodes, the silverback charges down the lane | over his shoulder (clear of it) → fast push down the lane to ground level in front of the charging gorilla | gallop with planted knuckles, leaves and dirt flying |
| 5 | 1469–1969 | "For a moment, the man didn't know… about to be attacked." | SLOW MOTION (0.12×): macro of his eyes widening; knuckles slamming the dirt; the gorilla's face; side view of both | macros at f/2.8, then a side two-shot | hands rise palms-out, half step back; the gorilla closes in |
| 6 | 1969–2394 | "But when the gorilla reached him, he wrapped himself around the man…" | the silverback rises on its legs and wraps its arms around him; his hands land on its shoulders; relief, eyes closed, smile | 270° orbit around the embrace | breathing sway, gorilla's head on his shoulder |
| 7 | 2394–2744 | "He even brought other gorillas over…" | it releases him, turns and grunts to the bush; a female and a kid knuckle-walk out and settle beside him | crane up to a wide of the group | he turns, smiles |
| 8 | 2744–3180 | "And when it was time to say goodbye… let him go." | he turns and steps away; the silverback follows and holds his hand, pulling him back; final embrace | low tracking toward him as he leaves, ends on a slow push-in to the gorilla's face over his shoulder, eyes closed | hand-in-hand contact, then hug |

## Quality bar (batch-3 addendum) — how each item is met
- Macro close-ups with DOF f/2.8 on faces/hands (focus object = the camera target), short wides only for geography.
- SSS skin (MPFB enhanced SSS), wet eyes (eye fix + catchlight), PBR planks/ground/plants (Poly Haven CC0).
- Warm sun key, coloured sky fill, a rim light that follows the camera; light volumetric shafts in the clearing (polish pass, preview-tested for speed).
- Motion blur ON (0.35 shutter), speed ramps on the charge (cold open + S5). Note: this overrides STYLE_ANIMATED's "no motion blur / no volumetrics", per the client's newer quality bar.

## Known blocking faults (to fix in the build pass, not yet shown as moving preview)
- 1a: macro frames 180/260 show the keeper's back and miss the baby → camera moves to his front-left; baby pose on lap to be re-staged.
- Older keeper still has dark hair → grey tint; fur not yet on gorillas (plastic look in the board).
- S6/S8 hug: arms are reaching straight out, not wrapping → re-key hands on the shoulder blades / gorilla's back with clearance audits.
- 3060/3180: camera too close behind his shoulder (lens blocker) → pull back and raise.
