# C04 MeteorDagger_v001: scene plan (checkpoint A)

The Dagger That Shouldn't Exist. 1080×1920, 60 fps, Cycles, one continuous camera, AgX Punchy.
The timing is a placeholder at 2.4 words/s from 0.3 s (`beats.json`), so frames **1–2545** (42.4 s). Each beat is keyed in its own block, so it can be retimed per beat when the client VO arrives.

Board: `review/blocking_board.jpg` (26 blocking stills at 270×480, rendered from the actual blocking build, labelled with beat and frame).
The blocking is rough (staging, sets, camera path). Polish is listed per beat under "Next".

## Cast and assets
- **Archaeologist** (1925; tomb only): MPFB, real MakeHuman shirt and trousers recoloured cream/khaki.
- **Smith** (ancient workshop; bronze, then meteoric iron): MPFB, real MakeHuman tee and trousers recoloured linen; print painted out.
- **Scientist** (lab): MPFB, female; real tee recoloured white, navy trousers.
- **Mummy**: an MPFB body with a bandage-wrap material, lying in a gold coffin trough, arms crossed, gold mask on the face.
- **Real assets (Sketchfab/Objaverse, credited in CREDITS.md)**:
  - Tutankhamun meteoric dagger, Tutankhamun gold mask, Morasko iron meteorite (CC0)
  - wall torch, khopesh, lotus vase, canopic jar, Anubis, small chest, scarab, hammer
- One instance of each story object per frame. The lab, museum and workshop daggers are copies, never two on screen together.
- **Logo**: DA KRAS FILMS on the lab scanner's equipment case (front, white logo on dark grey), readable about f1300–1440 (2.4 s), plus a red flight case in the lab.
- **Hands kept to the minimum**:
  - the archaeologist's right hand grips a rolled hem (Child Of the edge path, `grip_object`), and his left hand rests flat on the bier;
  - the smith's right hand holds the hammer (the only held tool), and his left hand rests on his knee;
  - the scientist's two hands rest flat on the bench.
  - No other grips.

## Beats (frame ranges at the placeholder timing)

| Beat | Frames | VO line | Image and action | Camera |
|---|---|---|---|---|
| B1 | 19–369 (open at 1) | "When King Tut's mummy was unwrapped, they found an iron dagger buried with him." | **Frame 1, already moving:** torchlit gold burial chamber with ochre painted walls and Anubis guardians. Close over the mummy's gold mask as the linen shroud is being peeled back from the waist toward the feet. The archaeologist leans over the bier: his right hand pulls the rolled hem, his left is braced on the bier. The silver blade on the thigh is uncovered with a glint (f~200). His face shows awe (brows up, jaw open). | Starts low over the mask, glides down the body with the peel, drops low onto the dagger as it appears, then cranes up across the mummy to his face. |
| B2 | 369–494 | "But there was a problem." | The dagger gleams; the torches flicker. | Fast push into the blade (macro, everything sharp, no DOF), then rises off the blade into a wall-torch flame until the flame fills the frame. |
| B3 | 494–687 | "His tomb was thousands of years old..." | **Time-lapse in the Valley:** out of the sun, the sun races across the sky over the cliff twice (day/dusk/night colour cycles). Shadows sweep across the cliff and tomb doorway, and a sand drift buries the stairs to the door. | Crash zoom out of the sun disc (400 mm → 26 mm), tilt down to the cliff and doorway, slow push-in. |
| B4 | 687–1012 | "...from a time when Egyptians shouldn't have had access to iron like this." | Ancient open-air workshop (mud-brick, reed awning, pyramids beyond). A smith on a stool hammers a **bronze** blade on a stone anvil, with sparks. Then a table of bronze, copper and gold work (khopeshes, copper ingots, gold bowl, scarab, painted vase), and among them the one **silver-grey iron** dagger on a linen cloth: "like this". | Swoops down from the cliff to the workshop, orbits to the smith's face mid-strike, glides along the table and lands on the iron blade (macro). |
| B5 | 1012–1237 | "For decades, nobody knew where the blade came from." | **Match on the blade:** the same macro framing, now in a teal museum gallery. The dagger on a red velvet cushion on a plinth. Decades pass: the window light cycles day/night 3 times and the sunbeam sweeps across. | Pull back and orbit the plinth, then push back into the blade macro. |
| B6 | 1237–1537 | "Then scientists examined the metal and found a strange pattern inside it." | **Match on the blade** in a purple lab. The dagger lies on a scanner bed; a gantry sweeps along it with a green scan line. On the monitor the crosshatch (Widmanstätten) pattern glows in, synced to the gantry. The scientist (behind the bench, hands on it) leans in, then turns to the monitor; her eyes widen (f~1430). **The logo** is on the scanner's equipment case in shot. | Pull off the blade, rise to her face over the scanner, swing to the monitor, push into the screen until the pattern fills the frame. |
| B7 | 1537–1687 | "A pattern normally found in meteorites." | **Match on the pattern:** the same crosshatch is now the etched cut face of an iron meteorite (Morasko asset, cut flat) tumbling in space. Earth is below, with a purple star field. | Pull back from the cut face and orbit to reveal the whole meteorite and Earth. |
| B8 | 1687–2037 | "Meaning the iron used to make the dagger wasn't dug out of the ground." | The meteorite dives; it glows orange and a fire trail grows. Out of the fire, it streaks across the afternoon sky over the desert and pyramids and **impacts** (f~1935): a fireball, an expanding dust dome, and debris on ballistic arcs. | Follows the dive into its fire (fills frame), chases the streak, and lands low on the ground for the impact; push into the fireball. |
| B9 | 2037–2280 | "Before it became a weapon buried beside a pharaoh..." | Out of the forge fire: the same smith now hammers **glowing meteoric iron** into a blade, with heavy sparks on every strike (hammer face on the blade). **Match on the blade** to the finished dagger lying beside the pharaoh in the tomb. | Pulls out of the coals to the smith's face, then down to the strike. Push into the hot blade, then out of the tomb dagger macro and up to the gold mask. |
| B10 | 2280–2545 | "...the metal had literally fallen from space." | Rise straight up from the pharaoh **through the tomb ceiling** (6 frames inside the slab), out into the night valley. A deep blue/purple sky full of stars; **a shooting star** streaks across. | Vertical crane up through the ceiling, then tilt up to the sky, slow push. End. |

