# SUR-001 "A Knife Went Through His Eye and Brain — And He Was Still Talking": Final Animation Production Plan
VO: not recorded yet. Timed from the script at 2.7 words/s + 0.4 s per line break (205 words, 27 lines) → VO 0.00–86.33 s, plus a 2.0 s logo tail.
**frames 1–5301 @60 fps (88.33 s)** · 1080×1920 · Cycles CPU · one continuous camera · Plan v1 (FAST) · **Status: AUDITED (pass 2): PASS, pending the VO**
Retime every key with `blender/pipeline/retime_to_vo.py` when `blender/director/vo/SUR-001_VO.mp3` lands. Character animation is extended at 1×, never stretched.
Folder `blender/SUR-001_v201`, branch `claude/sur-001-v201`. Cast: MAIN, OLDER, SECOND (rigs from `blender/characters/cast_nl/`).

## MAIN: role and screen share (MAIN CHARACTER RULE)
MAIN (moustache, mustard tee) **is the patient and the lead.** Every "he/his" in the VO is him. He is on screen in 15 of 17 shots (all except the
cross-section S9–S10, which is *his* head in anatomy form). **Screen share: about 74% of runtime with his face or body in frame, and about 50% with his face
readable.** OLDER (glasses, white moustache) is the lead neurosurgeon. SECOND is the assisting doctor. WOMAN is not used. There are at most 3 bodies per frame.

