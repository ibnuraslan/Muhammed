# WTF-002 "Scientists Turned Cockroaches Into Paramedics": PRODUCTION PLAN (fast plan, Dec 23 2026)
VO: `blender/WTF-002_v201/WTF002_VO.mp3` (43.0 s). Film = frames 1–2590 at 60 fps, frame = 1 + round(s×60).
Folder `blender/WTF-002_v201`, 1080×1920, Cycles, one continuous camera. Preview budget: 540×960, 6 spp, ≤15 s/frame on 2 threads.
This is a compact plan, as the caller asked: the shot table uses 7 fields per shot instead of the template's 17. The fields left out (lens, palette and so on) are global and listed in section 4.

## A. Research (facts the film must respect)
- The study is real and was published in *Advanced Science* (2026). It used two **giant burrowing cockroaches** (*Macropanesthia rhinoceros*, Australia): an "observer" carrying a Wi-Fi camera that sent live images to the operator's computer, and a second insect carrying a **spring-loaded injector**. Both were steered through electrodes.
- Results: **100% of designated checkpoints reached** in tests. Drug delivery succeeded **72% overall** and **up to 95% when fired from within 15 cm**. Failures from 15–25 cm came from the needle rebounding off the surface. Real-world use is estimated at 5–10 years away.
- Accuracy consequences: (1) the roach is wingless, stocky and glossy dark brown with a shovel-like head. A Madagascar-hissing model is acceptable if it is tinted darker and kept wingless. (2) The 95% shot must be staged at close range (target pad at ~10–15 cm). (3) The VO says "might be", so the ending is a possibility, not a triumph.
- Sources: [IEEE Spectrum](https://spectrum.ieee.org/cyborg-rescue-roach) · [New Atlas](https://newatlas.com/robotics/cyborg-cockroach-paramedics/) · [ConnectSci](https://connectsci.au/news/news-parent/10008/Paramedic-cyborg-cockroaches-created-for-search) · [Interesting Engineering](https://interestingengineering.com/ai-robotics/cyborg-cockroaches-rescue-robots-dangerous-spaces) · [Nautilus](https://nautil.us/cyborg-roaches-could-be-the-future-of-triage-medicine-1284583/)

Needs: MAIN rig (lead, "you", pinned at the shins), a rubble pocket set, 2 roaches with backpacks, a controller with screen and logo, a lab stand, a mini test course with 4 checkpoints, a gel target pad, and one gloved hand (operator; rescuer reuse).

## B. Approaches (scored 1–5: hook / clarity / retention / render cost / originality)
| # | Approach | H | C | R | Cost | O | Tot |
|---|---|---|---|---|---|---|---|
| 1 | **Rubble pocket + "light portal".** The camera explores one rubble pocket. To explain, it rises through the overhead daylight gap into a bright aqua explainer space (lab stand + bench + test course) and dives back down. | 5 | 5 | 4 | 5 | 4 | **23** |
| 2 | Roach-scale macro only: the whole film at insect height, MAIN seen only as giant body parts | 4 | 3 | 4 | 4 | 4 | 19 |
| 3 | Diorama cutaway: the rubble is a cross-section model on a lab table, and the camera pulls out to reveal it | 3 | 3 | 3 | 4 | 5 | 18 (it undermines "you are trapped") |
**Pick: 1**, borrowing #2's macro moments for the backpack and the injection. The overhead gap is the film's only light source and also the door to the explainer space. Every exit and return is a motivated vertical move through empty space, so the camera never cuts or teleports.

**Operator decision:** the controller sits **on the bench in a stand**, with ONE rigid gloved hand (blue nitrile, no rig, whole-hand rotation only) resting its thumb on the stick, always in medium shot. Reasons: it is a single contact point with no grip around a handheld object, it creates no dependency on the SECOND rig, it is cheap, and "operator" still reads. The same glove mesh, in orange, becomes the rescuer's hand at 2281 (no contact).

## C. Narrative architecture
- **Hook (f1–227):** frame 1 is bright. A warm sun shaft falls on MAIN, who is mid-push against a slab while dust drifts and pebbles fall. The open question: how does he get out?
- **Primary line:** trapped → something comes through the crack (dread) → it is a machine-animal (surprise) → how it works (explainer) → it finds him → a second one treats him → proof (tests) → the future.
- **Secondary line / background:** none, per the client rule; layers 4–5 are skipped. Background motion is limited to dust cards and the occasional pebble, all part of the narrated rubble.
- **Escalation:** roach silhouette → backpack reveal piece by piece (camera, electronics, needle, each outlined on its word) → the needle comes near skin → the injection pays off → the numbers pay off.
- **Anticipation:** the needle is shown at 685 but does not fire until 1561 (planted, then paid off). The injector cocks visibly at 1503, before it fires.
- **Callbacks:** the blue LED of roach #1 blinks when it "finds" MAIN (1233) and again in the final shot. The overhead daylight gap is crossed 4 times and is the motif of hope.
- **Loop ending:** the last frame repeats frame 1's composition (MAIN on his back in the sun shaft, slab, dust), now calm, with roach #2 on his forearm. When the loop restarts, the opening push follows naturally.

## D. Sets, assets, look
- **Set 1, rubble pocket (~3 × 2 × 1.6 m):** 6–8 bevelled cool-grey/teal concrete slabs (procedural noise bump, no grime), 10 bent rebar curves, ~150 instanced debris chunks, 8 alpha/emissive dust cards. Overhead **daylight gap** 0.9 × 0.5 m (sun lamp + emissive sky plane above). A floor-level **tiny crack** 6 cm high in the back wall is the roach entry point. A leg slab rests on two blocks so it covers MAIN's shins with a 2 cm air gap (no crush, no intersection).
- **Set 2, aqua explainer space (directly above the gap):** cyclorama #B8D8E0 centre → #2CD3D9 edges. A white bench holds: a lab stand with roach #1 duplicate, the controller in its stand (screen + "DA KRAS FILMS" on the case face), a mini rubble test course (40 × 30 cm) with 4 checkpoint posts (LED caps grey → green), and a gel target pad with a tick-only ruler (no text).
- **Roaches (free):** a Sketchfab CC0/CC-BY "Madagascar hissing cockroach", licence verified and credited. Fallback is procedural: bevelled ellipsoid segments plus 6 three-bone tapered legs. Tint to glossy dark brown with warm rim. The rig is procedural: a tripod-gait sine on the leg bones, antenna wiggle noise, small body bob. Length 7.5 cm.
- **Backpack (procedural, ~3 cm):** green PCB with a tiny "DA KRAS FILMS" silkscreen (hero macro only), black camera cube with glass lens, LED (#1 blue, #2 red), white strap harness around the thorax, and on #2 a clear vial with orange fluid plus a spring arm and a needle.
- **Tripo:** none. MAIN is the existing rig. Everything else is free or procedural.
- **Look (STYLE_BIBLE):** cool teal concrete and cyan cyclorama, warm subjects (MAIN in mustard, warm sun shaft, orange vial). Saturated, with real highlights. Frame 1 bright. Backpack macros at f/8+.
- **MAIN state:** on his back, head toward the camera-left wall, face in the sun. Shins under the slab, arms free. The RIGHT forearm lies palm-up on a flat slab for the injection (camera side). The face has one fixed expression, so emotion comes from head turns, chest breathing (0.25 Hz, faster when he panics), hands opening and closing, and a head drop when he relaxes. No face close-ups tighter than head-and-shoulders.

## E. Shot table (one camera; keys = word starts)
Every shot is 40–100 frames with a new framing. All named objects get an outline highlight on their word (VI-EAR-02). Key action stays above y = 0.70 H or below 0.83 H, never in the caption band.

| # | Frames | VO | Framing / camera move | Action & props | MAIN | SFX (frame) | Risk notes |
|---|---|---|---|---|---|---|---|
| 1 | 1–75 | "An earthquake traps" | Med-wide, high 3/4 over MAIN, decaying shake (amp 3°→0.5°) and a slow push | Sun shaft, dust cards swirl, 5 pebbles fall | Both palms pushing the slab edge, chest heaving | rubble rumble 1–90 (low, under VO); pebble ticks 18, 34, 52 | Palms flat on the slab underside: run a contact check, no fingers inside the slab. Frame 1 must be bright and pass style_check. |
| 2 | 76–150 | "you beneath a collapsed" | Crane down the body to the legs; slab reveal | The slab over the shins, rebar | Legs tug once (no gore) | slab grind 96; dust puff 110 | The camera keeps ≥0.3 m from the rebar |
| 3 | 151–226 | "building, and through" | Low push across the floor toward the back wall | Dust settles. The shake ends at 180. | Head turns toward the wall (seen from behind / profile) | gravel settle 160 | |
| 4 | 227–312 | "a tiny crack," | Macro push into the 6 cm crack, rack focus | Outline on the crack. Two antennae appear, wiggling. | (off) | small grit trickle 240; antenna tick 290 | Crack geometry must stay ≥ the camera near-clip. Keep the inside of the crack lit (no black). |
| 5 | 313–405 | "a giant cockroach starts" | Low macro, the roach emerges toward the lens; the camera backs away | Roach #1 (backpack hidden by angle, dark silhouette rim-lit) | (off) | leg skitter loop 320–405 | The roach must not cross the near-clip. Keep a warm rim on it, never black. |
| 6 | 406–482 | "crawling toward you." | Over MAIN's shoulder, roach in the mid-ground approaching | The roach crawls over debris | Head lifts, he pulls his hand in (fear by posture) | skitter 406–482; MAIN cloth rustle 430 | His face is in profile only |
| 7 | 483–548 | "But strapped to its back" | Fast arc up and over the roach (about 120° in 60 frames) | Harness straps outlined at 483 | (bg, soft) | whoosh 483; strap creak 500 | The arc clears the slabs by 0.3 m |
| 8 | 549–595 | "is a camera..." | Macro on the camera cube, the lens glints | Outline on the camera at 549. The lens turns toward MAIN. | (bg) | servo click 552 | f/8+ |
| 9 | 596–684 | "electronics..." | Slide along the PCB, blue LED blinks | Outline on the PCB at 596; the logo silkscreen passes (not counted for the 1.5 s) | (bg) | LED tick-beep 610, 650 (the LED is visible) | Silkscreen text crisp at preview res? Make it big |
| 10 | 685–758 | "and a tiny needle." | Macro on the syringe tip; slow push; rack focus to MAIN's face beyond | Outline on the needle at 685. The tip glints at 700. | Blurred bg, head turns to it | glass clink 690 | Plant: this needle does not fire until shot 17 |
| 11 | 759–838 | "Scientists implant" | **Light portal:** the camera rises vertically through the overhead gap (0.9 m, clear) into white-aqua brightness and up into Set 2 | Sun bloom up to exposure +1, then settles onto the cyclorama | (left below) | rising whoosh 765 | Clearance ≥0.3 m all round the gap. No blank frame: the gap edges stay visible until the bench enters at ~805. |
| 12 | 839–923 | "electrodes into the cockroach" | Orbit 60° around the lab stand, roach #1 duplicate | Hair-thin wires to the antenna bases and abdomen glow cyan in turn, outlined at 839 | (none) | tiny contact click 845, 880 | No wires into wounds. It is a clean clip-on look, accurate for the electrode concept. |
| 13 | 924–1045 | "so an operator can steer it through rubble" | Pull back and pan left to the controller stand; the glove enters at 930 | **Logo "DA KRAS FILMS" on the case face, readable 940–1109 (≥1.5 s)**. Thumb tilts the stick left at 1000, the roach on the stand turns its head and antennae left (link). | (none) | glove cloth 930; stick click 1000, 1030 | One contact: thumb on the stick top. Medium shot only. No other fingers on the case. |
| 14 | 1046–1108 | "using a controller." | Push to the controller's screen (screen live feed = baked still of the rubble route) | Outline on the controller at 1046 | (on the screen, tiny) | button press 1060 | The screen shows the image only, no text and no UI |
| 15 | 1109–1232 | "One cockroach can crawl ahead with a camera" | **Return portal:** dive down through the gap (wider in → back into Set 1), then a low tracking shot beside roach #1 in a rubble tunnel | The blue LED is lit and the roach crawls | Seen ahead, lit | dive whoosh 1112; skitter 1150–1232 | Dive clears the gap; the low track stays 5 cm above the debris |
| 16 | 1233–1291 | "to find you..." | Roach #1 stops at MAIN's open right hand; the camera tilts up the arm to his face | LED blinks twice (callback) | Head turns down to it, hand stays still, breathing slows | LED beep 1240, 1258 | The roach legs touch the ground, not the hand |
| 17 | 1292–1356 | "then another follows" | Whip-pan (≤60°/frame, empty space) back to the crack | Roach #2 emerges, red LED | (off) | whoosh 1292; skitter 1310–1356 | Whip ray clearance |
| 18 | 1357–1418 | "carrying medicine." | Macro along roach #2, orange vial sloshes | Outline on the vial at 1357 | (off) | vial slosh 1365 | |
| 19 | 1419–1502 | "Once it gets close enough..." | Side-low on MAIN's right forearm (palm up); the roach climbs onto the forearm | Tip-toe legs on the skin | Fingers curl slowly, chest rises | leg patter on skin 1440–1500 (soft) | Leg tips on the skin surface, no penetration. The arm is fixed, so it does not drift. |
| 20 | 1503–1560 | "the injector on its back" | Macro push on the spring arm cocking | Outline on the injector at 1503; the arm cocks at 1530 | Arm in bg | spring cock click 1530 | f/8 |
| 21 | 1561–1632 | "fires a needle" | Tight 3/4 on the needle and skin, slight snap-zoom at 1590 | Needle fires 1590 (3 frames), and the tip touches the skin surface (it shows only the touch, no penetration visible) | Fingers twitch at 1594 | needle snap 1590 | No blood and no wound. The roach body masks the actual contact point. |
| 22 | 1633–1698 | "into your skin" | Pull back to the forearm | A soft orange glow ring pulses at the contact (outline on the skin at 1633) | Hand opens | (silent: the glow has no sound) | Glow only, tasteful |
| 23 | 1699–1739 | "and delivers the drug." | Rise to a 3/4 view of MAIN's upper body | The vial level drops, a faint warm glow travels up the arm | **Relaxes:** head sinks back, long exhale, shoulders drop | cloth settle 1710 | Read by posture, no face close-up |
| 24 | 1740–1830 | "In testing, the cockroaches successfully" | **Portal up** again into Set 2, arriving top-down on the test course | Both roaches run the course | (none) | whoosh 1745; skitter 1770–1910 | Second portal: vary it by arriving top-down instead of side-on |
| 25 | 1831–1979 | "reached every checkpoint..." | Crane low along the course | Checkpoints light green at 1860, 1885, 1905 and **1915 (on "checkpoint")**, outlined | (none) | small click as each LED lights 1860/1885/1905/1915 | 2.5 s stretch, so the camera moves continuously |
| 26 | 1980–2092 | "and at close range, the injector worked up to" | Profile on the gel pad, roach #2 at ~12 cm (on the ruler ticks); the injector fires at 2040 | Glove thumb on the stick in the bg (medium) | (none) | needle snap 2040; pad tap 2042 | "Close range" shown accurately |
| 27 | 2093–2209 | "95% of the time." | Swing to the controller screen | The screen counter ticks to **95%** landing on 2093 (big digits only). The logo is readable again. | (none) | button press 2095 | Digits legible at 540 px wide. No other text. |
| 28 | 2210–2280 | "So in the future, if" | **Portal down** through the gap, slow, looking down at MAIN far below | Dust in the shaft | Small, resting, roach on his arm | descending whoosh 2212 | |
| 29 | 2281–2347 | "rescuers can't physically" | The camera holds under the gap looking up; an orange-gloved hand reaches down through the gap | The hand stops at the slab edge and cannot fit (the gap narrows) | (below) | glove scrape on concrete 2300; pebble 2320 | No contact apart from the scrape on the slab edge. Fingers stay outside the concrete. |
| 30 | 2348–2410 | "reach you..." | Tilt down the shaft to MAIN; the hand withdraws | The hand retreats out of frame top | Head turns up toward it | gravel trickle 2355 | |
| 31 | 2411–2537 | "the first paramedic that gets there... might be a" | Slow arc low around MAIN's forearm to roach #2 | Roach #2 turns toward MAIN's face, red LED steady | Head turns toward the roach, calm breathing | skitter 2440; LED tick 2500 | Keep moving (2 s stretch) |
| 32 | 2538–2590 | "cockroach." | Pull out and up to **frame 1's composition** (loop) | Sun shaft, dust, the roach on his arm | Calm, one hand resting on the slab edge | soft dust settle 2545 | The last frame matches frame 1 for the loop. No black at the end. |


## F. Phase E audit
**Pass 1 (as a viewer):**
- MUTE PASS: dread → reveal → explainer → treatment → proof → loop. CLARITY PASS.
- PREDICTABILITY **WEAK**. Shots 11 and 24 are both side-on rises through the gap, and the second portal feels repetitive. Shot 25 (2.5 s) risks a static crane.
- CONTINUITY: **FAIL risk**. Roach #1 is on the lab stand (Set 2) while it is also in the rubble. It needs a clear read that the stand roach is a "lab" exemplar.
- PERFORMANCE: MAIN's arm is frozen palm-up from 1233 to 2590, which reads as a mannequin. Shot 22 had an SFX with no visible source.
- PAYOFF PASS (the needle is planted at 685 and fires at 1590; the LED blink pays off at 2500). REWATCH: the logo silkscreen on the PCB (shot 9); the controller screen feed shows the same rubble route roach #1 crawls in shot 15; the stick tilt drives the roach's head turn in shot 13.
- PRODUCTION: there are two risky elements, the portals (clearance) and the leg-on-skin contact. ORIGINALITY PASS (the light-portal device is ours).
- Gates: logo PASS (940–1109 = 169 f). Hands: the operator thumb, the rescuer hand and MAIN's push are all single and staged. No gore PASS. Facts PASS (100% checkpoints, 95% only at close range).

**Revisions:**
1. Shot 24 now arrives top-down and shot 11 rises side-on. Shot 25 has a continuous crane plus checkpoint lights every ~0.4 s.
2. The lab-stand roach has no backpack and wears only electrodes, and the stand has a white specimen base. That makes it read as "how it is built", separate from the rescue roaches.
3. MAIN gets idle life on every frame where he is visible: breathing, a finger curl every ~1.5 s, a small head adjustment every ~2 s. The forearm stays planted (as contact demands) but the fingers and wrist move.
4. Shot 22's SFX is silent (the glow is visual only). The shot is short and the VO carries it.

**Pass 2:** MUTE, CLARITY, PREDICTABILITY, CONTINUITY, PERFORMANCE, PAYOFF, REWATCH, ORIGINALITY all PASS. PRODUCTION PASS with these fallbacks: if the portal clearance fails, replace it with a whip-pan across the open sky plane (≤60°/frame). If the leg-on-skin contact shows penetration, the roach stops on a flat slab beside the forearm and the injector arm extends 1 cm onto the skin edge. NEG: no static holds over 1 s, no ball-pit clutter (debris is chunky slabs, not spheres), outlines on every named object, and the ending is a moving pull-out, not a texture close-up. **Plan APPROVED for build.**

## G. Open risks
- Roach model licence and look: verify CC0/CC-BY and credit it in the README. Tint it to the giant-burrowing look.
- The PCB silkscreen logo may blur at 540 px. The controller-case logo is the one that counts toward the 1.5 s.
- Portal clearance through the 0.9 m gap at 60 fps: run the ray-clearance check (VI-042).
- MAIN lying on his back is a new pose for the rig. Check it from front, side and 3/4 (NATURAL POSTURE RULE), and run a contact check against the floor and the slab.
- Render time: Set 2 is a cyclorama plus a bench, so it is cheap. In Set 1, cap debris instances at ~150 and dust cards at 8, and use no volumetrics.
