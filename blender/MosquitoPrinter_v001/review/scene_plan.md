# C26 MosquitoPrinter v001: scene plan

They Built A 3D Printer Using Part Of A Mosquito. 1080×1920, 60 fps, Cycles, one continuous camera.
Blocked at 2.4 words/s from 0.3 s (placeholder until the client VO). Each beat is keyed in its own frame block so it can be retimed per beat.
Frames 1–2878 (48.0 s).

## Staging decisions (safety first)
- **No humans in the film.** The reference film has none either. This removes the client's #1 rejection class (hands, clothes, faces).
  Every tool is held by a machine: a **motorised micromanipulator** (a clamp block with knurled knobs and a steel rod, visibly mounted on the microscope stage) holds the fine tweezers, and the **printer carriage** holds the syringe and needle. No prop ever moves by itself.
- **The mosquito is the actor.** I use the rigged Aedes mosquito from our MosquitoDoctor package (CC BY, credited). Legs, wings, antennae and proboscis are keyed. Its materials will be rebuilt: chitin with sheen, striped legs, iridescent veined wings.
- **One world at real proportions** (1 unit = 1 mm). Proboscis 2.4 mm, needle 0.3 mm, sand grain 0.5 mm, printed line about 20 µm, printer 42 cm. The camera travels across those scales without any hidden jump. The skin set sits beside the microscope stage. It is only in view during B01 and is hidden (render and viewport keyed) after the whip.
- **Look (QUALITY BAR):**
  - Macro close-ups dominate, with shallow but readable DOF. I tune the f-stop by eye so the subject is always sharp and the background soft. Nothing blurred for more than 0.25 s.
  - SSS skin with pores and fine hairs (B01 only).
  - PBR steel, glass, resin and lab bench (Poly Haven CC0).
  - A saturated blue lab, a warm key, a strong cyan or white rim, and a magenta-violet fill.
  - Volumetric dust in the microscope light shaft (B02–B05).
  - Motion blur on, with speed ramps on the bite, the tube flights and the ink exit.
- **Through-object moves (3):**
  - B03: fly through the hollow tube.
  - B08: dive down the needle into the coated tube with the ink.
  - B12: pull back past the microscope objective to the lab.

  The camera only ever travels through empty space: the open bore and the air.
- **Logo:** a white DA KRAS FILMS decal on the black front panel of the printer base. It is readable in B07 (≈1.6 s, frames ~1440–1540) and in the B12 end wide (≈2 s, frames ~2700–2878). A second, smaller decal sits on the micromanipulator housing.

