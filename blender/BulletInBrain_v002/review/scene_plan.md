# C11 — The Bullet Stayed In His Brain For 30 Years: scene plan (v001)

Folder `blender/BulletInBrain_v001/`, branch `claude/batch3-c11-bullet-in-brain`.
1080×1920, 60 fps, Cycles, ONE camera. Blocked at 2.4 words/s from 0.3 s (100 words → last word ends 41.97 s, END frame **2550**).
Every beat is keyed in its own frame block so it can be retimed per beat when the client VO arrives.

## Cast and sets (fewest bodies and hands)
- **Soldier** (one MPFB model, the whole film): dark-blue period wool jacket over dark trousers (real MakeHuman garments, tinted),
  short dark hair. Right eye = the lost eye: lid closed, clean dark-plum bruise, no wound. Left eye = swollen lid (puffy, plum tint).
  He ages in the last act on the same model (MPFB old-skin blend, sag shape key, hair and brows grey; shirt and cardigan swap behind a flash).
- **Two field doctors** (MPFB): one in a cream shirt and dark waistcoat, one in a dark frock-style suit. No hand contact with anything.
- **X-RAY island**: a real CC-BY skull (Ruslan Gadzhiev) and brain (AH), glossy cream bone and pink brain, the skull cap removed as a
  clean horizontal anatomy cutaway (the brain cut face shows). Solid, never see-through. A glowing x-ray-blue gradient backdrop.
- **Night forest** (CC-BY pines), blue moonlight, orange explosion light; the canvas **field-hospital tent** in a clearing at the forest edge.
- **His home, 30 years later**: saturated teal room, a deep-red tufted armchair (CC-BY), side table, warm window time-lapse light.
- Scene changes happen inside the moving camera through a light that fills the frame for ≤ 0.2 s (an explosion flash, the x-ray
  lightbox, the window sun), as in the approved EscapeArtist v011.

