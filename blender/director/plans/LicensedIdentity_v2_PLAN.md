# LicensedIdentity v2: Final Animation Production Plan (client script + client VO, Dec 19 2026)
Supersedes the director-written script in `LicensedIdentity_PLAN.md` (v1, commit 79aff9ba, left untouched). The story beats follow the **client VO word for word**.
Plan version v2 · Status: **AUDITED (pass 2 PASS)** · 1080×1920 · 60 fps · Cycles · one continuous camera · fiction.
VO file: `blender/director/vo/LicensedIdentity_VO.mp3` (commit 57377629) · **101.88 s = frames 1–6113**.

Fictional company: **ECHOSELF**. Name check (Dec 19 2026 web search): no company called "EchoSelf" was found. Near names exist ("eSelf AI", several "Echo AI" firms), so the logo always spells the full word ECHOSELF as one custom wordmark (mirrored "E|Ǝ" glyph), never "Echo" alone. Fallback: **MIRRORMADE** (all signage uses one linked text datablock, so it's a single swap).
No real brands, banks, games, phone OSes or politicians. Rally signs: "VOTE 9", "CITY FIRST". The bank is "CIVIC SAVINGS", with no logo.

---

## 0. Duration
- **Estimate before the VO arrived:** 285 words. At 2.6–2.8 w/s that is 102–110 s of speech, and ~117 s with line breaths.
- **Real client VO: 101.88 s (6113 frames).** The speech ends at ~99.38 s, which leaves a natural 2.5 s tail for the logo and loop. The effective pace is 2.87 w/s, a little faster than Zack pace.
- The film runs ~1.7× our usual 60 s, so ≈6,100 frames to render. At ≤120 s/frame that is ≤204 CPU-hours in the worst case.

## 1. Beat table, timed to the real VO
How it was timed: `ffmpeg silencedetect` (n=-35 dB, d=0.18 s) found 45 pauses. A dynamic-programming fit then assigned the 38 line boundaries to pause ends, so each line's length stays proportional to its word count. **Caveat:** a few in-line comma pauses compete with line breaks, so lines 15–19 and 36–39 may be off by one pause. Before animating, the build session must confirm every marker by ear (or with a forced aligner) in `retime_to_vo.py`. Shots are built as beat-locked blocks that can stretch ±20 % without restaging.

| # | Line (verbatim) | Words | Start–end s | Frames | Shot |
|---|---|---|---|---|---|
| 1 | He sat inside the scanning booth while dozens of cameras photographed every angle of his face. | 16 | 0.00–5.47 | 1–328 | 1 |
| 2 | The company told him they would use it for AI advertisements, and every time his face appeared somewhere, he would get paid. | 22 | 5.47–11.86 | 329–711 | 2 |
| 3 | A few weeks later, he saw himself on a billboard. | 10 | 11.86–14.84 | 712–890 | 3 |
| 4 | Then as a character in a video game. | 8 | 14.84–17.18 | 891–1031 | 4 |
| 5 | Then as a virtual assistant answering questions on his friend's phone. | 11 | 17.18–21.08 | 1032–1265 | 5 |
| 6 | The money was incredible. | 4 | 21.08–23.30 | 1266–1398 | 6 |
| 7 | Until one morning, someone stopped him on the street and called him a thief. | 14 | 23.30–27.59 | 1399–1655 | 7 |
| 8 | That night, he searched his face online. | 7 | 27.59–30.16 | 1656–1809 | 8 |
| 9 | Security footage showed him robbing a bank. | 7 | 30.16–32.67 | 1810–1960 | 9 |
| 10 | Another video showed him attacking someone at a political rally. | 10 | 32.67–36.01 | 1961–2161 | 9 |
| 11 | Then he found something worse. | 5 | 36.01–38.12 | 2162–2287 | 10 |
| 12 | Police were looking for a man with his face after a murder. | 12 | 38.12–41.82 | 2288–2509 | 10 |
| 13 | He rushed back to the company and demanded they delete every version of him. | 14 | 41.82–45.98 | 2510–2759 | 11 |
| 14 | The employee calmly opened his contract. | 6 | 45.98–48.58 | 2760–2915 | 12 |
| 15 | He had given them permission to use his face. | 9 | 48.58–50.99 | 2916–3060 | 12 |
| 16 | His voice. | 2 | 50.99–51.81 | 3061–3108 | 12 |
| 17 | His fingerprints. | 2 | 51.81–52.98 | 3109–3179 | 12 |
| 18 | Even his name. | 3 | 52.98–54.32 | 3180–3259 | 12 |
| 19 | He grabbed the contract and told them none of that mattered because he was the original. | 16 | 54.32–57.01 | 3260–3421 | 13 |
| 20 | Security immediately entered the room. | 5 | 57.01–59.02 | 3422–3541 | 14 |
| 21 | One guard scanned his face. | 5 | 59.02–61.34 | 3542–3681 | 14 |
| 22 | **IDENTITY NOT RECOGNIZED.** | 3 | 61.34–63.15 | 3682–3789 | 14 |
| 23 | He pressed his thumb against the scanner. | 7 | 63.15–65.26 | 3790–3916 | 15 |
| 24 | **FINGERPRINT INVALID.** | 2 | 65.26–67.34 | 3917–4041 | 15 |
| 25 | Panicking, he opened his banking app. | 6 | 67.34–69.05 | 4042–4143 | 16 |
| 26 | Account unavailable. | 2 | 69.05–71.23 | 4144–4274 | 16 |
| 27 | His driver's license no longer matched him. | 7 | 71.23–72.83 | 4275–4370 | 16 |
| 28 | Even his passport showed a different photograph. | 7 | 72.83–75.09 | 4371–4506 | 16 |
| 29 | Then the elevator opened. | 4 | 75.09–77.80 | 4507–4668 | 17 |
| 30 | A man walked out wearing his face. | 7 | 77.80–79.71 | 4669–4782 | 17 |
| 31 | Same voice. | 2 | 79.71–80.78 | 4783–4847 | 18 |
| 32 | Same fingerprints. | 2 | 80.78–82.46 | 4848–4948 | 18 |
| 33 | Same name. | 2 | 82.46–83.43 | 4949–5006 | 18 |
| 34 | The scanner looked at him. | 5 | 83.43–85.89 | 5007–5153 | 18 |
| 35 | **IDENTITY VERIFIED.** | 2 | 85.89–87.22 | 5154–5233 | 18 |
| 36 | As security dragged the real man away, he screamed that they had stolen his life. | 15 | 87.22–91.34 | 5234–5480 | 19 |
| 37 | The other man watched him leave... | 6 | 91.34–94.03 | 5481–5642 | 20 |
| 38 | then sat down at his desk and signed another contract. | 10 | 94.03–95.92 | 5643–5755 | 20 |
| 39 | This time licensing the face to someone else. | 8 | 95.92–99.38 | 5756–5963 | 21 |
| – | (DA KRAS FILMS logo + loop tail, no VO) | – | 99.38–101.88 | 5964–6113 | 21 |

**Loop:** Shot 21 ends with a new stranger sitting inside the same scanning booth, under the same flash ring, on the exact camera and composition of frame 1. So "...to someone else." flows straight into "He sat inside the scanning booth...".

---

## Phase A: research & comprehension
- **Plausibility anchors (fiction built on real mechanics):**
  - Actors license likeness and voice for AI "digital replicas". Consent and scope of those clauses were central to the 2023 SAG-AFTRA strike (SAG-AFTRA 2023 TV/Theatrical agreement summary, sagaftra.org). This grounds "AI advertisements" and pay per appearance.
  - Digital doubles are captured in multi-camera photogrammetry booths: dozens of synchronised cameras on a dome (Wikipedia, "Photogrammetry", "Digital double"). This makes line 1 literal and accurate.
  - Face recognition, fingerprint minutiae matching and voiceprints are real biometric checks (NIST FRTE / fingerprint evaluation overviews, nist.gov). We borrow their UI language (landmark mesh, minutiae points, match %). The outcome is fiction.
  - Deepfake CCTV and fake rally clips are a widely discussed real risk (Wikipedia, "Deepfake").
- **Cast:** **LEAD** (the real man) = our main character, `main_rigged_v1.blend` (branch `claude/cast-v2-rigs`): black curly hair, mustard tee, grey chinos, grey slides. **DOUBLE** = the same rig as a second library override (Risk 1). **EMP** = the salesperson rig, suit and lanyard. **G1/G2** = salesperson recolour (navy uniform, cap parented to the head bone). **STREET MAN** (Harold Pickett recolour), **FRIEND** (Adam Shah recolour), **kid**, **STRANGER** (Mia Chen recolour), technicians, office workers, a rally crowd (cast recolours, human scale). **No Tripo assets needed.**
- **Hero props:** capture dome with 36 camera bodies, LEAD's phone, the friend's phone, contract tablet, stylus, handheld face scanner (a lens ring), wall thumb pad, wallet, driver's license, passport, elevator, desk.
- **Emotional beats:** nervous excitement → greedy delight → confusion → dread → horror (×3, escalating) → fury → disbelief → defiance → panic → recognition/horror → despair → cold irony → loop.
- **Visually hard:** the DOUBLE and LEAD in one frame; the drag; three crime videos with no violence or gore; UI legibility at phone size; 39 lines in one camera; "That night" without going dark.
- **Tone:** a bright tech thriller. Unsettling, no gags. The murder appears only as a WANTED bulletin.

## Phase B: creative exploration
| Approach | Idea | Orig. | Clarity | Ent. | Retention | Emotion | Feasib. | Total |
|---|---|---|---|---|---|---|---|---|
| 1 Linear | booth → city → apartment → office, plain follow cam | 2 | 5 | 3 | 3 | 3 | 5 | 21 |
| 2 Screens-as-portals (v1 spine, VI-123) | every screen showing his face is a doorway: push into one, exit from the next | 5 | 4 | 5 | 5 | 4 | 4 | 27 |
| 3 The lens ring follows him | the booth's camera ring recurs in every device that "sees" him (billboard, CCTV, guard scanner, elevator camera) | 4 | 4 | 4 | 4 | 5 | 4 | 25 |

**Chosen: 2 + the lens-ring motif from 3.** Portals carry lines 1–12. From line 13 the film stays on **one set, the ECHOSELF office floor** (desk, scanner pad, elevator, glass door), so the climax plays as one real-time scene. The same set is planted in Shot 2, which cuts build cost by half.

## Phase C: visual narrative architecture
- **Hook (0–1.5 s, frame 1 bright):** inside a white-and-teal dome, 36 cameras fire in a rolling flash cascade. Every flash leaves a floating translucent copy of LEAD's head in the air, and by 1.5 s a dozen copies of him hang around him. The question is "why so many of him?", and the film answers it.
- **Primary line:** the 39 VO lines (Phase D).
- **Secondary line (reinforcing only, narrated):** the **copies multiply**. Booth copies → his face on ads → copies committing crimes → the office screen wall full of his face → a copy walks out of the elevator in a body → the copy licenses "the face" onward → loop.
- **Background (beat-locked only):** technicians (S1), passers-by look from the billboard to him (S3), a waiter (S5), passers-by turn on "thief" (S7), workers look up on "rushed" (S11), guards enter (S14), workers greet the DOUBLE (S18).
- **DCU:** none (DCU and recurring background characters on hold, client Dec 16 2026).
- **Escalation:** booth → ads (a pay counter ticks up) → thief → bank < rally < murder → four contract ticks → "original" (defiance peak) → red, red, grey, glitch, stranger's photo → elevator reveal → three "same" hits → green VERIFIED (cruel inversion) → drag → cold signature → loop.
- **Reveals:** R1 the copies (hook), R2 thief, R3 WANTED, R4 contract ticks, R5 NOT RECOGNIZED, R6 the DOUBLE, R7 VERIFIED, R8 the next licensee.
- **Anticipation threads:** (a) the pay counter on LEAD's phone (S2, S6) freezes at "ACCOUNT UNAVAILABLE" (S16). (b) Four tiny checkbox icons scroll past in S2 and return huge in S12. (c) The booth lens ring returns as the guard's scanner (S14, S18). (d) Rewatch: in S2 the elevator closes on a figure in a charcoal suit (back to camera, soft).
- **Callbacks:** the flash-cascade sound and look (S1 → S14/S18 scans); the stylus click (S2 LEAD signs → S20 DOUBLE signs); the billboard smile (S3 → the DOUBLE's smile in S20, same shape-key values).
- **Payoff / loop:** the DOUBLE's new contract → push into the tablet → pull out in the booth as the STRANGER sits = the frame 1 composition. The DA KRAS FILMS logo sits on the booth floor-ring panel for 2.5 s.
- **Camera route (no cuts):** dome orbit → push into the control-room monitor → exit into the office (S2) → push into the tablet's billboard mock-up → real billboard → whip to the arcade window → slide to the café → spin on the street → time-lapse rise to the apartment window → laptop → into the CCTV clip → tab-swipe to the rally → back out to the laptop → door-frame wipe into the ECHOSELF lobby → follow into the office → office in real time (S11–S20) → into the tablet → booth (loop).

---

## Phase D: shot plan
Conventions: LEAD = real man; DOUBLE = suited copy; EMP = employee; G1/G2 = guards. Faces use sculpted shape keys (smile, frown, jaw-drop, brow-raise, brow-furrow, eye-wide, squint) with both-eye blinks every 2–4 s. **Nothing static >0.25 s:** breathing, eye darts, hair-card sway, live screen graphics, a slow camera drift on every hold. Captions: Montserrat ExtraBold, lowercase, 2–4 words, one line, top at H×0.765 (y 1469). **UI text sits above 0.70 H (y <1344)**, with letter height ≥60 px for the ** lines. Sky/backdrop: #2CD3D9 edges with a #B8D8E0 glow behind the subject, no clouds, in every window. **SFX frames are absolute film frames** (the retime shifts them with their markers).

### Shot 1 · 0.00–5.47 s (f 1–328) · SCANNING BOOTH (HOOK)
1. 1 · 2. 0.00–5.47 s, f 1–328 · 3. "He sat inside the scanning booth while dozens of cameras photographed every angle of his face."
4. **Primary:** LEAD on a stool inside a white geodesic dome of 36 camera bodies. On "dozens of cameras" the flashes roll around the ring. Each flash spawns a holo copy of his head (cyan wireframe resolving to shaded skin) that drifts outward. By "every angle", 12 copies hang around him (profile, 3/4, top).
5. LEAD: excited, nervous grin; eyes dart to each flash; squints at the brightest; lifts his chin following a dot on the operator tablet.
6. Copies begin (secondary line).
7. Two technicians behind glass, a monitor assembling his face mesh.
8. Dense set: struts, cables, softboxes, calibration chart, turntable floor ring, glass control room, aqua skylight.
9. Frame 1: MCU, low 3/4 front, 32 mm. Face in the upper-middle third, copies in the top third. The floor ring sits in the caption band.
10. Already orbiting at frame 1 (25°/s). A rise to top-down on "every angle" (halo of copies seen from above).
11. Flash → eyes → copies → monitor.
12. Unresolved image (twelve of him), satisfying flash cascade.
13. Tilt and push through the glass into the monitor's mesh (portal).
14. SFX: stool creak f 15; flash whine f 45; soft shutter clicks, one per visible flash, f 50–180; holo shimmer (very low) f 60–240; cloth on chin lift f 140; whoosh on rise f 280.
15. LEAD, 2 technicians, booth, 36 instanced cameras, holo material.
16. Copies = LEAD head baked to static meshes with a holo shader (not rigs). LEAD's hands loose on his knees.
17. Mustard tee. This composition is the loop target for S21.

### Shot 2 · 5.47–11.86 s (f 329–711) · THE DEAL
1. 2 · 2. 5.47–11.86 s, f 329–711 · 3. "The company told him they would use it for AI advertisements, and every time his face appeared somewhere, he would get paid."
4. **Primary:** out of the monitor into the ECHOSELF office floor. EMP turns a tablet: his face drops into ad mock-ups (billboard, game, phone). On "every time his face appeared" a "+$" pops from each mock-up into a counter. On "he would get paid" LEAD signs with the stylus (click), then a handshake.
5. EMP: polished smile, open hands while pitching, a tiny satisfied eyebrow lift as LEAD signs (rewatch). LEAD: a grin that grows with each "+$" and a quick nod.
6. Four small checkbox icons (face, mic, fingerprint, ID) scroll past unread (thread b).
7. Workers at desks; a screen wall of catalogue faces; the elevator chimes, EMP glances over, and a charcoal suit is seen as the doors close (thread d, soft focus).
8. Teal glass office, white desks, plants, ECHOSELF wordmark, aqua windows; the wall thumb pad by the elevator is planted.
9. Over EMP's shoulder onto LEAD (MCU) → 3/4 two-shot from the desk side.
10. Pull out of the monitor, arc 70°, push onto the counter.
11. Mock-ups → counter → stylus → handshake.
12. Animated mock-ups, money, the skipped fine print.
13. Push into the billboard mock-up, which becomes the real billboard.
14. SFX: office room tone; chair roll f 345; tablet slide f 380; elevator chime f 520 (visible light); "+$" pops f 560–640; stylus scratch f 650–680; pen click f 684; handshake pat f 700; whoosh f 708.
15. LEAD, EMP, 4 workers, office, tablet.
16. Handshake side-on, EMP's hand on the camera side, fingers wrapped per bone, 0 intersections. Stylus in a tripod grip.
17. Phone goes to LEAD's right front pocket. The icons match S12.

### Shot 3 · 11.86–14.84 s (f 712–890) · BILLBOARD
1. 3 · 2. 11.86–14.84 s, f 712–890 · 3. "A few weeks later, he saw himself on a billboard."
4. **Primary:** pull back from the giant billboard face (fictional "AURA" sneaker ad) over a bright street. LEAD below stops mid-step, looks up, points and laughs.
5. LEAD: double-take, jaw-drop to a huge grin; index finger points with the others curled.
6. The copy's first public form.
7. Two passers-by glance from the billboard to him on "himself"; a bus passes.
8. CC0 city buildings, real tree models, aqua sky.
9. ECU on the billboard eyes → low-angle wide, LEAD small in the lower-middle (above the caption band), his giant face above.
10. Crane down 8 m with a pull-back.
11. Billboard → his point.
12. Scale reveal.
13. Whip-pan right (motion blur) to the arcade window.
14. SFX: street bed; footsteps f 720–770; stop scuff f 780; cloth on point f 810; bus pass f 850; whoosh f 885.
15–17. LEAD, 2 passers-by, bus. CMU walk with foot lock. Phone pocketed.

### Shot 4 · 14.84–17.18 s (f 891–1031) · VIDEO GAME
1. 4 · 2. 14.84–17.18 s, f 891–1031 · 3. "Then as a character in a video game."
4. **Primary:** the arcade-window screen: his face on a stylised hero doing a flip and a victory pose while a kid plays. Outside, LEAD presses to the glass and mimics the pose.
5. LEAD: delighted disbelief; the kid concentrates.
6. The copy moves on its own.
7. Bright arcade cabinets with attract loops.
8. Window reflections, fictional game posters.
9. Through-window 3/4: game screen in the top half, LEAD's reflection over it (an early two-faces echo).
10. Lateral slide left.
11. Game hero → mimic.
12. Performance beat.
13. The slide continues across the street to the café (match-move).
14. SFX: muffled game blips (visible screen) f 895–1025; palm on glass f 930; cloth f 960.
15–17. LEAD, kid, CC0 cabinet. The game is pre-rendered to an image sequence. Palm flat on the glass, contact plane snapped.

### Shot 5 · 17.18–21.08 s (f 1032–1265) · FRIEND'S PHONE
1. 5 · 2. 17.18–21.08 s, f 1032–1265 · 3. "Then as a virtual assistant answering questions on his friend's phone."
4. **Primary:** at a café table the FRIEND holds a phone to LEAD. A tiny animated LEAD head answers (bubble: "Weather today: sunny"). LEAD leans in, covers his mouth laughing, and nudges the friend's shoulder.
5. FRIEND amused; LEAD proud and embarrassed.
6. The copy talks with his voice (set-up for "same voice").
7. A waiter wipes a table; cups steam.
8. Café terrace, umbrellas, plants, aqua sky.
9. Macro on the phone (screen 1/3 frame, above 0.70 H) → rack to the faces.
10. Push-in + rack.
11. Phone face → LEAD.
12. Macro, the face shrunk to an app.
13. A "+$" notification slides off the friend's screen; follow it to LEAD's own phone as he pulls it out.
14. SFX: cup clink f 1045; cloth f 1060; assistant chime (visible) f 1100; shoulder nudge f 1200; pocket rustle f 1250.
15–17. LEAD, FRIEND, waiter. Phone in a full fist wrap, screen to camera. Nudge = open palm on the shoulder, camera on that side.

### Shot 6 · 21.08–23.30 s (f 1266–1398) · THE MONEY
1. 6 · 2. 21.08–23.30 s, f 1266–1398 · 3. "The money was incredible."
4. **Primary:** the counter on LEAD's phone spins from $1,240 to $48,900. He kisses the phone and spins on the sidewalk.
5. LEAD ecstatic.
6. Counter thread (a) peaks.
7. A passer-by sidesteps his spin.
8. Street.
9. Over-the-shoulder macro on the phone → orbit with his spin.
10. 180° orbit in 1.3 s.
11. Counter → face.
12. Fast reward beat.
13. The orbit ends facing down the street as low warm sun sweeps in (next morning) and a man walks toward him.
14. SFX: counter ticks f 1270–1330; pivot scuff f 1350; cloth whoosh f 1360.
15–17. Counter digits above 0.70 H.

### Shot 7 · 23.30–27.59 s (f 1399–1655) · "THIEF"
1. 7 · 2. 23.30–27.59 s, f 1399–1655 · 3. "Until one morning, someone stopped him on the street and called him a thief."
4. **Primary:** shadows sweep (morning). The STREET MAN steps into LEAD's path, holds up his own phone showing a blurry clip, and jabs a finger toward him on "thief", stopping 40 cm short. Passers-by turn.
5. STREET MAN: furrowed, shouting. LEAD's smile collapses; he steps back, palms up.
6. First public consequence.
7. Two passers-by stare and one lifts a phone to film (beat-locked).
8. Street, warm morning light, aqua sky.
9. Low 3/4 two-shot, the man in the foreground left → push past his shoulder to LEAD's face.
10. Push-in 1.5 m.
11. Clip → finger → face.
12. Expression flip.
13. Rise past LEAD as the sky grades to deep aqua dusk up to his apartment window (time-lapse).
14. SFX: footsteps f 1405–1450; stop scuff f 1460; phone-raise cloth f 1510; LEAD's step back f 1600; whoosh f 1640.
15–17. No contact. Hands apart.

### Shot 8 · 27.59–30.16 s (f 1656–1809) · SEARCH (NIGHT, LIT BRIGHT)
1. 8 · 2. 27.59–30.16 s, f 1656–1809 · 3. "That night, he searched his face online."
4. **Primary:** through the window: LEAD on the couch drops a selfie into a fictional search "FINDFACE". A results grid floods in and shifts from ads to CCTV-style frames.
5. LEAD hunched, brows knit, scanning.
6. Copies in places he has never been.
7. No one else. Kettle steam.
8. **Night, bright:** sky deep aqua (#1FA9B0 high → #2CD3D9 horizon, no black, no clouds), warm practical lamps with a key on his face, teal walls. Luminance gate: mean >0.35.
9. Through the pane → over-the-shoulder → screen fills 2/3 of the frame.
10. Glass-pane wipe push, then over the shoulder.
11. Typing → results.
12. Dread build.
13. Push into one CCTV thumbnail, which goes full frame.
14. SFX: couch creak f 1680; keyboard taps f 1700–1740; trackpad click f 1760.
15–17. Dense apartment set. Fingers keyed over the keys.

### Shot 9 · 30.16–36.01 s (f 1810–2161) · BANK FOOTAGE → RALLY VIDEO
1. 9 · 2. 30.16–36.01 s, f 1810–2161 · 3. "Security footage showed him robbing a bank." / "Another video showed him attacking someone at a political rally."
4. **Bank (f 1810–1960):** a stylised, bright CCTV fisheye of the CIVIC SAVINGS lobby, with timestamp and REC dot. A man with LEAD's face in a black hoodie sweeps cash bundles into a duffel and runs. **No weapon.** The frame freezes on his face with a red "MATCH" box. **Rally (f 1961–2161):** the clip slides away like a browser tab into a phone video of a daytime rally (fictional signs). The hoodie copy lunges and shoves a man's sign. **The video freezes before any body contact.** A red "VIRAL · 4.2M" counter spins and the crowd scatters.
5. The copy: blank, cold stare (never smiles in the crimes). The crowd: shocked faces.
6. Escalation 1 and 2.
7. A teller ducks behind the counter; the crowd parts.
8. Marble/teal bank; rally plaza with banners and aqua sky.
9. CCTV high corner (new angle) → eye-level phone video.
10. Push-in → tab-swipe lateral.
11. Cash → MATCH → lunge → freeze.
12. Freeze-frame punctuation.
13. Pull back out of the clip to over LEAD's shoulder; he scrolls.
14. SFX (inside the clips, low): cash thumps f 1840–1880; duffel zip f 1900; running steps f 1920–1955; tab-swipe whoosh f 1963; crowd murmur f 1980–2150; sign clatter f 2090; freeze tick f 2100.
15–17. Hoodie copy = the DOUBLE override with a hoodie material (no new rig). Both clips pre-rendered at 540×960 onto screen planes.

### Shot 10 · 36.01–41.82 s (f 2162–2509) · SOMETHING WORSE: WANTED
1. 10 · 2. 36.01–41.82 s, f 2162–2509 · 3. "Then he found something worse." / "Police were looking for a man with his face after a murder."
4. **Primary:** LEAD's hand freezes on the trackpad, then clicks: a fictional "CITY POLICE · WANTED · HOMICIDE INVESTIGATION" bulletin with his face, a sketch, and a stylised photo of yellow tape across an empty, well-lit alley. **No body, weapon or blood.** On "murder" a big WANTED stamps on screen (above 0.70 H).
5. LEAD leans back slowly, hand over mouth, eyes wide, breathing faster (chest keys).
6. Escalation 3, the peak.
7. Silent red/blue light only inside the photo (no siren SFX).
8. Apartment.
9. Over-the-shoulder → arc to a 3/4 front MCU of his screen-lit face.
10. 140° arc from screen to face.
11. Bulletin → face.
12. Stamp + reaction.
13. He slams the laptop and stands; we follow through the front door frame (wipe) into the bright ECHOSELF lobby.
14. SFX: trackpad click f 2240; UI stamp thump (visible) f 2460; laptop slam f 2490; couch spring f 2500.
15–17. A wanted notice, not an arrest (matches the VO).

### Shot 11 · 41.82–45.98 s (f 2510–2759) · RUSHING BACK
1. 11 · 2. 41.82–45.98 s, f 2510–2759 · 3. "He rushed back to the company and demanded they delete every version of him."
4. **Primary:** LEAD strides through the lobby into the office. The screen wall shows his face in a dozen ad thumbnails. He plants both palms on EMP's desk and leans in on "delete every version".
5. LEAD furious. EMP unbothered, keeps typing a beat, small smile.
6. "Every version" = the wall of his faces behind him.
7. Workers look up on "rushed"; one stands.
8. Office (from S2), screen wall full of his face.
9. Tracking from behind → whip-orbit to the front, low, desk edge in the foreground.
10. Steadicam follow → 160° whip.
11. Stride → screens → palms.
12. Speed after the still apartment.
13. Stay at the desk.
14. SFX: brisk footsteps f 2515–2700; glass door push f 2540; whoosh on whip f 2700; palms slap desk f 2715; EMP chair creak f 2735.
15–17. Palms snapped flat to the desk plane, fingers spread on top.

### Shot 12 · 45.98–54.32 s (f 2760–3259) · THE CONTRACT
1. 12 · 2. 45.98–54.32 s, f 2760–3259 · 3. "The employee calmly opened his contract." / "He had given them permission to use his face." / "His voice." / "His fingerprints." / "Even his name."
4. **Primary:** EMP turns the tablet and opens the contract with LEAD's signature. Four big rows tick (above 0.70 H), and each icon lifts off the tablet as a holo toward EMP's side (VI-124 adapted): ☑ FACE (his face) f 3000 · ☑ VOICE (waveform) f 3065 · ☑ FINGERPRINTS (print glyph) f 3115 · ☑ NAME "THEO MARLOW" with his glowing signature f 3195.
5. EMP calm, polite smile, slow blink, taps each row with one finger. LEAD: anger draining to disbelief, jaw slack, eyes tracking each icon.
6. Thread (b) pays off.
7. A worker watches through the glass.
8. Desk close, office soft behind.
9. **Top-down 45° over the desk** (new angle), tablet in the upper half.
10. Four stepped push-ins (one per noun), each with a soft settle.
11. Each row in turn.
12. Rhythmic four-hit list.
13. LEAD's hands enter and grab the tablet.
14. SFX: tablet slide f 2775; UI open f 2820; finger taps + tick pops f 2998/3000, f 3063/3065, f 3113/3115, f 3193/3195.
15–17. Index finger taps, others curled.

### Shot 13 · 54.32–57.01 s (f 3260–3421) · "I'M THE ORIGINAL"
1. 13 · 2. 54.32–57.01 s, f 3260–3421 · 3. "He grabbed the contract and told them none of that mattered because he was the original."
4. **Primary:** LEAD snatches the tablet in a two-hand grip (fists round the edges, thumbs on the bezel), shakes it, then jabs his own chest with his thumb on "original". EMP leans back and reaches for a desk button.
5. LEAD defiant, shouting, head shaking. EMP amused patience.
6. Behind him the wall still shows his face.
7. Workers frozen mid-motion (breathing idles).
8. Office.
9. Desk-height low angle, LEAD towering, tablet face to camera.
10. Rise + 40° arc.
11. Grab → tablet → chest.
12. Defiance peak.
13. EMP presses the button: a blue pulse runs along the floor to the glass door (motivated pan).
14. SFX: tablet grab f 3265; tablet shake rattle f 3320; chest thump f 3395; desk button click f 3412; door lock beep f 3420.
15–17. Camera on the grip side, fingers per bone behind the tablet, 0 intersections. Thumb tip ray-snapped to the tee.

### Shot 14 · 57.01–63.15 s (f 3422–3789) · FACE SCAN: IDENTITY NOT RECOGNIZED
1. 14 · 2. 57.01–63.15 s, f 3422–3789 · 3. "Security immediately entered the room." / "One guard scanned his face." / "IDENTITY NOT RECOGNIZED."
4. **Primary:** the glass door slides and G1 and G2 stride in. G1 lifts a handheld scanner (a ring of small lenses, the booth callback). A cyan grid sweeps LEAD's face. On f 3682 a big red holo panel above his head (top third, letters ≥60 px): **IDENTITY NOT RECOGNIZED**.
5. Guards neutral. LEAD flinches, squints, then shock.
6. Lens-ring callback.
7. Workers step back.
8. Office.
9. Wide from behind the guards entering → push between them (0.6 m clearance) onto LEAD's face with the panel above.
10. Dolly forward + tilt up.
11. Door → ring → face → red panel.
12. Big red UI.
13. G1 points to the wall pad.
14. SFX: door slide f 3430; boots f 3440–3530; scanner power-up f 3560; scan sweep f 3600–3670; error buzz f 3682.
15–17. Scanner in G1's full fist, camera on the hand side.

### Shot 15 · 63.15–67.34 s (f 3790–4041) · THUMB: FINGERPRINT INVALID
1. 15 · 2. 63.15–67.34 s, f 3790–4041 · 3. "He pressed his thumb against the scanner." / "FINGERPRINT INVALID."
4. **Primary:** macro: LEAD's thumb presses the glowing wall pad. Minutiae points map and turn red: **FINGERPRINT INVALID** on the screen above the pad (above 0.70 H, 1/3 of the frame) at f 3917.
5. His face reflected in the pad glass; he presses harder.
6. –
7. Guards' legs and the office blur behind.
8. Wall pad by the elevator (planted in S2).
9. Side macro, thumb only, fingers curled away → rack to the red screen.
10. Push + rack.
11. Thumb → minutiae → red.
12. Tactile macro.
13. Tilt down as he pulls his phone out.
14. SFX: thumb on glass f 3840; scan ticks f 3860–3910; error buzz f 3917; pocket rustle f 4025.
15–17. Thumb snapped to the pad plane.

### Shot 16 · 67.34–75.09 s (f 4042–4506) · APP, LICENSE, PASSPORT
1. 16 · 2. 67.34–75.09 s, f 4042–4506 · 3. "Panicking, he opened his banking app." / "Account unavailable." / "His driver's license no longer matched him." / "Even his passport showed a different photograph."
4. **Primary:** a three-object cascade, **one object in hand at a time**. (a) Phone: the CIVIC SAVINGS app spins and goes grey, **ACCOUNT UNAVAILABLE** (f 4144; the frozen pay counter pays off thread a). Phone back to the pocket. (b) Wallet → license: G1's scanner beam passes over it and a red "NO MATCH" overlays it while the name line glitches (f 4275). The card goes back. (c) Passport from his back pocket, flipped open: a stranger's photo (f 4371).
5. Panicked breathing, rapid eye darts, a slight tremble, lips mouthing "no".
6. Every proof fails.
7. Guards close in one step each (f 4280, f 4460).
8. Office near the elevator.
9. Over-the-shoulder on his hands, each object in the upper half, his face soft in the lower left → rack.
10. Three micro-pushes with tilts between.
11. Phone → license → passport → face.
12. Varied failures (colour, device, scale).
13. Ding: the elevator light comes on and LEAD and the camera look up.
14. SFX: app tap f 4070; fail tone f 4144; wallet leather f 4285; card slide f 4300; scanner beep f 4320; passport page flip f 4390; guard steps f 4280, f 4460.
15–17. Fist and pinch grips keyed per finger. No jacket in the film (wallet in the front pocket, passport in the back pocket).

### Shot 17 · 75.09–79.71 s (f 4507–4782) · THE ELEVATOR: THE DOUBLE
1. 17 · 2. 75.09–79.71 s, f 4507–4782 · 3. "Then the elevator opened." / "A man walked out wearing his face."
4. **Primary:** the steel doors open on a bright cab. The DOUBLE walks out in a charcoal suit with glossy swept hair, calmly buttoning his jacket. LEAD's back and messy curls are soft in the left foreground, guards flanking. On "his face" a rack focus lands on the DOUBLE's face as he looks up.
5. DOUBLE: neutral, closed-mouth half smile, heavy lids, slow blink. LEAD (after the arc reveals his profile): jaw-drop, the widest eyes of the film.
6. The copies take a body (secondary peak).
7. Workers turn; EMP stands.
8. Elevator corner, brushed steel, teal walls.
9. Over LEAD's shoulder (face hidden), the DOUBLE sharp mid-background → 30° arc: LEAD's profile on the left edge, the DOUBLE deeper in the right third.
10. Rack + slow arc.
11. Doors → DOUBLE's face → LEAD's reaction.
12. The biggest reveal, held back by focus.
13. Continuous.
14. SFX: ding (visible light) f 4510; door slide f 4520–4570; dress shoes f 4669–4780; jacket button f 4720.
15–17. See Risk 1.

### Shot 18 · 79.71–87.22 s (f 4783–5233) · SAME VOICE / PRINTS / NAME → IDENTITY VERIFIED
1. 18 · 2. 79.71–87.22 s, f 4783–5233 · 3. "Same voice." / "Same fingerprints." / "Same name." / "The scanner looked at him." / "IDENTITY VERIFIED."
4. **Primary:** three hits on the DOUBLE as he walks past LEAD, each with the S12 icon. Voice: he mouths "good morning" to EMP and a waveform matching S12 appears (f 4785). Prints: his finger taps the wall pad and it glows green with the same minutiae (f 4850). Name: EMP's screen pops "THEO MARLOW ✓" (f 4950). G1's scanner ring turns to him (f 5007) and a big green panel above his head reads **IDENTITY VERIFIED** (f 5154).
5. DOUBLE serene, small nod. LEAD (foreground edge, guards' hands now on him, Risk 2): head whipping between the DOUBLE and the screens.
6. The S12 icons mirrored onto the DOUBLE.
7. Workers nod a welcome.
8. Office.
9. Track with the DOUBLE in profile, LEAD as a soft dirty foreground → 3/4 front on the DOUBLE under the green panel.
10. 2 m lateral track → push.
11. Each icon → green panel.
12. Three-hit echo of S12 + green inversion of the red panels.
13. G1 lowers the scanner and turns to LEAD.
14. SFX: dress shoes f 4783–4940; pad tap f 4848; positive chime (visible pad) f 4852; screen pop f 4950; scanner sweep f 5040–5140; success tone f 5154.
15–17. Index-finger tap, contact snapped. No extra dialogue audio (VO only).

### Shot 19 · 87.22–91.34 s (f 5234–5480) · DRAGGED AWAY
1. 19 · 2. 87.22–91.34 s, f 5234–5480 · 3. "As security dragged the real man away, he screamed that they had stolen his life."
4. **Primary:** G1 and G2 escort LEAD backward to the glass door (Risk 2). He twists back to the DOUBLE, mouth wide screaming, his free right arm reaching with an open hand.
5. LEAD: anguish, brows up-and-in, wet eye highlights. Guards: firm, neutral. DOUBLE: still.
6. The copy keeps the life.
7. Workers look away; EMP straightens his tie.
8. Office, glass door, aqua sky beyond.
9. **The DOUBLE's back 3/4 soft in the right foreground**, LEAD and the guards sharp in the midground centre, receding. Low angle, 35 mm.
10. Slow pull-back + rise.
11. Face → reaching hand → door.
12. Emotional peak, strong silhouette.
13. The door closes; arc around to the DOUBLE's face.
14. SFX: boots + slide scuffs f 5240–5460; sleeve cloth tug f 5245, f 5330; glass door swing f 5455; latch f 5478. No scream SFX beyond the VO.
15–17. Risk 2 staging.

### Shot 20 · 91.34–95.92 s (f 5481–5755) · HE SIGNS ANOTHER CONTRACT
1. 20 · 2. 91.34–95.92 s, f 5481–5755 · 3. "The other man watched him leave..." / "then sat down at his desk and signed another contract."
4. **Primary:** the DOUBLE watches through the glass, LEAD's reflection receding beside his face. He turns and sits at the desk; EMP, now standing, slides a new tablet; he signs with the same stylus click as S2.
5. DOUBLE: the S3 billboard smile (identical shape-key values), cold eyes.
6. Callbacks: smile and click.
7. EMP deferential; workers back at their screens.
8. Desk.
9. MCU 3/4 through the glass reflection → 120° orbit, low over the tablet.
10. Orbit + descend.
11. Face → reflection → stylus.
12. Stillness built from micro-motion.
13. Push into the signature line.
14. SFX: chair pull f 5650; sit cloth f 5670; tablet slide f 5690; stylus scratch f 5715–5745; pen click f 5750.
15–17. Tripod stylus grip.

### Shot 21 · 95.92–101.88 s (f 5756–6113) · TO SOMEONE ELSE (LOOP + LOGO)
1. 21 · 2. 95.92–101.88 s, f 5756–6113 · 3. "This time licensing the face to someone else." + 2.5 s tail.
4. **Primary:** the tablet shows "LICENSEE: NEW" and LEAD's face card sliding out. Push into the tablet's camera icon → it becomes the booth monitor → pull out inside the dome: a new STRANGER sits as the flash ring starts, and the first holo copy maps LEAD's face onto the stranger's wireframe. The final camera keys match frame 1 literally (orbit 25°/s, MCU, low 3/4).
5. STRANGER: the same nervous grin LEAD had at frame 1.
6. The copy track loops.
7. Technicians (as S1).
8. Booth.
9. Frame 1 composition.
10. Push → pull out → orbit.
11. Contract → booth → stranger → copy.
12. Seamless loop.
13. Loops into Shot 1.
14. SFX: UI send swoosh f 5790; stool creak f 5900; flash cascade starts f 6040 (the same sample as S1 so the loop is seamless).
15–17. **Logo:** DA KRAS FILMS on the booth's floor-ring panel, framed at y 0.55–0.68 H (above the caption band), readable f 5964–6113 (2.5 s). Captions off during the tail.

---

## Risk areas and staging

### Risk 1: the DOUBLE is the same rig as LEAD
- **Wardrobe:** LEAD keeps the mustard tee, grey chinos, grey slides and messy curls. The DOUBLE wears a charcoal two-piece suit, white shirt, slim black tie, black dress shoes and a wristwatch: separate meshes skinned to the same armature, with no edits to the shared rig. The silhouettes differ at a glance (warm yellow blob vs a tall dark V).
- **Hair:** the same mesh with a DOUBLE-only wet "product" gloss and a hair-card shape key flattened back ~15 %. If it deforms badly, use the gloss only.
- **Expression and body:** LEAD (S11 on) is big, fast and asymmetric: shouting, darting eyes, hunched. The DOUBLE is slow, symmetric and upright, heavy-lidded, with a closed half smile, 30 % slower blinks, a CMU "confident" walk and his chin slightly up.
- **Grade and light:** LEAD keeps the warm key. The DOUBLE gets a cool cyan rim and a faint cyan catchlight. Skin stays identical, because it must read as "his face".
- **Staging in one frame:** never a mirrored or side-by-side symmetrical two-shot. Always **depth separation**: one soft in the foreground (back or 3/4 back), the other sharp in the mid/background (S17: LEAD in front, DOUBLE behind; S19: reversed). Focus tells the viewer whose beat it is. Both faces are readable together only in the S17 arc and the S18 track, at clearly different sizes.
- **Avoiding duplicate-rig faults:** the DOUBLE is a separate **library override** of `main_rigged_v1.blend` in its own collection (`CH_DOUBLE`), with its own action and materials. Render visibility is keyed ON only in S9 (hoodie copy, f 1810–2161) and S17–S21 (f 4507–5755), plus the soft charcoal-suit glimpse in S2 (f 520–560). The booth copies are baked static meshes. A per-frame check asserts at most one LEAD and one DOUBLE render, with ≥0.4 m between them.

### Risk 2: "security dragged the real man away" (grab and contact)
- **No lift, no wrist grab, no neck hold.** It is a **firm backward escort**. G1 (on LEAD's left) cups his left upper arm above the elbow with one hand and lays the other flat on his shoulder blade. G2 (on his right) lays one palm flat between his shoulder blades and the other hand on the back of his right shoulder, so LEAD's **right arm stays free** to reach toward the DOUBLE. LEAD walks backward on a CMU resisted backward walk with foot lock and controlled slips, so it reads as dragged without being lifted.
- **Hands:** each guard hand is a Child Of the LEAD arm/spine bone with a hand-keyed curl. G1's fingers wrap the bicep on the far side with the thumb on the near side (a clean fist edge to camera). Fingertips are shrinkwrapped to the sleeve or tee with a 3 mm offset.
- **Camera:** low, on the outside of G2 (the flat-palm side, nothing to pierce). G1's grip is half-hidden by LEAD's torso.
- **Checks:** per-frame hand-vs-body ray test over f 4783–5480 (0 hits), fingertip–surface distance 0–5 mm, and five full-res 1080×1920 crop renders of the grips.
- **Fallback:** the DOUBLE takes more of the foreground and the escort goes softer in depth of field (grips read as shapes, not fingers).

### Risk 3: keep the murder non-graphic
- Shown only as a police WANTED bulletin: his face, a sketch, "HOMICIDE INVESTIGATION", and a stylised photo of yellow tape across an empty, well-lit alley. No body, blood, weapon, victim or attack. The bank robbery shows no gun. The rally "attack" freezes before contact.

### Other risks
- **Length (~6,100 frames):** 6 sets (booth, office, one street set for billboard/arcade/café, apartment, two pre-rendered clips). The office covers S2 and S11–S20 (~45 % of the film).
- **Timing confidence:** the silence-based markers for lines 15–19 and 36–39 must be confirmed by ear before animating (see §1).
- **UI legibility:** test-render S14, S15, S16 and S18 at full res. ** lines ≥60 px, all UI at y <1344.
- **Night (S8):** deep aqua sky, warm practicals, luminance gate.
- **Continuity:** no jacket anywhere (keeps the mustard tee visible for the DOUBLE contrast).

---

## Phase E: retention & quality audit
### Pass 1
| Shot | 1 Prim | 2 Interp | 3 Perf | 4 Sec | 5 BG | 6 Antic | 7 Cine | 8 Ret | 9 Callb | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | PASS |
| 2 | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✘ one static desk angle for 6.4 s | ✔ | FIX |
| 3–7 | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | PASS |
| 8 | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✘ draft had a black night window (dark frame) | – | FIX |
| 9–11 | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | PASS (non-graphic confirmed) |
| 12 | ✔ | ✔ | ✘ EMP static | ✔ | ✔ | ✔ | ✘ same angle as S2 | ✔ | ✔ | FIX |
| 13–15 | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | PASS |
| 16 | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✘ three objects in hand at once (clutter, duplicate risk) | ✔ | FIX |
| 17–18 | ✘ draft side-by-side two-shot: confusing + mirrored rig | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | FIX |
| 19 | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | FIX (PRODUCTION: draft gripped both arms and lifted him) |
| 20–21 | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | PASS |

Global pass 1: MUTE ✔ · CLARITY ✔ · PREDICTABILITY ✘ (S14–S16 = five failures in a row risk sameness) · CONTINUITY ✘ (a jacket appeared from nowhere in S16) · PERFORMANCE ✘ (S12) · PAYOFF ✔ · REWATCH ✔ · PRODUCTION ✘ (S17 mirrored rig, S19 grip) · ORIGINALITY ✔.

### Revisions
- S2: 70° arc to a two-shot, "+$" pops, the elevator rewatch beat.
- S8: deep aqua dusk + warm practicals + luminance gate.
- S12: top-down angle, EMP taps each row, stepped push-ins.
- S14–S16: each failure varies device, angle, scale and colour (handheld ring + big holo panel → wall-pad macro → hand cascade; red, red, grey, glitch, stranger's photo).
- S16: one object in hand at a time.
- Continuity: no jacket; passport in the back pocket.
- S17–S19: depth-separated staging and a separate DOUBLE override with visibility keys (Risk 1).
- S19: one arm grip + flat palms, free reaching arm (Risk 2).
- Retimed every shot to the real VO (101.88 s); line 39 + the logo tail fit exactly inside f 5756–6113.

### Pass 2
All 21 shots pass tests 1–9. Global: MUTE ✔ · CLARITY ✔ · PREDICTABILITY ✔ · CONTINUITY ✔ · PERFORMANCE ✔ · PAYOFF ✔ (threads a–d close; the copy track loops) · REWATCH ✔ (the charcoal suit in the S2 elevator; EMP's eyebrow lift; the DOUBLE's S18 waveform matching S12; the STRANGER's grin copying frame 1) · PRODUCTION ✔ · ORIGINALITY ✔.
Studio checks: hands and contacts staged with the camera on the hand side ✔ · no camera in meshes (S14 clearance 0.6 m) ✔ · no dark or black frames, frame 1 bright ✔ · logo readable 2.5 s ✔ · SFX only from visible sources (no siren, heartbeat, ringtone or scream SFX) ✔ · no gore ✔ · no side gags or recurring background characters ✔ · captions and UI zones respected ✔ · facts consistent with sources ✔.
**Verdict: PASS (pass 2).** Open item: confirm the VO markers by ear (§1 caveat) before animating.

---

## Production notes for the build session
- **Cast:** LEAD + DOUBLE (two overrides of `main_rigged_v1.blend`, branch `claude/cast-v2-rigs`), EMP (salesperson rig), G1/G2 (salesperson recolour), other roles from cast rigs recoloured at human scale. No Tripo.
- **Free assets (CC0/CC-BY, all credited in `CREDITS.md`):** Poly Haven: office furniture, plants, tree models, marble/wood/concrete textures, HDRIs for reflections only (sky replaced by the aqua gradient). Kenney (CC0): UI icons (checkboxes, fingerprint, mic). Sketchfab CC0/CC-BY (named models picked and credited by the build session): DSLR body (instanced ×36), elevator doors, arcade cabinet, café set, city buildings, bus, laptop, phones, tablet, wallet. Passport and license are modelled in-house with designed textures and a page-flip shape key (not a primitive look). Font: Montserrat ExtraBold (OFL). All brands and UI are designed in-house and fictional.
- **Mocap (CMU):** normal, brisk and confident walks, resisted backward walk, sit-down, idles. Foot lock on all.
- **Captions:** Montserrat ExtraBold, lowercase, 2–4 words, one line, top at H×0.765, white with a thin dark stroke and soft shadow. UI above 0.70 H. E.g. "he sat inside" / "the scanning booth" · "identity not recognized".
- **Backdrop:** #2CD3D9 edges, #B8D8E0 glow, no clouds; measured on every preview (±10 per channel).
- **Style gate:** `blender/style/style_check.py` PASS on test frames and on the preview.
- **Mandatory checks:** hand-vs-body per frame (S2 handshake, S13 tablet, S18–S19 escort: 0 hits), camera-in-mesh ray test, one instance per story object, DOUBLE visibility keys, no static >0.25 s, UI ≥60 px above 0.70 H, style_check PASS, full moving preview watched start to finish.
