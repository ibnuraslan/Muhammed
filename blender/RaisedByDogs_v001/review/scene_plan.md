# C05 "The Girl Who Lived With Dogs": scene plan (step 1)

Folder `blender/RaisedByDogs_v001/`, branch `claude/batch3-c05-raised-by-dogs`.
1080×1920, 60 fps, Cycles, one continuous camera, AgX Punchy, deep saturated colour.
**Provisional timing**: no VO yet, so every beat is blocked at 2.4 words/s from 0.3 s (`scripts/vo_words.json`,
`beats.json`, frame = 1 + round(t × 60)). The end is f2902 (48.4 s). Each beat is keyed in its own block so it can be
re-cut to the client's VO beat by beat. Character animation will be extended at 1× speed, never stretched.

Board: `review/board_blocking.jpg` (270×480 blocking stills, two per beat, with the frame number burned in).

## Cast and sets (one model per character)
| Who | Model | Wardrobe (real CC0 MakeHuman garments, solid) |
|---|---|---|
| **The girl** | MPFB girl, about 11 years old. In the flashback the rig is scaled to 0.80, and she grows to 1.0 during the time-lapse | B2–B7: the green jacket + jeans (her "thin coat"), slowly fading and dirtying over the 5 years (shader blend, motivated by the time-lapse). Long messy brown hair. B8: clean striped blouse + skirt, hair in a ponytail (the swap happens inside the headlight flash) |
| **The pack** | 4 dogs, one rigged PitBull model (Joseph AYYAD, CC-BY: 8 clips: bark, run, walk, eat, idle, sit) recoloured black, fawn, brindle and white-patched. The jaw opens and bares the teeth (the teeth were refitted into the mouth) | — |
| **Rescuer 1** (man) and **Rescuer 2** (woman) | MPFB adults | Hi-vis orange jackets with reflective stripes, jeans. One flashlight each in the night beats |

Sets:
- **The kennel compound** (one set, used in every era): a weathered wooden shed (the kennel, low door hole) with straw inside,
  a chain-link dog run in the snow, pines and one leafy tree behind (the season clock), snow banks, and a track where
  the rescue van parks.
- **The rescue van**: a white van with the **DA KRAS FILMS logo on the driver door**.
- **The clean room**: teal walls, warm wooden table and chairs, window light, plate, glass of milk, a mug with the logo.

Colour: night beats are saturated blue with warm flashlight and headlight pools on the faces. The time-lapse runs
through vivid green summer, orange autumn and white winter under a cyan sky. The room is teal and warm wood.

## Beats (provisional frames)
| Beat | Frames | VO | Image and action | Camera |
|---|---|---|---|---|
| **B1 Found** | 1–368 | "When rescuers finally found her... she barked, growled, and moved around on all fours." | **Frame 1, already moving:** inside the dark kennel, flashlight beams sweep across the straw and **the girl lunges on all fours straight at the lens, barking** (jaw wide, brows down). Two dogs flank her, snarling with bared teeth. She drives us back out of the door hole, crawls out after us into the snow growling, and circles on all fours with the dogs at her flanks. Snow kicks up from her hands. | Starts low (0.45 m) inside the doorway, **reverse dolly out THROUGH the kennel door** (through-object move), drops to ground level and orbits her as she circles. At f340–368 a flashlight beam swings into the lens and whites out the frame (scene change) |
| **B2 Cold** | 369–718 | "Years earlier, she had crawled into a dog kennel trying to escape the cold." | The same compound years earlier, in a night blizzard. The small girl (scale 0.8) in the thin jacket staggers through deep snow, arms wrapped around herself, shivering, snow streaking past. At "crawled" she drops to hands and knees and **crawls in through the door hole**. Inside, the black dog lifts its head and sniffs her. She curls up in the straw and the dog lies down and curls around her; her shivering slows and her eyes close. | Out of the white: a tracking shot beside her at her height, then the camera **follows her in through the door hole** (second through-object move), settling into a close two-shot of her face against the dog's chest |
| **B3 Stayed** | 719–1043 | "But instead of leaving... she stayed with the dogs for around five years." | Morning light through the slats; she opens her eyes and stays. Then a **time-lapse in one shot**: the sun races, the snow melts into green grass, the tree goes green → orange → bare → snow again, twice over five years. **She grows (scale 0.8 → 1.0)** while running on all fours around the run with the pack. Her jacket fades. | Pulls back out of the kennel door and **cranes up into a fast high orbit** over the run while the seasons cycle; it lands back at dog height in the final winter on "five years" |
| **B4 Copy** | 1044–1418 | "She began copying the animals around her until she stopped behaving like a normal child." | Bright winter day, cyan sky. The fawn dog lifts its head and barks; **she copies it**: head up, she barks back. The dog sniffs the snow; she sniffs the snow beside it. On "stopped behaving like a normal child" she **shakes her head like a dog**, hair flying, and growls. | A medium orbit at her height around the pair (girl and dog both in frame), then a fast push-in to her face on "normal child" |
| **B5 Eat** | 1419–1818 | "She would eat like them, pant, lick herself, and had lost the ability to properly speak." | Two steel bowls in the snow. The dog eats from one. **She drops her face into the other bowl and eats with no hands** (palms flat on the snow either side), and kibble scatters. She lifts her head **panting** (mouth open, tongue out, chest heaving), the dog panting beside her. **She licks the back of her wrist** like a dog grooming (tasteful, short). On "lost the ability to properly speak" she tries to form a word: her lips work, only a hoarse growl comes, and she frowns in frustration. | A low macro on the bowls (f/8), rising to a close-up on her face. **The light turns to dusk and then night** across the beat |
| **B6 Protect** | 1819–2143 | "And when authorities tried to take her away... the dogs aggressively protected her." | Headlights sweep across her face and she snaps her head toward them. The white rescue van has parked outside the run. **The DA KRAS FILMS logo on its driver door reads in full for at least 1.5 s** (about f1850–1960). The two rescuers in hi-vis jackets come through the gate with flashlights. Rescuer 1 reaches out an open hand. **The four dogs rush in and form a ring around her**, barking with teeth bared. One lunges at Rescuer 1, who steps back with his hands raised. | **Whip-pan** from her face to the van, tracking past the logo door, then a low, fast dolly between the dogs. **Speed ramp**: the lunge plays in slow motion, then snaps back to speed |
| **B7 Lure** | 2144–2493 | "They eventually had to lure the pack away with food just to reach her." | Rescuer 2 holds a raw meat chunk in her hand and **throws it** in an arc to the far corner. It lands on the snow and the **pack sprints after it**. The girl is alone. Rescuer 1 kneels slowly, a blanket over his forearm, and holds out his open hand; she sniffs it like a dog, hesitant, ready to bolt. | Follows the meat's arc, whips with the running dogs, then swings back and pushes in low on the girl and the outstretched hand (no contact). Ends on the van's headlights flaring into the lens (scene change) |
| **B8 Society** | 2494–2902 | "She was brought back into society... but some of those behaviours never completely disappeared." | Out of the white: a bright, clean room. She sits at a wooden table, clean, hair in a ponytail, in a striped blouse, hands resting on the table by a plate and a glass of milk. A mug with the **DA KRAS FILMS** logo stands on the table (second placement). On "but some of those behaviours" **she stops, tilts her head like a dog, and sniffs the air** in short dog sniffs, eyes narrowing; then she leans down and sniffs the plate with no hands, and looks up at us. | Pulls back to reveal the room, holds, then a **slow push-in** to her face for the end. The camera keeps moving (no static hold over 1 s) |

