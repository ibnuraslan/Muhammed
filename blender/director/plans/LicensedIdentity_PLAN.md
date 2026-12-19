# LicensedIdentity: Final Animation Production Plan
VO: none yet. Director-written VO below (Zack D style). Timed at 2.5 words/s + 0.5 s per sentence break → 58.3 s VO + 2.2 s logo/loop tail = **60.5 s · frames 1–3630 @60 fps** · 1080×1920 · Cycles · one continuous camera.
Plan version v1 · Status: **AUDITED (pass 2 PASS)**. Retime to the client VO with `blender/pipeline/retime_to_vo.py` when it arrives (beat table below = TIMING.md seed).

Fiction. No real brands, no real politicians, no real banks. Fictional company: **ECHOSELF** (build session: run a quick name search; fallback name "MIRRORMADE").

---

## VO script (director-written, 127 words)
| # | Line | Start–end s | Frames |
|---|---|---|---|
| 1 | This man just got arrested for being himself. | 0.0–3.7 | 1–222 |
| 2 | Two months ago, he was a broke actor. | 3.7–7.4 | 223–444 |
| 3 | Then a company paid him five grand to license his face for AI ads. | 7.4–13.5 | 445–810 |
| 4 | At first, it was awesome. | 13.5–16.0 | 811–960 |
| 5 | His face was on billboards, video games, even virtual assistants. | 16.0–20.5 | 961–1230 |
| 6 | Then strangers started recognizing him from places he'd never been. | 20.5–25.0 | 1231–1500 |
| 7 | A bank robbery. A political rally. A murder scene. | 25.0–29.1 | 1501–1746 |
| 8 | So he stormed into the company and demanded they stop. | 29.1–33.6 | 1747–2016 |
| 9 | They just showed him the contract. | 33.6–36.5 | 2017–2190 |
| 10 | He didn't license his image. He licensed his identity. | 36.5–40.6 | 2191–2436 |
| 11 | Legally, they now owned his face, voice, name, fingerprints and digital history. | 40.6–45.9 | 2437–2754 |
| 12 | Then security scanned him. | 45.9–48.0 | 2755–2880 |
| 13 | Counterfeit identity detected. | 48.0–49.7 | 2881–2982 |
| 14 | He tried to prove he was the original. | 49.7–53.4 | 2983–3204 |
| 15 | But every government database said the original belongs to the company. | 53.4–58.3 | 3205–3498 |
| – | (logo + loop tail, no VO) | 58.3–60.5 | 3499–3630 |

The loop: line 15 ends on the exact composition of frame 1, so "...belongs to the company." flows into "This man just got arrested for being himself."

---

## Phase A: research & comprehension
- **Facts and sources.** Fiction, but the premise must feel plausible, so the visuals borrow real mechanics:
  - Actors really do sell likeness rights for AI avatars/digital doubles; the 2023 SAG-AFTRA strike centred on digital-replica consent (SAG-AFTRA 2023 TV/Theatrical agreement summary, sagaftra.org/contracts-industry-resources). Gives the "five grand to license his face" line credibility.
  - Synthetic-avatar companies (generic, unnamed in film) pay one-off fees for face/voice capture sessions using a multi-camera capture rig; that's the signing-scene visual (Wikipedia, "Digital double"; "Deepfake").
  - "Counterfeit identity" UI borrows real biometric pipeline elements: face mesh landmarks, fingerprint minutiae, voiceprint waveform, database match % (NIST Face Recognition Technology Evaluation overview, nist.gov/programs-projects/face-recognition-technology-evaluation-frte). Accurate-looking UI, fictional outcome.
  - No real politician, bank, game, or assistant brand appears. Rally signs carry neutral fictional text ("VOTE NO ON 9"), the bank is "FIRST CIVIC TRUST"-style generic (use "CITY BANK" plate, no logo).
- **Needed:**
  - Characters: **Lead** = our main character (black curly hair, mustard tee, grey chinos, grey slide slippers; `main_rigged_v1.blend` on branch `claude/cast-v2-rigs`). **Company rep** = salesperson rig (same branch), suit. **Two security guards** = salesperson rig recoloured (navy uniform, cap as head-bone child) or Benny Walsh suit recoloured. **Passers-by** (3–5) = cast rigs recoloured (Adam Shah, Mia Chen, Harold Pickett), human scale. **AI doubles of the lead** = the SAME lead rig duplicated with a cool holographic/billboard material — no new character.
  - Props/sets: see Production notes. Hero spine prop: the **ECHOSELF talent lanyard card** "TALENT #0001" with his photo.
