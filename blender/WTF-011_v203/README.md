# WTF-011_v203: He Built a Secret Apartment Under Their House
Vertical 1080x1920, 60 fps, Cycles, one continuous camera, timed to the client VO (34.69 s). Built from the director plan
`blender/director/plans/WTF-011_PLAN.md` (audit PASS).

## Story on screen (film frames)
| Frames | VO | Picture |
|---|---|---|
| 1-57 | "A neighbor spotted" | Hook: OLDER (the neighbour) at his side fence, 3/4 close-up, eyes widen |
| 58-179 | "a man sneaking underneath a family's house" | Whip to the yellow house: MAIN sneaks along the facade, pushes the hatch in and ducks under; crane up to the kid's drawing in the window |
| 180-323 | "and immediately called the police" | OLDER lifts his phone to his ear (call icon), red/blue police light washes over him |
| 324-486 | "When officers forced open the door beneath the house" | Low push to the hatch, flashlight beams, it shudders twice and bursts in; the camera goes through the opening |
| 487-714 | "they found a man standing inside what looked like a small apartment" | MAIN frozen in the beams, hands half-raised; arc back to reveal the den |
| 715-1068 | "multiple televisions, gaming consoles, a kitchen, and even lights hanging from the ceiling" | TVs click on one by one, console LEDs, the kitchenette (stove coil), the hanging bulbs |
| 1069-1344 | "all powered by electricity the family upstairs was unknowingly paying for" | Energy pulses along the orange cable up the wall to the family's socket; WOMAN upstairs frowns at the electricity bill |
| 1345-1611 | "He was living so close to them that he could hear their private conversations through the floor" | Cross-section: her steps on the boards above his upturned face; she talks, cyan rings travel down through the floor to him |
| 1612-1759 | "And by the time police discovered him" | The hatch bursts again, he spins round with his hands up |
| 1760-1968 | "the parents and their little daughter had been living directly above this stranger" | The crayon family drawing; the full dollhouse wide with a glowing plumb line from her down to him |
| 1969-2172 | "for nearly three months" + tail | His wall calendar fills with red Xs; the DA KRAS FILMS box |

Cast: MAIN (squatter, lead), OLDER (neighbour), WOMAN (mother). Highlight outlines on the hatch, drawing, phone, TVs, consoles,
kitchen, bulbs, cable, bill, floor, family drawing and calendar.

## Files
- `WTF-011_v203_60fps.blend.part0/.part1` + `.sha256`: `cat` the parts to get the packed `.blend` (177.9 MB). See SETTINGS.md.
- `WTF-011_v203_VO.mp3`, `scripts/` (build: `blender -b --factory-startup --python scripts/film.py -- OUT.blend`), CREDITS.md, STATUS.md.
- `render_range.sh` + `RENDER_READY.md`: split preview render. `scripts/assemble_wtf.sh`: segments -> preview with captions + SFX.

## Render check
- Opens with `--factory-startup`, no missing files, all images and the VO packed, frames 1-2172, 60 fps, 1080x1920, camera FilmCam.
- Limb checks (rig_limb_check.py, every 10th frame, on camera): MAIN 0, OLDER 0, WOMAN 0.
