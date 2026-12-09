# Batch 3 brief (C01–C05): build from scratch, premium standard

Same studio spec as the approved batch 1 rebuilds:
- 1080×1920, 60 fps, Cycles, ONE continuous camera
- DA KRAS FILMS logo placed in the scene, readable for at least 1.5 s
- deep, rich colour
- real loose MakeHuman garments, solid bodies
- render 120 s/frame or less on a 4-core CPU
- "Render check: PASS" block in README

Before building, read `CLAUDE.md`, `blender/LESSONS_LEARNED.md` (HANDS, hats seated, props connected to hands, no floating signs, one-instance audit), `blender/briefs/REBUILD_BRIEF.md`, `blender/briefs/FIX_RECIPES.md`, `blender/PRODUCTION_RULES.md` and `blender/STYLE_ANIMATED.md`. Look at an approved package for the bar, e.g. `claude/rebuild34-escape-artist` → `blender/EscapeArtist_v011/`.

`C0N_reference_1fps.jpg` is a competitor's film on the same story, one frame per second. Use it for story beats only. Do NOT copy its look or shots: ours must be more cinematic.

## The new rule for this batch: INSANE, not lame
1. **Frame 1 is the most shocking image of the film**, already in motion, before any explanation.
2. **Every beat is an ACTION, not a pose.** Something moves, breaks, falls, explodes or chases in every line. No characters standing and talking.
3. **The camera is aggressive**: push-ins, orbits, a through-object move (through a windshield, under water, inside a tunnel) at least once per film, and speed ramps on the big moment.
4. **Scale and physics sell it**: debris, water spray, dust, sparks, smoke, motion blur. Use simple Cycles-friendly sims or hand-keyed debris. No pop-in.
5. **Faces show emotion** in close-ups: fear, strain, relief. Eyes and mouths must act.
6. **Contact is real**: hands on wheels, rope, rock and food. Check every hand in full-res crops (LESSONS_LEARNED HANDS section).

## Timing and voiceover
The client will send the VO mp3. Until then, block each beat at **2.4 words per second** (word counts below), starting at 0.3 s. Key each beat in its own time block so you can retime per beat when the VO arrives. When the director relays the VO, retime to it, build the preview with the VO and only then package.

## Process (mandatory, keep it fast)
1. **SCENE PLAN FIRST** (`review/scene_plan.md` + a 1-page board of blocking stills, 270×480): for each beat give the exact image, the camera move and the action. Push it and report it to the director **before** detailed building. The director checks the plan within minutes.
2. Block the full film, make the preview, run self-QC (a fresh subagent harsh-reviews every page, plus full-res hand crops).
3. Push `review/preview.mp4` after every check. Push the .blend only on PASS and after it has been retimed to the client VO.

Budget: one build pass plus at most 2 fix rounds. Push only to your own outcome branch. No paid renders. Report each push to the director session `session_01XfwPSmLbHQF2WV66wM8mt5` via send_message.

---

## C01 — His Car Wouldn't Slow Down (folder `blender/CarWontStop_v001/`)
Script (~120 words, ~50 s):
> The freeway ended in half a mile... and his car was still doing 120 miles an hour. Mark Saylor was driving a loaner car with his wife, daughter, and brother-in-law when the brakes suddenly stopped slowing them down. His brother-in-law called 911 from inside the speeding car, telling the dispatcher they couldn't stop. Mark kept trying the brakes... but ahead of them was an intersection filled with stopped vehicles. And at 120 miles an hour, half a mile disappears in about 15 seconds. The last thing his brother-in-law told the dispatcher was that they were approaching the intersection... and then told everyone inside the car to hold on.

Scene plan direction:
- OPEN: low ground-level shot, a sedan blasting past the camera at night, sparks and heat shimmer. A "FREEWAY ENDS ½ MILE" sign whips by (generic sign, no brand).
- Push THROUGH the windshield into the cabin: four people, white knuckles on the wheel, the speedometer needle pinned at 120.
- Close on a foot stamping the brake pedal with no effect; the pedal is pushed to the floor.
- The brother-in-law in the back seat holds a phone to his ear, the face lit by phone light, shouting.
- The camera exits through the side window as the car tears past slower traffic and the road narrows.
- Ahead: the intersection with stopped cars and red brake lights. A distance counter on the road shows the half mile shrinking fast (speed lines).
- END: the family braces, the daughter grabs her mother's hand, the camera rushes toward the red lights... CUT TO BLACK on "hold on" (just before impact; no crash shown).
- Logo: a billboard on the freeway or a stopped truck's trailer.

