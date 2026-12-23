# FIC-004 "The Town Where People Pay Someone Else to Feel Guilty": Production Plan
Plan v1 · Status: **AUDITED (pass 2 PASS)** · fiction · 1080×1920 · 60 fps · Cycles · one continuous camera (whips/push-throughs, no cuts).
VO: not recorded yet. Timed from the script (sheet_dec23/BRIEF.md: 2.7 w/s + 0.4 s per sentence break, start 0.3 s). Retime with `blender/pipeline/retime_to_vo.py` when `blender/director/vo/FIC-004_VO.mp3` lands. Shots are beat-locked blocks (±20 % stretch).
Folder `blender/FIC-004_v201`, branch `claude/fic-004-v201`.

**Fictional names (one linked text datablock each, so a swap is one edit):** company **LETHE** (custom wordmark: "LETHE" plus a cyan droplet over the E; never "Lethe Pharma"). A quick name check on Dec 23 2026 found no pharma company called Lethe, only near names (LETI Pharma, AltheRx). Fallback: **OBLIVA**. Father = **SAM KOVAC**, daughter = **MIA KOVAC** (name on props only), millionaire = **VICTOR CROWE**, car plate **CROWE 1**, hospital = **ST. AURA CHILDREN'S**. No real brands, cars or logos.

**MAIN's role: THE FATHER (lead). On screen in 13 of 17 shots, ≈47 of 62 s (≈76 %).** His face is frame 1 and his face is in the final frame (reflected in the display glass).

---

## 0. Timing table (script-timed; frame = 1 + round(s×60))
| # | Sentence (verbatim) | W | Start–end s | Frames | Shot |
|---|---|---|---|---|---|
| 1 | A pharmaceutical company invents a procedure that removes guilt. | 9 | 0.30–3.63 | 19–219 | 1 |
| 2 | Murderers, cheaters, corrupt executives — anyone can erase the emotion completely. | 10 | 4.03–7.74 | 243–465 | 2 |
| 3 | But guilt cannot actually be destroyed. | 6 | 8.14–10.36 | 489–623 | 3 |
| 4 | It must be transferred. | 4 | 10.76–12.24 | 647–735 | 4 |
| 5 | Poor people are paid enormous amounts to become guilt carriers. | 10 | 12.64–16.34 | 759–981 | 5 |
| 6 | One desperate father signs up to pay for his daughter's surgery. | 11 | 16.74–20.82 | 1005–1250 | 6 |
| 7 | Afterward, he begins crying for people he has never met. | 10 | 21.22–24.92 | 1274–1496 | 7 |
| 8 | He dreams about crimes he never committed. | 7 | 25.32–27.91 | 1520–1676 | 8 |
| 9 | Then he recognizes one memory. | 5 | 28.31–30.17 | 1700–1811 | 9 |
| 10 | A little girl being hit by a car. | 8 | 30.57–33.53 | 1835–2013 | 10 |
| 11 | He realizes the guilt belonged to the wealthy man who paid for his procedure. | 14 | 33.93–39.11 | 2037–2348 | 11 |
| 12 | And the girl in the memory was his daughter. | 9 | 39.51–42.85 | 2372–2572 | 12 |
| 13 | The man responsible for her accident had paid to forget what he did. | 13 | 43.25–48.06 | 2596–2885 | 13 |
| 14 | The father races to confront him. | 6 | 48.46–50.69 | 2909–3042 | 14 |
| 15 | But when he arrives, the millionaire calmly smiles. | 8 | 51.09–54.05 | 3066–3244 | 15 |
| 16 | Because he has purchased another transfer. | 6 | 54.45–56.67 | 3268–3401 | 16 |
| 17 | And this time, the father is the recipient again. | 9 | 57.07–60.40 | 3425–3625 | 17 |
| – | Tail: logo + loop (no VO) | – | 60.40–61.90 | 3626–3715 | 17 |

145 words · speech 0.30–60.40 s · **total 61.90 s = frames 1–3715** (61.9 s at 60 fps). Shot blocks run from each sentence start up to the next sentence start (shot 1 from f1), so the 0.4 s breaths sit inside the outgoing shot.

