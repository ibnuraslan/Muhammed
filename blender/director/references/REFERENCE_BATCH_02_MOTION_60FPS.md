# Reference batch 02: motion study at 60 fps (12 reference shorts, Dec 17 2026)
Batch 01 sampled at 2 fps and missed the animation. This pass goes through every frame.

## Method, and how far to trust the numbers
- **Source:** the client's Drive folder (13 files; the "(1)" duplicate of *Experience* was skipped).
  **Every Drive copy is 720×1280 at 29.97 fps**, so the reference animation exists on 30 distinct frames per second.
  Each video was decoded with `ffmpeg -vf fps=60`. Every source frame then appears twice (946 unique frames in 1,892
  for Vet cat, for example), and none are held for longer, so the animation is on ones. **All frame counts below are on
  our 60 fps timeline (1 source frame = 2 frames). The measurement resolution is ±2 frames.**
- **Automated pass (all frames):** MediaPipe FaceLandmarker (52 blendshapes, head yaw/pitch/roll, iris position) ran on
  every frame, plus a second pass on upscaled head crops located by PoseLandmarker (faces in these shorts are often
  only 10–20% of the frame width). PoseLandmarker found wrists, shoulders and ankles, Farneback optical flow measured
  camera and image motion, and the burned-in caption cards gave the VO beat clock: each card change sits within
  about ±8 frames of the phrase onset, checked against word timestamps on Vet cat. Whisper garbled 3 of the 12 audio
  tracks, so captions were used for all 12.
- **Visual pass:** 60 fps strips (8–16 consecutive frames, 2–8 frames apart) around every detected head turn, blink
  and large expression change, plus walks, reaches and camera moves found on 1 fps contact sheets. All **numbers marked
  (V) were read off the strips by eye**. Numbers marked (A) are automated detector statistics: good for rates and
  distributions, but expect noise. Stylised CGI eyes looking *down* can read as a blink to the detector, and the
  expression detector also reports 2–4 frame "changes" that are tracking jitter, so only the medians and the
  p75/p90 values are used.
- **Evidence:** 37 strips are in `references/batch02_strips/` (8 frames each, named `vNN_k_what.jpg`, with the frame
  number and time burned in).
- **Video key:** v01 Taxi/Daughter · v02 Attic $45k · v03 Gumbo · v04 Egg/blowtorch · v05 Experience/fishing ·
  v06 Piranha · v07 Hollow mask · v08 Chipotle · v09 Dinner surprise · v10 Vet cat · v11 Dirty soap · v12 Moms.

## Pooled measurements (A), all 12 videos
| Measure | p25 | median | p75 | p90 | Notes |
|---|---|---|---|---|---|
| Blink duration (frames) | 8 | 9 | 16 | 24 | n=70. Close 4–6 f, open 6 f (opening is slower than closing) |
| Blink rate while a face is on screen | | **21/min** (one every ~2.9 s) | | | per-video range 4–31/min. The low values are films with few frontal faces |
| Head turn duration (frames) | 12 | **16** | 24 | 32 | n=116 |
| Head turn amplitude | 15° | 24° | 40° | 60° | |
| Head turn peak-velocity position | 0.4 | **0.5** | 0.7 | | symmetric ease-in/ease-out, never linear |
| Expression transition (10→90%) | 4 | **10** | 20 | 28 | n=588 brow/eye/mouth changes ≥0.25 |
| Expression changes per second of face time | | **3.0** | | | range 2.1–4.4/s |
| Wrist gesture stroke (frames) | 6 | 8 | 20 | 46 | about 2 strokes/s |
| VO caption card interval | | **0.91 s** | | | range 0.85–1.11 s: a new beat about every second |
| Longest stretch with no image motion | | **0.10 s** | | 0.2 s | maximum 0.27 s (Taxi). The image is NEVER still |
| Face on screen (≥8% of frame width) | | **46% of the time** | | | range 23–79% |
| Face close-up (≥25% of frame width) | | **12% of the time** | | | range 0–73% (Hollow mask) |

## Per-video findings
**v01 Taxi / Daughter (48.6 s).** Face on screen 49%, close-up 11%, blinks 11.5/min, 11 head turns, longest still 0.27 s.
- *Search, 4.67–5.77 s (f280–346), (V):* he shouts with cupped hands, then the hands drop over 18 f (298→316) and he turns
  to the passer-by. The turn and the hand drop start 6–12 f **before** the caption "everywhere" (f316): the action leads
  the VO. He then reaches an open, pleading palm toward the passer-by (322–346). The camera pans right with his turn
  and reveals the second man.
