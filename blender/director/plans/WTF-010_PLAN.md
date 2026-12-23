# WTF-010 "A Robot Powered by Living Muscle": FAST Production Plan
Plan v1 · Dec 23 2026 · Status: **AUDITED (pass 2 PASS)** · 1080×1920 · 60 fps · Cycles · one continuous camera · captions in post.
VO: `blender/director/vo/WTF-009_VO.mp3` (**the correct recording**; the file named WTF-010 holds another script). 34.59 s → **frame_end 2080**.
Word timings: `WTF-009_VO.words.json`. All beat frames are `1 + round(s × 60)`.
Look: STYLE_ANIMATED.md + style/STYLE_BIBLE.md, aqua backdrop **#2CD3D9**, rim/glow **#B8D8E0**, warm subjects (MAIN's mustard tee, pink-red muscle) on cool teal set. Bright from frame 1.

## A. Facts (research)
- NUS-led study (Nature Communications coverage, 2025–26, "OstraBot"): two lab-grown skeletal muscle tissues joined in an antagonistic pair so that when one contracts it stretches the other; they "train each other" and get stronger (mutual exercise). One trained muscle then drives a boxfish-style robot with **two tails**; electrical stimulation controls it. Top speed reported **467 mm/min**, **>3× faster** than the same robot with conventionally cultured muscle, the highest speed reported for a skeletal-muscle biohybrid robot.
  Sources: [Newswise](https://www.newswise.com/articles/what-a-flex-swimming-robot-propelled-by-lab-grown-muscle-hits-record-speed), [heise](https://heise.de/-11217574). Earlier context: [Guix et al. 2021, Sci Robot](https://pubmed.ncbi.nlm.nih.gov/34043566/).
- Accuracy rules for the build: the robot is **centimetre-scale** (it fits in a petri dish or a small tank); the muscle is a **pink-red fibrous strip**, not a bodybuilder muscle; the slower rival in the speed beat is an **identical robot with conventional (untrained, paler) muscle** (the >3× claim). The clap stays as the script says. We never imply the clap powers it: the electrode cable is always visible on the tank.

## B. Approaches (scored /10: retention · clarity · buildability in 4 h)
1. **Bench + macro** (one lab set; the camera dives into the dish/tank for macro beats; the aqua culture gel *is* the "nowhere" backdrop): 8 · 9 · 9 = **26. CHOSEN.**
2. Giant "nowhere" diagram world with floating muscles and MAIN as a narrator: 7 · 8 · 6 = 21 (floating props, a second set to light).
3. MAIN shrinks and rides the robot: 9 · 5 · 3 = 17 (heavy, and inaccurate on scale).

## C. Architecture
- **Hook (f1):** MAIN, white lab coat over the mustard tee, latex-blue gloves, mid-clap in a bright aqua lab, and the robot in the tank behind him darts off on the clap. The open question: what is that thing swimming?
- **Primary line:** clap → robot swims → "no motor" → macro into living muscle → back in time to two strips in a dish → they pull against each other → a week passes (tear-off pad, clock) and they thicken → hands off → strip attached to robot → stimulator button → speed record.
- **Secondary line / background events / side gags:** **none** (client's final word). Every frame shows the narrated story only. Layers 4–5 skipped.
- **Escalation:** tiny twitch → antagonistic tug → visibly thicker strips → controlled turns → overtaking its twin.
- **Callbacks:** the MOTOR prop (B3) lies on the bench in the final wide, unused. The pale twin robot appears in B11 as the "before training" strip colour from B5.
- **MAIN screen share:** face or body on screen in B1, B3 (back of frame), B5 end, B8, B9, B11 end ≈ 553 f of 2080 (~27 %), ~30 % with his hand-only shots in B10. He plays the lead scientist throughout: clapping, at the microscope, hands off, attaching the strip, pressing the stimulator.
- **Loop:** the last frame is MAIN in MCU with his hands parting, ready to clap. It matches frame 1, so the loop restarts on the clap.

## D. Assets (keep it to ONE set)
| Asset | Source |
|---|---|
| MAIN (existing studio character) + lab-coat overlay + latex glove recolour on the real MPFB hands | reuse, procedural coat (cloth-free, shrink-wrapped shell) |
| Lab bench, wall tiles (#B8D8E0), shelf | procedural / Poly Haven textures |
| Small open-top glass tank (thin walls, flat water surface, aqua gel floor with **unnumbered** tick strip) | procedural |
| Petri dish with aqua #2CD3D9 culture gel | procedural |
| Microscope | Poly Haven / Sketchfab CC0 (or procedural cylinders) |
| Two muscle strips + white flexible bow frame (two posts) | procedural: fibre-grooved tube, shape keys *Contract / Stretch / Thick* |
| Robot: soft white rounded body, two flexible fin-tails (bone chain), pink strip on top, two gold electrodes, thin cable to the box | procedural, then duplicated with a pale strip as the slower twin |
| Stimulator box (one big round button, **DA KRAS FILMS logo** on its front) + mug with logo | procedural |
| Small grey DC motor | procedural (can + shaft + two tabs) |
| Tear-off day pad (blank coloured pages, one big dot each, **no numerals**) + wall clock without numerals | procedural |
| Tweezers | procedural |
No Tripo assets needed.

## E. Beat table (timed to the VO; angle change ≈ every 60 f, no cuts)
| # | Frames | VO (start words) | Camera (one continuous move, sub-moves) | What moves | Highlight (outline on word) |
|---|---|---|---|---|---|
| B1 Hook | **1–118** | "When scientists clapped their hands," (clapped f41) | f1 MCU MAIN, low 3/4 from his right (hand side), tank soft-lit over his shoulder · f60 slight arc right + push to hands · f95 whip-pan left over his shoulder to the tank (whoosh) | His hands are already rising at f1; palms meet at **f41** (clean flat contact, fingers together), part by f60, and he leans toward the tank, eyebrows up. The robot twitches at f45. | MAIN's hands f41 |
| B2 | **119–251** | "this tiny robot started swimming." (robot f155, swimming f198) | f119 the whip lands on a side view of the tank through the front glass · f160 crane down to robot level · f200 truck along with it | Robot (thumb-sized) sits on the gel, tails flick at f177 and it swims left to right from f198, leaving small ripples on the surface. | robot f155 |
| B3 | **252–361** | "But instead of using a motor," (motor f317) | f252 camera rises over the tank rim to the bench · f300 rack focus to the motor beside the tank · f330 arc so MAIN's face is in the back of frame | Motor lies on the bench. MAIN glances at it and gives a small head shake (f330–360). No hand contact. | motor f317 |
| B4 | **362–547** | "its tails were being moved by living muscle." (tails f371, living muscle f451–476) | f362 dive back over the robot, high 3/4 · f420 orbit 40° to the side, tails in profile · f480 slow push down onto the strip on its back · f530 the strip fibres fill ~70 % of frame and the camera keeps pushing (match-move into B5) | Tails beat (2 Hz). The strip on top visibly shortens/bulges in sync with every tail stroke. | tails f371, muscle strip f451 |
| B5 | **548–730** | "Scientists had grown two pieces of muscle in a laboratory" (two f594, laboratory f675) | f548 the push resolves into a top-down macro of **two strips on aqua gel** (match on fibre grooves) · f600 tilt to a low 3/4 · f640 fast pull-up and out: the gel is a petri dish on the microscope stage · f700 MAIN is revealed standing at the microscope (warm in the cool lab) | The strips are pale pink (young) and twitch faintly. MAIN straightens up from the eyepiece at f690 (natural standing pose) and looks at the dish. | strip 1 f594, strip 2 f615, microscope/lab f675 |
| B6 | **731–972** | "and connected them so that whenever one contracted, it pulled against the other." (connected f731, contracted f823, pulled against f882–929) | f731 push back down to the dish, top-down · f790 slide to a low side view of the frame · f880 orbit along the bow frame, following the pull | The white bow frame joins the strip ends at f731 (it is already in the dish; its posts settle as the camera lands). **f823** strip A contracts (shorter, thicker); **f882–929** the frame flexes and strip B visibly stretches. Reversal starts at f940. | frame f731, strip A f823, strip B f882 |
| B7 | **973–1252** | "The muscles continuously exercised against each other for nearly a week, growing stronger" (week f1167, stronger f1219) | f973 pull back to a medium of the dish on the bench, wall behind · f1040 slow arc left to bring the day pad and clock into frame top · f1110 hold the composition with a drift · f1200 push in on the strips | Time-lapse: the strips alternate fast (≈3 Hz). The clock hands spin, and 6 pad pages flip off one by one between f1000 and f1167 and land on the bench (no floating). From **f1205** the strips thicken (Thick shape key 0 → 1) and deepen to rich red-pink. | day pad f1136, strips f1219 |
| B8 | **1253–1387** | "without anyone controlling them." (without f1253, controlling f1303) | f1253 the dish in the foreground with MAIN 1.5 m behind: rack focus to MAIN · f1310 rack back to the strips with a slight dolly right | MAIN steps back one pace and shows both open gloved palms at chest height (natural, elbows bent), then folds his arms. The strips keep pumping on their own. | strips f1303 |
| B9 | **1388–1642** | "Scientists then attached one of these muscles to a robot with two flexible tails" (attached f1422, robot f1513, two flexible tails f1548–1587) | f1388 medium over MAIN's right shoulder (tweezer hand side) · f1450 push in · f1500 drop to robot level in the second dish/tank · f1560 orbit to the profile of the tails | MAIN holds tweezers in a **closed fist grip** (thumb + index, tips visible). He lifts one thick strip from the frame and lays it on the robot's back at **f1422–1470**, then pulls the tweezers away. The tails bend softly at f1548–1600. | strip f1472, robot f1513, tails f1548 |
| B10 | **1643–1795** | "and used electrical signals to control its movements." (electrical signals f1653–1682, control its movements f1716–1743) | f1643 MCU of the stimulator box with the **DA KRAS FILMS logo square to camera** (≥97 f readable) · f1700 follow the cable along the bench to the tank · f1745 crane over the tank, top-down | MAIN's index finger presses the big button at **f1653** (finger pad on the button, camera on the hand side). A cyan light pulse travels the translucent cable (f1660–1700), and the electrode tips glow softly. The robot swims a left S-turn at f1716 and a right turn at f1743. | box/button f1653, robot f1716 |
| B11 | **1796–2080** | "It became the fastest swimming robot powered by skeletal muscle ever recorded at the time." (fastest f1832, robot f1883, skeletal muscle f1938–1957, recorded f2004, time f2049) | f1796 low side view along the tank floor tick strip · f1830 truck alongside the two robots · f1890 push to the leader's strip · f1960 pull up and back out of the tank · f2010 swing to MAIN's MCU (the f1 framing) with the mug and motor on the bench | The pale twin robot (untrained muscle) swims slowly. Our robot overtakes it at **f1832** and pulls ahead >3× faster. Macro on the thick strip pumping at f1938. MAIN gives a pleased nod at f2004 (logo mug at his elbow, readable f2010–2080). His hands part at f2060, ready to clap, which loops to f1. | robot f1883, strip f1938 |

## F. SFX (every source visible; levels under the VO)
| Frame | SFX | Visible source |
|---|---|---|
| 41 | single clean clap | MAIN's palms meet |
| 45 | soft water flick | robot twitch |
| 95 | light whoosh | whip-pan |
| 177, 198 | tail splash ticks, small swim ripple bed (198–251) | tails, ripples |
| 252 | water drip / soft swish | camera crosses the tank rim (ripples visible) |
| 330 | cloth rustle | MAIN's head shake (coat collar) |
| 371–476 | soft rhythmic wet flaps, synced to strokes | tails beating |
| 530 | low swoosh | push-through into the fibres |
| 640 | whoosh | pull-out from the dish |
| 690 | coat rustle, faint creak of the microscope focus knob | MAIN straightening at the microscope |
| 731 | tiny plastic click | frame posts settle in the dish |
| 823, 882, 940 | soft elastic squeak / stretch | contraction and stretch |
| 1000–1167 | six paper flicks + six soft landings | pad pages |
| 1000–1167 | fast clock ticking (light) | spinning clock hands |
| 1272 | slide scuff + coat rustle | MAIN stepping back |
| 1422, 1470 | tiny metal tick, wet tap | tweezers grip, strip laid on |
| 1653 | button click | button press |
| 1660–1700 | faint electric hum | pulse travelling the cable |
| 1716, 1743 | swish | robot turns |
| 1832 | water whoosh (pitch-up) | overtake |
| 1960 | whoosh | pull-out of the tank |
| 2004 | cloth rustle | MAIN's nod |
No bells, rings, heartbeats or music stings used as SFX.

## G. Build notes for the 4-hour budget (4-core CPU)
- 2080 frames in ~2.5 h of render = **~4 s/frame**. Settings: Cycles 12–16 spp + OIDN, max bounces 4 (transmission 4, glossy 2), caustics off, no volume, no DOF blur beyond f/8 (rack focus = a subtle f/4 → f/8 shift only on B8), persistent data on, adaptive sampling. Glass: thin-walled transmission or transparent mix. Water: a flat plane with a gentle ripple displacement, **no refraction depth**.
- The camera never enters glass or water: "in-tank" views are through the front glass or from above the surface.
- Hand contacts: only 4 (clap, tweezer pinch, button press, open palms). All on MAIN's right side, with the camera on that side.
- Macro beats share the main set: they are the dish and tank at close range with the aqua gel as background, so there is only one set to light.
- Run `style_check.py` on the test frames and the preview. Review the first, middle and last frame of every beat, zoomed.

## H. Audit
### Pass 1
| Test | Result |
|---|---|
| MUTE | PASS: clap → swim → muscle → tug → week → record reads without sound. |
| CLARITY | PASS: no secondary content. |
| PREDICTABILITY | **FAIL**: B7 "week" was planned as a static medium of the dish (~4.6 s with one composition). |
| CONTINUITY | PASS (one set, one time of day; the clock time-lapse does not change the light). |
| PERFORMANCE | **FAIL**: MAIN was absent B6–B7 (~520 f). In B8 he only stood still. |
| PAYOFF | PASS: "what swims?" answered at B4; the motor returns in the final wide. |
| REWATCH | PASS: the strip pulses in sync with every tail stroke; the pale twin matches the young strip colour from B5. |
| PRODUCTION | **FAIL**: macro beats were first planned on a separate "nowhere" set (a second lighting rig, over budget). |
| ORIGINALITY | PASS. |
| NEG | **FAIL**: B4 ended on a static fibre texture close-up. |
| Studio gates | PASS except the B7 hold. Logo: box 97 f + mug 70 f (≥90 f met by the box alone). |
### Fixes
B7 now runs 4 sub-moves (pull-back, arc to the pad, drift, push-in) with the pages and clock always moving. B8 gives MAIN a step-back + open palms + arms-fold action. B4's close-up never stops: it match-moves into B5. The macro beats move into the petri dish (aqua gel = backdrop). MAIN's off-screen gap B6–B7 is accepted (the story is microscopic), but he is back at f1253.
### Pass 2
All tests **PASS**. MUTE, CLARITY, PREDICTABILITY (no composition held >~60 f), CONTINUITY, PERFORMANCE, PAYOFF, REWATCH, PRODUCTION (≈4 s/frame budget, flagged below), ORIGINALITY, NEG (an outline on every VO-named object, listed in column 6), studio gates.

## I. Open risks
1. **Render budget** (~4 s/frame) is the main risk. Fallback: render at 50 % resolution with 8 spp and upscale (client OK needed), or simplify the glass to transparent-only.
2. Tweezer pinch (B9). Fallback: MAIN lowers the strip already resting on a white plastic spatula (open-palm grip, larger contact).
3. Pad pages landing: if the drop sim looks wrong, the pages flip over the top binding and stay attached (like a flip calendar).
4. "Fastest… at the time" rests on the researchers' own report. The visual claims only ">3× its untrained twin", which the source supports.
