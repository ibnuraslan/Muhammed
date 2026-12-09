# C13 VenomMan v001: scene plan (step 1)

**Film:** "He Injected Himself With Snake Venom For 20 Years". 1080×1920, 60 fps, Cycles, ONE continuous camera.
**Timing:** placeholder VO at 2.4 words/s from 0.3 s (`beats.json`, 12 beats, frames 1–2774, 46.2 s). Every action is keyed
relative to its beat's first-word frame, so the film is rebuilt to the client VO when it arrives (never time-stretched).
**Board:** `review/blocking_board.jpg` (21 blocking stills from the real camera, 270×480, frame numbers burned in).

## Cast and sets
- **The man**: one MPFB model, deep-red tee with the **DA KRAS FILMS** logo printed on the chest (white), jeans. Ages over
  the 20 years: hair and brows grey, old-skin texture and a small sag shape key blend in (the EscapeArtist v011 method).
- **The researcher**: one MPFB model, teal scrubs (MakeHuman print painted out), black bob.
- **Three rigged snakes** built for this film (`scripts/lib_snake.py`): king-cobra-style cobra (bands, opening hood),
  black mamba (slim, coffin head, inky-black mouth), western diamondback (diamonds, black-and-white tail rings, a rattle).
  Each is one skinned mesh on a 44-bone spine + jaw: a real split mouth, folding fangs, a flicking forked tongue,
  the cobra's hood as a shape key, the rattle on the tail bone. Every pose is a full-body bend baked from a centre-line
  (coil, rear, S-cock, strike, bite, hold, release, sway), never a stiff tube.
- **Sets**: the snake room (deep teal wall, terracotta walls, lit terrariums with plants, a brass tally counter, a wall
  calendar, a window); the blood stream (a bending vessel tunnel, red cells, venom molecules, a plasma cell, antibodies);
  a sunny sandy yard with a fence and rocks; a violet research lab (island bench, microscope, vial rack, a cooler with
  the logo) with a 3D world-map table (Natural Earth land, public domain).
- **Logo**: the man's tee (front, flat to camera in the room beats, e.g. 1.9–3.0 s and 17–24 s) and the lab cooler
  (dark logo on white, ~37–39 s).

## Beats (placeholder frames; camera is one move, scene changes inside a light flash)
| # | VO (first words) | Frames | Image and action | Camera |
|---|---|---|---|---|
| 1 | He collected venom from a snake | 1–168 | **Frame 1: the cobra mid-lunge, hood spread, mouth open, coming at the lens over the venom jar.** Fangs punch the membrane at f10, it holds, venom drops fall and the yellow pool rises; it pulls back and rears, swaying, tongue flicking. The man behind the table watches, half-smile; syringe in his right hand. | Low at the jar, the strike comes at the lens; push to a macro of fangs + drops (f/11 look, no DOF); crane up and back to his face with the reared cobra in the foreground. |
| 2 | and injected a tiny amount directly into his body | 169–393 | The cobra lowers its hood and settles into its coil. He holds his left forearm out (fist clenched to raise the vein); the needle goes in at 22° into the top of the forearm, the yellow dose drains from the barrel; a wince, then a smile. | Down from his face to the forearm (his face stays in frame), then a slow push to the needle tip, which glows. |
| 3 | The dose was small enough not to kill him | 394–618 | **Venom-glow flash → inside his vein.** A small cloud of glowing yellow-green venom molecules bursts in and spreads with the flow; red cells tumble past; the vessel wall pulses. | Through-object move: flying down the vessel, orbiting the venom cloud. |
| 4 | but it forced his immune system … antibodies | 619–943 | A purple plasma cell on the wall sheds glowing cyan Y-shaped antibodies; they swarm and latch onto each venom molecule, which loses its glow and turns grey. | Flies alongside the swarm, banking round the catches. |
| 5 | So he kept doing it | 944–1068 | **Glow flash → out of the needle in his arm**: he is injecting again. | Pulls straight back out of the needle to him. |
| 6 | Over the next 20 years … 700 times | 1069–1343 | Montage in one place: he draws from a venom bottle and injects, three times; the brass counter rolls 1 → 700; calendar pages tear off and fly; the window cycles day/night; his hair greys and his face ages. | A wide arc in front of him (his face, the counter and calendar behind). |
| 7 | gradually increasing the amount … resistant | 1344–1593 | Each dose is bigger (barrel 45 % → 70 % → 95 %); he injects the biggest without flinching, smiles. Counter holds at 700. | Push in on the full syringe and his face; rise to the counter "700"; turn into the window's sky. |
| 8 | Eventually, he survived more than 200 bites | 1594–1768 | **Sky flash → the sunny yard.** Older now, he sits on a crate, left forearm out. The mamba strikes and bites, holds, lets go; the cobra (hood up) strikes. | Swoops down out of the sky to him, then low, ground-skimming moves past each snake to each bite. |
| 9 | from some of the world's most dangerous snakes | 1769–1968 | The rattlesnake (rattling) strikes. He shrugs: shoulders up, brows up, a grin. | Low orbit to the rattlesnake bite, up to his face for the shrug, then push into the bite. |
| 10 | And the antibodies in his blood became so unusual | 1969–2193 | **Bite flash → his blood**: a dense swarm of golden antibodies glittering among the red cells. | Fly-through in the vessel. |
| 11 | that researchers began studying … antivenom | 2194–2518 | **Vial-glow flash → the lab**: his blood vial glows in the rack; the researcher bends to the microscope, straightens, smiles. Cooler with the logo on the bench. | Pulls out of the glowing vial past the rack and the cooler to her face. |
| 12 | capable of protecting people … species | 2519–2774 | The world-map table: a glowing shield of antibodies grows from Florida over every continent; antibodies rain onto the land; a cobra (India), mamba (Africa) and rattlesnake (N. America) on the map recoil as it reaches them. The man (old) and the researcher stand at the map, lit by the glow, and smile at each other. | Down into the map at Florida, rides the shield edge, then cranes up to both faces over the glowing map. END. |

## Staging rules applied (LESSONS_LEARNED)
- Fewest contacts: the only grip in the film is the syringe in his right hand (pinch, Child Of the wrist bone, from frame 1;
  never picked up or put down). No snake is handled; the bites are snake-to-forearm contacts placed on the arm's own
  skin. The researcher's hands rest flat on the bench; at the map everyone's hands hang relaxed.
- Every visible hand has its arm and body in frame or off the edge; no arm crosses another body.
- The camera moves only through empty space; scene changes are hidden in a light that fills the frame (5 flashes).
- Faces: his face is in frame on every room/yard beat; the researcher's face reads at the microscope and the map.
- No x-ray or see-through solids: the blood stream is a real interior (camera inside the vessel).
- Snakes: rigged and animated full-body; hood, jaw, fangs, tongue and rattle all move.

## Assets and credits
- MakeHuman CC0 system assets (bodies, garments, hair) via MPFB 2.0.18.
- Microscope: "Microscope" by Eugen Vahrushin (Sketchfab, CC-BY 4.0), via Objaverse.
- Potted Plant 02 by Rico Cilliers (Poly Haven, CC0).
- Natural Earth 1:110m land (public domain).
- Snakes, syringe, jar, vessel, cells, antibodies, sets: built procedurally for this film.