- *Reading the result, 42.67–43.40 s, (V), the cleanest reaction in the set:* the camera tilts from the paper to the
  face in 12 f (2560→2572, motion-blurred). The eyes look down reading (2572–2576). The **eyes widen first** (2576→2580,
  4 f), the **hand reaches the mouth next** (2580→2584, 4 f, total travel about 8 f), and the hold of shock runs
  2584–2596 (12 f) with micro-motion. Then a **smile grows behind the hand** (2600+). So the order is eyes → hand →
  mouth, and shock turns to joy in about 20 f.
- *Hug, 45.0–46.5 s:* the woman has both hands at her mouth (surprise) while he walks in with flowers. A whip of
  2 blurred frames reframes wider, she opens her arms as anticipation (2764–2788), and the hug lands. Passers-by
  behind the child walk at about 2 steps/s (one step every ~28–32 f, (V), estimate) with heel-planted contacts. The
  seated child keeps a slow head tilt and teddy squeeze going: never a frozen hold.
- Strips: `v01_1…4`.

**v02 Attic $45k (43.9 s).** Face on screen 52%, close-up 21%, blinks 24.8/min (median 14 f).
- *"Looked around", 13.12–13.85 s, (V):* wide-eyed stare at the roll, then a **blink at the start of the turn**
  (799–807, about 10 f) with a small downward head dip (anticipation). The head then turns about 70° over 811–831
  (about 20 f). The eyes already point into the turn at 815, **before the head** gets there.
- *"Spent years", 36.97–37.17 s, (V):* looking up at the thought cloud, the caption changes at 2182. The eyes start
  closing **6 f after the beat** (2188) in a slow sad close of about 20 f (2188–2206). The head tilts down and to the
  side, the inner brows rise (sad), and the face settles by 2230: a 30–40 f soft emotional transition.
- *Awe hold, 12.32–12.68 s:* an extreme close-up with wide eyes and an "O" mouth held 22+ f. The face is nearly fixed,
  but the held roll and the camera drift keep moving.
- *Phone call, 39.4–39.8 s, (V):* the on-screen speaker's mouth shape changes every **2–4 f** (real lip-sync). He ends
  with eyes closed and a smile (2422–2430), then a **6 f cross-dissolve** (2432–2438) to the next set-up.
- Strips: `v02_1…4`.

**v03 Gumbo (36.6 s).** Face on screen 58%, 19 head turns (the most), 4.4 expression changes/s, longest still 0.07 s.
- *Turn to camera, 3.83–4.20 s, (V):* the head turns about 60° from the clock to the camera in **18 f** (230→248). The
  **smile forms during the turn**, not after it, and it ends in a small nod with a downward glance (250).
- *Whip arrival, 9.12–9.48 s, (V):* 6 f of motion blur (547–553), then an open-mouth laugh with a head bob. The face
  changes on almost every source frame from 555 to 569.
- *"Answered", 24.48–25.22 s, (V):* a sad man at the door lifts his lowered head toward the camera over **44 f** while
  the camera eases in. The mouth corners stay down throughout and the eyes stay lowered. Sad moves are slow.
- *Sitting down to the bowl, 1.83–2.13 s:* the camera tilts down **with** the lean.
- Strips: `v03_1…3`.

**v04 Egg / blowtorch (36.5 s).** Face on screen only 27%; much of the film is prop macro.
- *"Imagined", 15.55–15.92 s, (V):* the eyes go up and to the side (thinking), the camera pulls back about 22 f, and the
  thought cloud blooms from nothing to full in about **6 f** (947→953).
- *Lean to the drawer, 31.07–31.43 s, (V):* the camera cranes forward over his shoulder in the same direction as his
  lean, over the same 22 f. **The camera moves with the action, not after it.**
- Even in "pensive" holds the head drifts continuously and the gaze shifts down.
- Strips: `v04_1…2`.

**v05 Experience / fishing (45.0 s).** 15 head turns, the fastest camera (pan p90 0.79 frame-widths/s), longest still 0.03 s.
- *Copycat bystander, 14.73–15.10 s, (V):* the head turns about 60° up and toward the old man in **16 f** (888→904). At
  898 the head is turned but the T-shirt is still square to the camera. **The head leads and the shoulders follow
  about 6–8 f later.**
