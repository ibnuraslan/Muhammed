# C09 "The Bullet That Hit Him Twice": scene plan (step 1)

Folder `blender/BulletHitTwice_v001/`, branch `claude/batch3-c09-bullet-twice`.
1080×1920, 60 fps, Cycles, ONE continuous camera, bright animated-CGI look (AgX Punchy, blue Texas sky, saturated green field).
Story beats only from the competitor reference; our staging and look are our own.

**Timing:** blocked at 2.4 words/s from 0.3 s (119 words, END ≈ frame 3024, 50.4 s). Every beat is keyed in its own
frame block (table below) so each block can be retimed to the client VO at 1× when it arrives.

## Cast and set
- **The man** (one MPFB model): navy work shirt + dark trousers (real MakeHuman garments), boots. Young in beats 1–3.
  Back 10+ years later with greyer hair and a fedora (seated on the head bone).
- **The oak**: a real CC-BY oak model (~11 m), alone in a sunny field, a farmhouse and a split-rail fence behind.
- **The bullet**: a round-nose lead/copper slug, shown as a hero macro (≈1/3 of the frame) whenever it matters.
- **Props**: an axe already stuck in the trunk, a red 3-stick dynamite bundle strapped to the trunk, a long fuse,
  a wooden dynamite crate with **DA KRAS FILMS** stencilled on its side (logo, readable ≥1.5 s in beat 6),
  a 1905 newspaper and a corkboard of clippings (ending).
- **No gore**: the graze is a thin clean red line; the second hit cuts to black ~0.2 s before contact.

