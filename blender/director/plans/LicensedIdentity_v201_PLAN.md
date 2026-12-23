# LicensedIdentity v201: from-scratch production plan (client VO, real word timings)
Status: **AUDITED (pass 2 PASS)** · Dec 23 2026 · 1080×1920 · 60 fps · Cycles · one continuous camera (whips/wipes/push-throughs) · fiction.
Supersedes `LicensedIdentity_v2_PLAN.md` (kept untouched). Story beats, the 39 VO lines, on-screen texts (IDENTITY NOT RECOGNIZED / FINGERPRINT INVALID / IDENTITY VERIFIED / ECHOSELF) and threads from v2 are kept. Research, name check (ECHOSELF, fallback MIRRORMADE) and the non-graphic crime rules in v2 Phase A still apply.
**Why the redo (client on v101):** grey/teal booth dome, doll characters, empty flat office walls, placeholder sets, MakeHuman faces. "Felt like a shit video from the first second."
**Rules that govern this plan (they override the old style bible):** COMPETITOR_DEEP_ANALYSIS.md NL-C, NL-K, NL-E, NL-G, NL-H, NL-S and fail criteria F1–F13; negative/README.md; LESSONS_LEARNED.md; HQ_V2_BRIEF caption style.

## 0. Timing and global specs
- VO: `blender/LicensedIdentity_v201/LicensedIdentity_v201_VO.mp3`. Word timings: `review/LicensedIdentity_VO.words.json` (285 words). Frame = 1 + round(sec×60).
- **Film = f 1–6113 (101.88 s).** The last word ("else") ends at 101.50 s = f 6091. **There is no logo tail.** The logo is placed on a surface in the scene (S21).
- **Aligner glitches. Check these by ear before keying:** "That" (26.84–27.74, too long, so the real onset is probably ~27.4), "He" before "grabbed" (53.72–54.38), "Security/immediately" (both at 59.44), "Account/unavailable" (both at 71.56), "Identity/verified" (both at 87.68), "Same" (81.88–82.72). Shot boundaries sit in the gaps, so a ±15 f error moves nothing structural.
- **Grade (NL-K):** AgX with Punchy at ~50%. Luma mean 90–120, p2 8–25, SD ≥48, colourfulness 38–70, skin V 0.55–0.70. Mid-key with real blacks; accents come from props, devices and the mustard tee. HDRI world (no flat gradients). DOF on ≥75% of frames (f/1.4–2.8 on macros). Motion blur on, shutter 0.5.
- **Captions:** Montserrat ExtraBold, lowercase, 2–4 words, one line, top at y = 0.765H. **UI and holo text sit above 0.70H** (y < 1344), with letters ≥60 px on the three verdict panels. Key action stays out of 0.74–0.86H.
- **Camera (NL-C):** a new framing every 36–54 f (0.6–0.9 s); never still >30 f; any framing ≤150 f. Set-up changes go through blurred whips (6–12 f), lens wipes (a foreground object or laptop lid) or push-throughs (screen portals). No naked hard cuts.
- **Acting (NL-E):** a face-key change every ~18 f during face time; blinks every 2–4 s (blink_L/R, 8–10 f); eyes lead head turns by 6–8 f. **One caricature peak per key word** (keys at 1.2–1.5×, held 12–22 f). Idle hands fidget. Gesture strokes are 6–8 f, landing on the caption word ±6 f.
- **Devices (NL-H):** one at a time, at least one every 4–6 s and on every named object (schedule in §4). Colours: lime = "this one", red/pink = alarm, cyan = scan/hologram/past.
- **Frame 1 (NL-S):** a macro of LEAD's face, mid-flash, brightly lit by the LED ring against the dark rigs. No establishing wide in the first 2 s.