## Beats (frames at 60 fps; VO words in quotes)
| # | Frames | VO | Exact image | Action | Camera |
|---|---|---|---|---|---|
| 1 | 1–193 | "The bullet struck him in the face," | **Frame 1, already moving:** a spinning lead Minié bullet fills ⅓ of the frame, 15 cm from the skull's right cheekbone, glowing heat trail behind it, x-ray-blue backdrop. | Bullet-time: the bullet creeps in (speed ramp), then SNAPS into the cheekbone at f170: cream bone chips burst out, orange crack lines race across the zygoma, the skull whips back 12°. | Tracks alongside the bullet, then swings to a front ¾ on impact. |
| 2 | 194–493 | "hit the bone hard enough to knock one of his eyes out," | The skull from the front ¾, cracks glowing. | The impact wave reaches the orbit: the right eyeball (clean white, blue iris, no blood) is punched out of its socket and tumbles down past the jaw out of frame at "knock one of his eyes out" (f344–470). Bone dust drifts. | Fast orbit from the front to the right profile, pushing in to the empty orbit. |
| 3 | 494–668 | "then buried itself deep inside his brain." | Looking down into the open cranium at the pink brain cut face. | A red-hot channel ploughs across the brain from the front, the brain jolts (wobble), the bullet comes to rest half-buried, pulsing red; a shock ring. | Crane up over the cranium and push down into the lodged bullet (f8 depth of field, sharp). Flash: the bullet's red pulse becomes a white explosion flash (f664–672). |
| 4 | 669–818 | "With his remaining eye swelling shut," | **Night forest, his face in close-up** (bruised closed right eye, swollen left lid, sweat-free, clean), explosions behind him. | His left eye sags shut; he panics, stumbles against the dark; an explosion lights the trees orange behind him, dirt and needles rain down. | Starts on his face (eye line), drifting back. |
| 5 | 819–1143 | "he had to hold it open just to see while escaping enemy lines." | Close-up: his left hand comes up; the index fingertip lifts the swollen upper lid at the brow (one clean fingertip contact, thumb on the cheekbone); the eye opens and darts. | Then he staggers forward through the pines, the hand still holding the eye open, the other arm swinging; flares drift overhead, tracers streak past, two more fireballs behind; he ducks under a low branch. | Backward tracking in front of him at chest height (face always lit by a cool key + orange rim), then rises over him and **flies THROUGH the open door of the glowing field-hospital tent** ahead of him (through-object move, ≥ 0.6 m clearance). |
| 6 | 1144–1643 | "When he finally reached a hospital, doctors decided not to operate because they believed removing the bullet would kill him." | Inside the tent: lanterns, a lightbox on a stand with HIS x-ray (the skull + bullet from beat 3) fills ⅓ of the frame; two doctors study it. **DA KRAS FILMS** stencilled on a medical supply crate in the foreground (readable ≥ 1.5 s). | Doctor 1 points at the bullet on the film (no contact), both look at each other and shake their heads; Doctor 2 waves the surgical tray away without touching it and turns to the soldier. A shell lands outside: the tent shudders, lanterns swing, dust sifts down. The soldier sits on a crate, his left hand on his knee, looking up at them. | Orbit from the x-ray past the doctors' faces to the seated soldier (face in frame on every beat). |
| 7 | 1644–1868 | "But he survived with it still inside his head." | His face, close: he exhales, a small relieved half-smile, the bruise. | He breathes out, nods, looks to the lantern. | Push-in to his face; the lantern flares → flash → X-RAY island at the same framing (skull where his head was). |
| 8 | 1869–2130 | "And over the next 30 years, tiny pieces of metal slowly worked their way out through the wound," | The skull and brain cutaway with the bullet lodged. | Time-lapse in x-ray: the backdrop light cycles day/night fast; tiny metal flakes break off the bullet and drift up through the brain to the forehead, the bullet shrinks a little each cycle. | Slow orbit and rise to the forehead. Flash (window sun) → home. |
| 9 | 2131–2318 | "...through the wound," (cont.) | His home: he sits in the red armchair. | Time-lapse continues: the window light sweeps day/night, his hair and brows grey, the skin ages, he rocks and shifts. | Slow arc round the armchair to his face. |
| 10 | 2319–2550 | "eventually leaving a bullet-shaped hole in his forehead." | **END:** the old man lifts his right index finger and touches a small, healed, bullet-shaped scar in the centre of his forehead (tasteful, smooth pink scar, no blood). | He touches it, traces it, and lowers the hand with a slow nod. | Slow push-in to his face and the scar; ends on a held close-up (still moving). |

## Hand contacts (only two, both required by the brief)
1. Beat 5: left index fingertip on the swollen upper lid / brow (point pose set per bone, no IK fingers), thumb resting on the cheekbone.
2. Beat 10: right index fingertip on the forehead scar.
Doctors only point and gesture in open air. Everything is checked in full-res 1080×1920 crops.

## Logo
DA KRAS FILMS stencilled (white logo) on the front of a dark-green wooden medical supply crate in the tent, facing the camera in beat 6 (about f1200–1330).

## Board
`review/board_blocking.jpg`: one 270×480 blocking still per beat at the frames above.

## Blocking board status (first pass, frames stamped)
Known fixes already queued from my own look at the board (not yet done):
- f1–150 bullet-time: re-aim the tracking camera so the bullet AND the skull's cheek are both in frame; drop the pink glow shell (use a thin heat trail).
- f560–668: pull the camera back from the brain cut face (grid stair-steps visible at macro), smoother cut edge.
- f826–1150: move the fingertip from the temple onto the upper lid so it clearly reads as "holding the eye open".
- f1195–1300: the logo crate re-placed against the east wall facing the doorway (seen whole at ~1.4 m, no crate stacked on it).
- f1360–1480: camera beside the lightbox so the doctors' faces show while they shake their heads.
- f2366–2470: the forehead scar decal is not following the head yet (visibility bug), so the touch misses; fixing.
