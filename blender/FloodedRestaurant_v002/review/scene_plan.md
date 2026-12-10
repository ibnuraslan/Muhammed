# C16 FloodedRestaurant_v001: scene plan (step 1, checkpoint A/B)

**Film:** "He Flooded His Own Restaurant To Save It". 1080×1920, 60 fps, Cycles, ONE camera, no cuts.
**Timing:** blocked at 2.4 words/s from 0.3 s (105 words → frames 1–2660, 44.3 s) until the client VO arrives; every beat is keyed in its own block (`beats.json`) so it can be retimed per beat.
**Board:** `review/blocking_board.jpg`, one 270×480 blocking still per second (f1, f60 … f2660), frame + time burned in.
**Cast:** ONE character, the owner (MPFB, brick-red shirt, dark trousers). No other people (fewest hands).
**Hand contacts in the whole film:** ONE: his right hand on the pistol grip of the hose nozzle (wrap grip, nozzle is Child Of `wrist.R`), b1–b6; he lets it drop into the water at f1472. After that, hands are free (hang, point, open-palm welcome; no contact).

## Sets (real assets, saturated)
- **Restaurant A (now):** 10×7 m dining room, terracotta plaster over deep-teal panelling, cream/teal checker floor, timber beams, green enamel pendant lamps, bar counter with bottle shelves, Poly Haven dining tables + chairs (CC0). The EAST wall faces the river; one wide window there stands open (the camera's exit).
- **Outside:** brick facade with green-striped awnings and the **DA KRAS FILMS** sign board on the roof edge (white logo on navy), a raging brown river right beside it (Geometry-Nodes flowing surface with foam, Poly Haven trunks tumbling), colourful houses on the far bank and along the street.
- **Restaurant B (the memory):** the same room, dry and laid with tablecloths, for the "what would happen" flashback.
- **Cross-section:** the front of A (front wall, street, front flood) is removed for the diagram: blue clean water inside, the cut side walls, brown floodwater outside, glowing blue arrows (pushing OUT) and orange arrows (pushing IN) meeting at the walls. A soil block closes the cut.

## Beats (VO words → frames at 2.4 w/s)
| # | Frames | VO | Image | Camera | Action |
|---|---|---|---|---|---|
| b1 | 1–393 | When floodwater started rising outside his restaurant, he didn't try to keep the water out. | **OPEN (in motion):** clear water gushing from a yellow hose into the dining room, chairs already floating and bobbing, the owner calmly holding the red pistol nozzle; brown floodwater outside the windows. | Low glide just over the water surface through the floating chairs, rising to his face (24→26 mm). | Jet + spray, water level rising 0.50→0.78 m, chairs drift/bob/rotate, he sweeps the jet, breathes, blinks, calm half-smile. |
| b2 | 394–543 | He started pumping clean water inside. | The nozzle and the jet arcing into the room. | Push in on the nozzle, then ride along the jet to the foaming impact. | Spray drops, rising level. |
| b3 | 544–718 | The building sat right beside a river, | **Through-object move #1:** out through the open east window over the brown river (logs, foam), then the reveal of the whole building beside the river with the **logo sign** (readable ~f690–790, 1.7 s). | Whip to the window, fly out through it, sweep over the river, crane back to the facade. | River flowing, logs tumbling past. |
| b4 | 719–843 | and whenever the river overflowed, | The river surging along the bank and against the walls. | Drop low along the bank, then **plunge into the muddy water** (≤0.2 s brown = the hand-off to the memory). | Waves, logs. |
| b5 | 844–1193 | dirty water filled with mud and debris would force its way into the restaurant. | **Memory (restaurant B, dry):** the brown surge with a rolling foam lip hits the front, the doors burst open, mud water floods the dining room, tables tip, chairs tumble, logs and branches ride in, the lamps flicker and die. | Surface from the water in front of the doors, ride IN behind the wave front, swing left/right across the wreck; the water rises over the lens (hand-off back). | Doors burst (keyed), tables/chairs/debris keyed, lights flicker out. |
| b6 | 1194–1518 | So instead of waiting for that to happen, he filled the building first. | Back in A: clean water, chairs afloat, the owner keeps filling, level reaches 1.0 m; satisfied smile; he releases the trigger and drops the nozzle into the water. | Emerge just above the clear water, glide in to a close face, orbit. | Jet stops f1440, nozzle lowered and dropped f1472, sinks to the floor. |
| b7 | 1519–2118 | The clean water inside pushed outward against the walls while the floodwater pushed inward from outside, helping stop the dirty water from rushing through. | **The cross-section:** the camera pulls back out through the (removed) front wall: blue water inside, brown outside, blue arrows push OUT, orange arrows push IN, meeting at the walls; logs bump the outer wall; the owner stands in the middle and points at the wall. | Pull-back reveal (24→22 mm), push to the east wall close-up, swing out to the river side, back to the wide. | Arrows grow and pulse, logs bump. |
| b8 | 2119–2393 | Once the river dropped, he pumped the clean water back out, | The brown level outside falls back into the riverbed; a motor pump on the patio starts (shakes), its suction hose goes in through the open window, the blue discharge hose gushes into the river; the blue level inside drops to the floor. | Wide on the falling river, then to the pump, then back toward the room. | Levels keyed, pump vibration, gush. |
| b9 | 2394–2468 | dried the restaurant, | **Through-object move #2:** in through the front doorway; the floor goes from wet-glossy to dry, the pendant lamps flicker back ON, the chairs are back in place; he looks up at the lights, relieved. | Push in through the doorway to a medium on him. | Lights keyed on, floor roughness keyed. |
| b10 | 2469–2660 | and avoided far more serious flood damage. | **END:** the spotless dining room open again; he opens both arms in a warm welcome, smiling; the camera pulls back out through the open doorway to the facade and the **logo sign** (second placement, ~f2585–2660). | Pull back out through the door to the facade. | Welcome gesture (no contact), smile. |

## Rules applied
- One camera (`CAM_Film`, Track To with world up = level horizon), PCHIP path keyed every 2 frames; only empty space on the path; no DOF (sharp everywhere).
- Two scene hand-offs happen inside brown water (≤0.2 s) like the approved EscapeArtist light flashes; everything else is continuous.
- Logo: in-scene sign board only (b3, section b7–b8, end b10). No other text or brands.
- Look: AgX Punchy, bright sky gradient, saturated sets (STYLE_ANIMATED).
- Water: Geometry-Nodes surfaces whose level/front/time are keyed modifier inputs (they follow a VO retime); no Scene Time, no particles (spray drops are hand-keyed objects).

## Known blocking issues (fixing in the build pass, before any preview is called clean)
1. The clean water reads too invisible (floor looks dry) → tint, ripples, foam ring at the jet impact.
2. The jet reads as a grey pipe and at f1 it points at the lens → white tapered water strands, aimed away from the camera.
3. f640–680: the camera looks straight down into the river (all-brown frame) → keep the building + river in frame.
4. The memory surge reads as flat sand and covers the tables → lower, rougher, darker water with a rolling lip so tipping tables and tumbling chairs show; no leaf "blobs" on the branches.
5. Section: arrows hidden behind the cut faces → move in front of the cut; the front part of the bank wall must be cut too (grey beam across f1740–2280); deeper soil block (no sky under the cut).
6. Pump shot (f2280) is blocked by the bank wall → film it from over the river.
7. Door leaf near the lens at f2580 → doors removed for the open ending (doorway clear).
8. End: brown water on the street after the river dropped → flood level drops below street level (river back in its bed).
9. Idle arms after the nozzle drop look stiff/away from the body → closer, bent relaxed hang + breathing.