- *Turn to camera, 7.67–8.03 s:* about 50° in **12 f** (464→476). A bystander behind him punches a fist up in a cheer
  (470–482): a secondary reaction that **supports** the beat.
- *Rod pull, 1.33–1.70 s:* the camera pushes in toward him as he heaves the rod up with both hands (22 f).
- Strips: `v05_1…3`.

**v06 Piranha (25.9 s).** No human face; the motion is in the props and the creature.
- *Teeth falling, 5.0–6.0 s, (V):* the teeth release **staggered** (never all on the same frame), sink slowly with a
  slight tumble, and keep drifting the whole time the camera holds.
- *Swim-in and bite, 18.8–19.8 s:* the fish swims straight at the lens and fills the frame in about 24 f, and the
  camera keeps pushing through the bite. The image is never still (longest 0.03 s).
- Strips: `v06_1…2`.

**v07 Hollow mask (34.4 s).** The most face time (79%, close-ups 73%), blinks 30/min.
- *God hand turns the head, 8.72–9.08 s, (V):* a back-to-front rotation in about **8 f** (527→535), then a **10 f settle**
  (535→545) with small overshoot corrections. A fast move always gets a settle.
- *Presenter, 30.67–31.03 s, (V):* a blink lands on the caption change ("and suddenly", 1840→1844 open). A pout/"hmm"
  is held 1846–1854, then the **hand rises to the cheek in 8 f** (1854→1862) with a half-wink. Each beat gets a face
  change and a gesture, about 0.25 s apart.
- *Sad close-up, 23.42–23.72 s, (V):* a **slow emotional blink of about 20 f**, with the lids reopening over 1413→1423,
  and the frown held.
- Strips: `v07_1…3`.

**v08 Chipotle (59.3 s).** 3.8 expression changes/s.
- *"No" palm, 3.40–3.77 s, (V):* the eyes drop first (204), the palm rises from below frame to full height in **6 f**
  (210→216) with the fingers **already spread and flat as it enters**, then a **hold of 22+ f** (216–238) with small drift.
  The brows lower and the head tilts.
- *Pleading, 23.05–23.35 s, (V):* the palms meet in **10 f** (1383→1393), the inner brows go up and the head tilts. A
  co-worker in the background looks over (a supporting reaction).
- *Camera:* whip pans of **8 f** (2198→2206) and **12 f** (152→164), with motion blur on every whip frame.
- Strips: `v08_1…3`.

**v09 Dinner surprise (64.9 s).** Face on screen 57%, close-up 37%, blinks 21/min.
- *"He nodded", 11.25–11.62 s, (V):* the **eyes move first** (681→687), and the **head starts turning 6–8 f later** (689→697).
- *Ring box, 18.18–18.92 s, (V):* the named prop gets a pink rim-glow that ramps up over about 12 f (1095→1107) and
  fades out over about 12 f. He looks down at it and slides it into his jacket, and the shoulders and lean go with the
  hand (1123–1135).
- *Waiting, 48.4–48.8 s:* the woman keeps twisting the ring on her finger. **Idle hands always fidget**; they are never parked.
- *Camera:* a 12 f pull-back reveal (2767→2779) and an 8 f whip arrival (440→448).
- Strips: `v09_1…3`.

**v10 Vet cat (31.5 s).** Blinks 28/min, median 8 f.
- *"Recognized the cat", 12.62–12.92 s, (V):* a blink of **8–10 f** (763 half-closed, 765–767 closed, 769 half-open,
  771 open), and **the blink carries the expression change**: she closes neutral and opens with knitted brows (771–775).
- *Head dip, 20.12–20.42 s, (V):* a blink of about 8 f (1213–1219) during a head lowering, which opens into a smile (1221).
- *"Rushed back", 17.7–18.6 s, (V):* the camera goes through the doorway with the door frame wiping the lens (1062–1074).
  He jogs away at **one step every 14 f (4.3 steps/s)**, with full arm swing opposite the legs and elbows at about 90°.
  The camera follows behind and closes the gap.
- *Leaving the hospital, 3.0–4.0 s:* a slow, heads-down sad walk at about 2 steps/s, his arm around her shoulders.
- Strips: `v10_1…4`.

**v11 Dirty soap (30.4 s).** A presenter talking to camera: 3.7 expression changes/s, longest still 0.03 s.
- *Disgust turn, 11.62–12.35 s, (V):* the head goes from profile to the camera, about 90° in **36 f** (697→733), with a
  disgust face (squint, raised upper lip) held through the turn. At 733 the shoulders are still angled.
