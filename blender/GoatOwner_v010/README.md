# GoatOwner_v010: the from-scratch rebuild (batch 1, film 32)

**Status: ON HOLD.** My own watch of `review/preview.mp4` (the preview of this exact file) passes the film except for the ending crouch. There, two faults from the client's reject list are still visible (see "Known open faults"). Watch `review/preview.mp4` before this file goes to the client.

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

## Known open faults (found by my watch and by a fresh harsh reviewer)
1. **f1650–1793, the ending crouch:**
   - Her left sleeve shows a dark gap at the shoulder while the arm is raised to the goat's back.
   - Her left hand rests with its fingers pointing up, not flat on the goat.
   - Fix next round: lower the hand to the goat's shoulder, so the arm and sleeve stay down, with a flat palm.
2. **f501–640:** the goat close-up has no owner in frame for about 2.3 s. The goat moves (head shakes, stamps) and the camera keeps moving.
3. **Minor, from the audit:**
   - f989: one in-view step of the goat on the treads.
   - f999 and f1059: a toe 1.6–3 cm into a tread.
   - f793–1083: his hands clutching his belly touch the shirt surface. The fingers rest on the shirt; this is intended contact, and its depth is under 1 cm.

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
  | f20 | 38.5 s |
  | f790 | 28.4 s |
  | f1760 | 57.1 s |

  All are under the 120 s limit, and none is black, empty or pink.
