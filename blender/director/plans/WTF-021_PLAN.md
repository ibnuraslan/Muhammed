# WTF-021 "Levitating Objects With Sound": Final Animation Production Plan (FAST MODE)

Director: Visual Storytelling & Retention Director · Date: Dec 24 2026 · Status: **AUDIT PASSED (pass 2)** — build may start.
Format: 1080×1920, 60 fps, Cycles CPU (4 cores), ONE continuous camera, no cuts. Style: STYLE_BIBLE (cool teal lab, warm subject).
VO: `blender/director/vo/WTF-021_VO.mp3`, duration **32.52 s** (ffprobe). No `.words.json`, so word times are ESTIMATED from
measured pauses (silencedetect −35 dB) at 6.57–6.92, 16.47–17.12, 20.06–20.38 and 23.45–23.77 s, interpolated at the local pace.
**Builder: before keyframing outlines, nudge each word cue by ear (±0.3 s tolerance) in the preview.**
Film length: **34.50 s = 2070 frames** (VO 0–32.52, end card 32.6–34.5 with motion to the last frame).

## A. Research (facts the film must keep)
- Phased arrays of hundreds of small 40 kHz ultrasonic transducers (each about 1 cm across) can trap and steer small
  expanded-polystyrene beads (0.6–2 mm in Ochiai et al., 285 transducers per array). 40 kHz is above human hearing, so
  **the beam makes no audible sound**: no hum SFX. [arXiv:1312.4006, PMC4029622]
- University of Sussex: phased arrays combined with acoustic metamaterials make self-bending beams that travel around an
  obstacle and levitate an object above it. Earlier systems could not get past obstacles. [Sussex news 46415]
- Single-sided levitation 141–397 mm from one array has been reported, which backs "nearly 40 cm". [arXiv:2412.15539]
  So stage a **single upward-facing array** (no top array). Showing it is accurate and cheaper.
- Stylisation note: the ball is shown at about 1 cm so it reads on a phone (real beads are mm-scale). The "beam" is drawn as a
  stylised glow because it is invisible in reality. That is a highlight device, not a claim.
Sources: https://arxiv.org/pdf/1312.4006 · https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4029622/ ·
https://www.sussex.ac.uk/broadcast/read/46415 · https://arxiv.org/html/2412.15539v1

## B. Approaches (scored /10 for hook, clarity, feasibility)
1. **"Puppeteer without strings"**: MAIN steers the ball from a laptop as the camera orbits the beam column. Scores 8/9/9.
2. **"Inside the beam"**: the camera rides the wave rings up from the transducers to the ball. Scores 9/7/6 (risk of the camera entering meshes or glow).
3. **"Diagram lab"**: flat infographic overlays. Scores 5/9/10 (reads like a lecture and fails the 3D hook).
**Pick: 1 as the backbone, plus one controlled ride from approach 2** (macro rise up the array at 9.5–12 s, camera kept 3 cm above the board).

## C. Architecture
- **Hook (0–2 s):** frame 1 is bright. A white ball already hangs at MAIN's eye level, 10 cm from his face. MAIN leans in
  with a slow squint, the ball drifts sideways, and his eyes and head follow it as the camera arcs. Open question: "what is holding it?"
- **Primary line:** suspend, then reveal the array, the beam, steering moves, distance proof, obstacle test, then beam reformed.
- **Secondary line, background events and side gags: NONE** (client rule). Background life is purely narrative: the laptop
  screen shows the live ball position as a dot (mirrors the moves), and the array's status LEDs ripple with each command.
