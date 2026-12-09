# C23 — He Survived 133 Days At Sea By Turning Everything Into Bait — scene plan

Folder `blender/Raft133Days_v001/` · 1080×1920 · 60 fps · Cycles · ONE continuous camera · frames **1–3324** (55.4 s).
Blocking timing = 2.4 words/s from 0.3 s (129 words); beat frame = `1 + round(t × 60)`. Every beat is keyed in its own
block so it can be retimed per beat when the client VO arrives (`beats.json`).

## Cast, set and assets
- **Sailor** (MPFB, young Asian male, sunburnt SSS skin, wet eyes with catchlight, short messy hair, torn faded T-shirt + rolled
  work trousers, barefoot). Same clothes all film (a little cleaner in the night flashback = same costume).
- **Rescuer** (MPFB, fisherman, yellow oilskin jacket) only in the last beat, leaning over the bow rail.
- **Raft**: 2×2.4 m plank raft built from Poly Haven *weathered_planks* PBR, lashed barrels, a short mast with a canvas
  sun-shade (*fabric_pattern_07*), a drying line, a wooden supply crate (**DA KRAS FILMS logo stencilled on it**), the water tin.
- **Sea**: displaced ocean (Ocean modifier, keyed time, foam), deep blue PBR water, Poly Haven sky HDRI + sun; underwater:
  blue absorption gradient, emissive light-shaft cards, drifting particles (no murk, subject always in frame).
- **Real models (CC-BY, Sketchfab/Objaverse):** great white shark with *Swimming* + *Biting* rig actions (LasquetiSpice),
  tuna with swim rig (GoldenZtuff), small seabass (Sibience), seagull (Bwinji Shamutete, wings rigged by us), vintage
  flashlight (Tuuttipingu), jerry can (Caboose3d), cargo ship (hungry_drifter), torpedo (Kannamiya Systems),
  fishing boat (masterjack20). Credits go in CREDITS.md.

## Quality-bar settings (client QUALITY BAR)
- Macros dominate; DOF keyed to a focus empty that tracks the acting subject. **f/2.8–4 on mids, f/5.6–8 on true macros**
  (LESSONS: f/5.6 at 15 cm read as blur, so the subject plane stays sharp while the background goes to bokeh).
- SSS skin, PBR wood/metal/fabric/water, warm sun key + strong cool rim + coloured fill; underwater light shafts.
- Motion blur ON (shutter 0.35), speed ramps on the fish strike, the shark lunge and the torpedo hit.
- AgX Punchy, deep saturated blues, bright readable faces (STYLE_ANIMATED).

