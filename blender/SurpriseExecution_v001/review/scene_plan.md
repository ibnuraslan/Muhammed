# C24 SurpriseExecution_v001: scene plan

The script has 150 words. Blocked at 2.4 words per second from 0.3 s, the last word ends at 62.8 s (frame 3769), so the film runs **frames 1–3810** (63.5 s at 60 fps).
Word frames are in `scripts/vo_words.json` and beat frames in `beats.json`. Each beat is keyed in its own frame block, so it can be retimed per beat when the client VO arrives.
The film uses one continuous camera (`CAM_Film`), 1080×1920, Cycles, with motion blur ON.

## Cast (MPFB, one model each, real MakeHuman garments)
- **Prisoner:** a man of about 35 with short dark hair and stubble, in an orange work jumpsuit (`male_worksuit01`, tinted saturated orange) and boots.
- **Judge:** a man of about 60 with grey hair, in a black suit (`male_elegantsuit01`, tinted black) worn as a robe, seated behind a raised bench.
- **Guards (2):** navy uniforms (`male_casualsuit` tinted navy) with dark caps (Child Of the head bone).

## Sets (two islands, joined by one matched-calendar move)
- **COURT** (x = −30): a raised walnut bench, a brass lamp and a high window with a dust light shaft (volume). On the bench: the gavel and sound block, plus a manila case file with the **DA KRAS FILMS** logo. The prisoner stands at a wooden dock rail. A large paper wall calendar showing MON–FRI hangs on the panelled wall behind the judge.
- **CELL** (origin):
  - deep teal stone walls and a high barred window (night blue, then a gold dawn shaft through volume dust)
  - an iron cot along the back wall and the iron door on the right wall
  - the **same calendar**, larger, pinned on the left wall, with five thick paper day cards MON TUE WED THU FRI whose red headers glow
  - a tin mug on the shelf with the logo

## Beats (frame = film frame at 2.4 wps)

| # | Frames | VO | Image and action | Camera |
|---|---|---|---|---|
| 1a | 1–70 | "The judge told him…" | **Frame 1, already in motion:** a macro of the gavel head coming down. It **slams** onto the block at frame 10: a wood-dust burst, the block jumps and the case-file logo sits sharp beside it. The judge's hand grips the handle, with the black sleeve running off the frame edge. | A macro at f/2.8 with a speed-ramp-style slow settle after the impact. |
| 1b | 70–160 | "…he would be executed" | The prisoner at the dock flinches. A close-up of his face: fear, eyes wide, a swallow. | A **whip pan** (motion-blurred, ≤60°/frame across empty air) from the gavel to his face, then a push-in. |
| 1c | 160–444 | "…sometime the following week, but there was one condition." | The judge leans forward over the bench and speaks (jaw, brows down) and lifts the gavel again. At "following week" (269) the camera rises to the wall calendar MON–FRI behind him. At "one condition" (394) it returns to the judge's narrowed eyes. | An over-the-shoulder orbit from the prisoner to the judge, a crane up to the calendar, then a drop to the judge's eyes. |
| 2 | 444–644 | "The day had to be a complete surprise." | The calendar cards **flip and spin like a slot machine** and land face-down with a "?" back. At "surprise" (619) they slam face-up again. | A fast push **into** the calendar until the paper fills the frame (through-object move). It matches to the identical cell calendar at about 630. |
| 3 | 644–769 | "So the prisoner started thinking." | Pull back off the cell calendar, now glowing on stone, across the cell to the prisoner sitting on the cot edge, elbows on knees. His eyes narrow and flick up to the calendar. | A pull-back and a low arc around the cot through the moonlight and dust. |
| 4 | 769–1344 | "If he survived until Thursday night, then Friday would be the only day left, which meant he would know the execution was coming." | At "Thursday night" (869) the window goes deep night and the THU card glows night-blue. At "Friday" (944) the FRI card blazes gold-red and the other cards dim. At "he would know" (1194) we get a macro of his eyes with the **glowing FRI card reflected in his eyes**. He tilts his head and nods. | An orbit from his profile to the calendar and back, ending in an eye macro (f/2.8). |
| 5 | 1344–1494 | "So Friday couldn't be the day." | The FRI card **bursts into flame and burns away** from the edges: a burn-front shader, flying embers, a flash light and a smoke puff. He smirks. | A push-in to the card with a speed ramp on the ignition (1369). |
| 6 | 1494–1894 | "But once Friday was impossible, surviving until Wednesday night would mean Thursday was the only option." | The scorched gap where FRI was. WED glows at "Wednesday night" (1669). THU blazes at "Thursday" (1769). He stands up and steps toward the wall, pointing a finger at THU (a clear point pose, with the arm in open space). | A slide along the wall card by card, then a turn to him. |
| 7 | 1894–2044 | "That meant Thursday was impossible too." | THU **cracks and shatters**: hand-keyed paper shards blow outward and burn. | A crash push-in, then a quick pull. |
| 8 | 2044–2494 | "Using the same logic, he worked backward through the entire week until there were no possible days left." | A cascade: WED (2169), TUE (2244) and MON (2319) burn one after another, chain-lit by embers. By "no possible days left" (2394) the wall shows only scorch marks and drifting embers, and his face is lit orange. | A fast lateral track down the wall, then a pull back to a wide that includes him. |
| 9 | 2494–2719 | "He became completely convinced that the execution couldn't happen." | He sits back on the cot and **leans back against the wall, hands behind his head**, with a smug smile and a slow breath. The night turns to dawn. | A slow crane down and around to his face. |
| 10 | 2719–3044 | "Then on Wednesday morning, guards suddenly entered his cell and took him away." | At "Wednesday morning" (2769) a gold dawn shaft cuts through the window bars (volume dust). At "guards suddenly entered" (2844) the **iron door BANGS open** (a dust burst and a swing bounce) and two guards stride in. At "took him away" (2969) they **grab his upper arms** (Child Of the arm bones, palms on the sleeves) and haul him up to standing. | A low angle toward the door with a whip on the bang, then a push to the grab. |
| 11 | 3044–3144 | "He was genuinely shocked." | A macro of his face: brows shoot up, eyes wide, mouth open. Each guard's hand on his arm sits at the frame edge with the arm leading to its guard. | A fast push-in to a face macro at f/2.8 with the dawn rim light. |
| 12 | 3144–3394 | "And that was exactly why the judge's condition still worked." | The guards lead him to the door (framed chest-up, so feet slide nowhere). He looks back over his shoulder at the wall. They pass out through the door; we **cut on being led away** (PG: no execution). | A pull back and a turn to the scorched wall as they exit frame right. |
| 13 | 3394–3810 | "By proving to himself that the execution was impossible... he had made it surprising again." | Embers swirl back and the WED card **re-forms** from ash (the burn shader in reverse). At "surprising" (3719) a red **"SURPRISE" ink stamp** slams onto WED (a scale punch and an ink-splat ring). | A slow push-in to the card, a punch-in on the stamp and a hold with drift to the end. |