## Rules applied from LESSONS_LEARNED / batch-3 brief
- **Frame 1** is the shock image, already moving (the mask and the peel).
- **Every beat has an action:**
  - the peel and the glint
  - the time-lapse and sand
  - the hammering and sparks
  - the light cycling
  - the scan
  - the tumble, ignition and impact
  - the hot forging
  - the shooting star
- **Through-object moves:**
  - into and out of fire and light (torch → sun, meteor fire → sky, fireball → forge)
  - blade-to-blade and pattern-to-pattern match moves
  - the rise through the ceiling
- **Speed ramps**: the crash zoom on the sun and the impact.
- **No text on screen.** Only the logo, no "IRON?" lettering.
- **Camera:**
  - No DOF anywhere (macros stay sharp).
  - Horizon kept level (Track To, world up).
  - PCHIP paths.
  - No camera inside bodies or walls, except the deliberate 6-frame ceiling pass (0.1 s, under the 0.25 s limit).
- **Faces**: the archaeologist (B1), the smith (B4, B9) and the scientist (B6) each show emotion in close-ups.

## Next (the detailed build after your OK)
- **Tomb:**
  - The archaeologist's right hand still falls about 12 cm short of the hem for the first ~10 frames, so I'll lean him more at f1.
  - Tune his framing so his whole face reads (f220–300).
  - Make the shroud read as thin linen, and seat the gold mask properly in close-up.
- **Smith:**
  - Re-solve the hammer grip (the hand is on the handle end, not near the head).
  - The left hand goes on his knee with a relaxed arm (currently a sideways "wing").
  - Calibrate the strike so the hammer face meets the blade.
  - Use a proper anvil and stool, not blocks.
- **Valley:**
  - Cliff rock and the doorway need detail: a carved doorway, stairs, real rock relief, and boulders.
  - Warmer sky.
  - The drift should rise visibly.
- **Workshop and museum:**
  - Brighter lighting on the table.
  - A wider museum orbit.
- **Lab:**
  - Closer on her face.
  - The monitor reads the pattern clearly.
- **Space:**
  - Fix the meteorite's etched face: the pattern scale has to match the monitor.
  - Bigger Earth with clouds.
- **Desert impact:**
  - Closer chase on the streak.
  - Orange fireball, sand dome, crater.
- **Ending:** frame more sky, less dune, and a brighter shooting star.
- Then the full preview, self-QC (harsh subagent review of every page, full-res hand crops) and the report.