## Beats (frames at 2.4 w/s)
| # | Frames | VO | Image + ACTION | Camera |
|---|---|---|---|---|
| 1 | 1–218 | "He pulled the spring out of his flashlight," | **OPEN in motion**: extreme macro, sunburnt fingers already wrenching the torch end-cap off; the spring *twangs* out in a burst of rust flecks. Behind it, out of focus, his gaunt desperate face. | Macro orbit around the hands 30°, push in as the spring pops; rack to his eyes at f150. |
| 2 | 219–468 | "bent it into a fishing hook, and used it to" | Thumb + index of both hands pinch the straightened wire and bend the barb; strain in his face (brows down, jaw set). He ties it to a cord and **flicks it overboard**. | Orbit from hands up to face, then whip with the hook as it flies off the raft edge. |
| 3 | 469–568 | "catch a small fish." | **Camera dives THROUGH the water surface** with the hook (through-object move #1). Underwater: shafts of sun, the hook sinks, a small silver fish darts in and bites; line snaps taut. | Follow the hook down, crash-zoom on the bite. |
| 4 | 569–868 | "Then he used that fish as bait to catch a larger one," | The small fish now hangs as bait; a big tuna **explodes out of the blue at the lens**, jaws open, strikes (speed ramp to 25 %, then snap back). Line jerks upward. | Rise with the tuna and **burst back through the surface** in spray; above: he hauls hand-over-hand (rope in fists), tuna flops on the deck. |
| 5 | 869–1168 | "cut the bigger fish into strips, and dried the meat in the sun." | Macro: one palm flat on the tuna, the other draws a jagged tin-lid blade; a red strip peels away. He hangs strips on the drying line; heat shimmer, sun flare behind. | Low push along the deck to the knife, then crane up the drying line into the sun. |
| 6 | 1169–1493 | "The smell attracted a bird, which gave him another source of food." | A gull wheels in from the sky, lands on the raft edge, pecks a strip. He **lunges** and seizes it with both hands round its body (wings flapping). | Tilt up to the gull, follow its dive; whip to his lunge, close on hands + bird + his fierce face. |
| 7 | 1494–1868 | "He even used bait to catch a shark, but when he dragged it onto the raft," | **Under again (through-surface #2)**: bait drifts; a great white rises from the deep, bites (Biting action), the raft silhouette above. Above: he heaves; the 2 m shark slides up over the deck edge, thrashing, spray. | Dive, look up at the raft from below, rise with the shark; low deck-level dolly. |
| 8 | 1869–1993 | "the shark attacked him." | The shark whips round and snaps at his leg; he falls back on his elbows. Terror close-up (eyes wide, mouth open). Speed ramp on the snap. | Low fast push-in between the jaws and his face (empty space only). |
| 9 | 1994–2343 | "So he grabbed his water container, beat it to death, and ate that too." | He grabs the water tin by its handle, swings it overhead (below the hair line at grip) and smashes it on the shark's head three times: water spray, droplets, motion blur. The shark goes still. Then he sits chewing a strip, exhausted relief. | Orbit 120° around the blows, then a slow push to his chewing face. |
| 10 | 2344–2693 | "His ship had been torpedoed, leaving him alone on a raft with almost nothing." | **Flashback**: the camera rises off his face into the sky, the sky turns to night with stars; dive to the sea: a torpedo streaks under the surface toward a cargo ship, **fireball** lights the sea, the ship lists and burns; pull back to the tiny raft in the foreground, him alone, holding only the torch and the water tin. | Crane up → night whip across sky → surface-skim chase behind the torpedo → pull back to raft. |
| 11 | 2694–2963 | "But by repeatedly turning one catch into bait for the next..." | **Time-lapse** in one orbit: sun and moon sweep across, clouds race; fish after fish swung aboard, strips multiply on the line, he grows thinner; tally marks multiply on a plank. | Continuous 360° orbit around the raft with speed ramps. |
| 12 | 2964–3324 | "he managed to survive 133 days at sea before he was finally rescued." | Macro on the plank: his fingernail scratches the last tally mark (**133 marks in groups of five**, no digits). A shadow falls: the **bow of a fishing boat looms** over the raft, a rescuer in yellow oilskin leans over the rail and reaches down; the sailor reaches up, hands clasp. End: crane up, boat beside the raft, **DA KRAS FILMS logo on the boat bow**. | Macro → tilt up the bow → crane up and back. |

## Logo
1. The supply crate on the raft (frames ~900–1160, front-on, ≥1.5 s).
2. The rescue boat's bow (frames ~3180–3324). Never on the shark kill or the flashback.

## Risk list and how it is staged (LESSONS)
- Hands: the spring/hook macro, the rope haul, the knife, the gull grab, the tin grip and the final hand-clasp. Fingers are set
  bone by bone from `hand_poses` presets, props are Child Of the hand bone with no gap, every grip is checked in full-res crops.
  If one fails after one retry it is re-staged (hands framed out, object only).
- The shark and the gull are real models; nothing crosses his body (the snap stops 15 cm short of the leg).
- No camera through bodies, the canvas or the mast; through-moves go only through the water surface (camera never sits in the
  surface for more than 2 frames, no murky frames).
- No on-screen text: the day count is shown by scratched tally marks only.

## Blocking board (`review/blocking_board.jpg`, 270×480, frames 60 · 300 · 534 · 822 · 925 · 1406 · 1669 · 1944 · 2144 · 2480 · 2800 · 3215)
First blocking pass of the whole film: the camera path, every beat's action and all assets are in.
Known blocking faults (fixing now, before the preview):
- 60/300 opening macro: the forearms cross in front of the lens and the torch is hidden. The hands and torch are being re-staged lower and to the side.
- 822 the tuna strike is too close and blurred (the camera is pulled back). 925 the tuna lies belly-to-camera and reads pale (turn it so the blue back shows).
- 1406 the hands don't wrap the gull yet. 2144 the water tin isn't in his hand yet (the grip bake is being fixed).
- 2480 the explosion is blown out white (lower the fire emission, darker night sea).