## C02 — They Put a Nuclear Bomb Under a Fleet (folder `blender/NukeUnderFleet_v001/`)
Script (~105 words, ~44 s):
> They lowered a nuclear bomb 90 feet underwater... then positioned military ships directly above it. The Navy wanted to know whether warships could survive a nuclear explosion at sea. So in 1946, they detonated it. The ship sitting almost directly above the bomb, LSM-60, was completely pulverized. Other ships began sinking almost immediately. And even some that survived the initial explosion were hit with such extreme radiation that they were eventually destroyed. The experiment was supposed to test how tough the ships were. Instead... the ship closest to the bomb was practically erased.

Scene plan direction:
- OPEN underwater: a cable-hung bomb canister sinks past the camera into blue depth, with light shafts above.
- Tilt up through the surface: a fleet of grey warships anchored in a tropical lagoon, and one small landing ship (LSM-60, hull number painted) right above.
- Sailors aboard in period uniforms, then the decks are cleared (no people at detonation).
- DETONATION: a white water dome bulges, then a giant column erupts (the Baker-test look) and a ring of spray and a wave sweep outward. Slow-motion speed ramp.
- LSM-60 is lifted and torn apart into debris inside the column.
- Ships list and sink; a mist of radioactive spray (sickly green tint) washes over the survivors' decks.
- END: the water settles, and where LSM-60 was there is nothing, only rings on the water. Slow push-in.
- Logo: stencilled on a crate on a ship deck early in the film.

## C03 — He Thought He Knew Where the Tunnel Went (folder `blender/CaveWrongTurn_v001/`)
Script (~110 words, ~46 s):
> He kept crawling deeper into the cave because he thought he knew exactly where the tunnel would lead. The passage was extremely tight... but he had read about it before and believed that if he kept pushing forward, it would eventually open up. Except he had taken a wrong turn. This wasn't the passage he thought he was inside. It was an uncharted section that became tighter and tighter... until he became completely stuck upside down. Rescuers spent 27 hours trying to pull him free. They never managed to get him out. After he died, the cave was permanently sealed... with him still inside.

Scene plan direction:
- OPEN: a head-lamp beam in pure darkness, a face pressed sideways against rock, breath fogging, crawling forward. Claustrophobic close-up.
- A cutaway X-ray / cross-section move: the camera pulls back THROUGH the rock to reveal a glowing map of the cave, his path, and a fork where he went the wrong way (the map glows red on the wrong branch).
- The passage pinches: rock walls closing on his shoulders, hands clawing, the lamp flickering.
- He slides head-down into a crack and gets stuck upside down; feet kick at the top of the frame.
- Rescuers with ropes, pulleys and helmet lamps, a rope pulling taut (real hand contact on the rope).
- END: the cave entrance being sealed with concrete, a simple memorial plaque (generic, no real face), and the camera pushes into the sealed rock to darkness.
- Logo: on a rescuer's equipment case at the cave entrance.

## C04 — The Dagger That Shouldn't Exist (folder `blender/MeteorDagger_v001/`)
Script (~105 words, ~44 s):
> When King Tut's mummy was unwrapped, they found an iron dagger buried with him. But there was a problem. His tomb was thousands of years old... from a time when Egyptians shouldn't have had access to iron like this. For decades, nobody knew where the blade came from. Then scientists examined the metal and found a strange pattern inside it. A pattern normally found in meteorites. Meaning the iron used to make the dagger wasn't dug out of the ground. Before it became a weapon buried beside a pharaoh... the metal had literally fallen from space.

