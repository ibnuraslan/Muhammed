# C06 PenguinReturns_v001: scene plan (step 1)

Blocking timing: 2.4 words/s from 0.3 s, frames 1–2525 at 60 fps (42.1 s). Each beat is keyed in its own block
(`beats.json`) so it can be retimed to the client VO. One continuous camera (PCHIP paths, level horizon, ≤29°/frame turn).
Board: `review/blocking_board.jpg` (20 blocking stills, 270×480, real renders of the build, frame numbers below).

**Location:** one beach. The surf rocks on the left, the man's beach house and yard table up the sand, a fishing boat on the sand,
and the open sea, which the camera also goes under. **Cast:** one man (MPFB, real CC0 tee + jeans, coral-red tee), one penguin
(rigged CC-BY model, waddle and swim cycles keyed by script, oil coat as a keyed material wipe).
**Logo:** DA KRAS FILMS on the blue fish cooler (B3, about f450–550, fills about 1/3 of the frame) and on the boat hull (B4/B10).

| # | Frames | VO | Image / action | Camera |
|---|---|---|---|---|
| 1 | 1–244 | He found a penguin covered in thick black oil | **Frame 1:** a tight shot on an oil-black, glossy penguin on a surf rock. It slips and flaps its stuck flippers, waves explode on the rocks behind (spray), and oil drips. The man runs in, crouches, his hands slide onto its sides, and he lifts it to his chest (worried face). | Already pushing in at f1 (0.9 m, then 0.6 m), orbits round to reveal the man, then cranes up with the lift. |
| 2 | 244–444 | so he took it home, cleaned its feathers | Whip into the sky, then down into the yard: the penguin stands in a blue wash basin of black water. The man's hands scrub its flanks in foam (foam spray), and the oil wipes off top-down, revealing the white chest. The water clears from black to blue. | Sky whip (the relocation is hidden there), then a medium push-in to close on the chest turning white, orbiting about 40°. |
| 3 | 444–769 | and fed it until it was healthy enough to return to the ocean | His hand lifts a sardine out of the cooler (logo); the penguin looks up, snaps it and gulps with its head thrown back. Then it flaps hard and hops (healthy). | Starts on the cooler logo, rises to the snap close-up, pulls back for the flapping, then cranes up and turns to the ocean horizon. |
| 4 | 769–1069 | But when he finally released it, the penguin followed him back home | At the water line he lets go, stands, and sweeps his arm toward the sea ("go on"). He walks home; the penguin turns and waddles after him. He turns round and laughs. | From over the surf looking up the beach, then a low ground-level track behind the waddle, then a push to his laughing face. |
| 5 | 1069–1219 | Eventually it disappeared into the sea | The penguin waddles past the lens into the surf, hops and dives (splash), and is gone. | A whip round to the sea, a low follow, then the splash. |
| 6 | 1219–1444 | and he assumed that was the end of it | A sunset time-lapse (the sky goes orange, then purple). He stands alone at the water line, his face drops, and he turns and walks home with one look back. | A slow orbit from his face to his profile against the sunset. |
| 7 | 1444–1669 | Then a few months later, the same penguin returned | A time-lapse to morning. A burst of spray: the penguin shoots out of the surf toward the lens and waddles up the beach. The man's face lights up (surprise, then joy), and he crouches with open arms. | Low over the surf, the burst comes at the lens, then the camera swings round to his face with the penguin arriving. |
| 8 | 1669–1869 | And it kept coming back year after year | He waves; the penguin waddles back into the sea and dives. | Follows low behind it and **goes through the water surface with it** (through-object move #1). |
| 9 | 1869–2219 | For the next eight years, it would swim thousands of miles through the ocean | An underwater oner: the penguin torpedoes through the blue with a bubble trail, through fish schools that part, past a sea turtle, rocks and light shafts. The water colour cycles through the seasons (turquoise summer, green autumn, deep-blue winter, bright spring), and the penguin turns for home. | Chase cam with orbits: alongside, then wide and vast, then a head-on torpedo, then a chase up to the surface. |
| 10 | 2219–2525 | just to return to the man who had saved its life | It breaches in a burst of spray and waddles up the beach to the man, now older with grey hair, kneeling on the sand. He opens his arms, then rests his hand on its back, smiling. Golden light. | Exits the water with it (through-object #2), tracks low behind it, then a slow orbit round the pair. |

## Blocking faults already seen on the board (to fix in the build pass)
- The splash drops are too big (they read as white balls). They will be smaller, more of them, and shorter-lived.
- f225: the lift. The man's right arm goes over his head instead of under the penguin, so the hold needs re-solving through the whole lift.
- f1060, f1640: the arms cross in the "open arms" and laugh poses (the side sign is wrong). Fix: hands on his knees for the laugh, and open arms on the correct sides.
- The shore water rides up onto the sand where he kneels (B4). The sea level and wave height near the shore will come down.
- The grey hair at the end reads as a cap. It needs a mid-grey with the strand texture, not white.
- Underwater needs more depth: stronger blue haze, caustic light on the sand, denser schools.
- Every hand contact (the lift, the scrub, the fish pinch, the hand on its back) gets full-resolution crops before the preview.
