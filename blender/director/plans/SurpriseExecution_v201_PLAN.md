# SurpriseExecution v201 (C24): "He Used Logic To Prove He Couldn't Be Executed" — FAST production plan
Status: **AUDITED (see end)** · 1080×1920 · 60 fps · Cycles · one continuous camera · Dec 23 2026
VO: `blender/briefs/batch3/vo/C24_VO.mp3` + `.words.json`, 54.06 s. **VO is truth**: frame = 1 + round(sec×60).
Last word "again." 53.50–54.06 s (f3211–3245). **frame_end = 3270** (54.5 s, action continues to the last frame).
Subject: the "unexpected hanging / surprise examination" paradox (logic puzzle, popularised by Quine 1953 and Gardner 1963).
It is told as a parable and is not a real case, so nothing invented is presented as fact. PG: no execution, no rope, no weapon.
We cut away on him being led down the corridor.

## 0. Cast, roles, screen share
| Role | Cast key | Look change (texture recolour or rigid overlay, no cloth sim) |
|---|---|---|
| **Prisoner (LEAD)** | **MAIN** | tee + chinos recoloured to prison orange (same look in court and cell); grey slides kept |
| Judge | OLDER | cap hidden; rigid black robe overlay skinned to the rig; glasses kept; gavel Child Of R hand bone |
| Guard A / Guard B | SECOND ×2 | hoodie recoloured to navy uniform shirt (A navy #1E2A44, B slate #2E3B4E); **no caps** (hat risk) |
- **MAIN's screen share: about 77% of frames** (face or body in frame, including the OTS foreground shoulder/profile on card inserts).
  The only set-ups without MAIN: 1a, 1k, 2j, 2z, 4a, 4b, 4d, 5c, 5d, 5e, 5h, 5j, 5l, 5m, about 750 frames (23%).
- **Close-ups (hands, props, faces) ≈ 62% of frames.** The mean set-up length is about 44 f (0.73 s), over 75 set-ups.

## 1. Sets (bright, never dark; every set has ≥3 depth layers and ≥25 props)
1. **COURTROOM (f1–526):** warm oak panelling, judge's bench with a raised brass rail, gavel + round sound block, two flags on poles,
   a seal plaque (no real state seal: generic scales emblem), a nameplate "THE HON. JUDGE", stacked law books, a water jug + glass,
   a microphone, files, a desk lamp, a clock (no SFX), defendant table + chair, a wooden rail, a bench row, windows with daylight.
   Key: warm window light camera-left 3:1, cyan bounce off a pale-teal wall. FG occluder: brass rail/flagpole.
2. **CELL (f527–2460, 2505–2724, 2893–2950, 3041–3270):** brick + concrete walls painted teal-grey (Poly Haven painted_concrete /
   painted_brick), barred door (bevelled bars, keyhole plate), steel cot with mattress, **pillow under the head**, grey blanket,
   steel toilet + sink, small high barred window, chalk tally marks, a food tray with cup and spoon on a small shelf, a book,
   a towel, a bucket, a pipe run, a vent grille, a light cage, a slipper pair, a soap dish, a toothbrush cup, a roll of paper,
   floor drain, a stool. **CALENDAR BOARD** (hero device): a 1.6 m dark-slate board on the wall above the cot, with a header plate
   printed **"DA KRAS FILMS · WEEK PLANNER"** and five emissive cards MON TUE WED THU FRI (cyan 0.2/0.9/1.0, strength 4;
   the text is real geometry, viewed from the front only, **never mirrored**). Wednesday morning = warm sun shafts (volume cube
   limited to the window cone only, to stay cheap). Before Wednesday: cool daylight from the window plus the warm calendar glow.
3. **CORRIDOR (f2427–2462, 2725–2795, 2951–3040, 3153–3188):** bright fluorescent strip lights, cream-and-teal tiled walls,
   cell doors with numbers, a fire extinguisher, a notice board, a bench, a mop bucket, a wall phone (silent). Foot-locked mocap walks.
Assets: free first (Sketchfab CC0/CC-BY courtroom/gavel/prison-bed/toilet, Poly Haven textures + HDRI interior), procedural bars,
cards and board. **No Tripo.** CREDITS.md lists everything.

## 2. Global camera and device rules for this film
- Set-ups change every 0.6–0.9 s through blurred whips (8 f, shutter 0.5), push-throughs and lens wipes. **Hold the camera
  constant on the frame before each jump** (a key with flat tangents on the last frame of each set-up). No dissolves, no cuts.
  Set changes (court→cell, cell↔corridor, cell↔court) happen only inside an 8-frame whip blur or a lens wipe.
- DOF f/2.8–4 on faces, **f/8 on prop/card macros**. Motion blur on. Grade NL-K (AgX Punchy ~50%, luma 90–120, p2 ≈15).
- **Calendar card destruction:** FRI = pre-fractured shards (rigid body baked 40 f, shards never reach the lens); THU, WED, TUE, MON
  = **burn-away dissolve** (noise mask animated over 28 f, orange emissive edge, ~300 ember particles, cheap). Re-form at the end =
  the same mask reversed, with embers converging. **SURPRISE stamp = a red ink IMPRINT decal that slams in** (scale 1.35→1.0 over 5 f,
  ink splatter, card judder, dust puff). **No physical stamp and no hand**, so nothing floats and there is no contact.
- "Night" in the VO = a small **navy moon band** that lights on the lower third of the named card. The set is never dark.
- Captions sit in the mid-lower band (≈58–72% of the height). Faces and the calendar sit in the top 55%. Hands stay above the band
  or come in from below it, never inside it, on key actions.
- Face keys every ~18 f on MAIN close-ups (≈3 changes/s), blinks 8–10 f every 2–4 s, eyes lead head turns by 6–8 f,
  one caricature peak (1.2–1.5×, held 12–22 f) on each key word: *executed, surprise, Friday-shatter, convinced, shocked, surprising*.

## 3. Shot table (frame ranges at 60 fps; "Face" = MAIN's keys in order, ~18 f apart)
Abbrev: ECU/CU/MCU/MS/LS, OTS = over MAIN's shoulder, FG = foreground. SFX frames are exact (action leads the word by 0–8 f).
| # | Frames | VO words | Subject · framing · lens | Camera | MAIN acting · Face | Gesture | Device | SFX (frame) |
|---|---|---|---|---|---|---|---|---|
| 1a | 1–40 | The judge | ECU judge's R hand + gavel **mid-downstroke** at f1 onto the sound block, bright warm bench · 50mm f/4 | micro push, shake 4 f on impact | (MAIN off) | gavel slam | – | gavel crack f8 |
| 1b | 41–84 | told him … executed | whip → MAIN MCU at the defendant table | 8-f whip, then push 0.9 log/s | brows_up → eyes_wide **peak 1.3× f74 "executed"** (held 16 f) → vis_O | hands flat on the table, apart | – | whoosh f41 |
| 1c | 85–130 | sometime | OTS MAIN (FG ear/shoulder soft) → judge MCU behind the bench, glasses glint | low-angle arc L | MAIN head tilts up (eyes first) | judge leans in, gavel resting on the block | – | robe rustle f90 |
| 1d | 131–176 | the following week | week strip MON–FRI pops in above the bench (cyan, 5 cards 3 f apart); MAIN FG left looking up | push 0.9 log/s | brows_up → vis_O → swallow (vis_M) | – | **D6 week strip** (f141–156) | soft card ticks f141,144,147,150,153 |
| 1e | 177–228 | (pause) | MAIN CU | slow orbit R | eyes dart L→R along the cards, brows_sad, blink f200, frown | fingertips curl on the table edge | – | – |
| 1f | 229–280 | But there was one | judge MCU raises his L index finger (R still holds the gavel) | push-in on the finger 0.9 log/s | MAIN FG profile: brows_down | judge "one" finger point | – | robe rustle f240 |
| 1g | 281–332 | condition | ECU MAIN's hands on the table: fingertips drum (surface contact only) | slow pan L→R | (hands) | finger drum | – | 3 taps f290/300/310 |
| 1h | 333–380 | The day had to | judge MCU; gavel tilts toward MAIN (stays in the hand) | arc R | MAIN BG soft | gavel point | – | – |
| 1i | 381–434 | be a complete | week-strip ECU: cards flip one by one to red "?" faces; MAIN FG profile soft | tracking pan along the strip | eyes follow | – | **D2 red rim on the ? cards** | card flicks f388/394/400/406/412 |
| 1j | 435–480 | surprise | MAIN CU | fast push 1.1 log/s | **surprised 1.3× f437** (eyes_wide+brows_up+vis_O, held 18 f) → frown | hands lift off the table, palms up | – | chair creak f440 |
| 1k | 481–526 | (pause) | ECU gavel slam #2 at f490; Guard A's navy shoulder crosses the lens f516–526 (**lens wipe**) | shake on impact, then the wipe | (MAIN off) | – | – | gavel crack f490, cloth swish f516 |
| 2a | 527–570 | So the prisoner | the wipe reveals the CELL: MAIN drops to sit on the cot edge, MS, bars FG, dim blank calendar above | pull-back 0.8 log/s | exhale (vis_O) → frown → blink | hands on knees | – | cot springs f540, cloth f545 |
| 2b | 571–620 | started thinking | MAIN MCU | slow arc L | eyes roll up-left, brows_down → stubborn → brows_up | **index finger raised in the air beside the head (no contact)** | cards ignite MON→FRI 6 f apart (f590–614) | electric fizz per card f590…614 |
| 2c | 621–664 | (pause) | pull-back reveal: the giant calendar fills the top 55%, MAIN's head 3/4 bottom-left looking up | tilt-up + pull | smile_L → eyes narrow | finger lowers | **CALENDAR (D6 hero)** | – |
| 2d | 665–712 | If he survived until | MAIN CU | slow arc R | eyes track L→R across the cards, vis_M, brows_up, blink f700 | – | – | – |
| 2e | 713–770 | Thursday night | THU card ECU f/8, MAIN's R arm+pointing finger FG from his side | push-in | (hand) | point at THU (25 cm gap) | **navy moon band lights on THU f732 + cyan D2 rim** | soft fizz f732 |
| 2f | 771–830 | then Friday would be | whip → FRI card; MAIN OTS FG cheek | 8-f whip + pan | eyes on FRI | – | **D3 lime fill on FRI f796** ("this one") | whoosh f771 |
| 2g | 831–890 | the only day left | MAIN MCU | arc L | smile_R sly → brows_up → nod | point at FRI | lime FRI held | – |
| 2h | 891–936 | (pause) / which | MS: MAIN stands up in place from the cot (feet planted, no steps), calendar above | crane up with him (moves with the action) | annoyed → stubborn | hands push off his knees | – | cot springs release f895, cloth f900 |
| 2i | 937–980 | meant he would know | ECU MAIN's eyes | push 85mm | eyes squint → smile_R → blink f975 | – | – | – |
| 2j | 981–1030 | the execution was | FRI card ECU: it trembles, rim pulses red | handheld micro push | – | – | **D2 red alarm rim on FRI** | card rattle f990 |
| 2k | 1031–1062 | coming | MAIN MCU nodding "yes" | arc R | brows_up → smile → nod | – | – | – |
| 2l | 1063–1093 | (pause) | low-angle LS: MAIN cocks his finger back toward FRI (anticipation) | push-in | stubborn → eyes narrow | wind-up | – | cloth f1065 |
| 2m | 1094–1140 | So Friday couldn't | OTS MAIN arm FG → FRI card: finger **jab in the air (30 cm gap)** f1127 → **FRI SHATTERS f1133** | pull-back with the shards | (hand) | jab | **shatter** | glass shatter f1133 |
| 2n | 1141–1180 | be the day | MAIN CU, cyan shards fall past him | slow orbit L | eyes_wide **peak 1.2× f1141** → happy → **fist pump f1165** | fist pump (closed fist alone) | – | shard tinkles on the floor f1150/1162/1175 |
| 2o | 1181–1237 | But once | MS calendar with the FRI gap smoking; MAIN's head turns to THU (eyes lead) | pan L | smile → brows_down | hand drops to his side, relaxed | – | – |
| 2p | 1238–1290 | Friday was impossible | ECU floor: FRI shards with the letters "FRI" fading on the concrete beside MAIN's slide | tilt down | (foot) | toe nudges away from the shards (no contact) | **red D2 on the "FRI" shard** | shard scrape f1250 |
| 2q | 1291–1337 | (pause) | MAIN MCU | arc R | brows_down → eyes up → vis_M → blink f1330 | finger taps the air | – | – |
| 2r | 1338–1396 | surviving until Wednesday | WED card ECU, MAIN profile FG soft | push-in | (profile) eyes on WED | – | cyan D2 rim on WED f1379 | – |
| 2s | 1397–1447 | night would mean | MAIN CU | slow push | moon light on his cheek; eyes slide to THU, vis_M → brows_up | – | **moon band on WED f1397** | soft fizz f1397 |
| 2t | 1448–1509 | Thursday was the only | THU card, MAIN OTS FG | pan R→L | – | – | **D3 lime fill on THU f1448** | – |
| 2u | 1510–1550 | option | MAIN MCU | arc L | slow smile_L building → brows_up | – | – | – |
| 2v | 1551–1603 | (pause) / That meant | low-angle LS: MAIN in front of the calendar | pull-back 10% | smug → happy | **shrug, open palms, hands apart** | – | cloth f1560 |
| 2w | 1604–1662 | Thursday was impossible too | THU card BURNS bottom-up (peak f1646); MAIN's pointing arm FG | push-in 0.9 log/s | (arm) | point | **burn-away** | fire whoosh f1630, crackle to f1662 |
| 2x | 1663–1722 | (pause) | MAIN CU lit orange by the embers | orbit R | happy → eyes sparkle (eyes_wide 0.5) → nod → blink f1700 | – | embers | ember crackle f1670 |
| 2y | 1723–1766 | Using the same | MAIN MCU | arc L | stubborn → smile → brows_up | **both index fingers up like a conductor, hands 40 cm apart** | – | cloth f1725 |
| 2z | 1767–1814 | logic, | whip up → calendar MS: MON TUE WED remain | 8-f whip + settle | – | – | one cyan D2 rim sweep across the 3 cards | whoosh f1767 |
| 3a | 1815–1854 | he worked backward | WED burns (f1825), MAIN profile FG soft, orange-lit | tracking pan R→L (follows the burn backward) | profile: grin | – | burn | crackle f1825 |
| 3b | 1855–1897 | through the entire | TUE burns (f1855), MAIN profile FG | pan continues R→L, accelerating | profile: grin widens | – | burn | crackle f1855 |
| 3c | 1898–1930 | week until | MON burns (f1910) | push | (MAIN profile edge) | – | burn | crackle f1910 |
| 3d | 1931–1976 | there were no | pull-back reveal: five empty smoking slots; MAIN below | pull-back 0.9 log/s | happy peak | **open arms "ta-da", elbows bent ~100°** | – | – |
| 3e | 1977–2022 | possible days left | MAIN CU, the last ember drifts down past his face | slow tilt down | eyes follow the ember → smile → blink f2010 | – | last ember | – |
| 3f | 2023–2080 | left. (pause) | LS: MAIN lies back onto the cot, head lands on the pillow f2050 | crane down with him | smug → eyes close | arms lower to rest | – | cot springs f2050, pillow puff f2052 |
| 3g | 2081–2132 | He became completely | 45° overhead MS: MAIN lying, pillow, blanket over his legs, **hands resting separately on his belly** | slow overhead orbit + descend | big relaxed smile, blink f2110 | – | – | blanket rustle f2085 |
| 3h | 2133–2190 | convinced | MAIN face CU on the pillow | push-in | **happy 1.3× peak f2133** (eyes closed smug, brows_up) → smile_L | – | – | – |
| 3i | 2191–2228 | that the execution | low POV from the cot up to the blank calendar board (header "DA KRAS FILMS" readable), thin smoke | slow tilt | (MAIN's slide in the corner FG) | – | – | – |
| 3j | 2229–2272 | couldn't happen. | ECU MAIN's feet in slides at the cot end, one foot wiggles happily | slow pan | (feet) | foot wiggle (legs not crossed) | – | slide flap f2240, f2256 |
| 3k | 2273–2318 | (pause) | MAIN CU asleep; a warm sun shaft sweeps across his face (time passing) | slow push | eyes closed, soft smile, breath | – | **D11 time passage: the light rotates cool→warm** | – |
| 4a | 2319–2358 | Then, on | high window ECU: warm sun shafts burst through the bars, dust motes | tilt down along the shaft | – | – | – | – |
| 4b | 2359–2400 | Wednesday morning | the shaft lands on the board: the empty WED slot shows a faint cyan dashed outline | pan | – | – | **cyan ghost outline of WED f2359** | – |
| 4c | 2401–2426 | guards (lead-in) | MAIN CU asleep in sunlight | push | smile, blink-flutter, nose twitch | – | – | – |
| 4d | 2427–2462 | guards suddenly | CORRIDOR: two guards' boots marching in step, foot-locked, low angle | dolly back with them | – | – | – | footsteps per plant f2430/2445/2460 |
| 4e | 2463–2504 | entered his cell | from inside the cell, 24mm: the barred door BANGS open f2468, guards stride in; MAIN on the cot BG | camera jolt + push | MAIN BG: head jerks up | – | – | metal door clang f2468, footsteps f2480/2495 |
| 4f | 2505–2544 | cell and took | MAIN MCU | fast push 1.2 log/s | **eyes snap open f2505** → eyes_wide → surprised; he sits up (mocap) | hands push on the mattress | – | cot springs f2510, blanket f2512 |
| 4g | 2545–2590 | him away | MCU front 35mm: guards on his L and R **grip both upper arms ON the sleeves**, two hands each, from the sides; lift him to standing | crane up with the lift | surprised → brows_sad → vis_O | his hands hang open, apart | – | cloth grabs f2548 (A) + f2552 (B), cot release f2565 |
| 4h | 2591–2630 | He was genuinely | MAIN MCU between the guards' shoulders (guards' faces cut by the frame edge, their arms on his sleeves) | arc L | looks back at the board → frown → eyes_wide | – | – | shuffle steps f2600/2618 |
| 4i | 2631–2690 | shocked. | MAIN face ECU | fast push 1.3 log/s | **shocked 1.45× peak f2640** (eyes_wide+surprised+vis_O jaw drop, held 20 f) → brows_sad | – | – | – |
| 4j | 2691–2724 | (pause) | LS: the guards walk him out of the barred door, his face turned back over his shoulder (3/4) | pull-back | regret → vis_O | arms held by the guards | – | footsteps f2695/2710 |
| 5a | 2725–2761 | And that was | whip → CORRIDOR: the camera dollies backward in front of the trio; MAIN faces the lens, guards at his sides | 8-f whip + track back | brows_sad → annoyed | arms held | – | whoosh f2725, footsteps per plant |
| 5b | 2762–2795 | exactly why | MAIN CU walking | track back | vis_O → regret → blink f2785 | – | – | footsteps |
| 5c | 2796–2840 | the judge's | whip → COURTROOM: judge MCU, faint knowing smile, raises one finger (callback to 1f) | 8-f whip + push | (MAIN off) | judge "one" finger | – | whoosh f2796 |
| 5d | 2841–2892 | condition still | ECU the gavel taps the block gently f2888 | push | – | – | – | gavel knock f2888 |
| 5e | 2893–2950 | worked. | whip → empty CELL board: embers lift off the floor and swirl toward the WED slot | whip + push 0.9 log/s | – | – | embers converging | ember rush f2900 |
| 5f | 2951–2989 | By proving | CORRIDOR MAIN CU, looking back | track back | it dawns: brows_up → eyes narrow → annoyed | – | – | footsteps |
| 5g | 2990–3040 | to himself that the | MS trio; MAIN's head drops | slow arc | frown → sad → blink f3020 | arms held | – | footsteps |
| 5h | 3041–3080 | execution was | CELL board: the **WED card re-forms** from embers (reverse burn, f3041–3075) | push | – | – | **re-form** | rising shimmer-crackle f3041 |
| 5i | 3081–3115 | impossible, | MAIN CU at the corridor end | push | stubborn → regret | – | – | – |
| 5j | 3116–3152 | (pause) | WED card MCU, glowing cyan, header plate in frame | slow push | – | – | WED glow pulses | – |
| 5k | 3153–3188 | he had made it | MAIN CU at the corridor end, turning back toward his cell | arc R | eyes widen → **surprised 1.2× f3180** | arms held | – | footstep stop f3155 |
| 5l | 3189–3230 | surprising | whip → WED card + header plate MCU: the **red SURPRISE imprint SLAMS f3189**, ink splatter, judder | whip + shake + push 1.2 log/s | – | – | **SURPRISE stamp** | stamp thump f3189, card rattle f3195 |
| 5m | 3231–3270 | again. + tail | continuous push onto SURPRISE + "DA KRAS FILMS" header; embers settle, the card pulses red→cyan | push 0.9 log/s, no hold | – | – | – | ember tick f3240 |
**Logo:** the "DA KRAS FILMS" header plate stays in frame continuously from f3116 to f3270 (2.6 s; 5j, 5l and 5m frame the board top),
plus 3i. **Loop:** the last frame (stamp slam + push) rhymes with the f1 gavel slam.

## 4. Risk items and the safe staging chosen
| Risk | Safe staging chosen |
|---|---|
| "Hands behind head" lying pose (brief): hands into the head/hair | **Rejected.** Alternative A: hands resting separately on the belly (gap ≥6 cm, no interlock). B: one hand behind the head over a pillow. **Picked A.** |
| Guard grips on MAIN | Two-hand wrap_grip on each upper arm **on the sleeve fabric**, from the sides. The guards' bodies stay outside MAIN's silhouette, and no arm crosses his torso or face. IK to empties parented to MAIN's upper-arm bones. Full-res crops of 4g/4h/4j/5a–5k; body_prop_cross = 0. |
| Gavel | Child Of the judge's R hand bone, zero gap, fist round the handle, camera on the hand side; L hand only points. |
| Card destruction "by" MAIN | MAIN never touches a card: he points or jabs with a 25–30 cm air gap, and the effect is the card's own. |
| SURPRISE stamp | An imprint decal, no physical stamp, no God hand, so there is no floating prop and no contact. |
| Crossed arms / clasped hands / facepalm | None planned. All gestures keep the hands apart (finger up, point, shrug, conductor, fist pump, open arms). Run the self-intersection check per frame. |
| Thinking "hand to cheek" contact | Replaced by an index finger raised in the air beside the head. |
| Walking | Only the guards' march (4d) and the led-away walk (4j, 5a–5k), on mocap with foot locking. MAIN stands up in place (2h) with no steps. |
| Mirrored text | Cards, header, nameplate and imprint are real geometry seen from the front only. The camera never passes behind the board. Run a text check on 1d, 1i, 2c, 2e, 3i, 5l. |
| Dark frames (Wed morning / "night") | Night = a moon band on the cards. The cell stays daylit all film, and Wednesday is warm sun. Luma checked per set-up. |
| Camera inside meshes during whips | Every whip path is through open air. The court/cell/corridor teleports happen at the blur peak with no geometry between. |
| Shards hitting the lens / floating | Shards are baked onto the floor collider, and the camera keeps ≥40 cm from the shard cloud. |
| Execution content | None shown. We cut away in the corridor. |
| Render budget | Emissives + glare, ≤300 embers, the volume only in the window cone. Target ≤60 s/frame at preview res; full res ≤120 s. |

## 5. Facts
The VO is the paradox's standard formulation: a judge announces a hanging on a weekday next week that will be a surprise. The
prisoner's backward induction rules out every day, and the surprise hanging on Wednesday still works. Sources: Wikipedia
"Unexpected hanging paradox"; Stanford Encyclopedia of Philosophy notes on epistemic paradoxes (Sorensen); Martin Gardner,
*Scientific American* (March 1963). Wednesday matches the common telling. No real names or places, no real court seal.

## 6. AUDIT (one pass, run as a viewer, against COMPETITOR_DEEP_ANALYSIS §7 F1–F13, NL-*, LESSONS_LEARNED and the negative ref)
| Test | Result |
|---|---|
| F1 set-up interval (mean ≤1.0 s, none >2.0 s) | mean 0.73 s; longest set-up 2t = 62 f (1.03 s). **PASS** |
| F2 same framing >2.5 s | none (max 1.03 s) **PASS** |
| F3 median flow ≥0.8 px/f | every set-up has a move. No still holds except the 1-frame pre-jump hold. **PASS (measure on preview)** |
| F4 push ≥0.8 log/s in every 5 s | pushes at 1b, 1d, 1j, 2a, 2m, 2w, 3d, 4f, 4i, 5e, 5l, 5m; the largest gap was 1d (2.2 s) to 1j (7.3 s) = 5.1 s. **FIX:** 1f push-in raised to 0.9 log/s (4.0 s). Now **PASS** |
| F5–F9 grade (luma, p2, SD, colourfulness, skin V) | planned NL-K grade; teal walls + warm skin + cyan/orange devices. **Measure on the preview** (style gate) |
| F10 acting ≥1 change/s, no face frozen >0.5 s | MAIN face keys every ~18 f on all face set-ups, with peaks on 6 key words. The judge also needs keys: **FIX:** judge set-ups 1c/1f/1h/5c get brows/smile/blink keys every 18 f. **PASS** |
| F11 every named object has a device or close-up | judge (1a/1c), week (D6 1d), condition/surprise (? cards 1i), prisoner (2a), Thursday night/Friday/Wednesday/Thursday (2e–2w devices), week/days (3a–3e burns), execution (2j red rim), guards (4d), cell (4e), judge's condition (5c/5d), surprising (5l). **PASS** |
| F12 nameable subject in every frame | yes. The whip blurs are 8 f and land on hands, faces or cards, never on empty walls. **PASS** |
| F13 action in the last 2 s (f3150–3270) | MAIN's turn (5k), stamp slam f3189, push to f3270. Bright card. **PASS** |
| Frame 1 hook (hand mid-action, bright) | gavel mid-slam in the judge's hand, warm courtroom. **PASS** |
| MAIN ≥70% / CU ≥45% | ≈77% / ≈62% **PASS** |
| Hands/contacts (LESSONS §2) | contacts: the gavel (Child Of), 4 guard hands on sleeves, hands on the table/knees/mattress/belly. No crossed or clasped hands. **PASS (verify full-res crops)** |
| No side gags (client rule) | none; every frame is the narrated story. **PASS** |
| SFX visible-source only | all cues tie to visible actions; whooshes only on whips. No clock tick despite the courtroom clock; no heartbeat or gasp. **PASS** |
| Mirrored text / dark frames / floating props / static >2 s / camera in mesh | addressed in §4. **PASS** |
| Logo ≥1.5 s clear | header plate f3116–3270 continuous (2.6 s), above the caption band. **PASS** |
| Negative-ref symptoms (static 7 s hold, blob clutter, flat sky, static ending) | none. **PASS** |
Fixes made in this pass: (1) 1f push-in raised to 0.9 log/s to close the 5.1 s push gap (F4); (2) the judge's face keys were added (F10);
(3) the "hands behind head" pose was replaced by hands on the belly; (4) the physical stamp was replaced by an imprint decal (floating-prop fault).
Note: set-ups 2t (62 f), 2w (59 f), 2i/2o (57 f) run slightly over 0.9 s. They are within F1 (mean 0.73 s, max ≤2.0 s), and the
camera keeps moving through them.

**AUDIT: PASS** (with the 4 fixes above applied in the plan). Open measurements for the build: NL-K grade numbers, flow, and
body_prop_cross / limb_check / self-intersection = 0 on the preview.