## Through-object, speed ramp and scale checklist
- Through-object moves: out through the kennel door (B1), in through the door hole behind her (B2), and back out of the door into the crane (B3).
- Speed ramp: the dog lunge in B6. The camera's own ramp lands on "protected".
- Physics and particles: falling snow everywhere outdoors, snow puffs from hands and paws, kibble scatter, the meat's arc and landing puff, breath vapour on the night beats. Everything is hand-keyed or a simple particle system, with no pop-in.
- Faces act in every close-up: barking and snarling (B1), shivering then calm (B2), barking and copying (B4), panting and frustrated (B5), fear of the rescuers (B6), wary sniff (B7), the head tilt and sniff (B8).

## Contact plan (fewest hand contacts)
- The girl's hands are flat on the ground in every all-fours beat, placed by IK on the snow or straw surface. One hand-to-mouth moment (the wrist lick in B5), checked in full-resolution crops.
- The flashlights are held by the rescuers with a Child Of grip, only in wide or medium shots. The throw grip on the meat is a hand-keyed wrap with a release frame; the meat lands exactly on the snow.
- The blanket lies over Rescuer 1's forearm (Child Of the forearm), not gripped. The offered hand never touches her.
- In B8 her hands rest on the tabletop (raycast + 5 mm). She uses no cutlery.

## Assets (credits in CREDITS.md)
CC-BY (Sketchfab): PitBull (Joseph AYYAD), Old Wooden Shed (donnichols), European Delivery Van (Evan Hiltz),
Dog Bowl (Zambur), Old wooden table and chair (MaX3Dd), Flashlight (MAR.COS.), Meat piece raw (Phoenix_Connor),
Pine_Tree (JAdams), Trees low-Poly (Sereib), Chain Link Fence Low Poly (Kain Hunter).
CC0: MPFB / MakeHuman characters and garments.

## Blocking board status (first blocking pass, rendered from the real build at 8 spp)
`review/board_blocking.jpg`: 18 stills, two per beat, frame numbers burned in. Stills marked * are known blocking problems
that are already being fixed in the build pass:
- f700/f760 (curled in the kennel): the camera sees the crown of her head. It will drop to straw level in front of her face, her chin on her forearms, with the black dog lying curled behind her.
- f1490 (bowls): an idle dog's leg crosses the lens. The idle pack moves out of the camera lane, and the bowl shot is taken from the side so her face reads in the bowl.
- f1600 (wrist lick): the hand sits too high (forehead). It will be re-aimed to just in front of the mouth and checked in full-res crops. If it isn't clean after one retry, it is re-staged as a lip and nose lick with no hand.
- f2100 (ring of dogs) and f2290 (the throw): reframed wider so all four dogs, the girl and the throwing rescuer are in frame.
- The season tree was removed (its bare trunk read as a column). The seasons are carried by the ground (snow → spring green → summer → orange autumn → snow), the sky and a racing sun.
Working well already: the lunge and crawl (hands flat, knees down), the face acting (bark and growl), the logo on the van door (f1900), the room.
