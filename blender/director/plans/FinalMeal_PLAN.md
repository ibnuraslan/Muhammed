# FIC-002 · The Restaurant That Serves Your Final Meal: Production Plan (FAST format)
VO: client records later. Provisional timing = 2.7 words/s + 0.4 s per sentence break, VO starts at 0.00 s; 132 words → VO ends 56.49 s,
+2.0 s moving tail → **58.49 s, frames 1–3510 @60 fps** (frame = 1 + round(s×60)). Retime with `blender/pipeline/retime_to_vo.py` when
`blender/director/vo/FIC-002_VO.mp3` lands. Folder `blender/FIC-002_v201`. Plan v1 · Status: **AUDITED (pass 2)**.
FAST format: the 17 shot fields are folded into one beat table plus a compact block per beat (framing/move, action/acting, highlight, SFX@frame, build-cheap).

## Phase A: comprehension (fiction, so no external research; real-world details to get right)
- Pure fiction: no real people, places or brands. Accuracy covers everyday details: traffic light (red is the top lamp), an airbag deploying from the steering-wheel hub,
  car safety-glass breaking into small cubes (not shards), police in gloves with a torch, a thermal-paper receipt (header, items, total, footer line).
- Tone: eerie fable with a deadpan twist. No gore: the crash is a light flash, glass cubes and the airbag, then the wreck LATER with the driver seat empty. MAIN is never shown hurt.
- Needed: 4 sets (restaurant counter · daughter's party room · car interior at a red light, blue dusk · the same car as a wreck at the junction with police lights).
  Hero props: blank menu (logo cover), 2 silver cloches, hospital tray with soup, cheap slab birthday cake (×1, reused), plastic fork, receipt, traffic light, airbag.
- **Identity marks on the cake (make "the exact cake" provable):** a crooked pink sugar rose on the left corner and an orange "$4.99" price sticker on the cake board. Both get an outline highlight in B4 AND B9.

### Cast and screen share (MAIN CHARACTER RULE satisfied: MAIN is the lead)
| Role | Rig | Look change (overlay/recolour only) | Screen share |
|---|---|---|---|
| Young man → father (lead) | MAIN | none until B7; then **grey temples + grey streak in moustache** (hair texture mix, keyed at the orbit-wipe) | ~70% |
| Woman beside him (hospital soup) | WOMAN, instance A | **hair recoloured grey-streaked, rugby shirt hue-shifted to lavender knit** so she reads older and frail; never seen after B3 | ~8% |
| Grown daughter | WOMAN, instance B | original look (red/cream rugby shirt) + paper **party hat** (Child Of head, rim on hair). Twenty-odd years have passed, so an adult daughter fits | ~14% |
| Chef | OLDER | white apron overlay; flat cap swapped for a short toque if the cap is separable (fallback: keep the cap and add the apron) | ~10% |
| Party guest ("everyone") | YOUNG | party hat | ~4% |
| Police officer | SECOND | navy uniform recolour of the hoodie, peaked cap (Child Of head), torch in his right fist | ~6% |
Why not the YOUNG rig for the daughter: the script says "she", and YOUNG reads male. Instance A and instance B of WOMAN are separated by hair colour, outfit, a 20-year gap and the set, and the soup woman never leaves the restaurant.

## Phase B: creative exploration (1–5)
| Approach | Idea | Orig | Clar | Ret | Emo | Feas |
|---|---|---|---|---|---|---|
| 1 Literal | Show each sentence in turn: restaurant, party, car, crash, police | 2 | 5 | 3 | 3 | 5 |
| 2 "The receipt that waits" | The receipt sits face-down beside his plate at the counter with a blank footer (B4); the film pays off when the same receipt, now printed, lies on the passenger seat | 4 | 5 | 4 | 4 | 5 |
| 3 "Paper to paper loop" | Open on a blank white menu page in his hands, end on the white receipt filling the lens, so the last frame matches the first | 4 | 4 | 5 | 3 | 5 |
| 4 Countdown in the decor | Clocks and calendars count down | 3 | 3 | 3 | 2 | 3 |
**Chosen: 1 for the spine, plus 2 (the receipt) and 3 (the loop).** Rejected 4: it implies a decorative clock, and clock SFX are banned.

## Phase C: architecture
- **Hook (frame 1):** a macro of MAIN's hands, already mid-motion, opening a teal leather menu. A gold **DA KRAS FILMS** emblem sits on the cover. The pages fan open and they are **blank**.
  The open question: what kind of restaurant has no menu?
- **Primary line:** no menu → the chef serves "your last meal" → hospital soup, tears → cheap cake, laughter → years pass → the party, the exact cake → panic, refusal, hurt, one bite → relief → red light, crash → police → the receipt → FINAL MEAL CONFIRMED.
- **Secondary line / background:** none (client rule: narrated story only, layers 4–5 skipped). Every background element serves the beat on screen: steam rising from the soup, the "HAPPY BIRTHDAY DAD" banner, the red light, the police light.
- **Anticipation threads:** (1) the receipt seeded face-down at f ~1080, paid off at f 3033. (2) The cake marks shown in B4 and matched in B9. (3) Headlights growing in the driver's window behind MAIN's head from f 2700; the viewer sees them before he does.
- **Escalation:** curiosity → shock (soup) → comedy (cake) → calm (years) → joy (party) → dread (the cake again) → social pressure → relief (false release) → impact → cold reveal.
- **Callbacks:** the menu emblem returns as the receipt header; the B4 top-down cake composition is repeated exactly in B9; his laugh in B5 is answered by the guests' laugh at him in B12.
- **Loop:** the final push fills the frame with the white receipt margin, matching frame 1's blank white menu page.
- **DCU:** none (client: on hold, no recurring characters).
- **Camera route (one continuous camera, no cuts):** menu macro → pull-back reveal of the counter → lateral dolly along the counter → rack focus from WOMAN to MAIN → top-down dive onto the cake → snap-tilt to his face →
  **orbit-wipe** round his head (the background swaps from restaurant to living room while his head fills the frame, temples greying) → party coverage → top-down cake match →
  faces → **whip-pan** to the window that lands inside the car → airbag fills the lens → pull back out of the broken passenger window into the later wreck → torch-led descent to the receipt macro.

## Beat table (provisional timing)
| # | VO | s | frames | Framing / camera | Highlight device |
|---|---|---|---|---|---|
| B1 | A mysterious restaurant has no menu. | 0.00–2.22 | 1–134 | ECU of hands + menu, top-front, pull back to medium | gold rim pulse on the blank page (f 70) |
| B2 | You sit down, and the chef brings you the meal you will eat right before you die. | 2.62–8.92 | 158–536 | medium two-shot at the counter, lateral dolly to the chef, push to MCU | outline on the cloche at "meal" (f ~400); glint on the chef's glasses at "die" (f 520) |
| B3 | A young man thinks it's a scam until the woman beside him receives hospital soup and begins crying. | 9.32–15.99 | 560–960 | MCU MAIN, pan to the WOMAN, insert on the tray, rack focus back to MAIN | outline on the soup tray at "hospital soup" (f ~830); tear sparkle (f 920) |
| B4 | His own plate arrives: cheap birthday cake. | 16.39–18.98 | 984–1140 | the cloche lifts, top-down macro dive onto the cake | outline on the cake (f 1060), pulse on the rose and the "$4.99" sticker (f 1090) |
| B5 | He laughs. | 19.38–20.12 | 1164–1208 | snap-tilt up to a low MCU on his face | none (face) |
| B6 | He hates cake. | 20.52–21.63 | 1232–1299 | CU: his finger pushes the plate, grimace | small "no" outline flash on the plate as it slides |
| B7 | For years, nothing happens. | 22.03–23.51 | 1323–1412 | 300° orbit-wipe round his head; set swap + greying | warm-light sweep across the greying temples |
| B8 | Then one night his daughter surprises him with a birthday party. | 23.91–27.99 | 1436–1680 | MCU MAIN on the sofa in a dark room → lights on → widen to the party | outline on the "HAPPY BIRTHDAY DAD" banner (f 1600) |
| B9 | She brings out the exact cake. | 28.39–30.61 | 1704–1837 | follow the daughter in, then the exact B4 top-down match | the same rose + sticker pulses as B4 (f 1790) |
| B10 | He remembers the restaurant and panics. | 31.01–33.23 | 1861–1995 | rack focus from the sticker to his face, push to ECU | cold rim light ramps on his face; sweat glint (f 1960) |
| B11 | He refuses to eat it. | 33.63–35.48 | 2019–2130 | MCU over the cake, palms up | red "no" outline on the offered fork |
| B12 | Everyone laughs. | 35.88–36.62 | 2154–2198 | quick tight push across the daughter and YOUNG | none (faces) |
| B13 | His daughter looks hurt. | 37.02–38.50 | 2222–2311 | CU on the daughter, slow push | none (face; her lowered eyes lead to the plate) |
| B14 | So he takes one tiny bite. | 38.90–41.13 | 2335–2469 | CU: fork pickup from the plate → face | outline on the crumb at "tiny bite" (f 2420) |
| B15 | Nothing happens. | 41.53–42.27 | 2493–2537 | slow drift on his face, one eye opens | none |
| B16 | Relieved, he drives home. | 42.67–44.15 | 2561–2650 | whip-pan to the window (f 2575–2590), lands in the car interior | none (motion) |
| B17 | At a red light, another car crashes into him. | 44.55–47.88 | 2674–2874 | from the passenger seat: MAIN, the windscreen and the driver window behind him | outline on the red lamp (f 2700); headlight bloom grows from f 2700; impact f 2836 |
| B18 | Police later search the wreckage. | 48.28–50.13 | 2898–3009 | the airbag fills the lens, the camera pulls back out of the passenger window, the wreck at night with police lights | torch beam as the pointer |
| B19 | In the passenger seat is the restaurant receipt. | 50.53–53.50 | 3033–3211 | torch-led top-down descent to the receipt on the seat | outline on the receipt (f 3100); header emblem = **logo #2** |
| B20 | Printed at the bottom: FINAL MEAL CONFIRMED. | 53.90–56.49 | 3235–3390 | tilt down the receipt lines, push onto the footer | glow + outline on "FINAL MEAL CONFIRMED" (f 3300) |
| Tail | (none) | 56.49–58.49 | 3390–3510 | continuous slow push until the white margin fills the frame (loop) | police light pulses across the paper |

**Logo:** (1) the gold emblem on the menu cover, readable f 1–95 (1.6 s); the cover starts 15° open and opens slowly. (2) The receipt header, readable f 3060–3230 (2.8 s).
Both sit above the caption band, in the top 55% of frame. The CC-BY credit line runs 48.49–53.49 s only (end −10 s to end −5 s).
**Caption band:** y 55–72% of frame height. The key action (menu, cake, faces, red light, receipt text) is framed in the top 55%. On the receipt, the footer line is set at y ~35–45%.

## Phase D: per beat (SFX are listed only for visible sources, at the frame they happen)
**B1 · f 1–134.** Camera: 35 mm macro, 30 cm, hands in the upper half. Pulls back on an ease-out to reveal the counter, the stool and the pendant lamps (bright teal walls, warm lamps: **never dark**).
The pages fan open (f 1–60) and they are blank. MAIN flips one page and frowns (expression changes at f 70 and f 110). SFX: leather creak f 1, page flip f 45 and f 95, stool creak f 120.
*Build-cheap:* the menu is 3 bevelled planes with a hinge-bone rotation. The hands hold it from below with the fingers visible around the cover edge (Child Of the right hand), so no finger posing reaches the pages.

**B2 · f 158–536.** MAIN shifts on his stool (the literal "you sit down", f 160–220). The camera dollies along the counter to OLDER, who walks out of the kitchen pass carrying a cloche on a tray. He sets one cloche in front of the WOMAN, then one in front of MAIN.
At "die" he leans in over his glasses, and the camera pushes to his MCU. SFX: stool slide f 170, footsteps f 260/290/320/350, tray set-down f 400, cloche set f 430 and f 470.
*Build-cheap:* the cloche is a revolved curve. The tray is Child Of both hands, flat on the palms, with the thumbs on top (no finger wrap). The kitchen pass behind is a back-lit frosted panel with steam cards.

**B3 · f 560–960.** MAIN smirks, rolls his eyes and holds an open palm out to camera ("scam", f 600–700; his hands stay apart). OLDER lifts the WOMAN's cloche (f 760): a beige hospital tray with a lidded plastic soup bowl, a paper cup and a "WARD 4" tray label. Steam rises.
Her smile collapses, her chin trembles and tears well (f 860–960); her hand hovers in front of her mouth without touching. The camera racks focus to MAIN: his smirk freezes. SFX: cloche lift ring f 760, tray scrape f 790, soft sob f 880 (visible on her face).
*Build-cheap:* the tears are 2 glassy drop meshes on a shape-key path plus a wet-eye shine boost. The steam is 3 animated alpha cards, not a smoke sim.

**B4 · f 984–1140.** OLDER lifts MAIN's cloche (f 990). The camera dives to a top-down macro: a garish blue-iced slab cake, "HAPPY BIRTHDAY" piped on it, the crooked pink rose and the "$4.99" sticker.
The **receipt** lies face-down on a small silver dish beside the plate. On a rewatch, its edge shows a blank footer. SFX: cloche lift f 990, plate slide f 1010.
*Build-cheap:* the cake is a bevelled box with sweep-curve piping and a curl-mesh rose. Keep this exact composition as a saved camera keyframe pair for B9.

**B5 · f 1164–1208.** A snap-tilt to a low MCU: a big laugh, head back, then forward, a hand slapping the counter (palm flat, contact on the counter top). SFX: counter slap f 1180.
*Build-cheap:* the laugh comes from shape keys; the body shake is 3 keyed spine-bone oscillations.

**B6 · f 1232–1299.** CU: one index finger pushes the plate away (contact on the rim, camera on his right/hand side), plus a tongue-out grimace. SFX: plate scrape f 1245.
*Build-cheap:* the plate slides on a keyed path with the fingertip snapped to the rim at each key. No grip needed.

**B7 · f 1323–1412.** A 300° orbit at 40 cm round MAIN's head. Between f 1360 and 1375 his head fills ~80% of the frame: swap the restaurant collection for the living-room collection there, and key the grey-temple mix 0→1 over f 1340–1400.
He ends on the sofa, calm, in a room in blue dusk lit by one warm lamp (still readable). SFX: soft camera whoosh f 1330 (motion), sofa creak f 1400.
*Build-cheap:* the swap is a visibility key on the hidden frames. Both sets share the same key-light direction so the cut cannot be seen.

**B8 · f 1436–1680.** The WOMAN-B daughter's finger hits the wall switch (f 1460; contact visible, camera on the switch side). The ceiling string lights pop on. YOUNG pulls a party popper string (f 1490): 12 paper streamers, no confetti spheres.
The daughter throws both arms up (hands apart). MAIN startles, then laughs. The camera widens to the room: banner, 5 balloons tied to a chair, teal walls, blue-night window. SFX: switch click f 1460, popper pop f 1490, streamers rustle f 1500, both cheering f 1510, MAIN's startle laugh f 1560.
*Build-cheap:* the streamers are 12 curve objects with a keyed shrink-wrap fall onto the table, not a cloth sim. The balloons are subdivided spheres on a gentle noise bob.

**B9 · f 1704–1837.** The daughter walks in from the kitchen door carrying the cake on a plate: right hand under the plate (Child Of), left palm flat under the rim. She sets it in front of him (f 1770).
The camera lands on the **exact B4 top-down composition**, and the rose and sticker pulse again. SFX: footsteps f 1710/1740, plate set-down f 1770.
*Build-cheap:* it is the same cake object, relinked. Add one lit candle (flame = emission card, no SFX).

**B10 · f 1861–1995.** Rack focus from the sticker to MAIN's face: his smile drains, his eyes widen, his pupils shrink, a sweat bead runs. The chair scrapes back 10 cm. Expression keys every ~18 frames.
SFX: chair scrape f 1940. *Build-cheap:* the cold rim light is an extra area light keyed 0→60%. The "memory" is carried by the matched cake framing, not a flashback.

**B11 · f 2019–2130.** The daughter holds out a plastic fork. MAIN raises both palms, shakes his head and leans back; his hands stay apart and never cross the fork. SFX: fork tap on the plate edge f 2030.
*Build-cheap:* her fork is Child Of her right fist with the handle wrapped. Only her hand and forearm enter frame from the left.

**B12 · f 2154–2198.** A quick tight push across YOUNG and the daughter, both laughing, heads tilted. Tight framing makes two people read as "everyone". SFX: their laughter f 2155 (faces visible).
*Build-cheap:* both are shape-key laughs plus a shoulder bob.

**B13 · f 2222–2311.** CU on the daughter: her laugh fades, her lips press, her eyes drop to the cake, her party hat tilts, and she lays the fork on the plate (f 2290). SFX: fork set on plate f 2290.
*Build-cheap:* one slow push. Her face acting carries the beat.

**B14 · f 2335–2469.** MAIN picks the fork up from the plate (pickup, not a hand-over; fist round the handle, camera on his right) and takes a crumb-sized bite. The fork stops at his lips and never enters the mouth. He chews with his eyes squeezed shut.
SFX: fork pickup f 2350, fork into icing f 2380, soft chew f 2430–2460. *Build-cheap:* the crumb is a tiny mesh parented to the fork tip and hidden at f 2425.

**B15 · f 2493–2537.** One eye opens, he glances at his hands, then breathes out. The daughter's smile returns (soft focus behind). Slow 5 cm drift. SFX: exhale f 2520 (visible).
*Build-cheap:* none needed; the face and the drift do the work.

**B16 · f 2561–2650.** He smiles, relieved. A whip-pan toward the blue night window (f 2575–2590, motion blur) **lands inside the car**: a passenger-seat view of MAIN driving at ease, with streetlights sliding over the dash (blue dusk, warm streetlights, readable).
SFX: whoosh f 2575 (camera move), engine hum bed f 2590→, indicator clicks f 2620 (indicator lamp visible blinking on the dash).
*Build-cheap:* the whip hides the set swap. Fake the car motion with streetlight emitter cards sliding over the windscreen; the car itself stands still.

**B17 · f 2674–2874.** The car brakes to a stop (f 2680). The red lamp in the windscreen gets an outline (f 2700). He taps the wheel, relaxed. Behind his head, headlights grow in the driver's window (anticipation, f 2700–2830). He turns at f 2820, eyes wide.
**Impact f 2836:** a white bloom peaking at ~85% for 6 frames (silhouettes stay visible, never a blank frame), a camera shake, and ~25 glass cubes bursting outward. The airbag balloons toward the lens (f 2845–2875), hiding MAIN.
SFX: brake squeak f 2680, wheel taps f 2720/2750, approaching engine f 2780→, impact crunch f 2836, glass cubes f 2840–2870, airbag pop f 2845.
*Build-cheap:* the cubes are 25 instanced cubes on keyed outward paths, the airbag is a scaled shape key, and the impact is a camera noise modifier for 15 frames. No injury is ever shown.

**B18 · f 2898–3009.** The airbag fills ~90% of the frame (seams and print are visible, so it is not blank; it stops 15 cm short of the lens). The camera pulls back out through the empty passenger window frame (an opening, not the glass) into a **later** scene:
the car dented (lattice) at the junction, the driver door open, the driver seat empty with the airbag deflated, the front of a police car with its light bar pulsing (visible source). SECOND, capped, walks up with a torch. SFX: footsteps on glass grit f 2940/2970/3000, torch click f 2960.
*Build-cheap:* the deflated airbag is a second shape-key value. The time jump reads from the lighting change (blue/red pulse) plus the officer. The police car is a front clip only, and the light bar is 2 emission boxes on keyed strength.

**B19 · f 3033–3211.** The torch beam sweeps across the passenger seat and stops on a small white receipt. The camera descends top-down to a macro with the text **upright and not mirrored**; the gold DA KRAS FILMS header emblem matches the menu cover. SECOND's gloved hand rests on the door frame at frame top (no grip).
SFX: officer's knee on the seat f 3050, receipt rustle f 3150 (an edge flutter in the breeze through the broken window).
*Build-cheap:* the receipt is a plane with an image texture (made in Blender with text objects baked, or a PNG); check the UV is not flipped by rendering one test frame. The flutter is a simple-deform bend keyed on the corner.

**B20 + Tail · f 3235–3510.** Tilt down the receipt lines: "1 × BIRTHDAY CAKE 4.99", "TOTAL 4.99", "PAID IN FULL", then the footer in bold: **FINAL MEAL CONFIRMED**. It glows and gets an outline at f 3300 and sits at y 35–45%, above the captions.
The push continues through the tail with police-light pulses and the corner fluttering, never static, until the white margin fills the frame at f 3510 (the loop to frame 1). SFX: paper flutter f 3320, faint thermal-paper crinkle f 3450.
*Build-cheap:* one camera path, no new assets.

## Assets (free first; no Tripo spend; all characters from the cast)
Poly Haven: bar stools, pendant lamps, sofa, dining table and chairs, plants, HDRI (blue dusk, interior). Sketchfab CC0/CC-BY: a sedan with an interior (used for both the drive and the wreck), a police car front, a traffic light (else procedural).
Procedural: menu, cloches, hospital tray and bowl, cake, receipt, banner, balloons, streamers, glass cubes, airbag. Credit every CC-BY asset in CREDITS.md.

## Open risks
1. The WOMAN double-cast (soup woman / daughter): keep the recolours strong. Fallback: frame the soup woman in 3/4 profile with her face partly behind steam.
2. The orbit-wipe set swap: if the swap shows, fall back to a push into his dark hair (an occluder wipe) at f 1360–1375.
3. The night car and wreck scenes against style_check: lift them with warm streetlights, teal fill and the police pulse. Test-frame f 2700 and f 3300 early.
4. Hands at f 1460, 1770, 2030, 2350 and 3050: check each in a full-resolution crop. Fallback: frame the hand out and keep the prop motion.
5. Timing is provisional; retime to the real VO.

## Phase E: audit
### Pass 1 (as a first-time viewer, then a rewatcher)
| Test | Result | Reason |
|---|---|---|
| MUTE | PASS | blank menu, soup tears, cake laugh, the matched cake, crash and receipt all read without sound |
| CLARITY | FAIL | the soup woman and the daughter share one rig and might read as the same person |
| PREDICTABILITY | PASS | the false-relief bite and the delayed crash subvert the expected cake-death |
| CONTINUITY | FAIL | B16 originally pushed through the party window to a parked car, so MAIN would be in the room and in the car at once |
| PERFORMANCE | FAIL | B15 "Nothing happens" was planned as a hold, so it risked a static, mannequin read |
| PAYOFF | PASS | the receipt, the cake marks and the blank menu are each opened and resolved |
| REWATCH | PASS | (1) the receipt's blank footer at the counter in B4; (2) "$4.99" on both the cake and the receipt; (3) the menu emblem = the receipt header; (4) the headlights in the window before he turns |
| PRODUCTION | FAIL | the crash's full white flash would make blank frames; the airbag could intersect the camera; the B14 fork hand-over is a contact risk; the B3 hand-to-mouth touch is a contact risk |
| ORIGINALITY | PASS | an original story, paper-to-paper loop and orbit-wipe age change; no reference copying |
| Nine-layer | PASS (layers 4–5 skipped by rule) | every beat has a literal visual, a highlight and moving camera |
| Studio gates | FAIL | the receipt macro could read as a static texture close-up ending (NEG) and its text could mirror |
| NEG | FAIL | the same ending issue |

### Fixes applied
- CLARITY: WOMAN-A gets grey-streaked hair and a lavender knit and never leaves the restaurant; WOMAN-B gets the original outfit and a party hat, and appears only after the 20-year orbit-wipe.
- CONTINUITY: B16 is now a whip-pan that lands inside the moving car (the whip hides the swap).
- PERFORMANCE: B15 now has one eye opening, a glance at his hands, an exhale, the daughter's smile in soft focus and a 5 cm drift.
- PRODUCTION: the flash is capped at 85% for 6 frames; the airbag stops 15 cm short of the lens and the camera retreats; the fork is now picked up from the plate; the WOMAN's hand hovers in front of her mouth without touching.
- NEG/ending: the camera pushes continuously, the receipt corner flutters and the police light pulses across it; the text is upright, with a UV test frame required; the shot ends on the white margin for the loop.

### Pass 2
MUTE PASS · CLARITY PASS · PREDICTABILITY PASS · CONTINUITY PASS · PERFORMANCE PASS (expressions keyed every ~0.3 s, no hold over 1 s) · PAYOFF PASS · REWATCH PASS (4 details) ·
PRODUCTION PASS (4 sets, all simple; no sims; hand contacts limited to 5 staged moments, each with a fallback; ≤120 s/frame expected; one camera, no camera inside meshes) · ORIGINALITY PASS ·
Studio gates PASS (no frames below ~85% white or black, logo 1.6 s + 2.8 s, every SFX has a visible source, no gore, MAIN is the lead at ~70%) · NEG PASS (no static framing over 1 s, streamers are curves not spheres, every named object outlined on its word, a moving ending).
**Verdict: PASSED. Build may start.** Mandatory at build: style_check on f 1, 1100, 1600, 2700, 3300 and the preview; limb_check + body_prop_cross = 0; a full-resolution hand crop at the 5 contact frames.