- **Emotional beats:** desperation (broke) → greed/relief (signing) → delight (fame) → unease (being recognised) → horror (crime screens) → rage (storming in) → cold dread (contract) → panic (scan) → helplessness (database) → loop.
- **Visually hard sections:** the contract "identity" abstraction (solved by the peel-off, Shot 11); three crime scenes in 4 s without gore (solved by screens/posters, Shot 7); the arrest without contact faults (solved by a no-grab staging: a hand on shoulder only, camera hand side); legible UI text.
- **Tone:** dark tech-thriller premise told bright and clean. Unsettling, not tragic. No comedy gags; irony only through the story itself (his smiling ad face watching him get taken).
- **Opportunities beyond the VO:** his own grinning ad face appears in the background of EVERY later beat (it's the story itself, not a side gag): it reinforces "they own you".

## Phase B: creative exploration
| Approach | Idea | Originality | Clarity | Entertainment | Retention | Emotion | Feasibility | Secondary-story potential |
|---|---|---|---|---|---|---|---|---|
| 1 Linear city walk | Follow him chronologically: apartment → office → streets → office | 2 | 5 | 3 | 3 | 3 | 5 | 1 |
| 2 "Face everywhere" (screens as portals) | Open on the arrest; push into his own ad face on the lobby screen and travel the whole story through screens showing his face (billboard → game → assistant → news), each screen a portal (VI-041); end back in the lobby | 5 | 4 | 5 | 5 | 4 | 4 | 4 (his double as a silent second track that grows from smiling ad to "owner") |
| 3 Two-of-him duel | Split the film between the real man and his digital double, double gradually takes his place in his own life (apartment, ID, phone) | 5 | 3 | 4 | 4 | 5 | 2 | 5 |
**Chosen: 2, with the strongest idea from 3.** Screens-as-portals give a continuous camera that never cuts and turns every abstract beat into a picture. From 3 we keep one thread only: **the double's expression evolves** (smiling ad → neutral → in the final frame the double, now on the lobby wall, is the one wearing his lanyard while he holds a blank card). It is the narrated story itself, never a side gag.

## Phase C: visual narrative architecture
- **Opening hook (0–1.5 s, frame 1 bright):** bright teal glass lobby. Our lead, mid-scan inside a security arch, red laser rings around him, a big red panel "COUNTERFEIT" flickering — and directly above him on a 6 m LED wall, HIS OWN FACE, smiling, in an ECHOSELF ad. The viewer sees two of him and one is the criminal. Unresolved image, instantly readable.
- **Primary storyline:** the 15 VO lines, each a visual beat (Phase D).
- **Secondary storyline (reinforcing only):** the **double's journey**: S1 smiling on the wall → S5 smiling in ads (fun) → S6–7 the same face, now unsmiling, in the crime footage → S10 the double steps out of the contract as a hologram and takes the "identity" items → S15 the double on the wall wears his lanyard and gives the same cold smile from frame 1. Every appearance is literally what the VO says.
- **Background events (beat-locked only):** passers-by double-take on line 6; bank screen alarm strobe on "bank robbery"; rally crowd cheering the double on "rally"; office workers looking up on "stormed"; guards walking in on line 12.
- **DCU appearances:** none (DCU on hold, client Dec 16 2026).
- **Escalation curve:** low (apartment) → up (signing) → peak joy (ads) → turn (recognised) → three-step spike (robbery < rally < murder) → anger → contract dread → scan panic → database wall (biggest visual: a wall of 40 government screens all flipping to the company logo) → loop.
- **Major reveals:** R1 the double above him (hook); R2 "identity" word swap on the contract (line 10, the twist word literally replaces "IMAGE"); R3 the items peeling off his body (line 11); R4 COUNTERFEIT (line 13); R5 database wall flips (line 15).
- **Anticipation threads:** (a) the lanyard card given at 9 s → scanned and turns red at 48 s → on the double at 58 s. (b) Fine print: the rep's thumb covers one word of the contract at 11 s ("I license my ▇▇▇▇▇") → revealed "IDENTITY" at 38 s. (c) hook "arrested" opened at 0 s → explained by 49 s.
- **Callbacks:** the signature pen's click (S3) returns as the rep's same click at S9; the capture-rig ring of lights (S3) returns as the security scanner ring (S12); the billboard smile (S5) returns on the lobby wall (S15).
- **Final payoff / loop ending:** a pull-back from the database wall through the lobby lands EXACTLY on frame 1's composition (him in the arch, his face above), DA KRAS FILMS logo readable on the lobby reception desk sign for 2 s (58.3–60.5).
- **Camera route overview (no cuts):** Lobby (arch) → push into the LED-wall face → emerges from his bathroom mirror in the apartment (2 months ago) → follows him out the door into ECHOSELF signing room (door wipe) → capture-ring orbit → push into the capture monitor → out of a billboard over a street → whip across to a game screen in an arcade window → slide to a smart-speaker hologram on a café counter → passers-by on the street → crane into a storefront TV wall (robbery → rally → crime-scene poster) → tracking follow as he storms through ECHOSELF office → contract hologram over the desk → push into the word → white "nowhere" aqua backdrop for the peel-off → pull out into the lobby, security scan → close-up on the UI → database wall → pull back to frame 1.

---

## Phase D: shot plan
Character note for all shots: the lead = "LEAD", the rep = "REP". Faces use sculpted shape keys (smile, frown, jaw-drop, brow-raise, brow-furrow, eye-wide) and both-eye blinks every 2–4 s. Nothing static >0.25 s: idle breathing, eye darts, hair-card sway, screen motion graphics always running.

### Shot 1 · 0.0–3.7 s (f 1–222) · HOOK: ARRESTED FOR BEING HIMSELF
1. **Shot:** 1
2. **Timestamps:** 0.0–3.7 s, f 1–222
3. **VO:** "This man just got arrested for being himself."
4. **Primary:** LEAD stands in a glass security arch in the ECHOSELF lobby, red scan rings sliding down his body; panel on the arch reads "COUNTERFEIT" (blinking). Above, the 6 m LED wall shows his face smiling, ECHOSELF logo. On "himself" (2.9 s) the camera tilts up from real him to the wall face — the two faces in one 9:16 column.
5. **Expressions:** LEAD: eyes wide, brows up-and-in (panic), mouth open mid-protest, palms half-raised at chest (hands apart, open, visible). Wall face: frozen ad smile, slow blink (animated ad loop).
6. **Secondary (reinforcing):** the wall double is the irony: his face is the "real" one to the system.
7. **Background:** two guards (navy) at arm's length either side, one's open hand resting on LEAD's shoulder (camera on that hand side). Receptionist looks up. Office workers walk the mezzanine.
8. **Environment:** teal glass, white marble floor with reflections, aqua #2CD3D9 sky through the glass façade with #B8D8E0 glow behind the subject, plants, logo wall, turnstiles with blinking LEDs.
9. **Framing:** medium-full from a low 3/4 front (not profile), eye level 1.2 m, 26 mm; LEAD in the centre third, wall face top third, caption band (y 0.765 H) over the marble floor.
10. **Movement:** frame 1 already moving: slow push (0.15 m/s), then a 0.6 s tilt-up on "himself".
11. **Focus:** red rings → his face → tilt to wall face.
12. **Retention:** VI-001 consequence-first; the two-faces puzzle.
13. **Transition:** continuous push into the LED wall face until its pixels fill the lens (VI-041).
14. **SFX:** scanner hum + ring sweep f 1–60; error buzz from arch panel f 40, f 100; guard footstep f 70; LEAD cloth rustle f 90 (hands raise); shoulder pat f 130; camera whoosh on tilt f 175. Bed: lobby room tone + soft distant footsteps.
15. **Required:** LEAD, 2 guards, receptionist, 3 mezzanine walkers; lobby set, arch, LED wall.
16. **Animation:** guard hand on shoulder = hand-keyed palm flat on the deltoid, fingers rotated per bone, no penetration (ray test vs tee). LEAD's hands apart, no crossing. Scan rings: emissive torus moving down, 0.8 s cycle.
17. **Continuity:** LEAD wears the lanyard card (front facing camera, red tint from rings). This frame is the loop target for Shot 15.

### Shot 2 · 3.7–7.4 s (f 223–444) · BROKE ACTOR
1. 2 · 2. 3.7–7.4 s · 3. "Two months ago, he was a broke actor."
4. **Primary:** we exit the pixels through his bathroom mirror into a cramped bright apartment (morning sun). LEAD rehearses a dramatic line to the mirror, then turns to a corkboard covered in red-stamped "REJECTED" headshot letters; he pulls one off and drops it into an overflowing bin; his phone on the counter shows a bank app balance "$3.12".
5. **Expressions:** rehearsal grin → slump, sigh, eyes to the floor; drops shoulders.
6. **Secondary:** the "2 MONTHS AGO" reads as a wall calendar flipped back by the mirror pull (VI-104).
7. **Background:** none (single character); the corkboard is the story.
8. **Environment:** dense: headshot frames, cheap ring light, script pages, noodle cups, clothes rack, window to aqua sky, steam from a kettle.
9. **Framing:** from inside the mirror (over his reflection), then a 3/4 back-right MCU as he turns to the corkboard.
10. **Movement:** emerge through mirror (dolly back 0.8 m), then arc 60° left following his turn.
11. **Focus:** his face → REJECTED letters → the $3.12 phone (macro, 1/3 frame, VI-114).
12. **Retention:** surprise portal exit; quick sequence of 3 props in 3.7 s.
13. **Transition:** a knock-free cue: his phone lights with an ad "GET PAID FOR YOUR FACE" — camera pushes over the phone, he grabs it and walks out; we follow through the front door (door frame wipe, VI-040).
14. **SFX:** paper rip off corkboard f 300; paper into bin f 340; slide slippers on tile f 260, f 285; phone buzz on counter (visible vibrate) f 410; door handle f 440.
15. **Required:** LEAD, apartment set, corkboard, phone, bin.
16. **Animation:** pinch grip on letter corner (thumb+index, other fingers curled); phone picked up with a full fist wrap, screen to camera.
17. **Continuity:** no lanyard yet. Phone stays in his right hand.

### Shot 3 · 7.4–13.5 s (f 445–810) · SIGNING
1. 3 · 2. 7.4–13.5 s · 3. "Then a company paid him five grand to license his face for AI ads."
4. **Primary:** through the door into a white-and-teal ECHOSELF capture room. LEAD sits in the middle of a ring of 12 cameras/lights (the capture rig) — the ring flashes and a wireframe face mesh of him builds on a monitor (on "AI ads"). REP slides a tablet contract across the desk; on "five grand" a stack of cash bands is pushed to LEAD's side (one clean push). LEAD signs with a stylus. REP hands over the lanyard card "TALENT #0001".
5. **Expressions:** LEAD: wide delighted grin, eyebrows up at the cash, quick nod. REP: polished salesman smile, eyes narrow a hair when LEAD signs (subtle, rewatch detail), thumb resting over one word of the contract.
6. **Secondary:** the contract fine-print line "I license my ▇▇▇▇▇▇▇ to ECHOSELF" with REP's thumb covering the word (anticipation thread b).
7. **Background:** a technician (Adam Shah recolour) adjusts a rig light; monitors show other faces in a "catalogue" grid.
8. **Environment:** rig lights chasing, monitor face mesh assembling, glass wall to aqua sky, plants, logo.
9. **Framing:** start high-angle overhead looking down into the ring (geometric, new angle), descend to a front-3/4 two-shot over the desk.
10. **Movement:** crane down 2 m while orbiting 90°, ending low over the desk for the card hand-over.
11. **Focus:** ring flash → face mesh → cash → stylus tip → card (macro, card face to camera).
12. **Retention:** satisfying rig flash cascade (VI-114), money, the covered word.
13. **Transition:** push into the monitor's finished face mesh; it fills the frame with his face — which becomes a billboard.
14. **SFX:** rig flashes (camera shutter clicks from the visible rig) f 470, 490, 510, 530; tablet slide on desk f 600; cash stack slide f 640; stylus scribble f 690–720; REP pen click f 730; card hand-over cloth/plastic tap f 770; whoosh on push f 795.
15. **Required:** LEAD, REP, technician; capture rig, desk, tablet, cash bands, stylus, lanyard card.
16. **Animation:** hand-over: REP holds the card's top edge, LEAD takes the bottom edge, no overlap of fingers; held 0.3 s both hands on card, then REP releases. Stylus held in a tripod grip.
17. **Continuity:** from here LEAD wears the lanyard (card front). Cash goes in his back pocket (frame out).

### Shot 4 · 13.5–16.0 s (f 811–960) · AWESOME
1. 4 · 2. 13.5–16.0 s · 3. "At first, it was awesome."
4. **Primary:** the face pulls back to reveal a huge billboard over a sunny street: his ad face smiling with a fictional drink "FIZZO". Below, real LEAD on the sidewalk points up at himself and does a delighted double fist pump, taking a selfie with it.
5. **Expressions:** huge open grin, laughing, eyebrows up.
6. **Secondary:** the billboard face winks (ad loop) right as he looks up.
7. **Background:** 3 passers-by walking, one glances up at the billboard (reinforces fame).
8. **Environment:** city street, aqua sky, trees swaying, street lamps, café awning, traffic of 2 stylised cars.
9. **Framing:** low angle from the sidewalk looking up past LEAD's shoulder to the billboard (both faces again).
10. **Movement:** fast pull-back from billboard pixels and drop down 8 m to sidewalk (1.2 s), then slow arc right.
11. **Focus:** billboard → LEAD's selfie.
12. **Retention:** scale reveal (VI-005), joy.
13. **Transition:** whip-pan right (0.3 s, clear ≥0.3 m) to an arcade window.
14. **SFX:** street ambience bed; phone shutter f 920; footsteps of passers-by f 850, 880; whoosh on drop f 830 and on whip f 955.
15. **Required:** LEAD, 3 passers-by, street set, billboard.
16. **Animation:** phone in a full fist, arm extended, screen faces him (we see the back). Fist pump: closed fist, clean fingers.
17. **Continuity:** lanyard on chest.

### Shot 5 · 16.0–20.5 s (f 961–1230) · BILLBOARDS, GAMES, ASSISTANTS
1. 5 · 2. 16.0–20.5 s · 3. "His face was on billboards, video games, even virtual assistants."
4. **Primary:** a rhythmic tracking slide along the street: "billboards" = a bus-stop poster of him (second ad); "video games" = through an arcade window a game cabinet shows a heroic muscled game version of his face swinging a sword (fictional game "IRON VALE"); "virtual assistants" = in a café, a small hologram head of him floats above a fictional smart speaker on the counter, telling a customer the weather (animated mouth). Real LEAD walks along beside the camera, pointing at each, grinning.
5. **Expressions:** delight growing to awe; at the hologram he leans in and waves; the hologram waves back.
6. **Secondary:** the doubles grow more "alive" each time (poster → game → speaking hologram): escalation of the double.
7. **Background:** arcade kid player (Adam Shah scale-appropriate teen recolour, or adult) mashing buttons; café customer listens to the hologram.
8. **Environment:** window reflections, arcade lights, café steam, pastry case.
9. **Framing:** side-tracking at waist height 3/4 front of LEAD (he walks toward camera-left), each ad entering frame-right. Not a profile.
10. **Movement:** continuous truck left at walking pace with 3 beat-synced mini push-ins (one per noun).
11. **Focus:** each ad lights up with a rim glow (VI-101) exactly on its noun (16.3, 17.6, 19.0 s).
12. **Retention:** rule of three + escalating double.
13. **Transition:** the hologram head turns from the customer and looks straight at LEAD, unsmiling (eerie beat); camera follows LEAD as he backs out onto the street.
14. **SFX:** slipper footsteps f 975, 1000, 1025...; game sword swing from cabinet f 1060; arcade button taps f 1070; hologram chime/voice blip from speaker f 1140; café cup set down f 1170; door chime of café door as he exits (visible door) f 1215.
15. **Required:** LEAD, player, customer; bus stop, arcade window + cabinet, café counter, speaker, hologram head.
16. **Animation:** walking = mocap with foot locking (CMU walk), arm swing; wave hand with clean fingers.
17. **Continuity:** same street as Shot 4, lighting matched.

### Shot 6 · 20.5–25.0 s (f 1231–1500) · RECOGNISED
1. 6 · 2. 20.5–25.0 s · 3. "Then strangers started recognizing him from places he'd never been."
4. **Primary:** on the sidewalk, a woman (Mia Chen recolour) stops, stares, backs away clutching her bag; an old man (Harold Pickett) points and pulls out a phone to film him; a man crosses the street to avoid him. LEAD smiles at them at first, then the smile fades.
5. **Expressions:** passers-by: suspicion, fear (eye-wide, mouth tight). LEAD: smile → confusion (brow knit, head tilt) → unease, glancing around.
6. **Secondary:** across the street, the window of an electronics store glows with his face in a news frame (sets up Shot 7).
7. **Background:** the reactions ARE the beat; delayed and varied (VI-022).
8. **Environment:** pigeons-free; trees, traffic light changing, shop signage.
9. **Framing:** wide from above-behind the passers-by (over their shoulders, LEAD isolated in centre), then descend to his MCU.
10. **Movement:** slow circular dolly 120° around LEAD, closing in (claustrophobia).
11. **Focus:** each stranger's reaction → LEAD's fading smile.
12. **Retention:** mood flip; mystery of why.
13. **Transition:** LEAD turns toward the store window; camera cranes over him and pushes into the TV wall.
14. **SFX:** heels stop f 1260; bag cloth grab f 1290; phone pulled out f 1330; footsteps of crossing man f 1380, 1400; traffic-light click (visible) f 1440; whoosh on crane f 1485.
15. **Required:** LEAD, 3 strangers, electronics storefront.
16. **Animation:** bag clutched in a full fist to the chest (no arm crossing: one arm only). Phone held up, screen toward LEAD.
17. **Continuity:** same street block, the electronics store was visible in the bg of Shot 4–5.

### Shot 7 · 25.0–29.1 s (f 1501–1746) · ROBBERY, RALLY, MURDER SCENE
1. 7 · 2. 25.0–29.1 s · 3. "A bank robbery. A political rally. A murder scene."
4. **Primary:** inside the TV wall the camera flies through three screens in sequence, each a 3D vignette with his double:
   - 25.0–26.3 "bank robbery": CCTV-style (bright) — the double in a hoodie, face clearly his, walks out of "CITY BANK" carrying a duffel bag, alarm light strobing. On-screen lower third "BANK ROBBERY SUSPECT".
   - 26.3–27.7 "political rally": the double at a podium, fist raised, crowd waving neutral signs "VOTE NO ON 9", confetti. Lower third "RALLY SPEAKER".
   - 27.7–29.1 "murder scene": a bright daytime street with police tape, evidence markers, a covered shape far away (no body detail, no blood) — a police sketch board with HIS face photo and "WANTED · MURDER SUSPECT". The camera pulls back out of this screen to the real LEAD's horrified face reflected in the store glass.
5. **Expressions:** double: blank cold neutral (no smile) in all three. LEAD (reflection at end): jaw drop, hands to cheeks (hands on face = clean palm contact, ray-tested).
6. **Secondary:** the double's cold expression thread.
7. **Background:** rally crowd at human scale (6–10 extras, instanced); police officers stand near tape.
8. **Environment:** each vignette is its own bright mini set on aqua backdrop sky.
9. **Framing:** each screen frontal-centred then penetrated; final shot is through the glass at LEAD 3/4 front.
10. **Movement:** fast push-through chain (one screen per 1.35 s), whoosh each time; ends on a pull back out.
11. **Focus:** the double's face in each; lower third text (legible, white on dark-teal bar, kept above the caption band).
12. **Retention:** three-step escalation, rapid novelty (VI-004).
13. **Transition:** pull back reveals LEAD's reflection; he spins and runs off camera-left; camera whips with him and becomes the ECHOSELF office corridor (match move along a glass wall).
14. **SFX:** bank door slam f 1530; duffel bag shift f 1550; alarm buzzer from visible bank alarm light f 1515–1575; rally crowd cheer f 1600; confetti puff f 1620; police tape flutter f 1690; screen pass whooshes f 1580, 1662; glass gasp NOT used.
15. **Required:** double (lead rig, hoodie overlay mesh for robbery), crowd extras, officers, tape, markers, CITY BANK façade, podium.
16. **Animation:** double carries the duffel by its handle, full fist; podium fist raised (clean fist). Hands to cheeks for LEAD: palms flat, no fingers into face.
17. **Continuity:** these are footage, so "real" LEAD stays in mustard tee; the hoodie belongs to the double only.

### Shot 8 · 29.1–33.6 s (f 1747–2016) · STORMS IN
1. 8 · 2. 29.1–33.6 s · 3. "So he stormed into the company and demanded they stop."
4. **Primary:** LEAD bursts through ECHOSELF's glass doors, marches through the open-plan office past desks (every monitor shows his face in edits), slams both palms flat on REP's desk on "stop".
5. **Expressions:** furious: brows down hard, teeth showing, nostrils flared; REP: unbothered small smile, leans back.
6. **Secondary:** monitors reinforcing "they're using him".
7. **Background:** workers look up from desks one by one (delayed), one removes headset.
8. **Environment:** desks, plants, monitors, water cooler bubbling, glass meeting rooms, aqua sky.
9. **Framing:** leading follow from in front (camera backing up), LEAD walking toward lens, low angle; ends on a high angle over REP's shoulder (new angle) as palms hit.
10. **Movement:** backward dolly at walking pace, then a quick boom up and over REP on the slam.
11. **Focus:** his angry face → palms on desk.
12. **Retention:** energy spike, impact.
13. **Transition:** on the slam, REP calmly taps the desk; a holographic contract rises from the desk surface between them; camera rises with it.
14. **SFX:** glass door bang f 1760; brisk slipper slaps f 1790, 1815, 1840, 1865, 1890, 1915; office chair creak f 1900; palms slam on desk f 1990; desk items rattle (visible) f 1995.
15. **Required:** LEAD, REP, 4 workers; office set, desk, glass doors.
16. **Animation:** stormy walk = CMU brisk walk, foot locked; palm slam: palms flat on desk top, fingers spread, contact at desk height, no penetration.
17. **Continuity:** lanyard swinging with momentum.

### Shot 9 · 33.6–36.5 s (f 2017–2190) · THE CONTRACT
1. 9 · 2. 33.6–36.5 s · 3. "They just showed him the contract."
4. **Primary:** the contract hologram (a floating teal-white document with his signature glowing at the bottom) rises to eye level between them and slowly rotates to face LEAD; REP clicks his pen (callback) and gestures to it with an open palm.
5. **Expressions:** REP: calm, eyebrows raised, "see?" tilt. LEAD: anger freezes into confusion, eyes darting down the lines.
6. **Secondary:** the covered-word line is on screen; the word still blurred.
7. **Background:** a worker behind the glass watches.
8. **Environment:** hologram scan-lines and floating particles.
9. **Framing:** MCU of LEAD seen THROUGH the translucent contract (text mirrored, front for camera later).
10. **Movement:** slow orbit 120° around the hologram to end behind LEAD's shoulder reading it (now readable).
11. **Focus:** his eyes through text → the signature → the line.
12. **Retention:** reveal pending.
13. **Transition:** push into the line of fine print.
14. **SFX:** hologram rise shimmer from the visible projector f 2020; pen click f 2080; cloth of REP's gesture f 2100; whoosh on push f 2180.
15. **Required:** LEAD, REP, contract hologram.
16. **Animation:** REP's open-palm gesture, fingers together, never touching the hologram plane.
17. **Continuity:** same desk as Shot 8.

### Shot 10 · 36.5–40.6 s (f 2191–2436) · IMAGE → IDENTITY
1. 10 · 2. 36.5–40.6 s · 3. "He didn't license his image. He licensed his identity."
4. **Primary:** big macro of the line "I LICENSE MY IMAGE" (the word IMAGE legible) — on "didn't" a red strike-through crosses IMAGE; on "identity" the letters shuffle and reform into **IDENTITY**, glowing red. The lens pulls back just enough to see LEAD's face behind the text.
5. **Expressions:** LEAD: slow-motion realisation, mouth opening, eyes wide; a tiny head shake "no".
6. **Secondary:** the word REP's thumb covered in Shot 3 = paid off (thread b).
7. **Background:** defocused REP smiling.
8. **Environment:** hologram particle swirl.
9. **Framing:** extreme close-up text, text above caption band (y < 0.70 H).
10. **Movement:** micro push in on "image", rack focus from text to face on "identity".
11. **Focus:** the word swap.
12. **Retention:** the twist word made literal (VI-102).
13. **Transition:** "IDENTITY" flares bright white, the office dissolves into the aqua "nowhere" backdrop around LEAD (lights cross-fade, environment pulled back; no cut).
14. **SFX:** hologram letter-flip ticks (visible letters) f 2340–2370; shimmer flare f 2420.
15. **Required:** contract hologram, LEAD, REP.
16. **Animation:** letter-shuffle via text object keyframes; LEAD's realisation 0.6 s ease.
17. **Continuity:** contract stays in frame through the dissolve.

### Shot 11 · 40.6–45.9 s (f 2437–2754) · EVERYTHING THEY OWN
1. 11 · 2. 40.6–45.9 s · 3. "Legally, they now owned his face, voice, name, fingerprints and digital history."
4. **Primary:** LEAD alone on the aqua nowhere backdrop (radial #B8D8E0 → #2CD3D9). On each word a glowing holographic copy peels off him and flies into the contract's barcode, which stamps "PROPERTY OF ECHOSELF":
   - "face" (41.6 s): a translucent face mesh lifts off his face like a mask;
   - "voice" (42.4): a waveform pulls out of his open mouth;
   - "name" (43.1): the name on his lanyard card dissolves into floating letters;
   - "fingerprints" (43.9): he raises his right hand, palm to camera, a fingerprint whorl glows and peels off the fingertip;
   - "digital history" (44.8): a cloud of his photos, messages, IDs spirals out of his phone in his pocket.
5. **Expressions:** LEAD grabs at each as it leaves (missing), growing panic, eyes chasing.
6. **Secondary:** the hologram copies assemble into a full-body hologram of the double behind the contract (it's "theirs").
7. **Background:** none; clean backdrop for clarity.
8. **Environment:** floating particles, backdrop glow.
9. **Framing:** full-body front 3/4 at chest height; contract hovering top-right; the double forming top-left.
10. **Movement:** slow 180° orbit around him (varied angle, never profile at a beat).
11. **Focus:** each peeling item lit with rim glow on its word.
12. **Retention:** five fast visual beats in 5 s; the double assembling.
13. **Transition:** the completed double hologram turns and walks off; the backdrop fills back in as the ECHOSELF lobby, LEAD standing in it; guards walking up.
14. **SFX:** five distinct hologram peel swishes on each word f 2497, 2545, 2587, 2635, 2689; card letters crackle f 2590; barcode stamp f 2720.
15. **Required:** LEAD, double hologram, contract, backdrop.
16. **Animation:** hand raised palm-to-camera, fingers separated, per-bone posed (fingerprint macro needs a clean hand; check 1080×1920 crop). Grab-misses: hand closes in empty air just behind the item, never through own body.
17. **Continuity:** after this the lanyard card shows a blank name field.

### Shot 12 · 45.9–48.0 s (f 2755–2880) · SECURITY SCAN
1. 12 · 2. 45.9–48.0 s · 3. "Then security scanned him."
4. **Primary:** two guards walk up from the turnstiles; one lifts a handheld scanner, its fan of blue light sweeps LEAD head to toe; the arch beside him lights up and he's ushered into it with a hand gesture (no grab).
5. **Expressions:** guards: blank professional; LEAD: protest, palms up "wait".
6. **Secondary:** the LED wall above now shows the double's face (the same one from Shot 1).
7. **Background:** receptionist on phone, workers slowing down to watch.
8. **Environment:** lobby (same as Shot 1, from the reverse side).
9. **Framing:** low angle from beside the scanner hand (hand fills frame-left), LEAD centred.
10. **Movement:** follow the scan beam down, then rise up.
11. **Focus:** beam → his face.
12. **Retention:** the callback ring of light (capture rig → scanner).
13. **Transition:** the beam result jumps to the arch panel; camera pushes onto it.
14. **SFX:** guard footsteps f 2765, 2790, 2815; scanner beep f 2830; arch power-up hum f 2860.
15. **Required:** LEAD, 2 guards, handheld scanner, arch, lobby.
16. **Animation:** scanner held in a full fist with the thumb on a button.
17. **Continuity:** guards' caps parented to head bones.

### Shot 13 · 48.0–49.7 s (f 2881–2982) · COUNTERFEIT IDENTITY DETECTED
1. 13 · 2. 48.0–49.7 s · 3. "Counterfeit identity detected."
4. **Primary:** the arch panel (and then the whole LED wall) flashes red: "**COUNTERFEIT IDENTITY DETECTED**" (Montserrat ExtraBold uppercase UI text, white on red, legible, 3 lines, kept above y = 0.70 H). His lanyard card flips red too, reading "VOID".
5. **Expressions:** LEAD flinch, eyes wide, mouth open.
6. **Secondary:** the double on the wall stays smiling under the red alert.
7. **Background:** guards step closer.
8. **Environment:** red strobes in the arch only (key light stays bright; style check must still pass).
9. **Framing:** wide on the panel with LEAD's head small beneath (shows scale).
10. **Movement:** quick snap zoom in 0.25 s, then drift.
11. **Focus:** the text.
12. **Retention:** THE money frame; legible text matching the VO.
13. **Transition:** LEAD steps out and runs to reception's wall of terminals; camera swings with him.
14. **SFX:** error alarm buzz from the visible panel f 2885, 2920; card flip tick f 2930.
15. **Required:** UI text; panel; card.
16. **Animation:** UI flash 3 pulses.
17. **Continuity:** the panel matches Shot 1 frame 1 (it showed "COUNTERFEIT" then).

### Shot 14 · 49.7–53.4 s (f 2983–3204) · PROVE I'M THE ORIGINAL
1. 14 · 2. 49.7–53.4 s · 3. "He tried to prove he was the original."
4. **Primary:** LEAD presses his thumb on a reception fingerprint pad → "MATCH: ECHOSELF ASSET #0001"; he holds his old printed headshot up beside his face to the guard (old photo = proof) — the guard compares it to the LED wall, where the double matches perfectly; LEAD points at himself then at the wall.
5. **Expressions:** desperate, pleading, forced smile at the guard; guard shakes head.
6. **Secondary:** the headshot is the same REJECTED headshot from Shot 2 (callback).
7. **Background:** receptionist hides behind monitor.
8. **Environment:** reception desk, terminals, DA KRAS FILMS logo plaque on the desk front (in-world brand, VI-109).
9. **Framing:** over-the-guard's-shoulder MCU then macro of the thumb on the pad.
10. **Movement:** handheld-feel drift, quick push to thumb.
11. **Focus:** thumb → screen text → photo vs wall.
12. **Retention:** hope against it.
13. **Transition:** pad result spreads into a grid of screens on the wall behind reception; camera pulls back to reveal them.
14. **SFX:** thumb press tap f 3010; pad error beep f 3030; paper photo rustle f 3090; guard head-shake cloth f 3130.
15. **Required:** LEAD, guard, receptionist, pad, headshot photo.
16. **Animation:** thumb pad: thumb pad flat on glass, other fingers curled. Photo: two-finger edge grip, photo face to camera.
17. **Continuity:** headshot = Shot 2 texture.

### Shot 15 · 53.4–60.5 s (f 3205–3630) · THE DATABASE + LOOP
1. 15 · 2. 53.4–60.5 s · 3. "But every government database said the original belongs to the company." (+2.2 s tail)
4. **Primary:** a wall of 40 terminals labelled with generic agencies ("PASSPORT", "DRIVER LICENCE", "TAX", "VOTER ROLL", "MEDICAL", "POLICE") each shows his record; one by one in a cascade they flip from his photo to "ORIGINAL: PROPERTY OF ECHOSELF" with the double's portrait. The camera pulls back across the lobby to the arch — landing on frame 1's composition: LEAD in the arch, guard's hand on shoulder, the wall double smiling above, now wearing HIS lanyard. Logo plaque "DA KRAS FILMS" on the reception desk readable 58.3–60.5 s.
5. **Expressions:** LEAD slack-faced despair → the frame-1 panic pose (matching).
6. **Secondary:** the double wears the lanyard: the identity swap completed.
7. **Background:** guards lead him to the arch (walking beside, one hand on shoulder).
8. **Environment:** cascade of screen flips, lobby life.
9. **Framing:** wide on the screen wall → pull back high over reception → land on the frame-1 low 3/4 front framing.
10. **Movement:** a continuous 5 s pull-back with a boom down; exact match of frame-1 camera transform at f 3630.
11. **Focus:** the cascade → him → the double.
12. **Retention:** biggest visual + seamless loop (VI-113).
13. **Transition:** loop to frame 1.
14. **SFX:** cascade of screen flip ticks (12 audible, not 40) f 3215–3430; guard footsteps f 3440, 3470; shoulder pat f 3520; arch hum f 3560.
15. **Required:** screen wall, LEAD, guards, LED wall double with lanyard.
16. **Animation:** camera f 3630 = camera f 1 (copy keys). Pose of LEAD at f 3630 = f 1.
17. **Continuity:** credit line 50.5–55.5 s (end−10 to end−5), small, under captions.

---

## Phase E: audit

### Pass 1
| Test | Result | Reason |
|---|---|---|
| MUTE | PASS | Two faces, crimes, word swap, peel-off and red text all read without sound. |
| CLARITY | FAIL | Shot 7 lower thirds sat at y 0.78 H, colliding with the caption band; Shot 11 had 5 items in 4.3 s with the double forming at the same time — too much. |
| PREDICTABILITY | PASS | Twist word and the peel-off are unexpected; screens-as-portals vary. |
| CONTINUITY | FAIL | Lanyard card: Shot 13 showed his name though Shot 11 removed it. Shot 1 originally showed no lanyard on the wall double, but Shot 15 adds one: contradicts the loop. |
| PERFORMANCE | PASS | Every beat has a named expression; bystanders delayed and varied. |
| PAYOFF | PASS | Covered word, lanyard, capture ring, headshot all paid off. |
| REWATCH | PASS | (1) REP's narrowed eyes at the signing; (2) the hologram head turning unsmiling in Shot 5; (3) the IDENTITY word under REP's thumb; (4) the wall double already wears a lanyard in frame 1. |
| PRODUCTION | FAIL | Shot 1 originally had guards gripping both arms (contact fault risk); Shot 7 had 3 full vignette sets + crowd. Render budget risk. |
| ORIGINALITY | PASS | Original premise staging; no copied reference shots. |
| Gates | FAIL | Murder scene first draft showed a chalk outline: too grim. |

### Fixes
- Shot 7 lower thirds moved to y 0.62 H on the TV frames; caption band clear.
- Shot 11: double forms only AFTER the 5 items (44.9–45.9 s); items get a 0.15 s rim glow each.
- Lanyard: Shot 13 card shows blank name + "VOID". Frame 1's wall double now wears the lanyard too (rewatch detail #4), so loop matches.
- Shot 1/15: arm grips replaced by one open palm on the shoulder, camera on that side.
- Shot 7: vignettes are cards-on-backdrop mini sets (≤8 props each), crowd = 8 instanced extras, max 90 s/frame target; fallback: flat animated screen footage rendered as an image sequence on the TV planes.
- Murder scene: tape, evidence markers, WANTED board only. No outline, no body, no blood.

### Pass 2
| Test | Result |
|---|---|
| MUTE | PASS |
| CLARITY | PASS (subject in centre third; all UI above 0.70 H) |
| PREDICTABILITY | PASS |
| CONTINUITY | PASS |
| PERFORMANCE | PASS |
| PAYOFF | PASS |
| REWATCH | PASS (4 details) |
| PRODUCTION | PASS with flagged risks below |
| ORIGINALITY | PASS |
| Fault gates | PASS: hands planned, frame 1 bright, logo 2.2 s, SFX visible-source only, no gore, no side gags, no real brands/politicians |

---

## Production notes for the build session
- **Characters (no Tripo):** LEAD = `main_rigged_v1.blend` (branch `claude/cast-v2-rigs`). REP = salesperson rig. Guards/passers-by/workers = cast rigs recoloured. Double = LEAD rig duplicate (billboard/hologram materials; hoodie overlay mesh from Sketchfab CC0 for Shot 7 or recolour tee to grey "hoodie" look with a hood prop).
- **Props/sets (free):** office/lobby furniture: Poly Haven (chairs, plants, potted ficus, desk lamp) + Quaternius "Ultimate Office" pack (CC0); street: Quaternius city/street props (CC0), Kenney City Kit (CC0); arcade cabinet & smart speaker: Sketchfab CC0/CC-BY search ("arcade cabinet", "smart speaker"), branding removed; security arch: Sketchfab "metal detector" CC-BY or procedural (two boxes + emissive rings); capture rig: procedural ring of 12 Poly Haven camera/light models; holograms/UI: procedural emissive text + Montserrat ExtraBold. Record every creator + licence in `CREDITS.md`.
- **Mocap:** CMU walks (normal, brisk/angry), backing-away (Shot 6), idle breathing; all with foot locking.
- **Captions:** Montserrat ExtraBold, lowercase, 2–4 words, one line, top at H×0.765, white with thin dark stroke + soft shadow. Example chunks: "this man just" / "got arrested" / "for being himself".
- **Backdrop:** aqua #2CD3D9 edges, #B8D8E0 radial glow behind subject, no clouds, in every window and in Shot 11.
- **Style gate:** teal environments, warm subject (mustard tee), saturated; `style_check.py` PASS required.
- **Risky shots + fallbacks:**
  1. Shot 11 fingerprint macro (hand close-up). Fallback: thumb-only macro with fingers curled out of frame.
  2. Shot 7 render load. Fallback: pre-render vignettes to texture sequences on TV planes.
  3. Shot 1/15 loop match: copy camera + LEAD pose keys literally.
  4. Shot 3 card hand-over contact: hand-keyed per bone; check 1080×1920 crop.
  5. Legible UI text: test-render Shot 13 at full res; letter height ≥ 60 px.
- **Mandatory checks before preview:** hand-vs-body per frame (0 hits), camera-in-mesh ray test, one instance per story object, no static >0.25 s, style_check PASS, full moving preview watched start to finish.