## Phase A: research and comprehension
- **Sources (this is a type of injury, not a named case; nothing on screen names a person, place or date):**
  - Transorbital knife injury, blade lodged near the cavernous sinus/temporal fossa. The patient was awake and oriented, and the knife was left in place until surgery: [Case Rep Crit Care 2014, PMC4189941](https://pmc.ncbi.nlm.nih.gov/articles/PMC4189941).
  - Knife through the orbit into the middle cranial fossa. A fronto-temporal craniotomy, then the knife was disengaged and removed under direct vision with attention to the vessels, and there was no deficit: [Indian J Neurotrauma 2014](https://thieme-connect.de/products/ejournals/pdf/10.1016/j.ijnt.2014.03.002.pdf).
  - Stab wounds to the brain. Craniotomy and vascular control before extraction: [Thieme case series](https://www.thieme-connect.com/products/ejournals/html/10.1055/s-0031-1275257?lang=en). Knife tip against the carotid, with the team prepared for bleeding, and the artery stayed intact: [Kansas Health System 2020](https://www.kansashealthsystem.com/news-room/patient-stories/2020/01/endovascular-expertise-prevents-tragedy). Survivor of an eye stab with no brain damage: [Fox News 2016](https://www.foxnews.com/health/man-survives-knife-in-eye-socket).
- **Accuracy rules for the build:**
  - An impaled object is **left in and stabilised**, so a gauze ring/donut goes round the handle on the bandaged right eye.
  - The scan is CT, with the patient lying flat. A mobile CT gantry on floor rails in a hybrid OR is real, and it lets the patient stay on one table (no transfer move).
  - "Removed part of his skull" = a craniotomy bone flap near the orbit roof/temple, shown ONLY on the clean anatomical cross-section.
  - The withdrawal is slow and along the entry axis. The artery is generic and unlabelled (consistent with the internal carotid). Do not show a gap number ("dangerously close" only).
  - In the OR he is **under general anaesthesia**: left eye closed, and the drape screen at chin height hides any airway gear.
  - The recovery is next morning in a ward bed with a right eye pad and a head bandage.
  - No blood anywhere. The steel is clean and polished.
- **The film needs:** the patient awake with the knife handle (the hook and payoff image), the abilities test, the CT scan and monitor graphic, an anatomical cross-section (skull,
  brain, blade, artery, skull window), the gloved withdrawal, the full knife on a tray, the wait, the waking up, the same abilities test again, and a loop back to frame 1.
- **Tone:** astonishing, medical, respectful. Mass-audience safe.

## Phase B: creative exploration
| Approach | Idea | Orig. | Clarity | Ent. | Ret. | Feas. |
|---|---|---|---|---|---|---|
| 1 Three rooms, walk-throughs | ER → CT room → OR → ward, with the camera travelling corridors | 3 | 4 | 3 | 3 | 2 (4 sets, long empty travel) |
| 2 Cross-section only | Everything on an anatomical model on a cyan backdrop | 3 | 4 | 2 | 2 | 5 (but MAIN's face is absent, which breaks the MAIN rule) |
| 3 **One hybrid OR + monitor portals** | Patient stays on one table, the CT gantry rolls to him, and the camera dives through the boom monitor into the cross-section and back out (the room changes from awake to prepped while we are "inside"), then exits a ward monitor | 5 | 5 | 4 | 5 | 4 |
**Chosen: 3.** Two sets plus one graphic stage. Screens act as portals (VI-123). The ghost of the expected collapse (new VI-141) and a callback rhyme of the abilities test (new VI-142).

## Phase C: visual narrative architecture
- **Hook (frame 1):** a bright close, low 3/4 from his right side. A walnut knife handle juts diagonally out of a gauze ring over the right eye, toward the lens. His LEFT eye is open
  and blinking, and his moustache moves mid-sentence. There is a yellow neon outline on the handle by f20. The question: *how is he talking?*
- **Primary line:** impaled but talking → abilities → scan finds the artery → can't pull → skull window → slow withdrawal → free → wait → wakes → abilities again → loop.
- **Secondary line / background / DCU:** NONE (client rule). The only background motion is narrative: vitals monitor trace, gantry, drapes, window light.
- **Escalation:** the talking oddity (mild) → the artery on the scan (danger) → the ghost "slice" (peak fear) → mm-by-mm withdrawal (tension) → the knife free (relief) → the wait (doubt) → eyes open (payoff).
- **Reveals:** the scan (S6), the cross-section dive (S9), the skull window (S10), the room already prepped as we exit the screen (S11), and the full blade length on the tray (S13).
- **Anticipation:** "Will pulling kill him?" opens at S8 and pays off at S13. "Does his brain still work?" opens at S14 (grey brain regions + "?") and pays off at S17 (regions light up on talk/think/move).
- **Callbacks:** the S4 arms/feet test is repeated shot-for-shot in S16. The S1 framing returns in S17 with a ghost knife outline at the exact handle position, then dissolves. Loop: the last frame matches frame 1.
- **One continuous camera route (always through empty space ≥0.3 m from all geometry, level horizon, PCHIP path):**
  Set A hybrid OR. Table centre at origin, head toward +Y, his right side = −X. The boom monitor hangs at head-left (+X, z 1.9 m), so the camera can see it over the patient without crossing him.
  S1 low right-side close (−X, z 1.15) → S2 rise and drift to his right profile → S3 pull back to a medium from the foot-right diagonal → S4 tilt down his body to the feet, then
  S5 glide up the body's right side back to the face → S6 back off to a medium-wide, the gantry rolls in along +Y behind his head (never between lens and face) → whip right (55°/s, clear air above the table) →
  S7 push onto the boom monitor → S8 whip back down-left to his right side for the hand → S9 **portal 1:** push into the boom monitor until the screen fills 100% of the frame with the
  CT graphic, then the matching frame continues on the cross-section stage (Set C) → S10 orbit/push in the cross-section, then pull straight back out through the screen into the prepped Set A →
  S11–S13 on his right side and up to the monitor → S14 **portal 2:** push into the OR monitor's brain graphic, exit from the identical graphic on the ward monitor (Set B) and pull back →
  S15–S17 in Set B, ending on the frame 1 angle (right side, low, close).
  Portal rule: the screen image in the room is a pre-render of the Set C camera, so the frames on both sides of the switch are identical, and there is never a blank or black frame.

## Beat table (estimated; frame = 1 + round(s × 60))
| Beat | Start s | End s | Start f | End f | Words | Line | Shot |
|---|---|---|---|---|---|---|---|
| B01 | 0.00 | 2.96 | 1 | 179 | 8 | The knife went straight through his right eye... | S1 |
| B02 | 3.36 | 5.96 | 203 | 358 | 7 | and buried itself deep inside his brain. | S2 |
| B03 | 6.36 | 7.84 | 382 | 471 | 4 | But instead of collapsing... | S3 |
| B04 | 8.24 | 9.72 | 495 | 584 | 4 | the man kept talking. | S3 |
| B05 | 10.12 | 13.82 | 608 | 830 | 10 | He could answer questions and move his arms and legs. | S4 |
| B06 | 14.22 | 17.93 | 854 | 1077 | 10 | And the knife was still sticking out of his face. | S5 |
| B07 | 18.33 | 23.14 | 1101 | 1389 | 13 | Doctors scanned his head and found the blade had gone through his brain... | S6 |
| B08 | 23.54 | 26.13 | 1413 | 1569 | 7 | stopping dangerously close to a major artery. | S7 |
| B09 | 26.53 | 28.76 | 1593 | 1726 | 6 | They couldn't just pull it out. | S8 |
| B10 | 29.16 | 33.97 | 1750 | 2039 | 13 | Because even the slightest movement could slice the artery open inside his skull. | S9 |
| B11 | 34.37 | 38.07 | 2063 | 2285 | 10 | So surgeons removed part of his skull around the blade... | S10 |
| B12 | 38.47 | 41.81 | 2309 | 2509 | 9 | giving them access to the blood vessels beside it. | S10 |
| B13 | 42.21 | 44.80 | 2533 | 2689 | 7 | Then they began sliding the knife backwards... | S11 |
| B14 | 45.20 | 47.79 | 2713 | 2869 | 7 | through the exact path it had entered. | S11 |
| B15 | 48.19 | 49.30 | 2893 | 2959 | 3 | Millimeter by millimeter. | S12 |
| B16 | 49.70 | 52.67 | 2983 | 3161 | 8 | Because if the blade shifted sideways even once... | S12 |
| B17 | 53.07 | 55.29 | 3185 | 3318 | 6 | it could cut into the artery. | S12 |
| B18 | 55.69 | 58.28 | 3342 | 3498 | 7 | Eventually, the entire knife was pulled free. | S13 |
| B19 | 58.68 | 60.90 | 3522 | 3655 | 6 | Then the doctors had to wait... | S14 |
| B20 | 61.30 | 65.01 | 3679 | 3901 | 10 | because surviving the surgery didn't mean his brain still worked. | S14 |
| B21 | 65.41 | 66.89 | 3925 | 4014 | 4 | But the next morning... | S15 |
| B22 | 67.29 | 68.77 | 4038 | 4127 | 4 | he opened his eyes. | S15 |
| B23 | 69.17 | 70.65 | 4151 | 4240 | 4 | He could speak normally. | S16 |
| B24 | 71.05 | 73.27 | 4264 | 4397 | 6 | He could understand everything around him. | S16 |
| B25 | 73.67 | 77.01 | 4421 | 4621 | 9 | And he could still move his arms and legs. | S16 |
| B26 | 77.41 | 82.22 | 4645 | 4934 | 13 | The knife had passed straight through his eye and deep into his brain... | S17 |
| B27 | 82.62 | 86.33 | 4958 | 5181 | 10 | without taking away his ability to talk, think, or move. | S17 |
| tail | 86.33 | 88.33 | 5181 | 5301 | – | DA KRAS FILMS logo (f5185–5301, 1.93 s); CC-BY credit line f4701–5001 (end −10 s to −5 s) | S17 |
Word frames inside the beats are estimated at 2.7 w/s (e.g. "artery" B08 ≈ f1549). The action leads the word by 6–12 frames (VI-135).

## Highlight devices (named objects, on their word, 12 f in and out, one object at a time)
| Object | Device | Fires at (est. frame) |
|---|---|---|
| Knife (handle / whole knife) | Yellow neon inverted-hull + fresnel rim (VI-131) | f20 (S1), f877 (S5), f2620 (S11), f3460 full knife (S13); ghost yellow outline f4669–4930 (S17) |
| Right eye | Thin white ring pop on the gauze ring | f150 |
| Brain | Lime rim on the brain section in the sticker panel / monitor | f340, f1369, f4915 |
| Artery | Red neon tube outline, pulsing at the heart rate (in graphics/cross-section only) | f1549, f1890, f2420, f3301 |
| Skull window | Cyan dotted cut line traces round the entry point, then the flap gets a cyan rim and lifts | f2107–2281 |
| Monitor (scan) | Cyan bezel glow + a scan line sweeping the image | f1123 (on "scanned") |
| Blade path | Green dotted line along the knife axis, in-world and on the monitor | f2779–2869 |
| Brain abilities | Lime fill pops on 3 regions (speech, frontal, motor) on the ward monitor | grey "?" f3835–3901; lime f5113 / f5137 / f5161 |

## Phase D: shot plan (17 fields per shot; fields 6/7 are "none" by client rule)
### S1 · 0.00–3.35 s (f1–202)
1 S1 · 2 0.00–3.35 s, f1–202 · 3 "The knife went straight through his right eye..."
4 Bright close-up: the knife handle juts out of the gauze ring over his bandaged right eye, and he is mid-sentence.
5 His left eye blinks at f40 and darts toward the handle at f120. Brow up on "straight", lips moving (viseme loop), a calm half-smile (the oddity).
6 none · 7 none · 8 Vitals trace moves on the boom monitor (soft, top-left), and the surgical light flares.
9 Low 3/4 from his right, 28 mm. His face fills 60%, the handle points diagonally toward the lower-right third, clear of the caption band (the face sits in the upper-middle third).
10 Slow arc of 12° round to the front + push 0.15 m. It never stops.
11 Focus on the handle and eye at f/8. Yellow rim on the handle at f20, white ring on the eye at f150.
12 The impossible image held in frame 1, plus the "how is he talking?" question.
13 Continuous rise and drift to his right profile.
14 f40 a faint cloth rustle (head shift) · f120 the vitals monitor beep (visible) repeats every 50 f under the whole scene at −28 dB.
15 MAIN (mustard tee) on the radiolucent table, back raised 40°, gauze ring and knife prop (Child Of the head bone), Set A.
16 Knife: Child Of the head bone, entry at the eyelid centre, axis 15° up and 10° medial. The gauze ring is shrinkwrapped. Use mouth visemes, and the eye blink on both lids (the right lid is closed under the bandage).
17 The handle angle and length are identical in S5, S11 and the S17 ghost. Mustard tee until S10.

### S2 · 3.36–6.35 s (f203–381)
1 S2 · 2 3.36–6.35 s, f203–381 · 3 "and buried itself deep inside his brain."
4 A sticker-border panel (VI-133) pops in, upper third beside his head, with the clean cross-section: the blade path ends deep in the brain.
5 MAIN keeps talking and lifts his chin a little. His eye glances up toward the panel side (thought, not a look at the camera).
6 none · 7 none · 8 Vitals trace.
9 MCU right profile. The head is in the lower-middle third and the panel in the upper third (above the captions).
10 Drift up 0.2 m and a 10° pan, then hold the drift.
11 The panel pops in 6 f with overshoot at f250. The brain gets a lime rim at f340.
12 New information picture plus pop motion.
13 Panel shrinks back into the monitor position (top-left) at f370 as the camera pulls back.
14 f250 a soft panel pop (visible UI) · vitals beep continues.
15 Panel = a texture of the Set C cross-section pre-render.
16 The panel is a plane parented to the camera with a white 24 px border.
17 The cross-section design matches S9/S10.

### S3 · 6.36–10.10 s (f382–607)
1 S3 · 2 6.36–10.10 s, f382–607 · 3 "But instead of collapsing... the man kept talking."
4 A **ghost of the expected outcome** (VI-141): a translucent cyan silhouette of MAIN slumps back limp from his real body (f420–470) and dissolves upward. The real MAIN stays upright and keeps talking to OLDER.
5 MAIN gestures with his left hand on "talking" (open palm, hand away from the face). OLDER (scrubs, no mask yet) nods and his brows rise in disbelief.
6 none · 7 none · 8 Vitals trace.
9 Medium from the foot-right diagonal, waist up. MAIN is centre and OLDER on the left edge, his face readable.
10 Pull back 0.6 m with a slight lateral truck.
11 The ghost draws the eye at f420, then the eye snaps back to the talking mouth.
12 Contrast between expectation and reality.
13 Tilt down his body (S4).
14 the ghost is silent · f540 cloth rustle (MAIN's arm gesture) · f560 OLDER's scrub cloth rustle.
15 MAIN, OLDER (scrub overlay: royal blue + surgical cap, glasses kept).
16 Ghost = a duplicate mesh with the slump action, fresnel cyan, alpha 0.35 → 0 over 18 f with a noise mask. Arms with natural bends, hands apart.
17 OLDER stands at the head-right (−X, upstage of the camera) from S3 to S13, so his arms never cross MAIN.

### S4 · 10.12–14.20 s (f608–853)
1 S4 · 2 10.12–14.20 s, f608–853 · 3 "He could answer questions and move his arms and legs."
4 OLDER asks (mouth moves) and MAIN answers twice with nods (f655–697). MAIN lifts both forearms and opens and closes his hands (f750–790), then lifts his right knee and flexes the feet in the grey slides (f800–840).
5 MAIN gives a confident nod with a little smile. OLDER gives a quick glance at the feet.
6 none · 7 none · 8 Vitals trace.
9 MCU on his face → CU on his hands (chest height) → CU on his feet. A 3-step tilt-down.
10 Continuous tilt and dolly along his body's right side, about 0.5 m out.
11 One action per word: questions, arms, legs.
12 Rapid literal changes every 0.7 s.
13 Glide back up the body to the face (S5).
14 f660 and f690 soft neck/cloth rustle on the nods · f760 cloth rustle on the arm lift · f815 slide-sandal scuff + a creak of the table pad.
15 MAIN, OLDER, the table.
16 Hands: relaxed → open_alarm → relaxed presets, wrists inside limits. Knee lift 35°. Feet stay on the pad (no hover).
17 THIS EXACT TRIPLET returns in S16 (the callback).

### S5 · 14.22–18.32 s (f854–1100)
1 S5 · 2 14.22–18.32 s, f854–1100 · 3 "And the knife was still sticking out of his face."
4 Macro of the handle in the gauze ring, then a pull to the face. The handle trembles a few mm as he talks.
5 His left eye glances down-right at the handle and he gives a small wince-smile ("yes, still there").
6 none · 7 none · 8 Surgical light glint travels along the brass rivets.
9 Macro (handle fills 1/3 of the frame, f/11), then a front CU of the face.
10 Rise up the body, push to the macro, then pull back to the face. An arc of 20°.
11 Yellow rim at f877. The face is readable on "face" (f1057).
12 Hero macro (VI-114), held at most 1 s.
13 Back off to a medium-wide as the table back lowers.
14 f1000 table motor hum (the back lowers to flat, f1000–1090, visible) · vitals beep.
15 Knife macro material: walnut, brass rivets, specular 0.5.
16 Handle tremble = noise on a child empty, ±1.5 mm, synced to the visemes. The table back lowers 40° → 0° over 90 f.
17 Patient is flat from f1090 to the end of S13.

### S6 · 18.33–23.52 s (f1101–1412)
1 S6 · 2 18.33–23.52 s, f1101–1412 · 3 "Doctors scanned his head and found the blade had gone through his brain..."
4 The mobile CT gantry rolls along its floor rails until his head is inside the ring, and the red alignment laser line lands on his forehead. SECOND at the gantry control panel taps start (button press, f1110). The camera whips to the boom monitor: the scan builds slice by slice, and the blade is a bright line through the brain.
5 MAIN lies still and his left eye watches the ring. SECOND checks the screen with a focused squint.
6 none · 7 none · 8 Gantry ring lights cycle, and the monitor scan line sweeps.
9 Medium-wide from the right-foot diagonal (the gantry is behind the head, never between lens and face), then a monitor CU, screen in the upper-middle.
10 Truck back 0.8 m, then a 55° whip right through clear air above the table at f1280.
11 Monitor cyan bezel glow at f1123. The blade in the scan gets a yellow line at f1261 and the brain a lime rim at f1369.
12 New machine motion + reveal by the whip.
13 Push onto the monitor (S7).
14 f1110 panel button click (SECOND's finger, visible) · f1125–1230 gantry roll whir + CT rotor hum · f1280 camera whoosh · vitals beep.
15 SECOND (royal-blue scrubs), CT gantry on rails, the boom monitor.
16 SECOND: one point/press contact on a large flat button (fingertip on the surface, no grip). The gantry moves on a linear path, eased.
17 The scan graphic is the same cross-section geometry as S9 (same blade angle).

### S7 · 23.54–26.52 s (f1413–1592)
1 S7 · 2 23.54–26.52 s, f1413–1592 · 3 "stopping dangerously close to a major artery."
4 Monitor close: the blade tip, and right beside it a red artery pulsing. A thin bracket marks the tiny gap (no number).
5 (no faces: the screen carries the beat; MAIN's face returns 1.3 s later in S8)
6 none · 7 none · 8 Vitals trace beside the scan (same monitor).
9 Screen CU, 80% of the frame, tilted 8° for depth. The tip is in the upper-middle.
10 Push 0.25 m + a 6° roll-free orbit.
11 Red artery outline at f1549 pulses 3×.
12 The danger image, the first threat.
13 Whip back down-left to his right side (S8).
14 Vitals beep (on screen) · f1585 whoosh on the whip.
15 Boom monitor (graphic = pre-rendered Set C sequence).
16 The pulse is synced to the monitor HR (72 bpm).
17 The artery colour and route match S9/S10/S12.

### S8 · 26.53–29.15 s (f1593–1749)
1 S8 · 2 26.53–29.15 s, f1593–1749 · 3 "They couldn't just pull it out."
4 OLDER's gloved hand reaches toward the handle from the patient's right side, **stops about 8 cm short** (f1660), fingers open, then withdraws. He shakes his head once.
5 OLDER: lips pressed, a slow head shake. SECOND: a glance to OLDER. MAIN: his eye looks up at them, a worried brow.
6 none · 7 none · 8 Vitals trace.
9 Medium close, camera on the hand side. Hand, handle and MAIN's face all in frame; the hand stays above the caption band.
10 Lateral truck 0.3 m following the hand.
11 The gap between hand and handle is the subject.
12 Suspense: no contact.
13 Push up toward the boom monitor (portal 1).
14 f1610 glove/sleeve rustle on the reach · f1700 rustle on the withdraw.
15 OLDER (gloves = MPFB hand + latex material), MAIN, SECOND.
16 **ZERO contact.** Hand pose relaxed_even, elbow 90°, the arm stays outside MAIN's body volume.
17 OLDER at −X (MAIN's right, the camera side). The hand never enters the caption band.

### S9 · 29.16–34.35 s (f1750–2062)
1 S9 · 2 29.16–34.35 s, f1750–2062 · 3 "Because even the slightest movement could slice the artery open inside his skull."
4 **Portal 1:** the camera pushes into the monitor until the CT graphic fills the frame (f1800), then continues on the Set C cross-section stage: the large clean half-section of skull, brain, blade and artery on a cyan backdrop. A red translucent ghost blade wobbles 4° sideways (f1819–1861), and the artery flashes red where the ghost touches it (f1885–1945).
5 (no characters: the anatomy is the actor)
6 none · 7 none · 8 Backdrop gradient breathes slowly. The artery pulses.
9 Cross-section 3/4, skull filling 70%, and the contact point in the upper-middle.
10 Push-through, then an orbit of 25° + a push to the contact point. The framing changes every ~0.8 s.
11 Ghost blade (red) → artery flash. The skull rim reads at f2017 ("skull").
12 Peak fear picture. A new world opens (VI-107).
13 Continue the orbit to the skull-top view (S10).
14 f1795 whoosh on the push-through · otherwise no SFX (graphic world; the VO carries it).
15 Set C: a cyan studio backdrop (#6BB4CD → #3FA0C8), the anatomical skull + brain halves, the blade, an artery tube.
16 The ghost blade is a duplicate with an emission material. The real blade stays still. Section caps are clean pink-cream brain with cream bone.
17 Portal frame f1800: the screen image and the Set C render must match pixel for pixel (same camera from a pre-render).

### S10 · 34.37–42.20 s (f2063–2532)
1 S10 · 2 34.37–42.20 s, f2063–2532 · 3 "So surgeons removed part of his skull around the blade... giving them access to the blood vessels beside it."
4 A cyan dotted line traces a window around the entry region on the skull (f2107–2197). The bone flap lifts and slides aside (f2221–2281). The camera pushes into the window: the artery and branch vessels light up beside the blade, one by one (f2401–2443), with a green access ring. Then the camera pulls straight back out through the screen into the room (f2500–2532).
5 (anatomy)
6 none · 7 none · 8 Artery pulse.
9 Skull-top 3/4 → window CU → pull-out.
10 Orbit 30°, push 0.4 m into the window (no geometry within 0.3 m), then pull back 1.2 m through the screen plane.
11 Skull window cyan rim. The vessels are red, one at a time.
12 Mechanism reveal + the room state changed on exit (S11).
13 Exit from the screen reveals the prepped OR.
14 f2225 a soft bone-flap lift "click" (a visible part moving, low level) · f2510 whoosh on the pull-out.
15 Set C. The flap is a boolean-cut piece of the skull with thickness.
16 The flap moves on one float (VI-EAR-03 style). **During f1800–2510 the Set A state is swapped** (drapes, caps, masks, his eye closed, tee hidden under the drape).
17 MAIN's tee is no longer visible after S10 (draped, justified).

### S11 · 42.21–48.18 s (f2533–2892)
1 S11 · 2 42.21–48.18 s, f2533–2892 · 3 "Then they began sliding the knife backwards... through the exact path it had entered."
4 The prepped OR: blue drapes with a window around the right eye, MAIN asleep (left eye closed, forehead visible). OLDER's gloved right hand is **already wrapped round the handle** when the camera arrives, and he draws it back along its axis very slowly. A green dotted path line extends along the axis (f2779–2869), and the boom monitor in the upper third shows the graphic blade retracting along the same line.
5 OLDER: eyes locked on the monitor, then the hand. SECOND (masked) watches the monitor, his eyes moving with it.
6 none · 7 none · 8 Surgical lights, vitals trace.
9 Low medium on the hand side: the hand and handle in the middle third, the monitor upper-left, MAIN's closed eye visible.
10 A slow push 0.3 m + a 10° arc toward the axis line.
11 Yellow rim on the knife at f2620, green path at f2779.
12 Tension: a slow, steady, visible motion.
13 Push down into the handle macro (S12).
14 f2600 one soft glove creak on the grip tightening · vitals beep · f2650 a faint metal slide (very low).
15 OLDER + SECOND (cap, shrinkwrapped mask, scrubs), drapes (rigid meshes, no sim), drape screen at chin height.
16 **Only hand contact in the film:** wrap_grip, knife Child Of OLDER's hand bone from f2533 (switch from the head bone, keyed at f2505 while inside the portal). Withdrawal 6 mm/s on the knife axis. The arm comes from outside the drape and never crosses MAIN's face.
17 Knife axis identical to S1. OLDER's mask: ATTACH = 0.

### S12 · 48.19–55.68 s (f2893–3341)
1 S12 · 2 48.19–55.68 s, f2893–3341 · 3 "Millimeter by millimeter. Because if the blade shifted sideways even once... it could cut into the artery."
4 Macro at the gauze ring: clean polished steel appears as the handle base moves out. A mm-scale UI line beside it ticks 3 steps (f2893–2959). The camera rises to the monitor: a red ghost blade tilts sideways (f3073) and the artery flashes red (f3301). Below, OLDER's real hand stays rock steady.
5 SECOND's eyes widen above his mask (f3080). OLDER blinks once and holds his breath (shoulders still, slow blink).
6 none · 7 none · 8 Vitals trace, a steady rate.
9 Macro (f/11) → a vertical rise → monitor MCU with OLDER's hand soft in the lower-middle and SECOND's eyes upper-right.
10 Crane up 0.5 m along clear air beside the drape, with a slight orbit.
11 mm ticks → red ghost → artery red.
12 "What if" danger, the second peak.
13 Pull back to a medium for the release (S13).
14 f2900–2959 a faint metal slide (the steel visibly moving) · vitals beep (on screen) · no tick sounds for the UI ruler.
15 As in S11.
16 Steel: clean, no blood. mm UI = an in-world thin line with tick marks (VI-134).
17 Ghost red matches S9.

### S13 · 55.69–58.67 s (f3342–3521)
1 S13 · 2 55.69–58.67 s, f3342–3521 · 3 "Eventually, the entire knife was pulled free."
4 OLDER lifts the whole knife clear (the long blade's full length gets a yellow outline at f3460), turns it 30° to show it, and lays it on the steel tray on the Mayo stand (f3490). Monitor: the artery outline turns green (intact).
5 OLDER: a long exhale, his shoulders drop. SECOND: a small nod, his eyes smiling above the mask.
6 none · 7 none · 8 Vitals steady.
9 Medium side view, the knife's full length horizontal in the middle third.
10 Pull back 0.5 m + an arc to follow the knife to the tray.
11 The full knife is the subject.
12 Payoff of "will pulling kill him?" + the blade length surprise.
13 Push into the monitor's brain graphic (portal 2).
14 f3455 a soft metal slide as the tip clears · f3492 the knife sets down on the tray (clean metal clink) · f3500 glove rustle on the release.
15 Mayo stand + kidney/flat steel tray.
16 Release: the knife's Child Of is switched to the tray at the contact frame, lying exactly on the surface (no drop). Hand relaxed after.
17 The knife stays on the tray. It never appears again except as the S17 ghost.

### S14 · 58.68–65.40 s (f3522–3924)
1 S14 · 2 58.68–65.40 s, f3522–3924 · 3 "Then the doctors had to wait... because surviving the surgery didn't mean his brain still worked."
4 **Portal 2:** push into the OR monitor's brain graphic and exit from the identical graphic on the ward monitor. Pull back: MAIN asleep in the ward bed (head bandage, right eye pad, warm cream gown with a mustard print), OLDER (cap off) and SECOND beside the bed, waiting. The window light changes from evening amber to a soft blue night (still bright). Ward monitor: the speech, frontal and motor regions are grey and a "?" pulses (f3835–3901).
5 OLDER glances from the monitor to MAIN (f3700). SECOND shifts his weight and glances at the window. MAIN breathes slowly (chest rise).
6 none · 7 none · 8 The light pool slides across the blanket (time passing, VI-104).
9 Medium-wide from the foot-left diagonal, the bed centre, the monitor upper-right, all 3 faces readable.
10 Pull back 1.0 m, then a slow 15° arc. The light change keeps the frame alive.
11 The grey regions + "?" are the open question.
12 Anticipation: does his brain work?
13 Push to his face as the sun rises (S15).
14 f3540 whoosh on the portal · f3700 OLDER's cloth rustle · f3760 SECOND's shoe shuffle · ward monitor beep (visible) every 50 f.
15 Set B ward: mint walls, a window with blinds, hospital bed (frame, mattress, pillow, blanket), ward monitor on an arm, IV stand, chair, bedside table.
16 Doctors' hands hang relaxed with a slight bend (no crossed arms, no bed contact). Gown = a recolour of the tee.
17 Bandage on the right eye only. The left eye is closed until S15.

### S15 · 65.41–69.15 s (f3925–4150)
1 S15 · 2 65.41–69.15 s, f3925–4150 · 3 "But the next morning... he opened his eyes."
4 A sunrise beam sweeps up the blanket onto his face (f3940–4000). His left eye flutters and opens (f4063–4100) and focuses.
5 A slow blink, then the eye focuses and his brows lift slightly.
6 none · 7 none · 8 Dust-free bright morning light, and the blinds' stripes move across.
9 Push to a front-3/4 CU on the face, from his right side.
10 Push 0.5 m, easing to a slow creep.
11 The beam leads the eye to his eyelid.
12 The emotional payoff.
13 Ease back to an MCU to include OLDER (S16).
14 f4070 a soft pillow/cloth rustle as his head turns.
15 Set B, warm sun key (Nishita) through the window + cool teal fill.
16 Eyelid shape keys on the left lid. Catchlight on the eye (no black-hole eye).
17 Morning light continues to the end.

### S16 · 69.17–77.40 s (f4151–4644)
1 S16 · 2 69.17–77.40 s, f4151–4644 · 3 "He could speak normally. He could understand everything around him. And he could still move his arms and legs."
4 MAIN speaks to OLDER and smiles (f4195–4240). OLDER moves his index finger slowly side to side, MAIN's eye tracks it, then he looks around (window, monitor, SECOND) and nods (f4309–4397). Then the **S4 callback**: both forearms lift and his hands open and close (f4540–4580), and the camera tilts down as his feet flex at the blanket edge (f4590–4630).
5 MAIN: talking visemes, a warm smile, a nod. OLDER: a delighted brow lift. SECOND: a relieved grin.
6 none · 7 none · 8 Morning light, blinds.
9 MCU two-shot (MAIN's face and OLDER's raised finger) → hands CU → feet CU, the same framing as S4.
10 Arc 15° → tilt and dolly down the bed's right side (mirroring S4).
11 One action per phrase.
12 Callback rhyme (VI-142).
13 Glide back up to the frame 1 angle (S17).
14 f4200 cloth rustle · f4330 OLDER's sleeve rustle on the finger move · f4560 blanket rustle on the arm lift · f4605 blanket rustle on the feet.
15 MAIN, OLDER, SECOND, Set B.
16 OLDER uses the "point" preset, finger 40 cm from MAIN's face (no contact). Feet stay under the blanket edge, toes visible, no blanket sim (shape key bump).
17 Same arm/hand presets and timing as S4.

### S17 · 77.41–88.33 s (f4645–5301)
1 S17 · 2 77.41–88.33 s, f4645–5301 · 3 "The knife had passed straight through his eye and deep into his brain... without taking away his ability to talk, think, or move."
4 The camera returns to frame 1's low right 3/4. A yellow ghost outline of the knife appears exactly where the handle was in frame 1 (f4669), its dotted path extends into the eye pad, then it dissolves upward (f4900–4930, VI-130). Then: "talk" (he laughs and talks to OLDER), "think" (eyes up, thoughtful), "move" (a left-hand thumbs-up, apart from his face). The ward monitor regions pop lime on each word (f5113/5137/5161). Tail: a slow push continues, his smile, and the logo.
5 Big warm laugh → thoughtful eyes up → thumbs up and grin.
6 none · 7 none · 8 Morning light. The monitor regions light up.
9 Close-up, the same composition as frame 1 (the loop). The monitor is in the upper-left corner, and the logo sits above the caption band in the tail.
10 Rise and arc back into frame 1's position, then a continuous 0.2 m push to the end (no hold).
11 Ghost knife → brain regions → thumbs up.
12 The loop and payoff. The last frame matches frame 1 with the knife gone.
13 Loop to frame 1.
14 f4700 pillow rustle · f5155 cloth rustle on the thumbs-up · ward monitor beep (no laugh SFX; the VO carries it).
15 Set B, DA KRAS FILMS logo overlay (f5185–5301), CC-BY credit line f4701–5001.
16 Ghost = the knife mesh at the S1 transform relative to the head bone, emission yellow, alpha to 0 with a noise mask over 18 f. Thumbs-up preset hand at chest height.
17 The framing matches f1 within ±5% for the loop.

## Shot stats
Close-ups (face/hand/prop/anatomy inserts): S1, S2, S4, S5, S7, S8, S9, half of S10, S12, S15, half of S16, most of S17 ≈ 3,180 / 5,301 f = **60%** (50% even without the cross-section). Gate ≥45%: PASS.
Longest framing without change: about 0.9 s (S14 is carried by the arc and the light sweep). Static holds over 2 s: none.

## Phase E: audit
### Pass 1 (draft v0) → fixes
| Test | Result in v0 | Fix (now in v1) |
|---|---|---|
| Hook / never dark | PASS: bright clinical close on the knife, the face mid-word in frame 1 | – |
| Clarity of "inside his brain" (S2) | **FAIL:** v0 made the head translucent (a see-through solid, LESSONS §2.13) | Replaced by a sticker-border cross-section panel |
| Hands (S11) | **FAIL:** v0 animated OLDER's fingers closing on the handle on screen (grip acquisition = risk) | The grip is established while the camera is inside portal 1. On screen, the hand only translates along the axis |
| Gore | **RISK:** v0 S13 showed the blade exiting the eye at full length | The blade clears behind OLDER's wrist and the gauze. The full length is shown clean, on the tray side, with no blood |
| Continuity | **FAIL:** v0 had no explanation for drapes/caps appearing | The state is swapped during the portal (f1800–2510). The tee is hidden by the drape, and the gown is in the ward |
| Static | **FAIL:** v0 S14 was a 6.7 s near-static wait | Arc + light time-lapse + glances, with a framing change every ~0.9 s |
| SFX | **FAIL:** v0 had a heartbeat on "artery" and a clock tick on "wait" | Removed. Only the on-screen monitor beep, cloth, gantry, motor, tray and whooshes remain |
| MAIN rule | PASS: lead, about 74% on screen | – |
| Accuracy | **FAIL:** v0 put a gap number ("2 mm") on the scan | The bracket has no number, matching the VO's "dangerously close" |

### Pass 2 (v1, this plan)
- **MUTE:** PASS. Knife → talking → scan → can't pull → window → slow withdrawal → free → wait → eyes open → same test → loop all read without sound.
- **CLARITY:** PASS. One named object is highlighted at a time, the action stays above the caption band, and there is no side action.
- **PREDICTABILITY:** PASS. A new device every 2–4 s (ghost collapse, gantry, portal, skull window, mm ruler, ghost tilt, room change, sunrise).
- **CONTINUITY:** PASS. The knife axis is locked to the head bone, the swaps happen inside the portals, the bandage is on the right eye only, and the light goes morning → morning.
- **PERFORMANCE:** PASS (planned). Expressions change every ~0.3–0.6 s on the talkers, OLDER and SECOND react on every danger beat, and there are no A-poses.
- **PAYOFF:** PASS. "Will pulling kill him?" (S8→S13) and "does his brain work?" (S14→S17) are both resolved. No open threads.
- **REWATCH:** 1) the S17 ghost knife sits at exactly frame 1's handle position; 2) the S16 arms/feet test is shot-for-shot S4; 3) the S1 monitor already shows the trace that becomes the scan screen.
- **PRODUCTION:** PASS with risks (below). Two sets + one stage, no sims, one hand contact, Cycles ≤120 s/f estimated (OR with 2 area-light domes + window sun, 128 spp + OIDN).
- **ORIGINALITY:** PASS. The portal state-swap and the ghost-of-the-expected-outcome are our own devices, with no reference characters or shots.
- **NEG test:** PASS. No static >1 s, no particles, skin with pores/roughness breakup, no texture-close-up ending, every named object outlined on its word.
- **Studio gates:** hands PASS (1 contact, camera on the hand side) · camera in mesh PASS (portals = screen-filling match, ≥0.3 m clearance) · logo 1.93 s PASS · SFX visible-only PASS · no gore PASS · facts PASS.
**Verdict: PASS (pass 2). Cleared for build once the cast rigs are pulled. Retime to the VO when it lands.**

## Production notes for the build session
**Assets (free first; no Tripo needed, the cast exists):**
| Need | Source plan |
|---|---|
| Hospital bed (frame, rails, mattress, pillow) | Sketchfab CC0/CC-BY search "hospital bed"; fallback: procedural (bevelled frame + cloth-look mattress mesh) |
| Radiolucent OR table with a raisable back | Sketchfab CC-BY "operating table"; fallback: procedural, with the back section on a hinge bone |
| Mobile CT gantry + floor rails | Sketchfab CC-BY "CT scanner"; fallback: procedural torus ring housing with an inner light strip, rails as extruded profiles |
| Surgical lights (2 domes), ceiling boom, 2 monitors, vitals monitor, ward monitor arm | Sketchfab CC0/CC-BY "surgical light", "medical monitor"; screens are emission planes with our graphics |
| Mayo stand + steel tray, IV stands, cabinets, drape screen, bedside table, chair | Sketchfab CC0/CC-BY + Quaternius CC0 furniture; drapes = rigid sculpted meshes |
| Kitchen knife (walnut handle, brass rivets, 15 cm blade) | Sketchfab CC0 "kitchen knife" or procedural; Poly Haven wood texture |
| Anatomical skull + brain for the cross-section | Sketchfab **CC-BY only** "skull", "brain" (check the licence: no NC/SA); the artery is a procedural curve tube; section caps by boolean |
| Floors/walls | Poly Haven CC0 textures (vinyl floor, painted plaster). Walls teal/mint (#4FA9A6–#7CC7BE), scrubs royal blue, skin/props warm |
| Gauze ring, bandage, eye pad, caps, masks, gloves | Procedural (shrinkwrap 2 mm + head bone; MPFB hand + latex material) |
Record every CC-BY item in CREDITS.md.
**Graphics:** the monitor/panel images are pre-rendered from the Set C camera (540×960, 16 spp) as image sequences, so the portal frames match.
**Grade:** AgX Punchy, saturation ×1.35–1.45, real speculars on the steel, glasses and monitor glass. style_check must PASS on the test frames and the preview.
**Risky shots and fallbacks:**
- S11–S13 grip: if the hand isn't clean in a full-res crop after one retry, frame the hand out and show the withdrawal on the monitor + the handle macro only.
- Portals: if the pixel match fails, use a whip-blur into the screen (VI-040).
- Surgeon masks: if ATTACH ≠ 0, frame the surgeons from the side/back with their eyes visible, or drop the masks in favour of caps + loupes framing.
- Ghost collapse (S3): if it reads as a double exposure, replace it with a quick tilt-down of the table pad showing he never sinks (a hand flat on the pad), keeping the VO literal.
**Checks:** clip_scan, qa_check (portal frames f1800, f2510, f3540 listed as intended CAMJUMP), limb_check, body_prop_cross (knife, tray, rails, bed rails), arm self-intersection, style_check, full preview watch.