- *Showing the hands, 11.08–11.45 s:* the hands snap up in about 4 f (motion blur), then drop.
- *Soap grab and present, 13.1–13.95 s, (V):* the fingers are **already wrapped** on the bar in the dish (787–809), then
  he lifts it and presents it to the lens over **22 f** (815→837). His face follows with a smirk aimed at the camera,
  and the camera pushes in to meet the soap.
- *Eyes to camera, 18.5–18.8 s:* the eyes lift from the soap to the lens in **6 f** (1119→1125).
- Strips: `v11_1…3`.

**v12 Moms (43.5 s).** 13 head turns, longest still 0.03 s.
- *Match transition, 13.17–13.90 s, (V):* a **4–8 f dissolve** (794→802) from the mum to the prehistoric woman in the
  **same pose and the same smug smile**. The head then turns away in 16 f (818→834).
- *Point and turn, 41.87–42.27 s, (V):* the arm and finger point first, and the head comes round to the camera with a
  smile over about 20 f (2512→2534).
- *Lunge, 29.8–30.2 s:* the hunter lunges at the lens and the camera retreats ahead of him (22 f).
- Strips: `v12_1…3`.

## Cross-video patterns
1. **Blinks are acting, not filler.** They happen about every 3 s, and the ones we could see land **on** head turns
   (v02, v10) or **as the cut between two expressions** (v10: closes neutral, opens frowning). Normal blink 8–10 f,
   emotional 18–24 f.
2. **Eyes, then head, then body.** The gaze leads the head by 4–8 f (v09, v02, v11) and the head leads the shoulders
   by about 6–8 f (v05, v11).
3. **Head turns ease in and out:** 12–20 f for 15–60°, up to 36 f for 90° in a deliberate turn, about 44 f for a sad lift.
   Peak velocity sits mid-move.
4. **A face change on every beat.** Caption beats arrive about every 0.9 s and faces change about 3 times per second.
   Fast reactions (eyes widen) take 4 f, ordinary ones 8–14 f and sad ones 20–40 f. The order is eyes → hands → mouth.
5. **Hits, then holds:** a 6–10 f move into a pose, then a 12–24 f hold that is **never frozen** (drift, breathing, fidget).
6. **Hands are shaped before they arrive:** palms spread as they enter (v08), fingers wrapped before the lift (v11),
   and idle hands fidget (v09).
7. **Locomotion is real:** jog at about 4.3 steps/s with opposed arm swing, walks at about 2 steps/s with planted heels,
   sad walks slow with heads down.
8. **The camera never stops** (longest still 0.03–0.27 s). It moves **with** the action (push with the pull, crane with
   the lean, retreat from the lunge), whips in 6–12 f with motion blur, and arrives on a subject that is already moving.
   It reframes with 4–8 f subject-matched dissolves only (v02, v12).
9. **Faces get the screen:** a face is visible about 46% of the time and a close-up about 12%.

