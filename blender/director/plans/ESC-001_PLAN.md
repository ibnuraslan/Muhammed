# ESC-001 "Print Every Email Sent in One Day": Final Animation Production Plan
VO: none yet. Timed from the script (166 words, 2.7 words/s, plus 0.4 s per sentence break, so the VO runs 0.00–65.08 s), with a 1.2 s loop tail.
Frames 1–3979 @60 fps (frame = 1 + round(s×60)) · Plan v1 · Status: **AUDITED: PASSED (pass 2)** · Retime with `retime_to_vo.py` when `director/vo/ESC-001_VO.mp3` lands.
Folder `blender/ESC-001_v201`, branch `claude/esc-001-v201`.

## Phase A: research and comprehension
**Fact check.** The script text stays unchanged. All numbers hold, with one soft flag.
| Claim | Check | Verdict |
|---|---|---|
| ~392 billion emails a day | The Radicati *Email Statistics Report 2024–2028* forecasts 392.5 bn/day for 2026 ([exec summary](https://radicati.com/wp/wp-content/uploads/2024/10/Email-Statistics-Report-2024-2028-Executive-Summary.pdf)). Statista/Radicati give 376 bn for 2025 ([Statista](https://www.statista.com/statistics/456500/daily-number-of-emails-worldwide/)). | OK. Note that it is a forecast and counts emails **sent and received**. |
| Close to 2 Mt of paper | An 80 gsm A4 sheet weighs 4.99 g. 392e9 × 5 g = 1.96 Mt. | OK |
| Almost 100,000 trucks at 20 t | 1.96 Mt ÷ 20 t = 98,000 | OK |
| DC to almost Miami | DC–Miami by I‑95 is ~1,700 km. 98,000 trucks × 16.5 m (EU articulated) = 1,617 km, which is "almost" Miami. With 21–23 m US semis the line is 2,060+ km and **passes** Miami. | FLAG (soft): it holds for ~17 m trucks. Do not show a km figure on screen. |
| Over 60,000 years at 5 s each | 392e9 × 5 s = 1.96e12 s = 62,100 years | OK |
| 1 million people, ~23 days | 1.96e12 s ÷ 1e6 = 1.96e6 s = 22.7 days | OK |
| Over 9 trillion new emails | 23 × 392 bn = 9.0 trillion. That is "about 9", so "more than" is borderline (22.7 d × 392.5 bn = 8.9 tn). | FLAG (minor): fine for the VO. Show the on-screen counter as "9,000,000,000,000", not "9,0xx…". |

- **Needed:** MAIN only (no other cast). The characters are MAIN plus instanced static reader figures for the "1 million" beat.
- **Set:** ONE teal-walled print warehouse ("the hall") with five zones. A desk + printer, a pallet bay + floor scale, a dock door
  open onto a sunny truck yard, a painted floor map of the US East Coast, and a back roll-up wall that opens onto an outdoor field of reading desks.
- **Tone:** light and absurd-scale. Comedy comes from MAIN's reactions only, with no side gags.
- **Visually hard:** the 1 million readers (solved with instancing + impostor cards), the time-lapse of "60,000 years" (no aging rig:
  dust, cobwebs, calendar digits, a beard overlay with a fallback), and the DC→Miami line (solved by the floor-map miniature).

## Phase B: creative exploration
| # | Approach | Orig | Clar | Ent | Ret | Emo | Feas | Notes |
|---|---|---|---|---|---|---|---|---|
| 1 | Presenter on a cyan void with floating 3D infographics | 2 | 5 | 2 | 3 | 2 | 5 | Flat. Fails the dense-set rule (VI-137). |
| 2 | Real-world tour: office → highway aerials → globe → stadium of readers | 4 | 4 | 4 | 4 | 3 | 1 | 5+ sets. Aerial highway is too heavy for 4 cores. |
| 3 | **One print hall**: MAIN prints, weighs, loads, walks the floor map, reads, then the walls open on scale reveals | 4 | 5 | 4 | 5 | 4 | 4 | One set, reused zones. Each number gets a physical device. |
**Chosen: 3.** Take approach 1's clarity of diegetic counters and put them into approach 3's set as physical objects (VI-134, VI-115).

## Phase C: visual narrative architecture
- **Hook (0–1.5 s):** extreme close-up of MAIN's face lit by his laptop as his fingertip taps the trackpad. Behind him the router LEDs snap off
  one by one and the laptop shows a red-X Wi‑Fi icon. His eyes go wide. The frame is bright and teal-and-mustard.
- **Primary line:** offline → print → weigh → truck → line of trucks DC→Miami → "half the problem" → MAIN reads alone for 60,000 years →
  1 million readers → 23 days → the door opens on 9 trillion more → back at the laptop, the Reply button untouched.
- **Secondary line / background / DCU:** none (client rule: narrated story only; DCU on hold). Background motion comes only from story machines
  (the printer, the conveyor, trucks, the calendar).
- **Escalation:** desk (1 m) → hall (50 m) → yard (km) → map (1,700 km) → time (60,000 yr) → crowd (1 M) → horizon of paper (9 T).
- **Reveals:** R1 pallets to the horizon (B04). R2 the trucks are miniatures on a floor map (B10). R3 the back wall opens on the 1 M readers (B17).
  R4 the dock door opens on the 9 T paper sea (B22).
- **Anticipation:** the TALLY BOARD (a big LED counter over the dock) appears in B04 and fills at each number. Its "READ" half stays dark until B12 and pays off in B22.
  The dock door is closed in B21 and opens in B22.
- **Callbacks / loop:** B23 returns to the B01 desk and laptop. The final frame matches frame 1's framing, so the loop restarts on "If the internet…" (VI-113).
- **Camera route (one camera, no cuts):** desk A → pull back and pan to the map wall/printer → crane over the pallet bay B → dolly to the scale → whip to
  dock C → rise over the yard → drop through the dock to floor map D (crane up) → glide back to desk A (side 3/4) → pull back through the opening
  back wall to field E → whip to dock C → push-in back to desk A. Every move goes through open air. No walls or bodies cross the lens.
- **Logo:** "DA KRAS FILMS" printed on (1) the cardboard paper box on the desk (B03, 2 s), (2) the **truck door, upper half, the primary read**
  (B06, 14.1–16.7 s, 2.6 s, clear of the caption band), (3) the ream wrappers (texture repeat).

## Beat table (VO phrase → screen). Key action stays in the upper 60% of frame. Captions sit mid-lower.
| B | s start–end | frames | VO phrase | On screen (literal) + camera (new angle ~1 s) | MAIN action (contacts) | Number device | SFX (visible source @frame) |
|---|---|---|---|---|---|---|---|
| 01 | 0.00–1.85 | 1–112 | If the internet suddenly disappeared | ECU face + laptop glow, router behind. Slow push-in, then a 10° arc at f60 to frame the router | fingertip already mid-tap on the trackpad (resting), eyes widen at f45 | router LEDs off + red-X Wi‑Fi icon (rim pulse) | trackpad tap @2, LED click-off ×4 @30–48, laptop error blip @66 |
| 02 | 1.85–5.56 | 112–334 | and every email sent around the world in one day | pull back over his shoulder to the wall world map. Envelope icons stream from every continent into the big office printer. Pan at f220 to a 24 h flip clock flipping to "1 DAY" | turns his head to the map, points at it (point pose, no contact), leans toward the printer | envelope streams + flip clock "1 DAY" | soft whoosh on pull-back @114, envelope flutter on the stream @150–300, flip-clock clack @250 |
| 03 | 5.56–8.52 | 334–512 | had to be printed and delivered by hand, | macro of sheets shooting out of the printer (f334–420). Tilt down to the desk box with the LOGO. Arc around to MAIN | flat palm slides a ream into the logo box (the only grip-like contact: flat palm on top, camera on the hand side) | logo box rim on "hand" | printer whirr + sheet flaps @336–420, ream slide + box thump @450–470 |
| 04 | 8.52–11.48 | 512–690 | you'd need roughly 392 billion sheets of paper, | the output tray stack grows into a tower. The camera cranes UP along it and over a partition: pallets of reams to the far wall (instanced). The TALLY BOARD over the dock rolls up | MAIN looks up along the tower, jaw drop (1.3× shape key) at f600 | TALLY "392,000,000,000 SHEETS" (yellow LED, roll-up digits) | crane whoosh @515, paper riffle as the tower grows @520–600, board digit clatter @610–680 |
| 05 | 11.48–13.70 | 690–823 | weighing close to 2 million tonnes. | dolly to a giant industrial floor scale under a pallet stack. Its needle swings, then an LCD shows the value. Low angle up to MAIN on the platform edge | steps onto the platform (feet only), the platform dips, he windmills his arms once and steadies | scale LCD "2,000,000 t" + neon rim on the scale | footsteps @695/720, platform clunk @725, needle ratchet @735–790 |
| 06 | 14.10–16.70 | 847–1003 | Even if each truck carried 20 tonnes, | whip-pan (motion blur) to dock C: a truck reversed to the door, its trailer filling from a roller conveyor (pallets roll, no hands). Hold-move on the door: **LOGO + stencil "MAX 20 t"** | pats the door with a flat palm (f930), nods | stencil "20 t" neon rim on "20 tonnes" | whip whoosh @848, conveyor roll + pallet thuds @870/900, palm pat @930 |
| 07 | 16.70–19.29 | 1003–1158 | you'd need almost 100,000 fully loaded trucks | crane up and out past the trailer roof: an endless grid of identical trucks in the sunny yard (instances, LOD cards far). Camera pitches down | (off screen; the camera rose from his position) | TALLY repeated as a giant floor-painted "100,000" across the yard + lime glow on the trucks, staggered | rising whoosh @1005, idling-engine bed (visible trucks, low) @1010–1158 |
| 08 | 19.29–21.51 | 1158–1292 | just to move one day's emails. | drop back to the dock. MAIN presses a big green button and the trailer roll-door motors down. A "1 DAY" label on the trailer | fingertip press (point pose on a 10 cm button) | flip clock "1 DAY" seen behind (callback B02) | button click @1200, roll-door rattle @1205–1260, latch clunk @1265 |
| 09 | 21.91–23.76 | 1316–1427 | Park them one behind another, | low ground-level angle: trucks pull into ONE line on a road. They read full-size (f/8, no blur trick). Track alongside | (off screen) | none | engine pass-bys ×3 @1320/1350/1390, air-brake hiss @1415 |
| 10 | 23.76–27.10 | 1427–1627 | and if the traffic jam started in Washington, D.C., | **REVEAL:** crane up. The road is the painted floor map in the hall and the trucks are miniatures. MAIN's grey slide stands beside the DC pin (Capitol mini) | crouches by the DC pin, looks down at the tiny first truck, grins | pin + neon ring + flag "WASHINGTON, D.C." pops on "Washington" | crane whoosh @1430, slide scuff @1470, pin pop @1500 |
| 11 | 27.10–30.43 | 1627–1827 | it could stretch almost all the way to Miami. | the truck line extends south along the I‑95 route (instanced along a curve, glowing yellow trail). The camera tracks top-down beside MAIN walking alongside. A pin + flag "MIAMI" sits just past the line's end, with a small gap = "almost" | walks 6 steps alongside the line, stops at the gap, gestures pinch-small "almost" (no contact) | yellow trail grows, "MIAMI" pin, gap highlighted with a lime bracket | footsteps ×6 @1640–1760, trail grow shimmer = whoosh @1650, pin pop @1790 |
| 12 | 30.83–33.79 | 1851–2029 | But delivering them is only half the problem. | push-in to MAIN, who turns to camera. Rack (f/8) to the TALLY behind: split "DELIVERED ✓ / READ ✗". The left half lights green, the right blinks red | turns, shrugs, holds up an open palm, raises his brows | split board half-lit | body-turn cloth @1860, board segment clunk @1950, red blink buzz (board) @1990 |
| 13 | 34.19–36.79 | 2053–2208 | If one person tried reading every email, | glide back to desk A (side 3/4, a new angle vs B01). MAIN sits. The printer is now a feeder delivering one sheet onto a slanted reading stand. Behind him, the pallet wall | sits (chair contact), reads with hands on the desk edge (resting) | neon rim on the single sheet on "every email" | chair creak @2070, feeder whirr @2100–2200 |
| 14 | 36.79–39.38 | 2208–2364 | spending just five seconds on each one | macro of a desk timer counting 5→0. The feeder swaps the sheet. Arc to his eyes tracking | eyes scan left-right per sheet, lips mouth words | desk timer "0:05" | timer beep at 0 (visible timer) @2290, feeder sheet swap @2300 + @2350 |
| 15 | 39.38–40.49 | 2364–2430 | without ever sleeping, | close side: his eyelids droop, head nods, then he snaps awake. The wall clock hands spin fast behind. The hall stays bright (lit, no night) | yawn → nod → snap upright | spinning clock hands | yawn (on screen, soft) @2370, chair jolt @2410 |
| 16 | 40.49–43.82 | 2430–2630 | they'd still be reading more than 60,000 years later. | slow orbit 90°. Dust layer and cobwebs grow on the desk and printer. A white beard overlay grows. A year-counter flip calendar on the wall races to "60,000 YEARS" | exhausted, eyes half-lidded, still reading. A slow head turn to camera at f2560 | flip calendar "60,000 YEARS" + rim | calendar flip rattle @2440–2560, final clack @2565, feeder whirr continues low |
| 17 | 44.22–47.19 | 2654–2832 | So give the job to one million people. | MAIN stands (beard and dust dissolve back, a reverse time-lapse) and presents to the back wall. It rolls up and the camera pulls back through the opening: rows of desks with identical reader figures to the horizon under blue sky | stands, presents with an open palm toward the field, smiles | TALLY "1,000,000 READERS" on the roll-up wall's top beam | chair push @2660, roll-up wall motor @2700–2790, pull-back whoosh @2720 |
| 18 | 47.59–50.18 | 2856–3012 | Even with all one million reading nonstop, | low dolly between desk rows: heads bob and sheets flip on each desk's feeder (instanced animation offsets). MAIN is tiny, front row | (tiny, among them) | lime glow ripple across the rows, staggered | feeder whirr bed (many, soft) @2860–3012, near paper flips @2900/2950 |
| 19 | 50.18–52.77 | 3012–3167 | it would take them around 23 days | crane up to a giant flip calendar on a frame at the field edge flipping 23 pages. The sun sweeps across the sky (it stays daylight) | MAIN in frame bottom checks the calendar, taps his foot | calendar "23 DAYS" big digits + rim | page flips ×23 (whoosh-flutter) @3020–3150, final page slap @3155 |
| 20 | 52.77–56.10 | 3167–3367 | to finish the emails from just that one day. | push to the front row: the last sheet drops onto a "DONE" pile. MAIN presses a big button and the TALLY "READ ✓" lights green | fingertip button press, fist-pump (no contact) | READ half lights green (pays off B12) | sheet drop @3220, button click @3280, board segment clunk @3290 |
| 21 | 56.50–57.61 | 3391–3458 | And by then... | slow push on MAIN's face as he hears it: the dock door rumbles and starts rising. Whip toward it at f3445 | smile freezes, eyes slide sideways, slow head turn | none (anticipation) | dock door motor rumble @3395, whip whoosh @3445 |
| 22 | 58.01–62.46 | 3482–3749 | more than 9 trillion new emails would already be waiting for them. | door up: mountains of paper reams to the horizon in the sunlit yard where the trucks stood. Crane up and back. The TALLY rolls to 9,000,000,000,000 | MAIN steps into the doorway, small against the mountain, hands on head (on his own head: cup pose, check ray) | TALLY "9,000,000,000,000 NEW" + lime glow on the mountain | door clunk at top @3490, paper avalanche slide (visible) @3560, board digit clatter @3600–3700 |
| 23 | 62.86–65.08 | 3773–3906 | And nobody has even started replying. | whip-push back to desk A: laptop close-up, cursor hovering a big "REPLY" button that stays untouched. Pull to MAIN, who slumps cheek-on-fist (fist on desk, elbow on desk) | slump, defeated blink, then glances at the camera | neon rim on "REPLY" | whip whoosh @3775, chair creak @3820, trackpad tap (no click effect) @3880 |
| tail | 65.08–66.30 | 3906–3979 | (silence) | the push-in settles into frame 1's ECU framing. Router LEDs blink back on, ready to loop | eyes widen (matches f1) | none | LED click-on @3940 |

**MAIN screen share:** on screen in ~89% of the runtime (absent only in B07, B09, and tiny in B18 = 7.0 s of 66.3 s). He is the dominant subject (≥25% of frame) in ~60%.
Hand contacts: 5 kinds, all flat or point: a fingertip resting on the trackpad, a flat palm on a ream (B03), a flat palm pat (B06), two button presses (B08, B20),
and hands on his own head (B22, fallback: arms crossed).

## Phase D: shot cards (fields 1–17, condensed per zone. Timing, VO, action, camera, numbers and SFX are in the beat table above)
**S1 Desk A · B01–B03 (f1–512).** 5 Eyes widen f45, head turn to the map f130, lean-in f300, focus on the box f470. 6–7 None (client rule). 8 Router LEDs,
envelope streams, flip clock, printer sheets. 9 ECU 35 mm → OTS medium → macro printer (f/8) → medium. 10 Push-in → arc → pull-back/pan → tilt → arc.
11 LEDs → map → printer mouth → box logo. 12 Hook question "what happens offline?" plus the streaming envelopes. 13 The tray stack grows: crane up into S2.
15 MAIN rig, a desk with 25+ props (mugs, notes, pens, plant, lamp, keyboard), Poly Haven office props, a printer (Sketchfab CC0 office printer or Kenney + bevel),
a Natural Earth world map texture (public domain), a cardboard box with the logo decal. 16 Trackpad finger rests (Child Of not needed). The ream is pre-placed. In B03 the palm goes
flat on the ream top (`hold_flat_object`) and the ream slides 25 cm on a key while the hand follows; ray-check fingers vs the ream. 17 Mustard tee, chinos, slides throughout.
**S2 Pallet bay B · B04–B05 (f512–823).** 5 Jaw drop at 1.3× f600, windmill-steady f725–760. 8 The tower grows (array modifier count keyed), board digits, scale needle.
9 Vertical crane, then a low-angle 24 mm. 10 Crane up → dolly forward. 11 Tower top → board → LCD. 12 Each new number is physical. 13 Whip-pan right to the dock (S3).
15 Reams (procedural: white box + logo wrapper texture), pallets (Poly Haven/Kenney), floor scale (procedural slab + post + LCD emission).
16 Step-up uses a footstep IK path; arms swing outward ≤60° and elbows bend. 17 The scale and pallets stay in place when revisited from the dock in B12.
**S3 Dock C + yard · B06–B08 (f847–1292).** 5 Proud nod f935, thumbs-free press f1200. 8 Conveyor pallets, the roll-door, idling trucks (exhaust off: keep it clean).
9 Medium on the door (logo upper half) → high crane → medium. 10 Whip → crane up → crane down. 12 Logo + "20 t" read; the grid reveal. 13 Crane down
past the dock lip to floor level, where a road begins (S4). 15 A truck (Sketchfab CC0/CC-BY semi, e.g. "Low-poly semi truck"; credit it), roll-door procedural, conveyor (Kenney).
Yard instancing: ~400 real instances near, an image-card wall far. 16 Palm pat: flat on the door, ray-check ≥0 cm penetration. The button is a 10 cm cylinder at chest height.
**S4 Floor map D · B09–B12 (f1316–2029).** 5 Grin at the DC pin, "almost" pinch at the gap, shrug f1900. 8 Miniature trucks drive into line (follow-path, offsets).
9 Ground-level 35 mm f/8 → top-down crane → side-track top-down → medium push-in. 10 Track → crane up (the REVEAL) → top-down track → push-in.
11 The first truck → DC pin → the yellow trail head → the gap → MAIN's face → board. 12 Scale-flip reveal (miniature). 13 MAIN walks out of frame.
The camera glides back to desk A (S5) along the aisle (open air). 15 Floor-map texture: a stylised East Coast (Natural Earth, PD) with the I‑95 line,
miniature trucks = the same truck mesh scaled 1:150, Capitol dome mini (procedural or CC0). 17 The miniature count is "line-dense" (~600 instances), not 98,000.
**S5 Desk A, the lone reader · B13–B16 (f2053–2630).** 5 Scan eyes ~0.3 s cadence, yawn/nod/snap, exhausted half-lids. 8 Feeder sheets, timer, clock hands,
dust and cobweb growth (a shader mix keyed 0→1), calendar digits. 9 Side 3/4 medium → timer macro → close side → 90° orbit. 12 Escalating time-lapse.
13 He stands and the back wall opens: pull back (S6). 15 Reading stand + feeder (procedural), desk timer, wall clock, flip year-counter. Beard: a
hair-card overlay bound to the head bone, scale keyed. **Fallback if hair looks like clay:** no beard, dust + cobwebs + calendar only.
16 Hands rest on the desk edge. No page-turning (the feeder swaps the sheets). 17 The desk set matches B01 (same props). The dust and beard are fully gone by f2700.
**S6 Field E · B17–B20 (f2654–3367).** 5 Present-to-lens smile, foot tap, fist-pump. 8 Reader instances bob (object-level rotation noise, phase offsets).
The sun moves across the sky (sky rotation in B19 only, staying daylight). 9 Medium → wide pull-back → low dolly between rows → crane → medium front row.
12 The biggest crowd reveal. 13 The whip to the dock door motivates the sound (S7). 15 Readers = ONE static mesh of a seated generic figure
(MAIN rig baked to a seated reading pose, recoloured to grey-blue/white tees so no one reads as a MAIN clone) instanced ~3,000 near + a card field
to the horizon. Desk + mini feeder instanced. 16 Instances carry no hand contacts (hands on the desk). 17 Daylight throughout. The hall interior stays visible behind MAIN.
**S7 Dock C again + Desk A · B21–tail (f3391–3979).** 5 The smile freezes into dread, hands on head, slump, the final glance at the camera. 8 The dock door rises.
A paper-mountain avalanche (a keyed slab slide, no sim). Board digits. 9 Face ECU → whip → wide crane → whip-push → laptop ECU → ECU face (= frame 1).
12 The last reveal plus the loop. 15 Paper mountains = instanced reams on displaced hills (procedural). 16 Hands on head: `cup_hold` on the crown,
checked against the hair cards. **Fallback:** arms crossed. 17 The final frame matches frame 1's camera transform ±2%.

## Phase E: retention and quality audit
**Pass 1**
| Test | Result | Reason |
|---|---|---|
| MUTE | PASS | Every number is a physical device, and MAIN's reactions carry it. |
| CLARITY | PASS | One idea per beat and no side action. |
| PREDICTABILITY | FAIL | B07→B09→B11 are three truck beats in a row and risk sameness. |
| CONTINUITY | FAIL | B15 "without ever sleeping" was drafted with a night window, which breaks daylight and the never-dark rule. |
| PERFORMANCE | PASS | Expression keys every ~0.3 s are listed per beat. |
| PAYOFF | PASS | The TALLY split (B12) pays off in B20/B22. The dock door (B21) opens in B22. The loop returns to the f1 framing. |
| REWATCH | PASS | (1) The flip clock "1 DAY" from B02 reappears behind B08. (2) The miniature trucks in B10 are the same model as the full-size truck in B06. (3) The router LEDs blink back on in the tail. |
| PRODUCTION | FAIL | B14 drafted the sheet "sliding away by itself" (prop-moves-by-itself fault). The B16 beard risks clay hair. |
| ORIGINALITY | PASS | The floor-map miniature and the walls opening on scale are ours. Not copied from the references. |
| NEG / static >1 s | FAIL | B02 (3.7 s, one long phrase) was drafted as a single pull-back. |
| Gates | FAIL | The logo on the truck door was drafted on the lower door, inside the caption band. |
**Fixes applied:** (a) varied the truck beats: B07 high crane, B09 ground-level track, B10 the miniature REVEAL that reframes them, B11 MAIN walking top-down;
(b) B15 now uses spinning wall-clock hands with the hall kept lit, and no night; (c) B13–B14 now have a visible feeder machine that swaps the sheets, and the beard has a
fallback; (d) B02 is split into three moves (pull back f112 → pan to the map f160 → pan to the flip clock f220); (e) the logo moved to the upper half of the truck door
and onto the desk box (upper frame).

**Pass 2:** MUTE PASS · CLARITY PASS · PREDICTABILITY PASS · CONTINUITY PASS · PERFORMANCE PASS · PAYOFF PASS · REWATCH PASS · PRODUCTION PASS
(see the risk list) · ORIGINALITY PASS · NEG PASS (no framing still >1 s, every named object gets a rim or glow on its word) · Gates PASS (frame 1 bright, no hold >2 s,
SFX all visible, logo ≥1.5 s at B06 2.6 s + B03 2 s, hands flat/point only, no gore, facts checked). **STATUS: PASSED.**

## Production notes for the build session
- **Assets (all free, no Tripo):** MAIN rig (claude/c27-fortyfruit-v201 + the hair/skin fix from c32). Poly Haven office props + HDRI-free gradient sky #31B7E8.
  Semi truck: Sketchfab CC0/CC-BY (credit it), or a procedural box truck as fallback. Kenney conveyor/pallets. Natural Earth map texture (PD). Reams, scale, feeder,
  TALLY board, flip clock, calendar, roll-up doors: all procedural. Readers: a baked MAIN pose recoloured. No other cast.
- **Look:** teal hall walls (#4FA9B5), mustard MAIN, white reams with warm logo wrappers, yellow LED board, sun glints on the truck chrome. AgX Punchy + grade per VI-128.
  Run `style_check.py` on the first test frames and on the preview.
- **Render budget:** instancing + far image cards for the trucks (B07), readers (B18) and paper (B22). Cycles at 64–128 spp + OIDN, which should fit ≤120 s/frame on 4 cores.
  Measure B18 and B22 first (the heaviest frames).
- **Risky shots → fallbacks:** B16 beard → dust only. B22 hands on head → arms crossed. B17 reader field cost → a fog-free card horizon at 200 m.
  B10 miniature reveal reads as a toy → keep f/8, add floor-map grid lines and MAIN's slide in frame by f1470.
- **Checks:** clip_scan, limb_check, body_prop_cross (Ream, TruckDoor, Button, Chair), style_check. Watch the whole preview before pushing.
- **Facts to flag to the client (STATUS.md):** 392 bn is Radicati's 2026 forecast for sent+received emails. DC→Miami holds for ~17 m trucks. "More than 9 trillion"
  is ≈9.0 tn, borderline. The script is unchanged.
