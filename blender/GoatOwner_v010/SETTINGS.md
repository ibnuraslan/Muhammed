# GoatOwner_v010: farm render sheet

| Item | Value |
|---|---|
| File | `GoatOwner_v010_60fps.blend`, about 71 MB, compressed. Everything is packed, including the VO. No linked libraries, no drivers, no Python. Textures 1K, the logo T-shirt print 2K. Stored as a regular git file (no LFS). |
| Blender | 5.2.2 (opens with `--factory-startup`, no add-ons needed; MPFB2 was used only to build the people) |
| Engine | Cycles. Device saved as CPU; GPU also works. |
| Resolution | 1080 × 1920 at 100 % |
| Frame rate | 60 fps (fps_base 1.0) |
| Frame range | **1–1793**, step 1 (29.9 s). Built to the client's VO word timestamps from the start: no retime. |
| Camera | One camera, `CAM_Film`, keyed on every frame: **one continuous move, no cuts, no markers**. DOF off. |
| Samples | 24 max, adaptive sampling on (min 8, noise threshold 0.05) |
| Denoising | OpenImageDenoise |
| Light paths | Max 4, diffuse 2, glossy 2, transmission 4, transparent 12. Caustics off. Persistent data on. Simplify: subdivision 2, texture limit 2048. |
| Motion blur | Off |
| Colour | AgX, look "AgX - Punchy" |
| Output | PNG, RGB, 8-bit, to `//render/GoatOwner_v010_####.png` |
| Audio | `GoatOwner_v010_VO.mp3` (the client's VO, 29.3 s) is packed as the sound strip `VO` at frame 1, and sits next to the .blend for encoding. |
| Caches / sims | None. Grass is hair particles (instanced Poly Haven grass, no cache). All motion is keyframes. |
| Animated visibility | The rescuer, her clothes and the rope are hidden (keyed) until frame 1276, while the camera looks elsewhere. |

## The one move (VO beats)
| Frames | VO | What the camera sees |
|---|---|---|
| 1–136 | "The owner beat his goat with sticks" | Over the cowering goat toward him: he winds up and strikes the dirt beside it; it flinches back. |
| 137–330 | "trying to make it aggressive … guard his property" | In on the tense goat (head low, hoof stamps); he points at the yard, threatens again. |
| 331–472 | "This went on for a long time" | Crane up and orbit while the sun swings round (shadows sweep); more threats. |
| 473–640 | "But one day, the goat had had enough" | Close front 3/4 on the goat: lowered horns, stamping; he walks off and comes back with the stick raised. |
| 641–845 | "It charged and rammed its sharp horns straight into him" | Slow-motion charge seen from the side; it rears into his belly (790), dust; he doubles over and drops the stick. |
| 846–907 | "Twice." | The second ram (856). |
| 908–1085 | "He stumbled away, but the goat chased him onto the porch" | He staggers to the porch clutching his stomach, up the steps; the goat chases him. |
| 1086–1158 | "and knocked him off" | Side-on: the goat rams him at the open porch edge; he teeters and falls. |
| 1159–1343 | "He hit the ground hard and died within minutes" | He lands (1167) and lies still, eyes closed; the camera cranes up over him and turns. |
| 1344–1520 | "When his body was found, the goat was captured" | A rescuer leads the goat away on a rope, past the porch, toward the pasture gate. |
| 1521–1793 | "But instead of being put down, it was rescued and given a new home" | Under the DA KRAS FILMS sign into the green pasture; she crouches and strokes the goat. |

## Logo
DA KRAS FILMS, two placements: the painted board over the sanctuary gate reads in full at about **f1430–1640** (3.5 s), and the print on the rescuer's T-shirt faces the camera at **f1480–1793**.

## Suggested test frames
- **20**: the owner, the stick and the goat
- **790**: the first ram
- **1110**: the knock-off at the porch edge
- **1480**: the rescuer and the goat under the logo sign
- **1760**: the ending

## Measured render time
See the README "Render check: PASS" block (full resolution, 4-core CPU, no GPU).