## ANIMATION RULES (hard, measurable; every new film must meet them)
All frames are at 60 fps. "Beat" = a VO phrase onset (caption-card change or word-timestamp phrase start).
| ID | Rule | Pass condition |
|---|---|---|
| **AR-01 Blink cadence** | Every visible face blinks every 2–4 s; both eyes. | No face on screen for >4.0 s without a blink. Rate 15–30/min. Check the rig's eyelid keys plus a 60 fps strip; the detector blink count is too noisy to pass or fail a film. |
| **AR-02 Blink shape** | A normal blink is 8–12 f: close 2–4 f, closed 2–4 f, open 4–6 f (opening slower). Emotional or sad blinks are 18–24 f. | Never a 1–2 f pop. Never an eyelid "bar" (LESSONS). |
| **AR-03 Blink on transitions** | Every head turn >30° and every major expression change carries a blink that starts within 0–6 f of the move. | 100% of such events. |
| **AR-04 Eyes lead** | The gaze shifts toward the target 4–8 f before the head starts turning. A saccade takes 2–4 f. | Every head turn toward a target. |
| **AR-05 Head turn timing** | 15–45° in 12–20 f; 60–90° in 18–36 f. Ease in and out, peak velocity at 40–60% of the move, 4–10 f settle. | No linear-interpolated turns. No turn under 8 f unless it is a whip or a startle. |
| **AR-06 Head → shoulders → hips** | The shoulders start 4–8 f after the head; the hips 4–8 f after the shoulders. | On every body turn >30°. |
| **AR-07 Face on every beat** | Each on-screen face changes expression (brows, lids or mouth) within −6…+12 f of every VO beat. | ≥90% of beats with a face on screen. ≥1 visible change per 1.5 s of face time. |
| **AR-08 Transition speed** | Shock/surprise 4–6 f; normal 8–14 f; sad or soft 20–40 f. Then a hold of 12–24 f with micro-motion. | Expression keys show these spacings. |
| **AR-09 Order of a reaction** | Eyes/brows first, hands +4–8 f, mouth +4–16 f. | Every reaction beat. |
| **AR-10 Gesture on the stressed word** | The gesture stroke takes 6–10 f and starts 0–6 f before the stressed word, then holds 12–24 f. | One gesture per 1–2 beats for any character who is talking or reacting. |
| **AR-11 Hands posed before contact** | The final hand shape (wrap, pinch, cup, flat palm) is complete ≥4 f before contact; the grip closes over 2–4 f at contact; the prop moves only after the grip is closed. | Every grab. Check with a 60 fps strip on the contact frames. |
| **AR-12 Walk and run cadence** | Walk 1.8–2.2 steps/s (27–33 f per step); sad or old ≤1.8; jog 4–4.5 steps/s (13–15 f per step). Arms opposed to legs; planted foot slides 0 cm during contact. | Measure on a strip; foot-slide check per contact. |
| **AR-13 Never frozen** | No visible character goes >0.25 s (15 f) with zero motion: add breathing, head drift, fidgeting hands, a weight shift. The image as a whole never holds still >0.25 s. | `motion_check.py` longest static ≤0.25 s (reference max 0.27 s). |
| **AR-14 Overlap and settle** | After a fast move, the body settles 6–12 f. Hair, cloth and held props lag the body by 2–6 f and settle 6–12 f later. Several falling or moving objects are staggered ≥4 f apart. | Visible on the strip of every fast move. |
| **AR-15 Lip-sync** | A character speaking on screen changes mouth shape every 2–4 f, in sync with the line. | Any on-screen dialogue. |
| **AR-16 Camera with action** | The camera move starts within 0–6 f of the action it follows and in the same direction (push with a pull, crane with a lean, retreat from a lunge). Whips take 6–12 f with motion blur. A transition dissolve, if used, is 4–8 f and matches the subject. | Every camera move in the plan names the action it follows. |
| **AR-17 Faces get the screen** | A face (≥8% of frame width) is on screen ≥35% of the film; close-ups (≥25% width) ≥5% (target 10%+, the reference median is 12%), placed on the emotional beats. | `motion_check.py` face-on and close-up fractions. |

## Gap list: Batch 3 (v101 previews on the `claude/b3v2-c21…c33` branches), measured with the same tools
Previews were read with `gh api` raw (540×960, 30 fps). The same tracking was run, and 60 fps strips were made for C22,
C24, C30, C32 and C33. Faces in our films are small, so the face detector has less to work with. Where it found
nothing, the strips were checked by eye.

| Film | Face on | Close-up | Blinks/min | Longest fully static | Image motion (median flow, refs 1.0–2.7) |
|---|---|---|---|---|---|
| C21 EagleBeak | 5% | 0% | 0 | **1.13 s** | 0.34 |
| C22 ConcreteDrain | 13% | 0% | 6 | **1.10 s** | 0.76 |
| C23 Raft133Days | 12% | 0% | 0 | 0.80 s | 0.86 |
| C24 SurpriseExecution | 21% | 0% | 5 | **1.23 s** | 0.43 |
| C25 CantBlink | 18% | 9% | 0 | **2.77 s** | 0.31 |
| C26 MosquitoPrinter | 0% | 0% | – | 0.77 s | 0.50 |
| C27 FortyFruitTree | 0% | 0% | – | 0.03 s | 1.80 |
| C28 RealWinnie | 8% | 2% | (34, unreliable) | **1.50 s** | 0.63 |
| C29 SmootBridge | 0% | 0% | – | **1.67 s** | 1.83 |
| C30 PillSkier | 4% | 2% | 0 | 0.40 s | 2.30 |
| C31 MimePolice | 1% | 0% | 0 | **1.50 s** | 0.41 |
| C32 HighwayHouse | 16% | 1% | 0 | **1.10 s** | 0.64 |
| C33 LoadedGloves | 29% | 0% | (30, unreliable) | 0.60 s | 0.99 |
| **Reference median** | **46%** | **12%** | **21** | **0.10 s** (max 0.27) | **1.9** |