## Beat by beat (frames at 60 fps, blocking timeline)
| # | Frames | VO | Image | Action | Camera |
|---|---|---|---|---|---|
| 1 | 1–194 | "A man was shot in the head," | **Frame 1 = bullet-time:** the spinning bullet, air-ripple rings behind it, 3 cm from the young man's temple, eyes snapping wide, hair lifting in its wake. | The bullet creeps past the temple in super-slow motion and draws a thin red graze line; two hair wisps flick off; his head starts to jerk away. | Starts as a macro beside the bullet, orbits 120° round his head (from his face to his ear) at bullet speed. |
| 2 | 194–519 | "but the bullet only grazed him before burying itself inside a nearby tree." | The bullet leaves his head and crosses 3 m of sunlit air to the big oak trunk. | Speed ramps up; the bullet punches into the bark: a burst of bark chips and dust, the hole smokes. | Chase-cam just behind the bullet, then **THROUGH-OBJECT**: the camera pushes into the bullet hole and the trunk opens as a clean cross-section (growth rings, the bullet lodged in the wood). |
| 3 | 519–719 | "He survived the shooting and eventually moved on." | Pull back out of the cutaway to the young man by the tree. | He touches nothing; he staggers, looks back at the tree in shock, then turns and walks away across the field (arms swinging). | Pull-back and crane up to a mid-wide, tracking him as he leaves. |
| 4 | 719–1044 | "More than ten years later, he returned to cut down that exact tree." | Time-lapse on the oak: in the cross-section rings grow over the bullet, outside the leaves go green → orange (leaves falling) → bare with snow → green, twice; the bark scar heals into a lump. He walks back in, older, fedora on. | Seasons cycle; clouds and shadows race; he walks up to the trunk and lays his palm flat on the healed scar, looking up. | A slow 270° orbit round the trunk during the time-lapse, landing on a medium of him at the trunk. |
| 5 | 1044–1269 | "The trunk was too thick to bring down normally," | The huge trunk with his axe stuck in it, a small notch and chips on the grass. | He grabs the axe handle with both hands and yanks twice; it doesn't budge; he lets go, steps back and looks up the trunk, shaking his head. | Low worm's-eye push past his shoulder looking up the trunk (sells the thickness), then side medium for the face. |
| 6 | 1269–1544 | "so he strapped dynamite to it and set off the explosives." | The open crate (**DA KRAS FILMS**, logo readable ~1.6 s), the red bundle strapped to the trunk at chest height, the fuse snaking down the bark and across the grass to the crate. | He presses the bundle flat with both palms (strap already round), walks back to the crate, strikes a match (pinch grip) and lights the fuse end on the crate lid; sparks race off along the fuse. | Swoop low past the crate logo, rise to his face at the match, then a ground-level chase in front of the running spark back toward the tree. |
| 7 | 1544–1994 | "According to the story, the blast tore through the tree and sent the old bullet flying back out." | **EXPLOSION** in slow motion: bright stylised fireball, splinters radiating, the trunk band shatters and the crown starts to topple. Out of the splintering wood the old bullet tumbles free, glinting. | Speed ramp: fast blast → slow motion as the bullet appears → the bullet straightens and flies. | Push INTO the fireball (through-object #2) to find the bullet, then lock behind it as it flies over the grass toward the man. |
| 8 | 1994–2219 | "It struck the same man in the head again." | Bullet-cam: the man's face grows in frame, lit orange by the blast: eyes widen, mouth opens, he starts to flinch. | Slow motion: the bullet closes in. **SMASH TO BLACK ~0.2 s (12 frames) before contact** (no impact shown). | Behind/over the bullet, rushing at his face; nothing passes through his body. |
| 9 | 2219–2344 | "Only this time, he died." | Aftermath, wide: the felled oak crashes into the grass in a dust cloud; his fedora rolls to a stop in the foreground; he lies still on his back in the grass beyond (small, no wound). | Dust and smoke drift; chips settle. | Low on the hat, then crane up high over the scene into the rising smoke. |
| 10 | 2344–2719 | "The story first appeared in a newspaper in 1905 and has been repeated ever since," | Out of the white smoke onto an **1905 newspaper** on a wooden desk (oil lamp, window light): big "1905" date, greeked headline bars, an engraving-style illustration of the exploding tree. | Pages flutter in the breeze from the window; lamp flame flickers. | Descend from the smoke into a top-down of the page, then pull back and tilt up to a corkboard of later clippings (1930s, 1960s, a modern printout) about the same story. |
| 11 | 2719–2994 (end ≈3024) | "although there has never been solid proof that it actually happened." | The corkboard: red string between the clippings forms a big **"?"**. | Clippings flutter; the lamp sways a little. | Pull back off the board so the "?" lingers, then a slow final push-in on the "?". |

## Rules applied from LESSONS_LEARNED
- Fewest hand contacts: one flat palm on bark (b4), a two-hand wrap on the axe handle (b5), two flat palms on the bundle (b6),
  one pinch on a match (b6). Every grip is checked in full-resolution crops; anything not clean after one retry is reframed.
- The fedora is a Child Of the head bone with its rim on the hair; at the black frame it is released into a roll on the grass.
- One camera on a PCHIP path through empty space, level horizon, f/8+ on macros, no frame blurred or empty > 0.25 s;
  the only black is the brief's 12-frame smash cut.
- Exactly one instance of each story object per frame (bullet, hat, axe, bundle); hide keys on both viewport and render.
- Readable text: only "1905" and the logo (headline and columns are greeked bars).

## Blocking board
`review/board_blocking.jpg`: 28 blocking stills (270×480, frame numbers burned in) rendered from the first blocking pass of
the real build (scripts 00–02c), one camera, all beats. It is blocking only. Already on my fix list for the build pass:
- f1: the air-ripple rings read as a target; make them thin and faint, the bullet bigger in frame, his eyes wider.
- f250 / f1850 / f2050: bring the camera closer and to the side of the bullet so its profile fills about 1/3 of the frame (from straight behind it reads as a dot).
- f380 / f1660: dust and smoke read as clay; fire is too white. Use smaller chips, layered orange fire, softer smoke.
- f470: the cross-section face needs its growth-ring material checked (it reads as bark).
- f590 / f1070 / f1400 / f1495: faces turned away. He turns his body to look back; the side cameras show his face and hands.
- f590: his hair greys too early (the age key interpolates); switch it at the hidden frame only.
- f1150: the hands are not yet on the axe handle; f1495: the match and fuse need a close framing.
- f1320: the Poly Haven crate's own stencil letters on the upper crate must be painted out (only our logo may read).
- Crates, matchbox and spare sticks appear only from beat 6, while out of shot.
- f2300: the white smoke fill lasts about 1.2 s. Cut it to ≤ 0.2 s.
- The newspaper illustration becomes an engraving-filtered frame of our own blast.
