# GoatOwner_v010: the from-scratch rebuild (batch 1, film 32)

**Status: round 3 (client-approved fixes) done, for the client's review.** `review/preview.mp4` is the preview of this exact file, and I watched it start to finish.

One owner, one goat and one rescuer, filmed with one continuous camera. Built to the client's VO word timestamps from the start (the v009 recording), frames **1–1793** at 60 fps. The render sheet is `SETTINGS.md`; credits are in `CREDITS.md` (CC-BY credit block ready to paste). The scripts are in `scripts/`: 00/00b shirt textures, 01 build, 02 animate, 03 package, 04 render check, and `check_v010.py` (audits).

## The film
- **1–472:** He threatens the goat with a stick and strikes the dirt beside it (never the animal). The goat cowers and backs away. He points at the yard it should guard. The camera cranes up and the sun swings round: "a long time".
- **473–640:** A close front three-quarter view of the goat: head lowered, horns forward, head shakes, stamping.
- **641–907:** A slow-motion charge seen from the side. It rears into his belly twice (f790, f856) with dust. He doubles over and drops the stick, which lands flat in the dirt.
- **908–1158:** He staggers up the porch steps clutching his stomach while the goat chases him. It rams him at the open porch edge; he teeters and falls.
- **1159–1343:** He lands and lies still with his eyes closed. The camera cranes up over him.
- **1344–1793:** The rescuer leads the goat on a rope (to its collar) past the porch, under the DA KRAS FILMS gate sign, into the green pasture. She crouches and strokes it.

## Client lessons applied
- **Clothing:** real CC0 MakeHuman garments (shirt and jeans, T-shirt and jeans), given thickness, with the body hidden by MPFB delete groups.
- **Models:** one model per character for the whole film, and one goat.
- **Stick:** held in the fist (Child Of the wrist) and released once (f792). Its strikes touch the dirt (real contact), far from the goat.
- **Audits on every 2nd frame:**
  - the goat and the people never intersect (a contact separator on the rams)
  - the stick never goes through his body, head or hair, or through the goat
  - hooves stay off the tread edges
  - the rope is kept outside the goat
  - exactly one visible instance of each story object
- **Faces:** an eye fix and a camera catchlight. He has an angry face, then pain, then closed eyes; she has a warm smile.
- **No hats.** There are no crowds and no balloon sleeves (sleeves are MakeHuman garments).

## Round 3 (client-approved via the director)
- **Ending crouch (f1600–1793):** her left hand now rests on the goat's shoulder and neck. Her arm stays low, so the sleeve stays down and shows no dark gap (checked on the full-resolution f1760).
- **The goat close-up (f501–640):** it is now a side two-shot. The goat is in profile with its face visible, and the owner is in frame the whole time as he walks off and comes back.

## Remaining minor items (audit)
- **f1635–1793:** her left fingertips touch the goat's fur at the far side of its neck, mostly hidden behind its head. This is contact, not a hand through the body.
- **f989:** one in-view step of the goat on the treads.
- **f999 and f1059:** a toe 1.6–3 cm into a tread.
- **f793–1083:** his hands clutching his belly touch the shirt surface. This is intended contact.

## Logo
DA KRAS FILMS appears in two places:
- the board over the sanctuary gate, which reads in full from about f1430 to f1640 (3.5 s)
- the print on her T-shirt, from about f1480 to f1793

## Render check: PASS
On the exact file `GoatOwner_v010_60fps.blend` (71 MB), opened with `blender --factory-startup -b`:
- No linked libraries, no unpacked or missing images, and the VO sound is packed.
- No drivers and no Python texts. There are no errors or warnings, apart from one Blender deprecation notice from the check script itself.
- Camera `CAM_Film`, 1080×1920 at 100 %, 60 fps, frames 1–1793, PNG output to `//render/GoatOwner_v010_####.png`, and the VO strip at frame 1.
- Test frames rendered at full resolution (24 adaptive samples with OIDN) on a 4-core CPU with no GPU:

  | Frame | Time |
  |---|---|
  | f20 | 38.2 s |
  | f575 | 29.2 s |
  | f1760 | 56.5 s |

  All are under the 120 s limit, and none is black, empty or pink.