Per rule, what our Batch 3 films do wrong:
- **AR-01/02/03 Blinks:** no blink was detected in 9 of 13 films. The 60 fps strips confirm none in C22 (10.0–11.1 s),
  C24 (10.0–11.1 s, 42.0–43.1 s) or C32 (16.0–17.1 s): faces hold open eyes for 66+ frames. Where the detector did
  report blinks (C28, C33) they are 2 f events, which is jitter on tiny faces, not 8–12 f blinks. None are placed on turns.
- **AR-04/05/06 Eyes → head → body:** C24 10.0–11.1 s is one constant-speed head drift over 66 f with no eye lead and no
  ease. C32 16.0–17.1 s is a slow head lower with fixed eyes. Our detected turns are shorter (median 11 f vs 16 f) and
  mostly linear (peak velocity at the ends: p25 0.2, p75 0.8). Bodies turn as one block.
- **AR-07/08/09 Face on every beat:** C22 10.0–11.1 s keeps the same smile across "property and causing sinkholes" →
  "so blocking it seemed". C24 keeps the same smirk through "thinking. If he survived…". C24 42–43 s: "guards suddenly
  entered… took him away" shows no surprise, fear or resistance on the prisoner's face. C32 0.65 expression changes per
  face-second against the reference 3.0.
- **AR-10 Gestures on stressed words:** C32 4.2–5.3 s, the "$200,000" offer: the developer makes one small hand move and
  the homeowner stands still with no reaction. C22: arms hang at the sides through the beat.
- **AR-11 Hands before contact:** C33 14.0–15.1 s, "rushed over and grabbed the winner's glove": the father walks slowly
  in from behind and the hand shows no grab shape within the beat. C24 42–43 s: the guards' hands rest on the prisoner
  with no grip change for 66 f.
- **AR-12 Walk/run:** C33 "rushed" is a slow walk (the reference "rushed back" is a 4.3 steps/s jog with full arm swing).
  C30 18.0–18.7 s: the skier glides with static legs and no pole-plant rhythm. C24 42–43 s: "took him away" has no
  walking at all; the group stands for the whole beat.
- **AR-13 Never frozen:** 10 of 13 films contain stretches with no image motion of 0.6–2.8 s (reference max 0.27 s).
  Median image motion is 0.6 against the reference 1.9, so about **3× less movement on screen**. The worst are C25
  (2.77 s), C29 (1.67 s), C28 and C31 (1.50 s), C24 (1.23 s), C21, C22 and C32 (1.1 s).
- **AR-14 Overlap and settle:** not visible in any strip we made. Poses arrive and stop without a settle, and hair, cloth and
  props do not lag.
- **AR-15 Lip-sync:** none of our films has on-screen speech. The reference uses it for dialogue moments (v02 phone).
- **AR-16 Camera with action:** our cameras mostly do slow independent drifts (pan p90 0.2 frame-widths/s vs the
  reference 0.4) and do not push, crane or retreat with the character's action. We have no whips with motion blur.
- **AR-17 Faces get the screen:** a face is on screen 0–29% of the time (median about 8%) against the reference 46%. Close-ups
  are 0–9% against 12%. C26, C27, C29 and C31 have almost no readable face at all, and C24 shows the prisoner from behind
  in many cell shots.

**Top fixes for Batch 3 Part 2 / HQ:**
1. Put faces in the frame (AR-17).
2. Key a blink every 2–4 s and on every turn (AR-01…03).

`blender/pipeline/motion_check.py preview.mp4` measures AR-13 and AR-17 automatically (checked on v10: 0.07 s static, face 44%, close-up 4%; and on C24: 1.23 s static, face 21%, close-up 0%, so C24 fails all three). The close-up floor is a film-level target: two wide-staged references (v05, v10) fall under 5%, but they make up for it with 44–67% face-on time.
3. Key one expression per beat, with the reaction order eyes → hands → mouth (AR-07…09).
4. Remove every still stretch over 0.25 s (AR-13).
5. Make every verb physical at the measured speed: "rushed" means a jog, "grabbed" means a posed hand plus a grip
   (AR-11, AR-12).
6. Move the camera with the action (AR-16).
