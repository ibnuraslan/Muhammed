# C21 EagleBeak_v001: scene plan

Film: "They Rebuilt An Eagle's Broken Beak". 1080×1920, 60 fps, Cycles, one continuous camera.
Script: 92 words. Blocked at 2.4 words/s from 0.3 s, so it runs about 38.6 s plus a 1.4 s tail = **frames 1–2400 (40.0 s)**.
Each beat is keyed in its own frame block (below), so it can be retimed per beat once the client VO arrives.

## Cast and assets
- **Eagle ("her")**: "Free Eagle" by Filip (Sketchfab, CC-BY), a textured bald eagle with separate upper and lower beak meshes.
  I rig it myself: spine, neck, head, jaw, wings (shoulder/elbow/wrist), legs and tail.
  - Macro upgrades: a new eagle eye (gold iris, black pupil, wet cornea with a catchlight, brow ridge shadow).
  - Head feathers get smooth texture filtering and a fine feather bump.
  - The beak gets an SSS keratin shader (warm yellow, translucent edges).
  - Upper beak states (one instance visible per frame, hide keyed with hide_viewport + hide_render):
    1. intact
    2. broken stump (bisected, capped, a rough fracture edge)
    3. stump with pin
    4. stump with printed tip
- **Rescuer**: one MPFB woman (about 35), teal loose MakeHuman scrubs, hair tied back, blue nitrile gloves (latex material on the real MPFB hands). Her face shows in every wider beat.
- **Props**: bullet (copper and brass PBR), 6–8 keratin shards plus 4 drifting feathers, fish (trout, CC-BY), green towel, grey putty and mold, steel pin, tweezers, glue syringe, small UV curing pen.
- **Sets**:
  - a river gorge and rock outcrop (Poly Haven rock and water, CC0) under a clear blue sky
  - a riverside rehab clinic with an open window onto the same river
  - a wooden exam table, the CAD monitor and the 3D printer (furniture as in ToucanBeak_v009, CC-BY)
- **Logo (DA KRAS FILMS)**:
  - the 3D printer's front side panel (white logo on a dark panel), readable for at least 2 s in B5
  - a transport crate by the window in B3 (dark logo on light wood)

## Beats (one continuous camera; every shot moves; speed ramps on impacts)
| # | Time (s) / frames | Line | Image, action and camera |
|---|---|---|---|
| B1 | 0.0–4.05 / 1–244 | "A bullet shattered the front of an eagle's upper beak," | **Frame 1 is the shock: bullet-time.** A macro: a copper bullet with a heat-shimmer ring is 10 cm from the yellow beak tip of a soaring bald eagle. Wings are spread over a sunlit river gorge. The camera orbits 120° around the frozen moment (bullet at 2 % speed). On "shattered" the tip bursts into keratin shards, and down feathers spin away (no blood). The speed ramps back to real time: the eagle jerks its head, the eye flinches (nictitating blink), it banks and drops toward the river, and the camera whips to follow. |
| B2 | 4.05–9.88 / 244–594 | "leaving her unable to eat properly because food kept slipping out of her mouth." | The eagle lands on a river rock with its wings flared, and the camera skims low over the water. A trout lies on the rock. She dips and grabs it with the broken beak, lifts it, and the fish slips out and slaps onto the rock (water drops). She tries again and it slips again. Macro on the stump and her eye, then a frustrated head shake. |
| B3 | 9.88–13.63 / 594–819 | "So rescuers first made a mold of what remained," | **Through-object move 1:** the camera rises off the rock, crosses the river bank and flies **through the clinic's open window**. Volumetric light shafts and dust motes. The eagle is wrapped in a green towel on the exam table (wings hidden, the real raptor hold). The rescuer's left glove rests flat on the towelled back. With her right glove she presses a grey putty pad over the stump. The camera pushes from her face (focused) to a macro of the putty wrapping the stump. |
| B4 | 13.63–17.38 / 819–1044 | "giving them the exact shape they needed to rebuild." | She peels the putty off: the hardened mold sits in her pinch, turned toward the lens to show the stump's negative imprint. The camera orbits it. She sets it on the scanner pad, and a red laser line sweeps across it while the camera tracks the line. |
| B5 | 17.38–21.13 / 1044–1269 | "They designed the missing section, 3D printed a replacement," | The monitor shows the stump scan, and a blue wireframe of the missing tip draws on and fills solid while the model turns. **Through-object move 2:** the camera pushes **into the screen**, and the CAD tip becomes the real print. We emerge at the 3D printer: the glowing nozzle (on its gantry) lays layers, and the ivory beak tip grows layer by layer (no pop-in). The DA KRAS FILMS logo is on the printer side panel. |
| B6 | 21.13–25.30 / 1269–1518 | "and attached a small metal pin to the damaged beak." | Back on the table, a macro of the stump with the eye in frame. Gloved fingers hold tweezers with a steel pin and slide it into the drilled hole in the stump. A spec glint runs along the pin, and the eye blinks. The camera slowly orbits. |
| B7 | 25.30–30.72 / 1518–1843 | "The new piece was then slid into place and secured with dental glue." | Fingertips (a pinch) slide the printed tip onto the pin until it sits flush. The glue syringe runs a bead along the seam, and the UV pen glows blue to cure it (an emission glow). The camera orbits 90° around the head, ending on her profile with the beak whole. |
| B8 | 30.72–35.30 / 1843–2118 | "And after losing the part of her beak she needed most..." | The towel opens, and she stands on the table and rouses her feathers. The rescuer steps back smiling. The eagle spreads her wings and **flies out through the open window (through-object move 3)**, with the camera chasing just behind her tail into the sunlight. |
| B9 | 35.30–40.0 / 2118–2400 | "she was finally able to eat normally again." | She lands on the same river rock and tears into a fish: the beak grips, pulls and the bite holds. Macro on the new tip doing the work. Then she lifts her head and **spreads her wings to the camera**, and the camera rushes in low to a hero frame. End on the hold with a breath and feather ripple, never a frozen frame. |