Scene plan direction:
- OPEN: torchlight in a golden tomb, linen wraps peeling back from a mummy, revealing a gleaming dagger with a gold hilt.
- Push into the blade: the reflection shows the ancient Egyptian era (bronze tools, gold) and an "IRON?" mystery moment.
- A modern lab: a scientist's gloved hands under an X-ray scanner, with a screen showing the crosshatch Widmanstätten pattern glowing on the blade.
- Match-cut the pattern INTO a meteorite surface in space, a flaming meteor streaking through the sky over the Egyptian desert and impacting.
- A smith hammering the glowing meteoric iron into a blade (sparks, real hammer contact).
- END: the dagger laid beside the pharaoh, the camera rising up through the tomb ceiling to a starry sky, with one shooting star.
- Logo: on the lab's equipment case or monitor bezel.

## C05 — The Girl Who Lived With Dogs (folder `blender/RaisedByDogs_v001/`)
Script (~120 words, ~50 s):
> When rescuers finally found her... she barked, growled, and moved around on all fours. Years earlier, she had crawled into a dog kennel trying to escape the cold. But instead of leaving... she stayed with the dogs for around five years. She began copying the animals around her until she stopped behaving like a normal child. She would eat like them, pant, lick herself, and had lost the ability to properly speak. And when authorities tried to take her away... the dogs aggressively protected her. They eventually had to lure the pack away with food just to reach her. She was brought back into society... but some of those behaviours never completely disappeared.

Scene plan direction:
- OPEN: flashlights sweep into a dark kennel; a girl on all fours snaps and barks at the camera, surrounded by dogs. Instant shock.
- Flashback through a snowy night: a small girl in a thin coat, shivering, crawls into a kennel and a dog curls around her for warmth.
- A time-lapse of seasons in the same shot (snow → leaves → snow) as she grows, running on all fours with the pack.
- Close-ups: eating from a bowl without hands, panting. Keep it tasteful, not graphic.
- Rescuers in hi-vis approach; the dogs bare their teeth and form a ring around her (real dog acting, aggressive stance).
- A rescuer throws meat; the pack runs to it while another reaches her with a blanket.
- END: the girl in a clean room in normal clothes, sitting at a table... then she tilts her head and sniffs like a dog. Hold, then a slow push-in.
- Dogs: use proper rigged dog models (CC0/CC-BY, credited), never stretched cubes.
- Logo: on the rescue van door.

## QUALITY BAR (client, added after start; this overrides "good enough")
The competitor reference films (`C*_reference_1fps.jpg`, e.g. C05, C10, C23, C25, C33) are the bar, and the client says their quality is "insane". Match or beat them:
- **Macro close-ups dominate**: eyes, hands, objects filling the frame with shallow depth of field (f/1.4–2.8 DOF), and only short wide shots for geography.
- **Skin**: soft subsurface scattering and wet eyes with a specular highlight, in the stylized animated look (like the reference films). Not photoreal; no plastic or waxy skin.
- **Materials**: detailed textured surfaces (wood grain, metal sheen, water, fabric weave) WITHIN our stylized 3D-animation look (see STYLE_ANIMATED.md and the reference films). NOT photoreal or live-action. No flat untextured colours.
- **Lighting**: a motivated key, a strong rim light and a coloured fill; volumetrics where natural (dust, underwater shafts, smoke).
- **Motion**: every shot moves, with no static frames, motion blur ON, and speed-ramps on impacts.
- Self-QC compares your frames side by side with the reference sheet at the same beat. If ours looks cheaper, fix it before reporting.
Deadline target: a scene plan within ~45 min of start, a first full preview as fast as possible after that. Speed matters, but never at the cost of the hands, contact and clothing rules.

## SFX (client, added 2026-12-10)
Every preview gets a matching SFX bed under the VO: specific, story-matched sounds (barking for dogs, the gavel slam, an engine roar, splashes, a door bang, wind). Subtle: always under the VO (SFX peaks about -12 dB below the voice, ducked under speech), no music, no constant noise, nothing cartoonish or overdone that kills the mood. Use CC0 sounds only (freesound CC0, Sonniss GDC packs, or synthesised), and list their sources in the README. Deliver `review/sfx_mix.wav` (SFX only, full length, aligned to frame 1) plus the preview with VO and SFX. The director uses sfx_mix.wav in the final film.
Client VO files are in `blender/briefs/batch3/vo/CNN_VO.mp3`.