- **Escalation:** float, then steer, then far away (40 cm), then through an obstacle.
- **Anticipation:** at 23.5 s the acrylic block rides in on a motor rail toward the beam. Will the ball fall? It dips 1 cm, then re-locks.
- **Callback / loop:** the last frame repeats the frame-1 composition (ball at eye level in front of MAIN's face, now with the block below), so the loop is seamless.

## D. Set, cast, assets
- **Set (one, compact):** a bright acoustics lab with teal-cyan walls, white bench and soft acoustic foam panels in pale teal.
  **No windows**, so no sky is needed. Warm key light on MAIN, cool fill, rim light on the ball.
- **Array:** a 30×30 cm box with a 16×16 = **256 transducer** grid (instanced cylinders, silver rim with a black mesh cap, about 1 cm each).
  Front label: **"DA KRAS FILMS ACOUSTICS"** (second logo surface). Status LED strip on the box edge.
- **Ball:** a 1 cm white EPS sphere with slight subsurface scatter and a rim highlight. **Never touched.**
- **Laptop:** on the bench 60 cm left of the array. **DA KRAS FILMS sticker on the back of the lid** (main logo surface).
  The screen shows a minimal UI: an XYZ dot plus arrow keys glowing per command.
- **Ruler:** an upright 50 cm acrylic ruler beside the beam column with yellow tick marks and a red marker cursor at 40.
- **Obstacle:** a 12×12×4 cm clear acrylic block (slight teal tint, edge highlight) on a **motorised linear rail** with a
  visible small motor and carriage. It slides itself between the array and the ball, so **no hand contact**.
- **Cast:** MAIN only (short dark hair, thick moustache, mustard tee, off-white chinos, grey slides). **Skip the lab coat** (risk).
- **Assets:** MAIN is an existing Tripo rig (reuse it; no new Tripo). Everything else is procedural: the transducer instancing, ruler,
  acrylic, laptop (procedural or Kenney/Poly Haven), and Poly Haven bench/foam if available.
- **Beam visual (cheap, no volumetrics, no particles):** (a) emission-shader expanding concentric rings on flat planes rising
  from the grid; (b) a stack of 6–8 thin translucent cyan "node discs" along the beam axis, with the ball sitting in one node and the
  discs breathing gently; (c) a faint additive cylinder gradient (alpha ≤0.25). In the obstacle beat the rings split around
  the block edges as two curved arcs that rejoin above it (animate shape keys on the ring meshes).

## E. Beat table (VO times estimated; f = frame at 60 fps)
| # | VO (s) | Words | Camera (new angle about every 1 s) | MAIN action | Highlight device | SFX (visible source @frame) |
|---|---|---|---|---|---|---|
| 1 | 0.00–2.10 | "Scientists managed to suspend" | 0.0 CU of ball before MAIN's face, 3/4 low, slow arc R · 1.0 arc continues past his ear as the ball drifts R | Leans in, squints, eyes track the ball, small head follow | Rim light pings on the ball | soft lean cloth @f20; whoosh on arc @f60 |
| 2 | 2.10–3.60 | "a tiny ball in midair" | 2.1 pull back and tilt down: reveal empty air under the ball (no string) · 3.0 MS low angle up | Raises eyebrows, glances under the ball | **Outline on ball @"ball" (2.2 s, f132, 1 s)** | ball settle tick @f150 (very soft) |
| 3 | 3.60–5.50 | "and move it in different directions" | 3.6 MWS side view, ball travels L then forward · 4.5 orbit 30° · 5.0 push in | **Types at the laptop** (camera behind the lid, fingers hidden); head follows the ball | Laptop dot mirrors the path | key clicks @f220, f236, f290; whoosh @f270 |
| 4 | 5.50–6.92 | "without physically touching it" | 5.5 ECU on the ball with MAIN's hands visible OFF the bench (both raised, palms open, 40 cm away) · 6.2 rack focus to his face | Shows empty palms (no contact), small "look, no hands" shrug | – | cloth shrug @f345 |
| 5 | 6.92–9.50 | "They did this by combining sound waves" | 7.0 crane down past the ball toward the array · 8.0 top-down 45° · 9.0 low across the board | Leans over the array, points down (finger 25 cm away) | First rings bloom from the grid @"sound waves" (f530) | whoosh crane @f420; dial click @f480 (he turns the array's single big dial, staged from the hand side; fallback: laptop key) |
| 6 | 9.50–11.90 | "from hundreds of tiny ultrasonic speakers," | 9.5 **macro glide** 3 cm above the 256-transducer grid · 10.5 rise and tilt to reveal the full grid · 11.4 grid to label | Out of frame (seen soft, reflected in the box) | **Outline on array @"speakers" (≈11.2 s, f672)**; LED ripple across the grid | whoosh glide @f570; LED tick none (silent) |
| 7 | 11.90–13.20 | "creating an invisible beam" | 11.9 rise up the beam axis following the rings · 12.6 side view of the full column | Watches up the column, mouth slightly open | **Beam turns on** (node discs fade up @"beam" ≈12.8 s) | whoosh rise @f714 |
| 8 | 13.20–16.47 | "powerful enough to hold a small object against gravity." | 13.2 MS: ball in a node · 14.2 low angle, gravity arrow (small yellow ↓ in scene) vs ring push ↑ · 15.2 orbit 40° · 16.0 slow push | Nods slowly, taps the air (no contact) | **Outline on ball @"object" (≈14.8 s)**; ↓ arrow balanced by ↑ ring arrows @"gravity" | ball micro-bob settle @f900 |
| 9 | 16.47–19.80 | "By controlling these sound waves, they could move objects up," | 17.1 **behind-laptop shot**: lid sticker in the upper-middle frame (35–50% from top), MAIN typing beyond it · 18.2 hold-and-drift · 19.0 whip up to the ball rising | Types confidently (fingers hidden by the lid), then glances up | **LOGO on the lid readable 17.1–19.1 s (2.0 s)**; screen arrow ↑ glows | key clicks @f1030, f1060, f1100; whoosh whip @f1140 |
| 10 | 19.80–21.70 | "down, and sideways" | 20.0 ball drops 8 cm, camera tilts with it · 20.8 lateral truck as the ball slides sideways 10 cm | Head bobs down, then sweeps sideways with the ball | Motion trail ribbon (short, cyan) | key click @f1200, f1250; ball settle tick @f1300 |
| 11 | 21.70–23.45 | "from nearly 40 centimeters away" | 21.7 crane up along the ruler from array to ball · 22.6 wide-ish MS: ruler + array + ball + MAIN | Steps back one pace and gestures along the gap (open hand, no touch) | **Outline on ruler @"40 centimeters" (≈22.3 s)**; red cursor slides to 40 with a "≈40 cm" in-scene label | slide step @f1320; whoosh crane @f1305 |
| 12 | 23.77–25.40 | "They even managed to levitate objects" | 23.8 3/4 high: motor rail carriage starts · 24.7 track alongside the block | Presses a key, then folds his arms nervously | Block edge highlight | rail motor whirr @f1430–1520 (visible motor); key click @f1425 |
| 13 | 25.40–27.00 | "behind physical obstacles," | 25.4 low side view: the block slides under the ball and the beam breaks · 26.2 ball dips 1 cm (anticipation) | Leans in, worried, brows up | **Outline on block @"obstacles" (≈26.4 s)**; rings hit the block and stop | soft carriage stop thunk @f1530; ball dip no SFX |
| 14 | 27.00–29.80 | "because the sound waves could travel around the obstruction" | 27.0 X-ray-feel side profile: rings split into arcs curving around both block edges · 28.0 orbit 35° · 29.0 push up over the block | Traces the curve in the air with a finger (no touch) | Arcs bright cyan; the block's edges glow where the arcs pass | whoosh orbit @f1680 |
| 15 | 29.80–32.52 | "and reform the beam on the other side." | 29.8 arcs rejoin above the block, node discs relight, ball snaps back up · 30.8 rise to eye level · 31.6 MAIN's face behind the ball (frame-1 echo) | Relieved grin, small fist pump AWAY from the ball | Beam re-forms flash (gentle) @"reform" ≈30.0 s | ball settle tick @f1810; cloth fist pump @f1900 |
| 16 | 32.60–34.50 | (end card) | Slow continuous pull back plus a 10° arc; the ball keeps a slow 2 cm figure-8 | Watches the ball, slight sway | Credits on the end card only (lower third above the caption band), clean | soft whoosh @f1960 |

**Caption band:** mid-lower (about 58–75% from top). Keep the ball, logo, ruler cursor and block contact point above 55% or in the upper half in every beat.

## F. Production notes and risk fallbacks
- **Hand contacts, kept to 3:** laptop typing (lid occludes the fingers; camera on the lid side), a single dial turn in beat 5
  (fallback: replace it with a laptop key), and a key press in beat 12. Every other gesture is a point, trace or open palm at ≥20 cm from any prop.
- **Ball:** constrained to an Empty animated on clean curves. Node discs are parented to the same Empty's Z so the ball always sits in a node.
- **Camera:** one Bezier path plus a target Empty. Clamp min distance: ≥3 cm from the grid, never inside the glow cylinder (make it
  camera-ray invisible if needed), never inside the acrylic.
- **Render:** emission rings plus a little glass (acrylic, 8 bounces maximum) keeps it ≤120 s/frame; instanced transducers. Denoise on. No volumetrics.
- **Outlines:** only on named objects (ball, array, ruler, block), each for 0.8–1.2 s on its word, then faded. Nothing else outlined (no stray outlines).
- **Audio:** VO plus the listed SFX only. No ultrasonic hum (inaudible in reality). Master peak **≤ −6 dB**, SFX about −14 dB under the VO.

## G. Audit (Phase E)
### Pass 1
| Test | Result | Note / fix |
|---|---|---|
| Nine-layer, 1 Primary | PASS | Every VO fact has a literal visual |
| 2 Interpretation | FAIL (beat 6) | Static grid macro reads as texture. **Fix:** moving glide plus LED ripple plus rising rings |
| 3 Performance | FAIL (beat 6) | MAIN absent for 2.4 s. **Fix:** his soft reflection in the box plus return at 11.9 s |
| 4–5 Secondary/background | N/A | Skipped per client rule (narrative-only screen/LED life) |
| 6 Anticipation | PASS | "What holds it?" (0–7 s) and "will it fall?" (25–30 s) |
| 7 Cinematography | FAIL (beat 9) | 2 s logo hold risks a static frame over 1 s. **Fix:** slow drift plus parallax during the logo |
| 8 Retention | PASS after fixes | Nothing static over 1 s |
| 9 Callbacks | PASS | The frame-1 composition returns at 31.6 s and on the end card (loop) |
| MUTE | PASS | Readable as a silent puzzle-and-solve |
| CLARITY | PASS | No side activity |
| PREDICTABILITY | FAIL (beat 13) | The block sliding in is obvious. **Fix:** ball dips 1 cm, MAIN reacts, beam visibly breaks before re-forming |
| CONTINUITY | PASS | One set, one light state, the block stays after it arrives |
| PERFORMANCE | PASS | Every beat has a head or eye action; no A-pose (arms start relaxed at sides) |
| PAYOFF | PASS | Both questions resolved |
| REWATCH | PASS | (1) the laptop dot mirrors every move; (2) the array label also reads DA KRAS FILMS; (3) the ruler cursor sits exactly at 40 |
| PRODUCTION | PASS w/ fallback | Dial turn: fallback to a key; camera clamps set |
| ORIGINALITY | PASS | Own staging, no reference shots copied |
| NEG test | FAIL (beat 6) | Static texture close-up. Fixed as above. Outline on each named object: ball ✓, speakers/array ✓, beam (glow itself) ✓, ruler ✓, obstacle ✓ |
| Fault gates | PASS | Hands minimal, logo 2.0 s, SFX visible-only, no gore, facts cited |
| Studio rules | PASS | Bright frame 1, 3D hook with MAIN at 0 s, no sky/windows, credits only on the end card, motion to the last frame, peak ≤ −6 dB |

### Pass 2 (after fixes)
All nine-layer checks, the nine tests, the NEG test and the fault gates: **PASS**. The fixes are already written into section E above.

## H. Open risks
1. Word cues are estimated (no words.json). Verify by ear in the preview and shift outlines ±0.3 s.
2. "Nearly 40 cm" was not confirmed for the Sussex obstacle experiment itself (single-sided 141–397 mm is documented).
   The VO is the client's; the visual only shows a ruler, so it adds no new claim.
3. The dial turn (beat 5) is the riskiest contact. Use the laptop-key fallback if the grip isn't clean on the first test frame.
4. Glass and acrylic plus the glow could push render time. Test frames at f1650 (arcs plus acrylic) and f1050 (logo) first, and run style_check.py.