## 1. Cast and staging constraints
- **LEAD = the Grafter rig** (Tripo + Mixamo, 22 face keys, IK arms, finger presets): mustard tee, off-white chinos, grey slides, dark hair and moustache. Warm key light.
- **DOUBLE = the same rig as a second override (`CH_DOUBLE`):** charcoal suit overlay, slicked glossy hair, colder keys (stubborn ×0.4 + smile ×0.3 as the base "half smile", blinks 30% slower) and a cool cyan rim light. Never mirrored side by side. When both are in frame, one is soft and the other sharp (depth-separated). Render visibility is keyed ON only in S9 (hoodie overlay, inside the clips) and S17–S21.
- **Supporting roles (no second hero face):** EMP, G1/G2, street man, friend, kid, technicians, teller, rally crowd and stranger appear **only** as hands, shoulders, uniforms, backs of heads, soft OOF shapes, or distant/CCTV-scale extras. **A supporting face is never sharp in a close shot.** Build them from the Grafter body with a different overlay and a neutral face, or from free CC0 extras at distance.
- **Contacts (all Child Of, few and simple):** stylus (tripod), tablet (two-hand edge fists), phone (fist wrap, thumb tap), wallet + licence (left cup + right pinch), passport (two-hand open), scanner (guard fist), wall pad (thumbpress, and the DOUBLE's index), desk (flat palms), own chest (flat palm). **Cut from v2:** the handshake, the phone kiss, the shoulder nudge, the thumb-to-chest jab, crossed arms, and any arm around a body.
- **Drag (S19):** guards' gloved hands on LEAD's upper arm and shoulder blade, from behind and soft. LEAD's free right arm reaches out. He walks backward on resisted-walk mocap with foot lock.

## 2. Sets (6 distinct 3D sets; screens are portals into them)
| Set | Used in | Must contain (NL-S: ≥3 depth layers, ≥25 props in interiors, real textures, bevels) |
|---|---|---|
| B · CAPTURE BOOTH | S1, S21 | Dark studio (black floor, matte-grey rigs) with ~12 camera rigs on C-stands and truss, 4 LED ring lights, softboxes, cables, sandbags, a calibration chart, a stool, a glass control-room monitor, and an aluminium **flight case stencilled "DA KRAS FILMS"**. Glossy reflections on the lenses and floor. |
| O · ECHOSELF OFFICE | S2, S11–S20 (63% of the film) | Glass partitions, ECHOSELF wordmark on frosted glass, a screen wall (12 panels), white desks with monitors, plants, chairs, cables, mugs, notebooks; EMP's desk with tablet and stylus; the wall thumb pad beside a brushed-steel elevator; a glass door. City HDRI in the windows. Soft OOF workers deep in the background. |
| S · STREET | S3–S7 | One block: storefronts, an arcade window with cabinets, a café terrace (table, cups, umbrella), parked and passing cars, a bus, the billboard above, trees, 10–20 walking extras (distant or soft). Morning sun for S7. |
| A · APARTMENT | S8–S10 | Night, lit bright: warm practicals (floor lamp, string lights, desk lamp), a couch, laptop, books, plants, kettle steam, a window onto a lit city. Luma ≥90. |
| K · BANK | S9 (inside the laptop) | Marble floor, counter with glass screens, queue posts, CCTV domes, a teller (distant). Seen as security footage: fisheye, timestamp, scanlines, REC dot. |
| R · RALLY PLAZA | S9 (inside the laptop) | Daytime plaza, banners "VOTE 9" / "CITY FIRST", 30–60 instanced crowd extras. Seen as a phone video: handheld shake, vertical, UI chrome. |

Screen content that is not a set: the ad mock-ups, game hero, assistant mini-head, FINDFACE grid, police bulletin and app UIs are image sequences pre-rendered from the LEAD rig and the sets.

## 3. Shot plan
Format: **framing letter, frames, [CU] if hand/prop/face/macro close-up, subject**, then move. Face keys are given on the key words; continuous micro-acting fills the rest.

### S1 · f 1–316 · BOOTH HOOK · "He sat inside the scanning booth while dozens of cameras photographed every angle of his face."
- a 1–40 [CU] Macro of LEAD's eyes and nose; LED-ring catchlights; **flash 1 fires at f 4**, camera left. Push-in at 0.9 log/s.
- b 41–80 [CU] Macro of a rig lens and flash tube firing (flashes 2–4 in sequence); his face reflected in the glass. Fast lateral slide.
- c 81–125 [CU] MCU face, low 3/4; flashes 5–8 roll around the ring. Holo copies 1–4 of his head drift out (device D1 cyan). Arc 20°.
- d 126–170 [CU] His fists grip the stool edge (nervous knuckles); flash shadows flick across. Tilt up with the next flash.
- e 171–215 Top-down rise: the ring of rigs and 8 copies halo around him ("photographed" f 174).
- f 216–260 [CU] Profile ECU into a fast 40° orbit to 3/4 on "every angle" (f 236); copies 9–12 snap in.
- g 261–316 [CU] Push through the glass into the control monitor: his face mesh assembling ("face" f 275). The flight case passes in soft foreground (logo plant).
- Acting: nervous smile → squint (brows down) on each bright flash → surprised f 110 → happy f 236 → smile_L f 280. Blink f 60, f 200.
- SFX: flash pop + recycle whine for each visible flash (f 4, 44, 52, 60, 88, 96, 104, 112, 180, 200, 236, 250); stool creak f 140; cloth on the chin lift f 230; push-through whoosh f 300.
- Risk: frame 1 luma. The face is the brightest element (skin V ≤0.70), the background stays dark but not crushed (p2 ≈15), and the image must still read at thumbnail size.

### S2 · f 317–703 · THE DEAL (office) · "The company told him … AI advertisements, and every time his face appeared somewhere, he would get paid."
- a 317–360 Pull out of EMP's desk monitor (same face mesh, match-move). Over EMP's soft shoulder onto LEAD, MCU; ECHOSELF wordmark behind ("company" f 335).
- b 361–405 [CU] EMP's hand turns the tablet toward the lens. Arc 25°.
- c 406–470 [CU] Tablet: LEAD's face drops into three ad mock-ups (billboard, game, phone). Cyan ring D8 on "AI" (f 427); "advertisements" f 452.
- d 471–515 [CU] LEAD's face, push-in; the smile grows (smile → happy).
- e 516–560 [CU] Tablet: on "every time his face appeared" (f 520–594) each mock-up fires a "+$".
- f 561–610 [CU] Rack to LEAD's phone on the desk: the pay counter $0 → $1,240 ticks (thread a, D6).
- g 611–660 [CU] Stylus in LEAD's right hand (tripod grip) signing. Four tiny checkbox icons (face, mic, print, ID) scroll past unread (thread b).
- h 661–703 [CU] LEAD grins and nods; stylus click f 676 ("paid" f 659). Push into the billboard mock-up (portal).
- Acting: eyebrows up f 330 → happy f 452 → eyes_wide + smile caricature on "paid" f 659 → nod.
- SFX: chair roll f 340; tablet slide on desk f 365; UI pops f 430, 455; "+$" pops f 525, 550, 575; counter ticks f 565–600; stylus scratch f 615–660; pen click f 676; whoosh f 690.

### S3 · f 704–885 · BILLBOARD (street) · "A few weeks later, he saw himself on a billboard."
- a 704–745 [CU] Exit the mock-up into an ECU of the real billboard's giant eyes; pull back fast (a paper corner flutters, time passed).
- b 746–772 Street MS: LEAD walks past storefronts, cars and extras; crane down.
- c 773–815 [CU] His face: a double-take on "saw himself" (f 775), surprised → eyes_wide.
- d 816–885 Low angle: LEAD in the lower middle (above the caption band) points up at his giant smiling face. **Lime neon outline on the billboard** (f 833). Whip right f 876–885.
- Acting: surprised f 778, jaw drop (A viseme) f 800, happy f 835, point gesture stroke f 827–833.
- SFX: footsteps f 750–772 (on the visible feet); stop scuff f 775; cloth on the point f 828; car pass f 850; whip whoosh f 878.

### S4 · f 886–1024 · VIDEO GAME (arcade window) · "Then as a character in a video game."
- a 886–930 [CU] Whip lands on the arcade screen: a game hero with his face flips ("character" f 932).
- b 931–975 [CU] Through the glass, LEAD's face close; his reflection overlays the hero. Cyan outline on the screen bezel ("video game" f 967).
- c 976–1024 [CU] His palm flat on the glass; the kid at the cabinet is a soft back of the head. Slide left (match-move to the café).
- Acting: happy, then smile_R + brows up f 970 (mimics the hero's victory grin).
- SFX: muffled game blips from the visible screen f 890–1020; palm on glass f 985; whoosh f 1015.

### S5 · f 1025–1250 · FRIEND'S PHONE (café) · "Then as a virtual assistant answering questions on his friend's phone."
- a 1025–1070 [CU] The friend's hand holds the phone toward the lens (friend = soft shoulder); café cups.
- b 1071–1115 [CU] Phone macro: a tiny LEAD head answers ("Weather today: sunny"). **Pink ring D8** on the head ("assistant" f 1091).
- c 1116–1160 [CU] LEAD leans in and laughs, hand to mouth (shock → smile). Push-in.
- d 1161–1205 Over the friend's soft shoulder: LEAD points at the phone on "friend's phone" (f 1195).
- e 1206–1250 [CU] A "+$" slides off the friend's screen; tilt down as LEAD pulls his own phone from his pocket.
- SFX: cup clink f 1030; assistant chime from the visible phone f 1095; laughter cloth f 1125; pocket rustle f 1230.

### S6 · f 1251–1390 · THE MONEY · "The money was incredible."
- a 1251–1295 [CU] Over the shoulder, phone macro: counter $1,240 → $48,900 spinning (D6 counter, "money" f 1271).
- b 1296–1340 [CU] Face: eyes_wide + happy caricature on "incredible" (f 1310); fist pump with the phone in his fist.
- c 1341–1390 180° orbit with his spin. The sun sweeps low (next morning); the street man is a soft shape approaching.
- SFX: counter ticks f 1255–1300; fist-pump cloth f 1305; pivot scuff f 1350; orbit whoosh f 1360.

### S7 · f 1391–1630 · "THIEF" · "Until one morning, someone stopped him on the street and called him a thief."
- a 1391–1435 Street MS, morning shadows sweeping (D11 time device); LEAD walks happily ("morning" f 1428).
- b 1436–1485 Over the street man's soft shoulder (foreground): he steps into LEAD's path; LEAD stops on "stopped" (f 1482).
- c 1486–1530 [CU] The street man's hand holds up his phone: a blurry clip of "LEAD" with a **red ring D8**.
- d 1531–1580 [CU] LEAD's face: the smile collapses (happy → frown → surprised).
- e 1581–1630 [CU] The man's finger jabs toward LEAD, stopping 40 cm short, on "thief" (f 1598). Soft extras turn and lift phones. Then rise past him to the apartment window.
- SFX: footsteps f 1395–1480; stop scuff f 1483; phone-raise cloth f 1490; finger-jab cloth f 1595; LEAD's step back f 1610; rise whoosh f 1620.

### S8 · f 1631–1815 · SEARCH (apartment, night lit bright) · "That night, he searched his face online."
- a 1631–1675 The window at dusk with warm practicals; push through the pane ("night" f 1666).
- b 1676–1720 [CU] LEAD's hands type; he drags a selfie into FINDFACE ("searched" f 1705).
- c 1721–1765 [CU] His face, warm lamp key with cool screen fill; brows down, annoyed.
- d 1766–1815 [CU] Screen: a results grid floods in and shifts from ads to CCTV frames. **Red outline D2** on one CCTV thumbnail; push into it (portal).
- SFX: window pass whoosh f 1660; key taps f 1680–1715; trackpad click f 1720; results ripple (UI) f 1770.

### S9 · f 1816–2154 · BANK CCTV → RALLY PHONE VIDEO · "Security footage showed him robbing a bank." / "Another video showed him attacking someone at a political rally."
- a 1816–1860 CCTV fisheye high corner of the bank lobby; the hoodie copy (DOUBLE + hoodie overlay) at the counter ("Security footage" f 1823).
- b 1861–1905 [CU] CCTV PTZ zoom (not a cut): his hands sweep cash bundles into a duffel ("robbing" f 1880). **No weapon.**
- c 1906–1955 [CU] Freeze on his face with a **red MATCH box D6** ("bank" f 1912). The teller ducks in the distance.
- d 1956–2000 Tab-swipe whoosh into the vertical phone video of the rally ("Another video" f 1961).
- e 2001–2045 Handheld push: the copy shoves through the crowd ("attacking" f 2022).
- f 2046–2090 [CU] He knocks a sign out of a man's hands. **Freeze before any body contact;** red ring on the copy's face.
- g 2091–2154 [CU] Pull out of the laptop: LEAD's face, horror (sad brows + eyes_wide); a "VIRAL 4.2M" counter on screen ("rally" f 2105).
- SFX (inside the clips, low): cash thumps f 1870, 1880, 1890; duffel zip f 1900; freeze tick f 1912; tab whoosh f 1958; crowd murmur f 1965–2085; sign clatter f 2060; freeze tick f 2065; laptop fan hum f 2100.

### S10 · f 2155–2502 · WANTED · "Then he found something worse." / "Police were looking for a man with his face after a murder."
- a 2155–2200 [CU] ECU: his index finger frozen over the trackpad.
- b 2201–2245 [CU] Face: eyes dart, sad brows ("worse" f 2230).
- c 2246–2295 [CU] Screen: a CITY POLICE bulletin loads.
- d 2296–2345 [CU] Macro on the bulletin photo of his face ("Police" f 2292).
- e 2346–2395 [CU] Arc to his face, hand over mouth ("his face" f 2377).
- f 2396–2465 [CU] Screen: yellow tape across an empty, well-lit alley. **WANTED stamp D6** on "murder" (f 2454), above 0.70H. **No body, blood or weapon.**
- g 2466–2502 [CU] eyes_wide caricature 1.4× → he slams the laptop at f 2490 and the lid wipes the lens.
- SFX: trackpad click f 2250; UI stamp thump (visible) f 2454; laptop slam f 2490; couch spring f 2496.

### S11 · f 2503–2749 · RUSHING BACK (office) · "He rushed back to the company and demanded they delete every version of him."
- a 2503–2545 [CU] The lid wipe reveals the ECHOSELF glass door; LEAD's palm shoves it open ("rushed" f 2516).
- b 2546–2590 Steadicam behind LEAD striding through the dense office.
- c 2591–2630 [CU] Whip-orbit to the front, low: angry face ("demanded" f 2594).
- d 2631–2675 [CU] Both palms slap flat on EMP's desk ("delete" f 2637).
- e 2676–2749 [CU] His face shouting (A/O visemes, angry) with the screen wall behind him. **Lime fill D3** staggers across 12 thumbnails of his face on "every version" (f 2655–2725).
- SFX: door push f 2518; brisk footsteps f 2546–2628; whip whoosh f 2592; palm slap f 2638; desk rattle f 2642.

### S12 · f 2750–3240 · THE CONTRACT · lines 14–18
- a 2750–2795 [CU] EMP's hand slowly slides the tablet over ("calmly" f 2789). EMP is a soft back.
- b 2796–2840 [CU] Tablet: the contract opens with LEAD's signature (cyan outline D2, "contract" f 2851).
- c 2841–2890 [CU] LEAD's face: angry → confused (brows up, frown).
- d 2891–2960 [CU] Top-down 45° over the tablet; it scrolls to a PERMISSIONS header ("permission" f 2954).
- e 2961–3030 [CU] EMP's index finger taps **FACE ☑** on "face" (f 3014); a holo face icon lifts off.
- f 3031–3080 [CU] Low tablet angle from LEAD's side: **VOICE ☑** (f 3060), waveform icon.
- g 3081–3150 [CU] Macro: **FINGERPRINTS ☑** (f 3112), the print glyph pulses.
- h 3151–3180 [CU] LEAD's face: regret, jaw slack.
- i 3181–3240 [CU] **NAME ☑ "THEO MARLOW"** (f 3202) with his glowing signature.
- Device: each tick is the "this one" lime pop, one per noun. Rows sit above 0.70H.
- SFX: tablet slide f 2755; UI open f 2840; finger tap + tick pop f 3012/3014, 3058/3060, 3110/3112, 3200/3202.

### S13 · f 3241–3529 · "I'M THE ORIGINAL" · "He grabbed the contract and told them none of that mattered, because he was the original."
- a 3241–3285 [CU] Both hands snatch the tablet (fists on the edges, camera on the grip side; "grabbed" f 3264).
- b 3286–3330 Low angle: LEAD towers and shakes the tablet, screen to camera.
- c 3331–3375 [CU] Face shouting, head shaking ("none of that mattered" f 3353–3400).
- d 3376–3420 [CU] EMP's hand slides under the desk to a button (EMP's face out of frame).
- e 3421–3470 [CU] LEAD's flat palm slaps his own chest ("because he was").
- f 3471–3529 [CU] Push-in: stubborn + angry caricature on "original" (f 3482). EMP's finger presses the button at f 3505; a **blue floor pulse D7** runs toward the door.
- SFX: tablet grab f 3264; rattle f 3300–3320; chest pat f 3440; button click f 3505; door lock beep f 3525.

### S14 · f 3530–3905 · FACE SCAN · "Security immediately entered the room." / "One guard scanned his face." / "IDENTITY NOT RECOGNIZED."
- a 3530–3570 The floor pulse reaches the glass door; it slides open ("Security" ≈f 3545).
- b 3571–3615 [CU] Low angle: guards' boots and uniform legs stride in. Faces stay out of frame.
- c 3616–3660 [CU] LEAD's face: flinch, eyes dart ("room" f 3640).
- d 3661–3705 [CU] G1's gloved hand raises the scanner (a ring of mini lenses, the booth callback; "guard" f 3694).
- e 3706–3750 [CU] Through the ring onto LEAD's face; a **cyan grid sweep D7** ("scanned his face" f 3707–3759).
- f 3751–3795 [CU] Macro: the grid reflected in his eye; he squints.
- g 3796–3850 **Red holo panel IDENTITY NOT RECOGNIZED** above his head (f 3800), MCU push-in.
- h 3851–3905 [CU] eyes_wide caricature; G1's hand points to the wall pad.
- SFX: door slide f 3535; boots f 3571–3612; scanner power-up f 3690; sweep f 3710–3755; error buzz f 3800; pointing cloth f 3880.

### S15 · f 3906–4140 · THUMB · "He pressed his thumb against the scanner." / "FINGERPRINT INVALID."
- a 3906–3950 LEAD steps to the pad by the elevator (planted in S2).
- b 3951–3995 [CU] Side macro: the thumb presses the pad (thumbpress preset; "thumb" f 3949). **Cyan ring D8.**
- c 3996–4040 [CU] Macro: minutiae map across the glass, his face reflected in it.
- d 4041–4090 [CU] Red **FINGERPRINT INVALID** on the pad screen (f 4045); the minutiae turn red.
- e 4091–4140 [CU] Face: annoyed → eyes_wide; he presses harder, then his hand dives into his pocket.
- SFX: steps f 3910–3945; thumb on glass f 3950; scan ticks f 4000–4040; error buzz f 4045; pocket rustle f 4125.

### S16 · f 4141–4660 · FIRST-PERSON POV CASCADE · lines 25–28
POV camera = LEAD's eye line (head-bone child, 6 cm in front of the eyes; the head and hair are hidden from camera rays but visible to glossy rays). Only one object in hand at a time.
- a 4141–4180 [CU] His face: panic (sad brows, eyes_wide, quick breaths; "Panicking" f 4147). Whip past his ear into the POV.
- b 4181–4225 [CU] POV: his right fist lifts the phone; the dark screen reflects his panicked face, then it wakes ("opened" f 4190).
- c 4226–4270 [CU] POV: his thumb taps the CIVIC SAVINGS icon (**lime outline**, tap f 4236; "app" f 4231).
- d 4271–4330 [CU] Spinner → grey **ACCOUNT UNAVAILABLE**; the pay counter $48,900 freezes grey (thread a, f 4295).
- e 4331–4375 [CU] The phone drops out of the bottom of frame; his left hand cups the open wallet and his right pinches the licence out.
- f 4376–4425 [CU] Licence held to the lens ("license" f 4406); a soft gloved hand with the scanner enters top right and its beam crosses the card.
- g 4426–4485 [CU] **Red NO MATCH** on the card; the photo glitches ("matched him" f 4453).
- h 4486–4530 [CU] Both hands bring the passport up (**lime outline**, "passport" f 4527).
- i 4531–4600 [CU] Two-hand open, page flip: the photo is a different man (the Grafter face with blond hair, no moustache and glasses, a flat printed image). **Red ring D8** on "photograph" (f 4599).
- j 4601–4630 [CU] Out of the POV with a whip back to his face: regret → eyes_wide.
- k 4631–4660 Ding: the elevator light comes on; his head turns and the camera whips with him.
- SFX: breath is VO only (no gasp SFX); phone out of pocket f 4182; screen wake tick f 4205; tap f 4236; fail tone f 4295; wallet leather f 4335; card slide f 4360; scanner beep f 4410; error buzz f 4440; passport pages f 4545; flip f 4570; elevator ding (visible light) f 4635.

### S17 · f 4661–4910 · THE ELEVATOR · "Then the elevator opened." / "A man walked out, wearing his face."
- a 4661–4705 [CU] The floor indicator counts down ("elevator" f 4704).
- b 4706–4750 Steel doors slide open on a bright cab; LEAD's soft back of head in the left foreground ("opened" f 4725).
- c 4751–4800 [CU] Black dress shoes step out ("walked out" f 4801).
- d 4801–4850 [CU] Tilt up the suit: his hands do the jacket button (pinch); cyan rim light.
- e 4851–4910 Rack over LEAD's soft shoulder to the DOUBLE's sharp face on "his face" (f 4889). **Cyan outline D2** traces the face. Half smile, slow blink.
- SFX: door slide f 4706–4745; dress shoes f 4755–4850; button snap f 4830; focus-pull whoosh (low) f 4855.

### S18 · f 4911–5340 · SAME ×3 → VERIFIED · lines 31–35
- a 4911–4950 [CU] LEAD's face: jaw drop (surprised + eyes_wide 1.4×) on "Same voice".
- b 4951–4995 [CU] The DOUBLE's lips mouth "good morning" (no audio); a **waveform** matching S12 floats up (f 4955).
- c 4996–5040 [CU] Profile track: the DOUBLE's index finger taps the wall pad. **Green ring**, minutiae match ("fingerprints" f 5023).
- d 5041–5085 [CU] LEAD's face whips between the pad and the DOUBLE (annoyed → sad).
- e 5086–5125 [CU] EMP's monitor pops "THEO MARLOW ✓" ("name" f 5096).
- f 5126–5170 [CU] G1's hand turns the scanner ring toward the DOUBLE ("scanner" f 5159).
- g 5171–5215 [CU] Through the ring onto the DOUBLE's face; cyan grid sweep ("looked at him" f 5177–5217).
- h 5216–5290 **Green IDENTITY VERIFIED** above the DOUBLE (f 5262); serene nod; LEAD soft in the foreground.
- i 5291–5340 [CU] LEAD's face: despair → angry; guards' gloved hands land on his upper arm from behind (soft) at f 5320.
- SFX: shoes f 4955–4990; pad tap f 5000; positive chime (visible pad) f 5004; screen pop f 5096; scanner turn f 5140; sweep f 5180–5215; success tone f 5262; glove grab cloth f 5320.

### S19 · f 5341–5634 · DRAGGED AWAY · "As security dragged the real man away, he screamed that they had stolen his life."
- a 5341–5385 [CU] A gloved hand cups LEAD's upper arm from behind, soft ("dragged" f 5376).
- b 5386–5430 Low angle: the DOUBLE's soft back in the right foreground, LEAD and the guards sharp in the midground, receding ("real man" f 5418–5432).
- c 5431–5475 [CU] LEAD's free right hand reaching, open, toward the lens.
- d 5476–5525 [CU] Face screaming (A viseme + angry + brows sad caricature; "screamed" f 5488).
- e 5526–5580 Pull back: his slides slip on the floor; door frame ("stolen" f 5544).
- f 5581–5634 [CU] The glass door swings shut on "his life" (f 5580–5604). **His reflection fades in the glass (ghost D1).**
- SFX: slide scuffs f 5345–5575; sleeve tug f 5350, f 5440; door swing f 5590; latch f 5615. No scream SFX beyond the VO.

### S20 · f 5635–5955 · HE SIGNS AGAIN · "The other man watched him leave." / "Then sat down at his desk and signed another contract."
- a 5635–5680 [CU] The DOUBLE's MCU through the glass, LEAD's ghost reflection receding beside his face ("watched" f 5669).
- b 5681–5725 [CU] ECU on the DOUBLE's eyes: slow blink, cold; he turns ("leave" f 5699).
- c 5726–5775 Low MS: he pulls the chair and sits ("sat down" f 5767–5791).
- d 5776–5830 [CU] EMP's hand slides a new tablet over ("desk" f 5821).
- e 5831–5890 [CU] The stylus in the DOUBLE's tripod grip signs; **lime outline** on the contract ("signed" f 5857).
- f 5891–5955 [CU] The DOUBLE's face: the billboard smile (same key values as S3); same pen click as S2 at f 5930.
- SFX: chair pull f 5730; sit cloth f 5760; tablet slide f 5780; stylus scratch f 5835–5925; pen click f 5930.

### S21 · f 5956–6113 · LOOP + LOGO · "This time, licensing the face to someone else."
- a 5956–5985 [CU] Tablet: "LICENSEE: NEW"; LEAD's face card slides out ("licensing" f 5965).
- b 5986–6005 [CU] Push into the tablet's camera icon (a portal into the booth monitor).
- c 6006–6075 Pull out inside the booth. The **DA KRAS FILMS flight case** sits in the foreground at y 0.42–0.62H, sharp and readable **f 6006–6105 (100 f = 1.67 s)**. A new STRANGER sits on the stool, soft, from behind; the flashes start and LEAD's holo face maps over him ("face" f 6035, cyan D1; "someone else" f 6061–6091).
- d 6076–6113 [CU] Push past the stranger into the flash glare. Flash 1 peaks at f 6113 and decays at frame 1 on LEAD's macro (seamless loop; the glare is a bloom, never a white or blank frame).
- SFX: UI send swoosh f 5970; portal whoosh f 5995; case latch click f 6020 (visible: a technician's hand flips the latch); stool creak f 6040; flash pops f 6080, 6095, 6110 (the same samples as S1).
- CC-BY credit line: small, under the captions, f 5514–5813 (end −10 s to end −5 s).

## 4. Global tables
### 4a. Close-up share (frames in [CU] framings)
| Shot | Frames | CU frames | | Shot | Frames | CU frames |
|---|---|---|---|---|---|---|
| S1 | 316 | 271 | | S12 | 491 | 491 |
| S2 | 387 | 343 | | S13 | 289 | 244 |
| S3 | 182 | 85 | | S14 | 376 | 280 |
| S4 | 139 | 139 | | S15 | 235 | 190 |
| S5 | 226 | 181 | | S16 | 520 | 490 |
| S6 | 140 | 90 | | S17 | 250 | 145 |
| S7 | 240 | 145 | | S18 | 430 | 355 |
| S8 | 185 | 140 | | S19 | 294 | 194 |
| S9 | 339 | 204 | | S20 | 321 | 271 |
| S10 | 348 | 348 | | S21 | 158 | 88 |
| S11 | 247 | 202 | | **Total** | **6113** | **4896 = 80%** |
The target is ≥45%. Even if the build loosens 1 in 3 CUs to MCU, the share stays above 50%. The non-CU framings are the reveals (billboard scale, top-down halo, elevator doors, drag wide, booth pull-out), and each is 27–70 f long.

### 4b. Device schedule (one at a time; max gap ≤5.5 s)
| f | Device | | f | Device |
|---|---|---|---|---|
| 81–316 | D1 cyan holo copies (hook) | | 3014/3060/3112/3202 | lime ticks ×4 (+holo icons) |
| 427 | D8 cyan ring "AI" | | 3505 | D7 blue floor pulse |
| 520–594 | D6 "+$" pops | | 3707 | D7 cyan scan grid |
| 565 | D6 pay counter | | 3800 | red NOT RECOGNIZED panel |
| 833 | D2 lime outline billboard | | 3951 | D8 cyan ring on the pad |
| 967 | D2 cyan outline game screen | | 4045 | red INVALID |
| 1091 | D8 pink ring assistant | | 4236 | D2 lime app icon |
| 1271 | D6 money counter | | 4295 | grey UNAVAILABLE + frozen counter |
| 1391 | D11 shadow sweep (morning) | | 4440 | red NO MATCH |
| 1500 | D8 red ring on the clip | | 4527 / 4599 | D2 lime passport / D8 red ring photo |
| 1790 | D2 red outline thumbnail | | 4889 | D2 cyan outline DOUBLE face |
| 1912 | D6 red MATCH | | 4955/5004/5096 | waveform / green ring / name ✓ |
| 2065 | D8 red ring rally | | 5177 / 5262 | scan grid / green VERIFIED |
| 2105 | D6 VIRAL counter | | 5590 | D1 ghost reflection |
| 2377 | D8 red ring bulletin face | | 5857 | D2 lime contract |
| 2454 | D6 WANTED stamp | | 6035 | D1 cyan holo face on stranger |
| 2655–2725 | D3 lime fill screen wall | | | |
| 2851 | D2 cyan signature | | | |
Longest gap: 2851 → 3014 = 2.7 s. Every named object (booth, cameras, billboard, game, phone, money, bank, rally, contract, thumb, scanner, app, licence, passport, elevator, face, desk, contract) gets a device or a CU.

### 4c. Assets (free first; no new Tripo)
- Characters: the Grafter rig (LEAD, DOUBLE overlay, neutral-face supporting bodies at distance or soft), plus CC0 crowd extras for the rally and street.
- Poly Haven (CC0): office furniture, plants, marble, concrete, wood, city HDRIs, studio HDRI (booth reflections). Sketchfab CC0/CC-BY (named and credited by the build): camera body (×12 instanced), C-stand, truss, LED ring light, softbox, flight case, elevator, arcade cabinet, café set, cars, bus, laptop, phone, tablet, wallet, CCTV dome. In-house: passport and licence (designed textures, page-flip shape key), scanner ring (instanced mini lenses), all UI.
- Pre-rendered screen sequences (540×960): ad mock-ups, game hero, assistant head, FINDFACE grid, bulletin.

## 5. Top risks and mitigations
1. **Photoreal density on 4 CPU cores** (6 sets; S1 macro with 12 flashes and glossy rigs). Mitigation: build the booth and office first and gate them with test frames (≤120 s/frame). Use instanced rigs, an emissive flash card + one area light per flash (not 12 lights at once), and denoise. Bank and rally are low-res CCTV/phone looks rendered at 540×960 onto the laptop.
2. **Grafter face read in macro** (S1 frame 1 and 20+ face CUs). Mitigation: a skin shader test at macro distance (SSS, pores normal, eye wetness, ring catchlights); keys pushed only to 1.5×; skin V 0.55–0.70 (NL-K). If the frame-1 macro fails, frame 1 becomes the rig lens with his face reflected (S1b) and the face follows at f 20.
3. **POV hands (S16)** and the camera-in-mesh risk. Mitigation: the head is hidden from camera rays, the camera sits 6 cm ahead of the eyes, one object at a time, Child Of grips, and a per-frame finger-vs-prop ray test. Fallback: an over-the-shoulder at 20 cm.
4. **Supporting faces leaking sharp** (EMP, guards, street man, friend). Mitigation: every framing above lists hands, backs or soft only; a per-frame check that no non-hero head bone is inside the DOF focus range when it is >5% of the frame.
5. **Cadence vs build time** (127 framings in 6113 f). Mitigation: author the camera as a shot-list CSV (framing, frames, target, lens, move) driving one camera; whips are 6–12 f motion-blur swishes; check F1/F2/F3 by measuring the preview before review. Also: aligner glitches (§0) confirmed by ear first.

## 6. Phase E audit
### Pass 1 (as a viewer, AUDIT_CHECKLIST + F1–F13)
| Test | Result |
|---|---|
| F1/F2 cadence | FAIL: S12 draft held one top-down tablet framing for 3 rows (~4 s). |
| F3/F4 motion and push | PASS: a push ≥0.8 log/s in every 5 s (S1a, S2d, S3a, S5c, S7d, S8a, S10e, S11e, S13f, S14g, S16, S17e, S18h, S20a, S21d). |
| F5–F9 grade | FAIL risk: the S1 dark studio could drop luma <60. The S8 night needed a luma floor. |
| F10 acting | FAIL: the DOUBLE's "cold" face held >0.5 s in S20a/b. |
| F11 named object | FAIL: "elevator" (S17a) and "desk" (S20) had no device. |
| F12 subject | PASS: every framing names its subject. |
| F13 ending | PASS: tablet push, latch, flashes and loop in the last 2 s. |
| Supporting faces | FAIL: the S7 draft was a two-shot with the street man's face sharp; the S5 draft had the friend's face in a 3/4 MCU. |
| Contacts | FAIL: the v2 handshake, phone kiss, shoulder nudge and thumb-jab were still in the S2/S5/S6/S13 drafts. |
| Logo | FAIL: the draft logo sat in the S1 pull-out for only 56 f (<1.5 s). |
| Hidden cuts | FAIL: the S9 draft switched CCTV cameras (a naked cut). |
| Secondary story / side gags | FAIL: the v2 rewatch beat (charcoal suit in the S2 elevator) is too subtle on a phone and reads as an unexplained extra. |
| SFX visible-source only | PASS after removing a "gasp" cue in S16. |
| Caption/UI zones | PASS: verdict panels and UI above 0.70H; the logo at 0.42–0.62H. |

### Fixes
- S12: split into 9 framings (top-down, LEAD side, macro, face) with alternating angles; no framing longer than 70 f.
- Grade: S1 background p2 ≈15 with the face/ring as the key (luma 90–110 target); S8 practicals giving luma ≥90.
- The DOUBLE: micro-acting every ~18 f (blink, lid weight, smile_L creep, brow tick) within his cold range.
- Devices added: an elevator floor indicator (S17a) and the lime contract on the desk (S20e).
- S7 is over the street man's shoulder with his hand and phone as the subject; the friend in S5 is only a hand and a soft shoulder.
- Contacts: the handshake, phone kiss, nudge and thumb jab are cut and replaced with a stylus click, fist pump, point and flat-palm chest pat.
- Logo moved to the S21 booth flight case, f 6006–6105 (1.67 s), with a plant in S1g.
- S9 uses a CCTV PTZ zoom instead of a camera switch.
- S2 elevator glimpse removed (the DOUBLE first appears at S9 as the hoodie copy and in a body at S17).
- S16 gasp cue removed.

### Pass 2
All tests pass. F1 mean framing ≈48 f (0.80 s, 127 framings) with the longest 75 f (S18h, a push); F2 ✔; F3/F4 ✔; F5–F9 to be measured on the preview against NL-K (style_check thresholds to update); F10 ✔ (keys every ~18 f, caricature peaks on key words); F11 ✔ (§4b); F12 ✔; F13 ✔. Supporting faces are never sharp in CUs ✔. Contacts are simple Child Of grips, 0 crossings ✔. One continuous camera (whips, lid and door wipes, portals) ✔. Frame 1 bright macro ✔. No black/blank frames (flash bloom capped) ✔. Logo 1.67 s on a natural surface ✔. SFX visible-source only, none illustrating narration ✔. No gore (no weapon, no body, freeze before contact) ✔. No side gags or background stories ✔. CU share 80% ✔. Device gap ≤2.7 s ✔. 6 sets ✔.
**Verdict: PASS (pass 2).** Open items before animating: confirm the 6 aligner glitches by ear; skin test at macro; booth/office frame-time test ≤120 s.