## Logo (DA KRAS FILMS)
- **Placement 1:** printed on the manila case file beside the gavel block, sharp and readable during frames 1–110 (1.8 s).
- **Placement 2:** on the tin mug on the cell shelf, visible during frames 650–760.

## Quality bar (client, latest)
- **Macros dominate:** the gavel, his eyes with the card reflection, the burning cards, the shocked face and the stamp. Macros use f/2.8 with the focus distance keyed to the subject's empty (focus is tracked, never a blur stretch). Wides use f/5.6+.
- **Skin and eyes:** MPFB ENHANCED_SSS skin, the eye fix with a camera catchlight, and roughness variation.
- **Materials:** procedural PBR wood, stone, iron, paper and brass, with no flat colours. Poly Haven textures where the network allows.
- **Lighting:** a motivated key (window or lamp), a strong rim and a coloured fill (cool night, then warm dawn). Volume dust is confined to the light-shaft boxes.
- **Motion:** every shot moves, motion blur is ON and impacts are speed-ramped (gavel, FRI ignition, THU shatter, door bang, stamp).

## Contact plan (fewest risky hands)
- **Judge:** one right-hand grip on the gavel handle (`grip_object`, Child Of the hand). The other hand rests flat on the bench.
- **Prisoner:**
  - hands on his knees while seated
  - one point gesture at THU, in open space
  - hands behind his head while reclining, hidden between the head and the wall, with the elbows out
  - no prop grips
- **Guards:** each puts one hand on the prisoner's upper arm (a palm on the sleeve, with the IK target Child Of the prisoner's `upperarm01`) and the other hand on his forearm or hanging. They stand on the outside so no arm crosses a body.
- Audits run at blocking: `clip_scan`, `limb_check`, `body_prop_cross` (cot, door, bench) and full-res crops of every hand beat.

## Risks and fallbacks
- If the reclining hands-behind-head pose fails the audit, he reclines with his hands laced on his stomach.
- If the guards' walk-out looks bad, the camera stays chest-up and turns away to the wall early.
- The calendar day names and the "SURPRISE" stamp are story graphics required by the brief. They are the only text besides the logo.