## Beats (frame ranges at 2.4 w/s)
| # | Frames | VO | Image | Action | Camera |
|---|---|---|---|---|---|
| B01 | 1–218 | Scientists removed the feeding tube from a mosquito | **FRAME 1: extreme macro of the mosquito's proboscis already sinking into glistening skin.** The skin dimples around the entry, fine hairs lean, and the abdomen pulses. | The bite (f1–90). Then the mosquito yanks free and takes off (wing blur). Whip (≤60°/frame, ~10 frames) across the blue lab to the microscope stage: a mosquito specimen lies on a glass slide, and the micromanipulator's tweezers close on its proboscis and slide it free. | Rides down the proboscis toward the skin, follows the take-off, whips, then pushes in low across the slide. |
| B02 | 219–343 | and discovered something extremely useful. | The isolated tube in the tweezers, lifted into the microscope's light shaft (dust motes). | A glint runs along the whole tube as it turns. | 120° orbit around the tube, pushing closer. |
| B03 | 344–568 | The tube was hollow, perfectly straight, and incredibly thin. | Head-on view into the open end, a perfect ring. | **Fly-through:** the camera enters the bore and races down a dead-straight amber tunnel with ring ridges, toward the bright exit dot (speed ramp). It exits at the tip, which is next to a human hair lying on the slide. The hair dwarfs the tube. | Axial flight, then it swings around the tip to frame tube and hair. |
| B04 | 569–918 | The problem was that it was far too fragile to use on its own. | Tube tip meeting the glass, low angle. | The tweezers lower it, and the tip touches and **buckles** like spaghetti. It springs back with a damped wobble. A second press kinks it, and the tip frays. | Low dolly along the glass, orbit to the side profile, push to the kink. |
| B05 | 919–1143 | So they coated it in resin to strengthen it, | A big glossy resin droplet on the slide (clear, slight amber, caustic-like highlights). | The tube dips in tip-first. Resin climbs it, and it is drawn out with a glossy coat and a drip falling back. A violet UV flash cures it, the coat sparkles and the tube stiffens straight. | Follows the dip down, rises with the withdrawal, rim light flashes violet. |
| B06 | 1144–1343 | attached it to the end of a needle, | A massive blunt steel dispensing needle tip, pointing down. | The tweezers feed the coated tube up into the needle bore. A glue fillet bead forms. The tweezers open and retract. The tube now hangs from the needle. | Low angle looking up at the joint, slow orbit. |
| B07 | 1344–1543 | and built a tiny printing system around it. | Needle → luer hub → syringe barrel of green ink → print-head carriage → gantry printer. | Rails, frame posts and the bed slide in and lock around the head (mechanical assembly with small spark/dust puffs). The head jogs. | Fast exponential pull-back from 5 mm to 60 cm. Ends on the printer front with the **logo** readable. |
| B08 | 1544–1743 | When ink was pushed through the mosquito tube, | The syringe plunger driven down by the printer screw (green ink). | The ink is pushed through. | **Dive:** the camera rushes back down the barrel axis outside, along the needle and INTO the coated tube bore, with glowing green ink racing past toward the exit (speed ramp). |
| B09 | 1744–2018 | the printer could create lines thinner than a grain of sand. | The tip over a glass bed with a big sand grain (rock-like, 0.5 mm). | An ink bead emerges and the tip sweeps, laying a razor-thin green line that runs past the sand grain, then a second parallel line. | Low tracking dolly beside the tip, the grain looming in the foreground. |
| B10 | 2019–2368 | That allowed it to build structures far smaller than most normal printers could produce. | Lattice towers rising layer by layer under the zigzagging tip. | The towers grow (keyed reveal). Reveal: beside them sits the edge of a normal printed part, an orange layered wall whose single layer line is taller than our whole tower. | Orbit up the tower, then pull sideways to reveal the orange layer wall. |
| B11 | 2369–2593 | So one of the smallest feeding tools in nature... | A live mosquito flies in and lands on the needle hub, right beside the nozzle tube. | It lands (legs settle, wings fold, antennae twitch). Its own proboscis sits next to the printer's nozzle: the callback. | Arc around the mosquito and nozzle, both sharp. |
| B12 | 2594–2878 | ended up becoming the nozzle of a 3D printer. | The nozzle and mosquito, then the whole printer on the bench. | The print head finishes a pass. The mosquito takes off and flies out past the camera. | Exponential pull up and back to the lab wide. The logo on the cross-bar is readable ≥1.5 s at the end. |

## Risks and how I avoid them
- **Tweezers or tube floating:** the tube is Child Of the tweezers jaw from the grip frame, then Child Of the needle from the release frame (one object, no swaps).
  The tweezers are rigidly on the micromanipulator rod, and the manipulator body is in frame at the start of each tweezers beat.
- **Empty or blurred frames:**
  - The whip is ≤12 frames.
  - The tube flights always show the bore wall and the exit light.
  - DOF is checked so the subject is sharp in every frame.
- **Static holds:** every beat has a moving camera and an acting subject.
- **Primitive look:** the tube gets a ringed, ribbed chitin surface, the needle is bevelled steel, and the printer, microscope and syringe are real models (CC BY).

## Assets
- Mosquito (Anastacio Games, CC BY, from our MosquitoDoctor package)
- Game Ready PBR Microscope (Leo_Newman, CC BY)
- 3D Printer (Gregsterius, CC BY)
- Syringe (Stakler, CC BY)
- Poly Haven CC0 textures and HDRI
- Procedural: micromanipulator, tweezers, tube, needle, sand grain, hair, lattice, resin
