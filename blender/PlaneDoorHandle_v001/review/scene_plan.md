# C07 PlaneDoorHandle v001: scene plan (step 1)

**Film:** What happens if you try to open a plane door mid-flight? 1080×1920, 60 fps, Cycles, ONE continuous camera.
**Timing:** blocked at 2.4 words/s from 0.3 s (112 words). Frames 1–2861 (47.7 s). Every beat is keyed in its own block from
`scripts/beats.py`, so when the client VO arrives the beat starts change and `02_animate.py` is re-run. Character motion is never
time-stretched: longer beats get longer idles.

| Beat | Frames | VO |
|---|---|---|
| B1 | 19–268 | If someone pulls the emergency door handle during a flight, |
| B2 | 269–643 | most people think the door would suddenly fly open and passengers would be sucked outside. |
| B3 | 644–1318 | But at cruising altitude, the pressure inside the cabin pushes the door so tightly into place that a person usually wouldn't be strong enough to open it. |
| B4 | 1319–1518 | That doesn't mean pulling the handle is harmless. |
| B5 | 1519–1768 | The crew can be alerted immediately, flight attendants will intervene, |
| B6 | 1769–2218 | and if the situation becomes dangerous enough, the pilots may divert the aircraft and make an emergency landing. |
| B7 | 2219–2568 | So trying to open the door probably won't throw everyone out of the plane. |
| B8 | 2569–2861 | But it could still bring the entire plane back down. |

## Set, cast and look
- **Set:** our own airliner cabin and cockpit from NoPilotPlane v012 (purple bulkhead, wine carpet, blue seats). It now has a real
  forward left **plug door**: a curved white door with a big red lever, a yellow plate behind the lever, an outer skin lip that overlaps
  the frame (this is what the pressure pushes into), a porthole, a green/red door lamp, and an aft grab bar.
- **Outside:** a dusk sky (orange horizon, magenta, deep indigo), farmland 1.3 km below, cloud banks. A generic white/blue/orange
  airliner (CC-BY Sketchfab 737 shape, our own livery, no airline name), and a runway with edge, threshold, approach and PAPI lights.
- **Cast:** one MPFB model each, in real MakeHuman garments:
  - the **man** (plain deep-red long-sleeve top, jeans)
  - the **flight attendant** (teal blouse, navy skirt, ponytail)
  - the **captain** with a headset, and the first officer
  - nine passengers
- **Logo:** DA KRAS FILMS on the purple panel over the cockpit doorway (it reads as the camera flies up the aisle into the cockpit,
  B5→B6, about 1.5 s) and on the galley cart.
- **Grade:** the myth (B1–B2) plays in a hot "imagination" grade (warm, magenta lift, extra saturation). The rewind is cyan and
  desaturated. Reality is the normal AgX Punchy look.

## Beat by beat (image, action, camera)
1. **B1 (0–4.5 s), the myth, frame 1 already moving.**
   - Image: a 3/4 front close-up of the man's straining face and his fist on the red lever, already yanking it up. His other palm is
     braced flat on the door. The door lamp flashes red.
   - Action: the seal bursts into white decompression fog (f38) and the door blasts out into the sunset sky, tumbling away (f46).
     Cups, napkins, magazines, pillows and a blanket rip toward the hole. Yellow oxygen masks drop and swing toward it. Passengers
     duck and throw their hands up. The man is thrown at the hole and catches the aft grab bar with one hand.
   - Camera: whips back from the close-up and pulls up the aisle through the debris stream, showing the hole, the sky, the man
     clinging and the passengers.
2. **B2 (4.5–10.7 s).**
   - Camera: arcs round to the row-5/6 passengers' terrified faces with the gaping hole behind them, then to the man's face. He looks
     back at the cabin, screaming, feet sliding to the sill.
   - "...sucked outside": his grip slips and he is pulled out head first. The camera rushes to the edge of the doorway and watches
     him tumble away below the wing into the clouds.
   - **Rewind (≈1 s):** everything runs backwards fast, cyan grade: he flies back in, the door slams back, the debris returns, the
     masks retract. It lands on reality.
3. **B3 (10.7–22 s), reality.**
   - Image: the same close-up, but now the lever only creaks a few degrees. He heaves again and again, the brows knotted, the jaw
     clenched, the lever rattling.
   - Through-move: the camera tilts down onto his hands and **rises straight up through the cabin ceiling** (hidden while the camera
     looks down, so nothing pops).
   - The cutaway: it ends in a top-down view of the "roofless" cabin, a clean section cut with a coral cap on the wall tops.
     Passengers in their seats, the FA in the galley, the man at the door. Clouds and farmland are far below and the wing is beside us.
   - The pressure: glowing orange arrows grow from the cabin air and push outward at every wall. Big red-hot arrows hammer the door
     outward into its frame, and thin blue outside-air arrows push weakly back.
   - The camera orbits down to a high 3/4 view as he keeps heaving and fails, then descends back in through the ceiling (looking
     steeply down, so the ceiling returns unseen) to his exhausted face.
4. **B4 (22–25.3 s).** He gives one more furious yank. The door lamp and the mood strips go red and flash. Seen from the forward
   galley: his face in profile and the row-5/6 passengers turning to stare at him.
5. **B5 (25.3–29.5 s).** The flight attendant hurries from the galley, grips his right forearm (real hand contact) and pulls it off
   the lever, her other palm up: "stop". He turns to her. The two-shot is taken from just aft of the door, with both faces. The camera
   then flies up the aisle, under the DA KRAS FILMS panel.
6. **B6 (29.5–37 s).**
   - The camera passes through the open cockpit doorway. The captain radios with his headset: his mouth moves, his left hand is on the
     yoke and his right on the throttles. The FO turns to him.
   - "Divert": the yokes roll left and the throttles come back.
   - Through-move: the camera turns to the windscreen and **flies out through it**.
   - Outside, it swings ahead of and beside the nose and pulls back: the airliner banking hard left against the sunset.
7. **B7 (37–42.8 s).**
   - The camera slides along the left side to the **closed door seen from outside** (its seam is visible): it did not open.
   - Speed ramp: the plane noses down and dives through the cloud deck, then bursts out low over farmland with the runway lights ahead.
8. **B8 (42.8–47.7 s).**
   - The camera drops to the runway edge ahead of the touchdown zone. The approach lights stream past and the jet flares and
     **touches down with a puff of tyre smoke on "back down"**.
   - It ends with a slow push toward the rolling jet in the dusk light.

## Rules handled up front
- Hands: the lever is an underhand wrap grip (`grip_object`). The brace is a flat palm placed on the door surface. The grab bar is a
  wrap grip. The FA grips a helper ring that rides his forearm, so her fingers stay outside the sleeve. The captain uses the same yoke
  and throttle grips as the approved NoPilotPlane v012.
- Contact staging: the window seat next to the door is left empty, so no legs cross the man's feet.
- Camera: it moves only through empty space and the hidden ceiling. The windscreen pane it flies through is hidden 0.1 s before.
  The interior is hidden once the camera is outside. f/8+ (DOF off).
- No pop-in: the ceiling hides and returns only while it is out of view. The debris/masks/fog appear only through motion. The FA is
  hidden during the myth, while she is off-camera.
- The airliner has no airline name or logo. Our logo is the only text-like element.
