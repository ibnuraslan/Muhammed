# C03 "He Thought He Knew Where the Tunnel Went": scene plan (CaveWrongTurn_v001)

Board: `review/blocking_board.jpg` (20 blocking stills, 270×480, rendered from the real blocking file; frame number top-left).

## Setup
- 1080×1920, 60 fps, Cycles, ONE camera (`CAM_Film`), frames 1–2874 (47.9 s).
- Blocking timing: 2.4 words/s from 0.3 s. Each beat is keyed in its own block, so it can be retimed per beat when the VO arrives.

| Beat | Frame | Words |
|---|---|---|
| B1 | 19 | He kept crawling deeper… |
| B2 | 490 | The passage was extremely tight… |
| B3 | 636 | but he had read about it… open up |
| B4 | 1157 | Except he had taken a wrong turn |
| B5 | 1353 | This wasn't the passage… |
| B6 | 1599 | uncharted… tighter and tighter |
| B7 | 1870 | stuck upside down |
| B8 | 2066 | Rescuers spent 27 hours… |
| B9 | 2312 | They never managed to get him out |
| B10 | 2508 | After he died… sealed |
| B11 | 2729 | with him still inside |

- One world at real scale. The whole cave lies in the plane y=0 and the rock is cut there:
  - Inside the tunnel (B1–B3), the front half of the rock is present, so the passage is fully enclosed and claustrophobic.
  - At B3 the front half opens while the camera faces his profile. The camera then pulls back out of the cut face, and the cut face becomes the "map": deep terracotta, ochre and plum strata, with the passages as voids.
- Passages:
  - entrance shaft
  - main passage, then a fork
  - KNOWN branch: rises to a big open chamber (the route he believed in)
  - WRONG branch: descends, narrows into a squeeze, ends in a small pocket, then a vertical crack
- Characters:
  - caver: red cordura oversuit, yellow caving helmet with a lamp, knee pads
  - two rescuers: yellow/navy and blue/black suits, white and orange helmets
  - All are MPFB, with real MakeHuman casualsuit02 garments recoloured and solidified, and the eye fix applied.
- Logo: DA KRAS FILMS (white) on the rescuers' navy equipment case on the pocket floor, f2066–2250 (B8, before the death beat). It is never in the sealing or tragic beats.

## Beats: image, action, camera
| Beat | Frames | Image and action | Camera |
|---|---|---|---|
| B1 OPEN | 1–489 | Frame 1: headlamp in darkness, his face jammed under the low ceiling, head turned sideways, breath fogging. He army-crawls: hands plant and pull, legs frog-push, the body surges forward. | In the tunnel ahead of his face. It rises over the helmet to look along his squeezed back (f300), then **flies on down the tunnel ahead** (the through-tunnel move, f420: "where the tunnel would lead"). |
| B2 | 490–635 | Shoulders jammed between the walls, strain on his face. | Whips back to his face, low front 3/4, then close on the shoulders. |
| B3 | 636–1156 | He looks ahead, calm and confident. The front rock opens (f700). On "read about it" the white route draws from the entrance through the fork to the big chamber, which glows cyan on "open up". | Profile ECU, then a fast pull-back with a speed ramp out through the cut face to the full cross-section map (f900–1100). |
| B4 | 1157–1352 | "Wrong turn": a red ring pulses on the fork, the white route dims, and the red real route draws down the wrong branch to where he actually is. | Push toward the fork. |
| B5 | 1353–1598 | "Not the passage": he is a small figure crawling down the red branch, and the chamber glow fades out behind. | Continues pushing in along the red line to a side view of him in the cut. |
| B6 | 1599–1869 | The squeeze: ceiling on his helmet, hands clawing forward, the lamp flickers twice, strained face. | Close 3/4 front at the open cut face, slow push. |
| B7 | 1870–2065 | He tips over the lip **head-first into the crack** and wedges upside down, facing us, eyes wide. Feet kick above. | Whip down with him (speed ramp), lands on the upside-down face, then tilts up the body to the kicking boots. |
| B8 | 2066–2311 | The pocket above the crack: two rescuers sit braced and haul hand-over-hand. The blue rope runs from his ankle loop over a red pulley on a ceiling bolt through their fists (rope points are keyed to the fists every 2 frames). The logo case is at the left. | Crane up to the pocket, a wide medium of the whole rescue. |
| B9 | 2312–2507 | The bolt rips out: the pulley drops, the rope goes slack, both rescuers fall back, and his boots slide 12 cm deeper into the crack. | Push in to the boots slipping down. |
| B10 | 2508–2728 | Rescuers gone. Concrete pours from a chute and fills the shaft from the bottom up (grey plug rising in the cut). | Rises up the cut face to the surface: the sealed shaft and a granite memorial stone with a bronze plaque (generic emblem, illegible lines, no text or face). |
| B11 | 2729–2874 | The cut face again: the sealed entrance at the top and his lamp still burning, tiny, far below in the crack, dimming. | Slow pull back to the whole cross-section. It ends on a readable frame, never on black. |

## Blocking issues already found (fixing in the build pass)
- f700: the profile camera sits too close and his right arm fills the frame. Move it ahead and higher so only the face and helmet show while the front rock opens.
- f420: the fly-ahead tunnel is too dark. Add warm camera fill and the beam on the walls.
- f1–300: the helmet hides too much of the face. Lower the camera and turn the head more toward the lens. The lamp lens is now dimmer.
- Logo case: too small and partly behind Rescuer1. Frame the case large at the start of B8 (≥15 % frame width for 1.5 s).
- End (f2760): the sealed shaft and plaque read too small. Frame closer on the plaque, and fix the plaque and stone look.
- The concrete plug and chute need a cleaner pour and a lower chute.
- Map lines draw in front of the cut (y=-0.5) and hide during all close shots.

## Hands and contact plan
- Crawl hands are IK-planted palm-down on raycast floor points, with "relaxed" fingers. They never hold a prop.
- Rescuers wrap their fists on the rope. The rope passes through the curled fingers because its points are taken from the evaluated finger bones.
- Upside down: the arms reach down past his head, with palms facing the crack walls 1.5 cm off.
- Every hand gets full-res crops before delivery.