## Look (the client QUALITY BAR, which overrides the older "no DOF, no volumetrics" notes)
- **Macro close-ups dominate** (eye, beak, gloves, pin, printer nozzle), and wides are short and only for geography.
- **DOF**: f/2.8 on macros with the focus on an animated empty locked to the beak or eye, so the subject is always sharp, and f/5.6+ on wides. Nothing out of focus for more than 0.25 s.
- **Shaders**:
  - keratin SSS on the beak
  - SSS on the rescuer's skin with roughness variation
  - a wet eye with a specular catchlight
- **PBR materials**: Poly Haven wood, rock, metal, fabric and water.
- **Lighting**: a warm sun key, a strong cool rim on the eagle's white head, and a coloured fill (teal clinic, warm river). Volumetric shafts only in the clinic window move (a local volume box, to keep the render time down).
- **Motion**: motion blur ON (shutter 0.3; the bullet-time beat uses a shorter shutter so the shards stay crisp), and a speed ramp on the impact and on the window fly-through.
- The colour stays deep and saturated: AgX Punchy, a cyan sky, a teal clinic, a yellow beak.

## Risk staging (LESSONS_LEARNED)
- **Hand contacts are kept to four**, all short, each with the arm going back to the visible rescuer:
  - the flat hand on the towel
  - the putty press
  - the tweezers pinch
  - the fingertip slide plus the syringe wrap grip

  Each is checked in full-res 1080×1920 crops. If any hand fails twice, it is re-staged with the hand framed out.
- The tweezers, syringe and mold are Child Of the hand bone with no gap. The printer nozzle is always connected to its gantry.
- One instance of each beak state at a time, and the shards spawn on the impact frame only. No pop-in elsewhere.
- The camera only moves through empty space: the window opening is 1.2 m wide, and the screen push is into the display plane with the CAD scene behind it (a portal, not through a body).
- Render target: ≤120 s/frame on 4 cores (adaptive 16–48 samples, OIDN, short light paths, local volume only).

## Blocking board (`review/blocking_board.jpg`, 270×480 stills with frame numbers)
Frames: 1, 70, 120, 200 (B1) · 280, 375, 400, 525 (B2) · 622, 680, 712, 819 (B3) · 930 (B4) · 1100, 1200 (B5) · 1300, 1420 (B6) · 1700 (B7) · 1900, 1985, 2035 (B8) · 2125, 2205, 2300, 2400 (B9).
Blocking only: camera path, sets and eagle beats. Known gaps, all being built now:
- the rescuer still faces the wrong way (her back to the lens)
- no hand work yet (putty, mold, tweezers and pin, slide-on, glue)
- the CAD screen is blank, and the printer logo panel is mis-scaled
- the head feathers are pixelated (low-res scan texture), so a procedural feather shader is coming for the macros
- the bullet needs to be bigger and brighter in frame 1

DOF note: at a 0.3 m macro distance, a real f/2.8 has about 6 mm in focus, so the beak would blur (the LESSONS_LEARNED fault). Macros therefore use f/11 at 0.3 m: the background still melts, and the subject stays sharp.
