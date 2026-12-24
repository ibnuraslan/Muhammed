# WTF-009 "Tiny Robots That Swim Through Blood to Attack Clots": FAST production plan (v201)

Folder `blender/WTF-009_v201`, branch `claude/wtf-009-v201`. VO `blender/director/vo/WTF-009_VO.mp3` = 31.56 s.
Film length is **33.5 s** (VO plus a 2.0 s moving end card) = 2010 frames at 60 fps, 1080×1920, one continuous camera.

**Timing note:** no word-timestamp file existed when this was written. At 2.7 w/s the script's 94 words would run about 36 s, but the
real VO is 31.56 s, so all times below are **estimates scaled to the real VO length** (0.2 s lead-in, 0.35 s per sentence break,
about 0.32 s per word). Snap every beat to the real words with `pipeline/transcribe.py` before blocking. The action lands 6–12 frames before its word.

## Research (Phase A, short)
- ETH Zurich study (preprint, late 2026). Each robot is about 8 µm long (about the width of a red blood cell) and **rice-grain shaped**:
  a sugar-based polymer carrying iron-oxide nanoparticles. External rotating magnets make the robots **tumble/roll along the vessel wall**.
  That stirs the stagnant blood near the clot and pushes the clot-dissolving drug toward it. Lab tests in silicone vessel models with
  pig-blood clots. Pig experiments are early, there are no human trials yet, and the paper is not peer reviewed.
  Sources: [Singularity Hub, Nov 16 2026](https://singularityhub.com/2026/11/16/tiny-magnetic-robots-help-dissolve-blood-clots-six-times-faster-than-with-drugs-alone/),
  [Live Science](https://www.livescience.com/health/heart-circulation/tiny-robots-can-tumble-through-blood-vessels-to-help-dissolve-blood-clots-early-test-shows).
- **Fact flag:** Singularity Hub says "six times faster", which matches the script, but Live Science says "about 10 times". Follow the client's script (6×) and put no other number on screen.
- Accuracy rules for the visuals: the robots are smooth rice-shaped capsules, not spheres and not sci-fi bugs. They move by **end-over-end tumbling along the wall**,
  never by swimming with propellers. The magnet sits **outside** the body. The comparison set is a **lab model** (clear silicone tubes), not a patient.

## Concept (Phase B → chosen)
Three approaches, scored on hook, clarity, cost and MAIN share (out of 20):
(1) everything inside the artery: 13, because MAIN is missing and the film is monotonous.
(2) lab-only, with monitors showing the artery: 11, because it is flat and screen-in-screen.
(3) **lab ⇄ artery via a forearm cutaway iris, then a whip to a lab bench comparison: 18. CHOSEN.**
MAIN is a doctor-scientist (white lab-coat overlay garment over his usual outfit, plus a clip-on badge) and he **leads**: he presents the robots, starts the
magnet and reads the 6× result. SECOND is the patient, lying on a treatment couch under a blanket, arms resting on top, with a clean IV line in the forearm. He has no lines and only small breathing and eye movement.
**MAIN screen share ≈ 15.5 s / 33.5 s ≈ 46%** (0–6.3, 15.7–19.5 and 26.0–31.4 s). He is never off screen for more than 9.4 s.

## Sets (3, lean)
1. **LAB-CLINIC** (one room, which is also the bench area): teal-cyan walls and cabinets, warm wood bench, white couch with mustard blanket (SECOND),
   IV pump on a pole, a **magnifier lens on an articulated stand** with a glowing vial of robots behind it, a **magnet ring on a motorised rolling arm**
   (a torus with cyan emissive field-coil stripes), and two clear silicone **tube models** on the bench with a **timer/6× display** above them. There is a window with flat aqua sky and no clouds.
   At least 25 props (racks, beakers, tablet, plants, cables), all Poly Haven or procedural.
2. **ARTERY INTERIOR** (used twice, at stylised scale): coral-pink wall tube with soft sheen and fine wall grooves. Cyan back-glow fog cards set the cool
   environment. There are **biconcave red blood cells** instanced on flow curves (about 40 in frame, smooth paths, no jitter). The **clot** is a cherry-red mound wrapped in
   pale fibrin strands (clean and stylised, no gore). **Medicine** is an amber emissive ribbon or wisp, not loose particles. There are **5 robots**: teal-chrome rice capsules with a cyan
   emissive band. The **rotating field cue** is 3 translucent cyan torus rings around the artery axis that rotate in sync with the tumble. The artery is reached only through the
   **cutaway iris** (VI-EAR-01): a clean circular skin-layer cutaway opens on the patient's forearm and the camera passes through the opening, never through a mesh.
3. **END CARD**: the LAB magnifier and vial composition, matching frame 1 for the loop, with the DA KRAS FILMS logo and credits text (the only credits in the film).

## Beat table (estimated times; snap to the real words)
| # | Time (s) | VO words | Set | Camera move (new framing ~every 1 s) | Action | SFX (visible source, frame-synced) |
|---|---|---|---|---|---|---|
| 1 | 0.0–2.0 | "Scientists have developed" | LAB | **Frame 1:** fast arc-in, close on MAIN's face behind the big magnifier lens (eye enlarged), then tilt to the vial | MAIN leans in mid-motion, brows up, grinning. The vial's robots tumble and glow cyan behind the lens. Window aqua sky behind. | cloth rustle on lean; soft glass ting as the lens stand settles |
| 2 | 2.0–3.4 | "tiny robots the size of red blood cells" | LAB (lens inset) | push into the lens; 15° roll-settle | Inside the lens, one robot floats beside one red blood cell at the same size. Outline highlight on the robot on "robots" and on the cell on "red blood cells" (VI-131, 12 f in/out). | lens-focus click; soft hum from the robot's glow |
| 3 | 3.4–6.3 | "that could be injected into your bloodstream." | LAB | pull out, then crane down following the clear IV line from the pump to SECOND's forearm; swing round to the arm side | MAIN taps the IV pump's big button (point pose, fingertip on the button, camera on the hand side). Glowing robots flow down the clear line into the forearm. SECOND glances at the line and breathes. | pump button click; pump motor whirr; soft fluid trickle in the line |
| 4 | 6.3–8.3 | "When a blood clot blocks an artery," | LAB → ARTERY | push to the forearm; the **cutaway iris** opens; fly through into the artery; arc to reveal the clot ahead | Robots are not seen yet. The red cells drift and pile up against the **clot**, which gets its outline on "clot". | soft iris "shff" whoosh on the push; low wet thrum of flow |
| 5 | 8.3–12.4 | "even the medicine designed to dissolve it can struggle to reach the blockage," | ARTERY | slow lateral track along the stalled column (angle beats at ~9.3, 10.4, 11.4) | The amber **medicine** ribbon (outlined on "medicine") pushes forward, stalls short of the clot and curls back. The red cells sit almost still with a slow bob. | faint fizz from the medicine wisp; muffled stall "thup" when it halts |
| 6 | 12.4–15.6 | "because the blood carrying it has stopped flowing." | ARTERY | short pull-back with a 20° tilt to show the gap between the medicine and the clot; a dotted **gap line** appears (VI-134) | The cells slow to a near-stop (drift ≥ 0.5 px/f, never frozen). The gap marker pulses. | soft decelerating flow whoosh to near-silence (still under the VO) |
| 7 | 15.6–19.5 | "So using magnets outside your body, doctors could make" | ARTERY → LAB | reverse fly-out through the iris to the forearm; arc up to MAIN at the console | MAIN slaps the large console button (open palm, flat hand). The **magnet ring** swings on its rolling arm over the forearm. Its cyan coil stripes light up and **rotate**, and the magnet gets its outline on "magnets". MAIN's eyes follow the ring and he nods. | big button thunk; servo whirr of the arm; magnetic hum rising as the coils rotate |
| 8 | 19.5–22.0 | "these microscopic robots repeatedly flip along the walls of your arteries," | LAB → ARTERY | push back through the iris; low wall-hugging dolly beside the robots | **5 robots tumble end-over-end** in a row along the lower wall. The 3 cyan field rings rotate around the artery in sync (cue: the field rotates, the robots follow). Outline on the robots on "robots". | a soft "tk" per flip contact (spaced, low); field hum continues |
| 9 | 22.0–25.9 | "pushing the surrounding blood and carrying the medicine toward the blockage." | ARTERY | rise and follow the swirl; push down the artery to the clot face (angle beats at ~23, 24, 25) | The tumbling stirs a visible vortex: the red cells swirl forward. The amber ribbon streams with the robots up to the clot face, where its edge starts to soften and dissolve. | swirl whoosh; gentle fizz as the medicine meets the clot |
| 10 | 25.9–28.9 | "In laboratory experiments, these tiny robots helped dissolve blood clots" | ARTERY → LAB | **whip** forward along the flow (motion streak, never blank) and land on a close-up of the bench tubes, then pull back to reveal MAIN behind them | Two clear tube models with clots, labelled by icon (left: medicine drop; right: medicine drop + robot). The right clot shrinks fast, the left one slowly. MAIN leans on the bench edge, hands flat (hold_flat_object), eyes darting between the tubes. | whip whoosh; glass tube clink as the camera lands; soft timer ticks from the display |
| 11 | 28.9–30.6 | "six times faster" | LAB | punch-in on the display, then tilt down to MAIN | The display counter rolls 1×→**6×** with a lime glow fill (VI-131) as the right clot vanishes. MAIN's caricature peak: jaw drop, then grin (VI-138), and he points at the right tube (point preset). | counter tick-rolls (6 ticks); a bright display chime when 6× lands (the display is visible) |
| 12 | 30.6–31.4 | "than the medication alone." | LAB | rack focus and pan to the left tube | The left clot is still mostly there, with the slow medicine-only wisp. MAIN raises a brow at it. | soft glass tap as MAIN taps the bench |
| 13 | 31.4–33.5 | (no VO) | END CARD | continuous arc and push back to the magnifier and vial (frame-1 composition) | The logo DA KRAS FILMS slides in, readable for ≥1.5 s, with the credits below. The robots keep tumbling in the vial (no static end). The frame matches frame 1 so the film **loops**. | logo whoosh (logo plate moves on screen); vial hum |

Captions sit mid-lower. All key action (robots, clot, display, MAIN's face) is in the upper 60% of the frame.

## Production notes (lean build, ~3.5 h on 4 CPU cores)
- **Hand contacts: 3, all low-risk.** Fingertip on the IV-pump button (#3), flat palm on the console button (#7) and flat hands on the bench (#10–12), plus one point gesture.
  There are **no grips**: the syringe is replaced by the IV pump and line, and the magnet is motorised on its arm. Run body_prop_cross on the pump, console and bench.
- **SECOND lying:** pelvis on the couch surface, blanket overlay to mid-chest, forearm resting on the arm board. Check front, side and 3/4 at full resolution (SEATING RULE applies to lying).
- **Cutaway iris:** an animated alpha/boolean disc on a skin cap over the forearm, so the camera passes through the open hole. The artery set is a separate collection placed
  behind the cap (a scale cheat). The fly-in and the fly-out reuse the same camera path, reversed, which builds once and is used twice.
- **No volumetrics** (fog cards only) and no simulations. Robots, cells and medicine all run on keyed curves and drivers. The tumble angle is driven from the field-ring rotation, so they stay in sync.
- **Render:** Cycles, 4 samples + OIDN for the preview. Glass tubes and lens use thin transmission with ≤8 bounces. The target is ≤60 s/frame at preview and ≤120 s at full resolution. Use SPLIT RENDERING (4 ranges of 502–503 frames).
- **Assets:** MAIN rig (cast_nl) + lab-coat overlay garment; SECOND rig (cast_nl); Poly Haven lab and household props; everything else procedural (magnet ring, arm, pump,
  lens stand, tubes, display, artery, cells, robots, clot). **Tripo: none.**
- **Grade:** VI-128 mid-key with real blacks, teal-cyan room and artery fog against warm subjects (MAIN, coral wall, amber medicine, red cells). `style_check.py` must PASS. Audio peak ≤ −6 dB.

## Phase E audit
**Pass 1:**
- Hook PASS: MAIN's face is mid-motion on frame 1 and the camera arcs.
- CLARITY PASS.
- MUTE: FAIL on #5–6. A mute viewer cannot tell that the medicine is blocked by stopped flow.
- NEG: FAIL on #6. The cells' near-stop risks reading as a static hold of about 3 s.
- PRODUCTION: FAIL on #3. The original syringe-in-hand injection needed a grip close to the patient's arm.
- PREDICTABILITY: FAIL on #8–9. A 6 s artery stretch with the same dolly risks getting dull.
- Everything else passed.

**Fixes:**
- #5–6: added the medicine stall-and-curl-back and a pulsing gap marker.
- #6: kept the cells drifting at ≥0.5 px/f and added a pull-back with a tilt, so the camera keeps moving.
- #3: the syringe became the IV pump and line, with a fingertip on the button.
- #8–9: broke the stretch into 4 angle beats (wall dolly → rise → swirl follow → clot face), and the robots arrive through a new framing from below.

**Pass 2:**
| Test | Result |
|---|---|
| Hook ≤2 s with a moving character | PASS |
| MUTE | PASS: stalled amber wisp + gap line, then the rotating rings + tumble + swirl, then 6× |
| CLARITY | PASS |
| PREDICTABILITY | PASS: a new framing every ~1 s |
| CONTINUITY | PASS: one lab, daylight, the same props across #1/#7/#10/#13 |
| PERFORMANCE | PASS: MAIN's peaks on "robots", "magnets" and "six"; SECOND breathes and glances |
| PAYOFF | PASS: clot opened in #4 and dissolved in #9/#11; loop to frame 1 |
| REWATCH | PASS: the robot in the lens in #2 is the same model that tumbles in #8; the display icons in #10 match the vial and the medicine colour |
| PRODUCTION | PASS: 3 sets, 0 grips, no sims or volumetrics, one reversed camera path. Fallback: if the iris reads badly, use a soft push into a cyan glow on the forearm skin that resolves into the artery (no blank frames). |
| ORIGINALITY / no side gags | PASS: narrated story only, no DCU or background characters |
| Fault gates | PASS on paper: no camera in meshes, no blank frames, no hold over 2 s (or over ~1 s of framing), logo ≥1.5 s, SFX from visible sources only, no gore, outlines only on named nouns at their word (no stray outlines), credits only on the end card, aqua sky with no clouds, bright frame 1 |
| Accuracy | PASS: rice-shaped robots that tumble along the wall, with the magnet outside the body and the comparison in lab tubes. Open flag: the 6× vs 10× source split (the script's 6× is used). |

**Open risks:**
1. Beat times are estimated and must be snapped to the real word timestamps.
2. The look of the cutaway iris needs one full-resolution test still before animation.
3. Glass render time on the tubes and lens.
4. SECOND's lying pose against the couch and blanket.

## Build deviations (build session, Dec 24, under the 4 h deadline; "simplest re-stage wins")
- Beats snapped to the real VO words (`blender/WTF-009_v201/timing/WTF-009_VO.words.json`, transcript matches the script word for word).
- No SECOND/patient, IV pump or forearm cutaway iris. Lab ⇄ artery are hard cuts (as WTF-005), each shot one continuous moving camera.
  "Injected" is shown inside the artery (a needle tip enters through the wall and releases the robots); "magnets outside your body" is the
  ring magnet around the clear vessel-model tube on the bench, switched on by MAIN at a dial. Fewer bodies and hand contacts (dial pinch + flat palms only).
- Hook = MAIN mid-action at the microscope with a fast push (WTF-005 lab set and rig reused). No lab coat (cast look kept). No window/sky in this film.
- Field rings (dashed, rotating, drive the robots' end-over-end tumble), stalled amber medicine + pulsing gap dots, 6× / 1× result tags kept.
- End card: logo + CC-BY credit as a translucent overlay on the last 2 s of still-moving lab footage (no static ending).