---

## Phase A: research and comprehension
- Speculative moral thriller; a child is hurt, so the tone is serious: no gags, no secondary stories. The menace comes from the friendly corporate look.
- Plausibility props: consent contract with payment field, surgery invoice ($240,000, so the $250,000 fee covers it), wristband, client case cards, a transfer progress UI.
- Story logic made visible: (1) guilt is extracted as a physical red "unit"; (2) it cannot be deleted; (3) it is routed SOURCE → RECIPIENT; (4) Victor is the SOURCE of MAIN's transfer (card planted in shot 2, revealed in 11); (5) the memory is the driver's POV because it is the driver's guilt; (6) the yellow backpack + gold star keychain links road and bedside; (7) the penthouse has a LETHE floor ring, so MAIN becomes RECIPIENT again.
- **No child body anywhere:** Mia = yellow backpack + star keychain, teddy with "MIA KOVAC" wristband, a drawing "DAD", a blanket mound with the bed head hidden by a drawn curtain.
- Name check source: web search Dec 23 2026 (e.g. https://www.cbinsights.com/company/letipharma/people, near name only).

## Phase B: creative exploration
| Approach | Hook | Clarity | Feasible | Twist | Total |
|---|---|---|---|---|---|
| A. The film as a LETHE commercial that cracks | 4 | 3 | 4 | 3 | 14 |
| B. "Red thread": follow the glowing guilt unit from chair → canister → cable → MAIN → back to MAIN | 5 | 5 | 4 | 5 | **19** |
| C. Mostly inside his head (dream space) | 4 | 3 | 3 | 4 | 14 |
**Pick B + A's corporate screens as the device layer.** Memories/dreams: cool desaturated-teal grade, cyan rim glow, bloom edges, luma ≥95, never darkness.

## Phase C: visual narrative architecture
- **Hook f1:** MAIN's warm face, tight, lit cyan by a LETHE screen, eyes widening mid-turn.
- **Primary line:** the guilt unit's journey + MAIN's arc (desperate → paid → haunted → recognition → rage → trapped). **Secondary line/background:** none (client rule); motion only reinforces the beat (counters, canister pulse, rocking star).
- **Plants → payoffs:** card "0415 · CONFIDENTIAL" (2) → "SOURCE: VICTOR CROWE" (11); star keychain (6, 8) → road (10) → MAIN cups it (12); empty RECIPIENT chair (4) → MAIN in it (7) → floor ring (15 unlit, 16–17 lit); "$250,000" (5) → "PAID BY V. CROWE" (11) → "TRANSFER #2 · PURCHASED" (16).
- **Reveals:** 11, 12 (match-move on the star), 16–17. **Loop:** final frame = MAIN's cyan-lit face reflected in the LETHE display, rhyming with frame 1.

---

## Phase D: shot plan
Global: **fields 6–7 (secondary story, background characters) = none** (client rule). Fields per shot: Act (4–5, 16), Cam (9–11), Dev (12), SFX (14), Cap, Trans (13); props/rigs (15) and continuity (17) where relevant. Captions 2–4 words, per-word timing, y 0.62–0.74 H; key action above 0.58 H. DOF + motion blur (shutter 0.5). Camera never still >0.5 s, new framing every 0.6–0.9 s (NL-C1). Devices: **lime** = this one, **red/pink** = guilt/alarm, **cyan** = memory/LETHE. Every whip (6–12 f) gets a whoosh on its peak frame.

Sets (5): **S1 LETHE clinic** (lobby kiosk + glass-walled procedure room, white/teal), **S2 hospital room** (afternoon sun, teal walls), **S3 memory street** (crosswalk, teal grade; reused in normal grade for the run in shot 14), **S4 CROWE penthouse** (glass, teal city HDRI, warm wood, LETHE floor ring), **S5 dream void** (bright cyan gradient space with floating sticker-border panels, cheap).

### Shot 1 · f1–242 · 0.00–4.02 s · S1 lobby · "A pharmaceutical company invents a procedure that removes guilt."
- **Act:** f1 tight face: MAIN turns his head toward the lobby wall screen, eyes widen (expression beats: curious f1 → eyes widen f40 "pharmaceutical" → brows up f120 "procedure" → swallow f190 "guilt"). The hands stay at his sides, out of frame.
- **Cam:** 50 mm CU at eye height, arc 25° past his ear (f1–90), then a rack to the screen: a LETHE ad (molecule spin, "LETHE · GUILT REMOVAL PROCEDURE"). Push in f150–242 until the screen's glass becomes the glass wall of the procedure room behind it.
- **Dev:** LETHE wordmark f30–150; **red outline pops on "GUILT"** on the word (f195).
- **SFX:** soft screen UI chime when the ad's text animates in, f60 (visible screen) · slide tick f150 · glass push whoosh f230.
- **Cap:** "A pharmaceutical company" / "invents a procedure" / "that removes guilt."
- **Trans:** push-through the glass into the procedure room.
- **Props/grips:** none. **Continuity:** MAIN in mustard tee, no wristband yet.

### Shot 2 · f243–488 · 4.03–8.13 s · S1 procedure room · "Murderers, cheaters, corrupt executives — anyone can erase the emotion completely."
- **Act:** the console monitor flips three client cards on the words, each a **ghost silhouette (VI-130)** with no body: "0412 · HOMICIDE" (red, f250), "0413 · INFIDELITY" (pink, f290), "0415 · FRAUD / CONFIDENTIAL" (orange, f335). Pan to the chair: **SECOND (Victor, charcoal suit, white shirt, tie, slicked hair)** reclines; the **motorised headset arm** lowers onto his head (no hands). OLDER (lab coat) presses a big console button with one extended index finger, f380. A red "GUILT 100 %" meter drains to 0 % (f390–470); Victor's face goes tense → slack → a closed-mouth smile at "completely" (f470).
- **Cam:** a slow 35° orbit on the monitor (f243–330), a 10 f whip to the chair (f330–340), a slight push on Victor's face f420–488.
- **Dev:** the cards; the red meter; a red droplet "unit" rises out of the headset into a glass canister (f420–488).
- **SFX:** card flip ticks f250/f290/f335 · headset arm servo whirr f345–375 · button click f380 · meter drain hum f390–470 · canister fill glug f440.
- **Cap:** "Murderers, cheaters," / "corrupt executives —" / "anyone can erase" / "the emotion completely."
- **Rigs:** SECOND arms on the armrests (below shoulder height), visemes 0 (he is silent). OLDER's arm is at waist height, camera on the button side.
- **Trans:** follow the droplet down into the canister (shot 3).

### Shot 3 · f489–646 · 8.13–10.75 s · S1 · "But guilt cannot actually be destroyed."
- **Act:** macro on the canister: the glowing red-orange **GUILT UNIT** pulses, labelled "GUILT · 1 UNIT". OLDER's fingertip taps "DELETE" on the touch console at f560; the screen flashes "ERROR: CANNOT BE DESTROYED" in red (f575).
- **Cam:** an 85 mm macro arc around the canister at f/2.8 (the canister in focus), then a rack to the screen at f560.
- **Dev:** red rim outline on the canister on "guilt" (f500); red error pop on "destroyed".
- **SFX:** a low canister pulse hum (visible glow) f489–646 · screen tap f560 · error buzz f575.
- **Cap:** "But guilt cannot" / "actually be destroyed."
- **Trans:** the camera follows the cable out of the canister's base.

### Shot 4 · f647–758 · 10.75–12.62 s · S1 · "It must be transferred."
- **Act:** the unit's glow travels along a cable (an animated emissive dash along the curve) to a **second, empty chair** with its own headset; its label "RECIPIENT" lights cyan at f700.
- **Cam:** a fast tracking dolly alongside the cable at a low angle (5 % tracking move), landing on the empty chair's headset; a push-in on the "RECIPIENT" label.
- **Dev:** dotted path along the cable (VI-134); cyan label pop on "transferred".
- **SFX:** an electric zip along the cable f650–700 · label beep f700.
- **Cap:** "It must be" / "transferred."
- **Trans:** pull back out through the glass into the lobby (a pull-out reveal).

### Shot 5 · f759–1005 · 12.62–16.73 s · S1 lobby · "Poor people are paid enormous amounts to become guilt carriers."
- **Act:** the pull-out reveals the lobby kiosk wall: "GUILT CARRIERS — APPLY HERE", a ticket display "NOW SERVING 0388", and a list of applicant numbers scrolling. MAIN stands at the kiosk in worn clothes and pulls a paper ticket from the dispenser ("0391"), a pinch grip on the ticket edge, camera on the hand side. A price board counter rolls "$250,000 PER TRANSFER" (f880–940); his **eyes bug out** (a caricature peak, 1.3×, held 18 f) on "enormous amounts" (f900).
- **Cam:** pull-out f759–820 → arc onto MAIN's 3/4 face → a 8 f whip up to the price board f870 → push in on the number.
- **Dev:** lime glow on "$250,000" (f905); cyan outline on the sign "GUILT CARRIERS" (f975).
- **SFX:** ticket tear f800 · footstep shift f830 · counter roll clicks f880–940 · whoosh f870.
- **Cap:** "Poor people are paid" / "enormous amounts" / "to become" / "guilt carriers."
- **Grip:** the ticket is Child Of the right hand, thumb-and-index pinch with no gap; it goes into his pocket at f990 (the hand is low, out of the caption band).

### Shot 6 · f1006–1273 · 16.73–21.20 s · S1 kiosk counter · "One desperate father signs up to pay for his daughter's surgery."
- **Act:** a whip down to the counter. MAIN's **left fist holds the hospital invoice** ("ST. AURA CHILDREN'S · SURGERY · PATIENT: MIA KOVAC · $240,000") flat on the counter. His right hand signs the tablet contract "LETHE GUILT CARRIER AGREEMENT · PAYMENT $250,000" with a **stylus tethered to the counter** (a fist grip, camera on the right-hand side, the stylus tip on the glass). Face: desperate (brows knit, f1010) → a resolute jaw set on "signs up" (f1080) → soft eyes on "daughter's" (f1180).
- On "daughter's surgery" (f1185) a **sticker-border thought panel (VI-133)** pops above his head: the hospital bedside, with the blanket mound (head end behind the curtain), a teddy with the "MIA" wristband, and a **yellow backpack with a big gold star keychain** hanging on the bed rail. **The star gets a lime outline (the plant).**
- **Cam:** top-down 3/4 on the hands and paper (f1006–1110), a tilt up to his face (f1110–1180), a pull back to frame the panel (f1180–1273).
- **Dev:** cyan outline on "PAYMENT $250,000"; a green "SIGNED ✓" stamp animates on the tablet (f1110); the panel; the lime star.
- **SFX:** paper crinkle as the fist presses the invoice f1015 · stylus squeak on glass f1060–1100 · tablet confirm chime f1110 · panel pop f1185 · keychain jingle (visible in the panel, the star swings) f1200.
- **Cap:** "One desperate father" / "signs up" / "to pay for" / "his daughter's surgery."
- **Trans:** the panel enlarges and its white border wipes the lens (a lens wipe) → shot 7.

### Shot 7 · f1274–1519 · 21.20–25.30 s · S1 recipient chair · "Afterward, he begins crying for people he has never met."
- **Act:** MAIN in the RECIPIENT chair; the headset arm lifts off him (no hands), and the screen reads "**TRANSFER COMPLETE**" in green (f1285). A cyan **"GUILT CARRIER" wristband** is on his left wrist (from here on). His hands grip the armrests (palms flat, fingers curled over the edge). His chin trembles, then glossy stylised tears run (f1340 →). On "people he has never met" (f1420–1500), **three cyan ghost silhouettes of adult strangers** (a hat, a ponytail, an older stoop) bloom around him and dissolve upward.
- Face: dazed f1280 → confused f1320 → chin quiver f1350 → crying f1380 → looks around at the ghosts f1440 → anguish f1490.
- **Cam:** a slow push from a medium shot to an ECU on his eyes (f1274–1400), then an orbit 40° as the ghosts pass (f1400–1519).
- **Dev:** "TRANSFER COMPLETE"; a cyan outline on the wristband label "GUILT CARRIER" (f1300, callback to "guilt carriers"); the ghosts.
- **SFX:** headset servo f1278 · screen chime f1285 · chair leather creak as he grips f1330 · a shaky exhale with a visible chest heave f1380 (his own body, visible, quiet).
- **Cap:** "Afterward," / "he begins crying" / "for people" / "he has never met."
- **Trans:** a 10 f whip-pan right (f1510–1519) into the hospital room.

### Shot 8 · f1520–1699 · 25.30–28.30 s · S2 hospital → S5 dream · "He dreams about crimes he never committed."
- **Act:** MAIN dozes in the bedside chair in afternoon sun; his head nods, then rests tilted. Foreground: the bed rail with the **yellow backpack + star keychain** and the drawing "DAD" (the real objects, seen for the first time; the bed's head end is behind the curtain). The camera pushes to his forehead, and a cyan bloom wipe (bright, never black) opens into **S5 dream void**: floating diorama panels in teal grade, with **no people**: an open safe spilling banknotes, a forged signature glowing on a contract, a shattered shop window with a crowbar on the floor. MAIN stands among them, turning, looking at his own open palms (hands apart, in front of the chest), in shock.
- **Cam:** a push-in f1520–1600, the bloom transition f1600–1615, then a slow 360°-feel orbit of MAIN as panels drift past (f1615–1699).
- **Dev:** foreign-memory grade (cyan rim, saturation 0.6, luma ≥95); a red outline on each crime panel as it passes (staggered 12 f).
- **SFX:** chair creak as he settles f1540 · bloom whoosh f1605 · glass tinkle under the shop-window panel as it drifts past f1650 · banknote flutter from the safe panel f1675.
- **Cap:** "He dreams about crimes" / "he never committed."
- **Trans:** the panels spin faster, then one stops.

### Shot 9 · f1700–1834 · 28.30–30.57 s · S5 · "Then he recognizes one memory."
- **Act:** one panel (a sunny crosswalk) slides to a stop in front of MAIN; it gets a **lime outline** on "memory" (f1790). He squints, leans in, and his eyes narrow (f1720 → f1760 → recognition flicker f1800).
- **Cam:** an over-shoulder arc, then a push past his cheek into the panel.
- **SFX:** panel slide whoosh f1705 · soft lock-in thunk when it stops f1730.
- **Cap:** "Then he recognizes" / "one memory."
- **Trans:** a push-through into the panel (it fills the frame) → S3.

### Shot 10 · f1835–2036 · 30.57–33.93 s · S3 memory street (teal grade) · "A little girl being hit by a car."
- **Action (the driver's POV, because the memory is the driver's):** through a car windscreen; the steering wheel rim sits at the bottom (no hands: the POV is high enough that the hands sit below frame). A phone on the dash mount lights up "MARKET +12 %" (f1850). The view dips toward the phone (the driver looks down, f1860–1900), then snaps up: the zebra crossing fills the windscreen, the pedestrian signal shows the green "WALK" man, and a small **yellow backpack strap** is at the hood edge (f1910). Brake lurch, then a **bright cyan-white flare** (f1925–1935, no impact shown). Then a low camera on the asphalt: the car's front bumper stopped, plate **CROWE 1**; the **yellow backpack lies on the zebra stripes** and its **gold star keychain rocks** on its ring (f1950–2036).
- **Cam:** handheld-feel POV f1835–1935 → the flare as the transition → a ground-level slow push toward the backpack f1950–2036.
- **Dev:** lime outline on the star (f1990, the same outline colour as shot 6 = the viewer's recognition before MAIN's).
- **SFX:** engine hum (visible car interior) f1835–1915 · phone screen buzz (visible on the mount) f1850 · tyre screech f1915–1940 · flare whoosh f1930 · keychain jingle f1995.
- **Cap:** "A little girl" / "being hit" / "by a car."
- **No body, no impact, no blood.** The VO carries the event; the picture carries the aftermath through the props.
- **Trans:** the camera rises from the backpack to the bumper and plate.

### Shot 11 · f2037–2371 · 33.93–39.51 s · S3 → S5 · "He realizes the guilt belonged to the wealthy man who paid for his procedure."
- **Act:** a crane up from the plate "CROWE 1" (lime, f2060) over the car's glossy black hood, then a pull-out back through the panel border into the dream void: MAIN faces the panel. The panel flips like a LETHE card (callback to shot 2): "CLIENT 0415 · SOURCE: **VICTOR CROWE**" with SECOND's portrait photo (f2180), then a second line types "TRANSFER SPONSOR · PAID $250,000 → RECIPIENT: SAM KOVAC" (f2280).
- MAIN: brows knit on "realizes" (f2045) → stare f2120 → jaw drop (a caricature peak) on "wealthy man" (f2200) → horror on "paid for his procedure" (f2320).
- **Cam:** crane f2037–2120 → pull-out reveal f2120–2180 → a slow push on MAIN's face with the card soft behind him f2180–2300 → an arc to the card text f2300–2371.
- **Dev:** a red outline on "SOURCE: VICTOR CROWE"; a lime underline on "PAID $250,000".
- **SFX:** card flip f2170 · typing ticks f2280–2330.
- **Cap:** "He realizes the guilt" / "belonged to" / "the wealthy man" / "who paid for" / "his procedure."
- **Trans:** a white-cyan bloom (bright) → he jolts awake → S2.

### Shot 12 · f2372–2595 · 39.51–43.25 s · S2 hospital · "And the girl in the memory was his daughter."
- **Act:** MAIN jolts awake in the bedside chair (a torso lift, his hands pushing on the armrests, f2380). The camera **match-moves** from his face to the bed rail: the **star keychain lands in the same screen position as in shot 10** (f2450). He leans forward and **cups the star from below with his right palm** (one contact: the palm is under the star with the fingers loosely curled around it, no squeeze; the camera is on the right side, f2480–2595). A lime outline on the star on "daughter" (f2540). Face: shock f2390 → realisation f2460 → tears and a mouth quiver f2540.
- **Cam:** a fast whip-and-match (f2430–2450) → a 2-shot CU, the keychain sharp in the foreground and his face soft behind, then a rack to his face (f2520).
- **SFX:** chair creak f2380 · keychain jingle as his palm lifts the star f2485.
- **Cap:** "And the girl" / "in the memory" / "was his daughter."
- **Trans:** his eyes lift to the curtain's edge, and a cyan sticker panel pops beside him (shot 13).

### Shot 13 · f2596–2908 · 43.25–48.48 s · S2 · "The man responsible for her accident had paid to forget what he did."
- **Act:** a **sticker panel (cyan border)** floats beside MAIN, replaying shot 2 from a new angle: Victor in the LETHE chair, the meter "GUILT 100 % → 0 %", with a new label "ERASED: CROSSWALK INCIDENT" and Victor's closed-mouth smile (f2700–2820). MAIN lowers his hand from the star (it rocks, f2620) and stands slowly as he watches (bent knees, hands pushing off his thighs, f2640–2720). Rage builds: brows down f2700, nostrils flare f2780, jaw clench on "what he did" (f2860).
- Also on the bed foot (lime, f2650): the clipboard invoice stamp "PAID — LETHE / SPONSOR: V. CROWE".
- **Cam:** a slow arc 50° around MAIN with the panel on the opposite side of frame (f2596–2780), then a push on his clenched face (f2780–2908).
- **SFX:** keychain jingle f2620 · chair scrape as he stands f2650 · meter drain hum in the panel (a visible meter) f2720–2800.
- **Cap:** "The man responsible" / "for her accident" / "had paid to forget" / "what he did."
- **Trans:** he turns to the door; the camera whips with his turn (NL-C4).

### Shot 14 · f2909–3065 · 48.48–51.08 s · S2 → S3 (normal grade) → S4 · "The father races to confront him."
- **Act:** MAIN strides out (mocap fast walk into a run, foot-locked). A whip (f2950–2960) → a street run on the S3 sidewalk in bright day grade; **the black CROWE 1 car is parked outside a glass tower** (lime plate flash f3000). He pushes through the tower's revolving glass door (a flat palm on the door's push bar, f3040), and the door's glass panel wipes the lens into S4.
- **Cam:** a tracking follow at hip height (f2909–2950) → whip → a side tracking dolly alongside the run (f2960–3030) → a lens wipe by the revolving door (f3040–3065).
- **SFX:** footsteps on the hospital floor f2915/2930/2945 · whoosh f2955 · footsteps on the pavement every 18 f from f2965 · revolving door swish f3045.
- **Cap:** "The father races" / "to confront him."
- **Fallback:** if the run mocap slides, use a fast walk with the same camera.

### Shot 15 · f3066–3267 · 51.08–54.45 s · S4 penthouse · "But when he arrives, the millionaire calmly smiles."
- **Act:** MAIN bursts in (f3070) and stops on a polished floor; a subtle LETHE ring is inlaid in the floor under his feet (unlit, planted). He points at Victor (index-finger point, arm at chest height, f3120). **Victor turns in a leather chair** by the window, hands resting on the armrests, and gives a **calm closed-mouth smile** (f3190–3267, visemes 0).
- MAIN: panting f3075 → rage point f3120 → confused by the smile f3220.
- **Cam:** a whip-follow MAIN in (f3066–3090) → a 2-shot over MAIN's pointing shoulder (the hand side visible), then a slow push on Victor's smile (f3170–3267).
- **SFX:** door bang (the glass door swings, visible) f3070 · slides squeak on the floor as he stops f3085 · chair swivel creak f3170.
- **Cap:** "But when he arrives," / "the millionaire" / "calmly smiles."
- **Continuity:** Victor in the same suit, tie and slicked hair as shot 2.

### Shot 16 · f3268–3424 · 54.45–57.08 s · S4 · "Because he has purchased another transfer."
- **Act:** a rack focus past Victor's shoulder to a glass wall display: "LETHE · **TRANSFER #2 · PURCHASED ✓ · $250,000**" (f3300). The **floor ring under MAIN lights cyan** (f3360); MAIN looks down at his feet in alarm and tries to step back, but his feet stay planted (a freeze effect on the ring, f3380).
- **Cam:** a rack (f3268–3300) → a tilt-down crane to the ring at his feet (f3340–3380) → a tilt back up to his face (f3390–3424).
- **Dev:** a gold/lime outline on "PURCHASED"; a cyan pulse ring at his feet.
- **SFX:** display chime f3300 · floor ring power-up hum f3360–3424 · slide scuff f3380.
- **Cap:** "Because he has purchased" / "another transfer."
- **Note:** no technician and no headset fitting (no hand-on-head contact). The ring is the device.

### Shot 17 · f3425–3715 · 57.08–61.90 s · S4 · "And this time, the father is the recipient again." + tail
- **Act:** the display lists "SOURCE: V. CROWE → **RECIPIENT: SAM KOVAC**" in red/cyan (the RECIPIENT line pops f3520, on "recipient"). A red guilt glow streams from the display's cable conduit into the ring and climbs MAIN's legs like a light. MAIN: horror f3440 → tears f3500 → a frozen-mouth gasp shape f3560 (no audio gasp) → a hollow stare f3620. Victor, foreground left and soft, holds his calm smile; one palm rests open at waist height, as if presenting the screen.
- **Final frame (f3640–3715):** the display (upper right, y 0.18–0.40 H) reads RECIPIENT: SAM KOVAC; Victor's smile is mid-left; **MAIN's cyan-lit face is reflected in the display glass**. **DA KRAS FILMS** is etched into the penthouse glass wall at the upper left, y 0.08–0.16 H, readable **f3560–3715 (2.6 s)**. Captions stop at f3625.
- **Cam:** a slow push on MAIN (f3425–3520) → an arc 30° to the over-Victor's-shoulder 2-shot (f3520–3640) → a very slow push on the display (still drifting, never static).
- **SFX:** display ping f3520 · energy hum rising f3530–3640 · ring hum settles f3700.
- **Cap:** "And this time," / "the father" / "is the recipient" / "again."

---

## Assets (free first; no Tripo)
Rigs: MAIN, SECOND (suit overlay from LicensedIdentity v201 `wardrobe.py`), OLDER (white lab-coat overlay, same method). Sketchfab CC0/CC-BY: medical chairs, hospital bed, backpack (recolour yellow), generic sedan (badges removed, plate CROWE 1). Poly Haven: asphalt, fabrics, furniture, HDRIs (teal sky / city). Kenney/Quaternius city kit for the street and tower. Procedural: headset arm, gold bevelled star, emissive floor ring, all UI planes. Record everything in CREDITS.md.

## Risks and fallbacks
1. Stylus (6): tethered, fist grip, checked at full res; fallback = thumb on a fingerprint pad. 2. Star cup (12): palm under the star, no wrap-through; fallback = fingertip touch. 3. Run (14): foot-locked mocap; fallback = fast walk. 4. Ghost silhouettes: adults only, never a child shape. 5. Dream void: panels + ≤40 large soft bokeh discs, never an empty gradient or ball-pit clutter. 6. SECOND: arms below shoulders, visemes 0. 7. Heaviest sets = street + penthouse: instanced dressing, 256 samples + denoise.

---

## Phase E: retention and quality audit
### Pass 1 (draft)
| Test | Result | Reason → fix (applied in Phase D) |
|---|---|---|
| Shot 2 | FAIL | OLDER lowered the headset by hand (hand-on-head) → motorised arm + one-finger button. |
| Shot 4 | FAIL | Near-static wide of an empty chair → tracking dolly along the lit cable. |
| Shot 5 | FAIL | "Poor people" was only a sign → queue ticket 0391, "NOW SERVING 0388", applicant list. |
| Shot 10 | FAIL | Backpack bobbing above the hood (floating prop, implied body) → driver POV + phone + flare + backpack lying still. |
| Shot 13 | FAIL | MAIN idle >2 s while the panel played → he stands, rage beats every ~0.3 s, arc move. |
| Shot 16 | FAIL | Hidden technician fitting a headset on MAIN → planted floor ring lights. |
| CLARITY | FAIL | No reason the memory was Victor's → planted card in 2, reveal "SOURCE / PAID $250,000" in 11. |
| CONTINUITY | FAIL | Wristband had no entry point → on the left wrist from shot 7. |
| Logo ≥1.5 s | FAIL | Only 0.9 s → etched glass, f3560–3715 (2.6 s). |
| SFX visible only | FAIL | Drafted heartbeat in 12 → removed. |
| NEG (outline per named object) | FAIL | "car", "procedure" missing → plate CROWE 1 lime (10–11); headset cyan outline on "procedure" (11, f2340). |
| MUTE, PREDICTABILITY, PERFORMANCE, PAYOFF, REWATCH, PRODUCTION, ORIGINALITY | PASS | |

### Pass 2 (after fixes)
| Test | Result | Note |
|---|---|---|
| Nine-layer, all 17 shots | PASS | Literal picture per phrase above the caption band; layers 4–5 skipped by client rule. |
| MUTE / CLARITY / PREDICTABILITY | PASS | Sponsor link reads from the cards; twist planted by the ring in 15. |
| CONTINUITY | PASS | Fixed wardrobe; one backpack/star/canister per frame; all bright daylight. |
| PERFORMANCE | PASS | Face beats ≤0.3 s on key words; caricature peaks in 5, 11, 12. |
| PAYOFF / REWATCH | PASS | Rewatch: the CONFIDENTIAL card is Victor; CROWE 1 parked at the tower; the unlit ring in 15. |
| PRODUCTION | PASS | 5 sets, 3 rigs, 4 hand contacts (ticket, stylus, star, door bar); push-throughs go through glass/bloom, never meshes. |
| ORIGINALITY | PASS | Original staging, no reference characters or shots. |
| Fault gates (hands, no black, holds ≤2 s, logo, SFX, no gore) | PASS | f1 is a bright face; memory/dream grades stay luma ≥95. |
| NEG test | PASS | Every framing moves; outlines on every named object; moving final 2-shot. |
| Close-up share | PASS | ≈56 % face/hand/prop CUs (1, 3, 4, 6, 7, 9, 10, 12, 16, 17 + inserts). |
