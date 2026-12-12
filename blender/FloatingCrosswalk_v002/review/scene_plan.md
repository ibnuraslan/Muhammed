# C15 FloatingCrosswalk v001: scene plan (step 1, before detailed build)

Film: "The Crosswalk That Looks Like It's Floating". 1080×1920, 60 fps, Cycles, ONE continuous camera, no cuts.
Timing: blocked at 2.4 words/s from 0.3 s (end ≈ 44.9 s, frame_end 2731) until the client VO arrives; every beat is keyed in its own time block so it can be retimed per beat.
Board: `review/blocking_board.jpg` (15 blocking stills, 270×480, real set and cars; the blue cylinders are stand-ins for the two painters).

## The trick, done for real
The crosswalk is a true anamorphic decal, not a 3D model. For each of the 9 stripes we define a virtual block 0.45 m tall standing on the road, and project every face of it onto the road along rays from the design eye E (driver's eye: x 1.38, 7.5 m before the near stripe edge, 1.20 m high):
- the white top projects exactly onto an ordinary white stripe (the workers really paint plain stripes),
- the front face, side face and cast shadow project into long grey and near-black shapes "underneath and beside" the stripes.

From E the paint is identical to solid blocks (board stills 8, 9 and 13). From above it is a stretched, strange pattern (still 6). Off-axis it collapses to flat paint (stills 14 and 15). All of this comes from the geometry, with no fake blending.

## Set
- A city street, 2 lanes plus kerbs and tiled sidewalks, trees, lamps, pedestrian lights and apartment blocks on both sides, in bright animated colour (AgX Punchy, saturated blue sky).
- Crosswalk A (y -55) for the opening. Crosswalk B (y 0) is painted by the workers.
- Cars: two Kiri '86 sedans (CC-BY, real interior, seats and steering wheel). Car1 is blue (opening), Car2 is red (the driver beat). Badges are removed and plates blanked.
- Parked cars line the far kerb. The painters' white van is parked past crosswalk B.
- Logo: DA KRAS FILMS on the van's rear doors (facing the camera through beats B1b–B4, about 15 s) and on its street-side panel.

## Beats (time = block start at 2.4 w/s)
| # | Time | VO | Image and action | Camera |
|---|---|---|---|---|
| 1 | 0.0–1.4 s | "They paint ordinary white crosswalk…" | OPEN, frame 1 already at 15 m/s: the driver's POV inside Car1 (hood and dash edge at the bottom, no hands in frame). Crosswalk A's 3D blocks float across the road ahead, and the car slams on the brakes: the nose dives and the frame pitches. | In-car at eye height, travelling with the car. |
| 2 | 1.4–2.6 s | "…stripes onto the road," | The car skids, tyre smoke puffs from the front wheels. The camera keeps going by inertia OUT THROUGH THE WINDSHIELD (glass hidden for the 8 frames of the pass, pillars clear of the lens) and over the hood. | **Through-object move**, speed ramp. |
| 3 | 2.6–4.0 s | | The camera skims low over crosswalk A, which now reads as flat paint (a first hint of the trick), then whips up the street toward B. | Fast dolly, 3 m high, decelerating. |
| 4 | 4.0–6.0 s | "…then add carefully placed…" | Painter 1 (MPFB, real worksuit garment, cap) pushes a long-pole roller along the last white stripe. Fresh white paint appears exactly under the roller (keyed reveal). The van's rear doors with the logo sit behind him. | Arc around him at 2.5 m, roller and face in frame. |
| 5 | 6.0–8.2 s | "…dark shapes underneath and beside them." | Painter 2 rolls a dark grey front shape. The paint again follows the roller, with real roller-to-road contact. | Low push-in to the roller (f/8), then rising. |
| 6 | 8.2–12.8 s | "From above, it looks like nothing more than a strange pattern." | Both painters step back onto the kerb (walk, then idle with head turns). The finished pattern from straight above: stretched trapezoids that mean nothing. | Crane up to a 20 m drone shot, slow rotation. |
| 7 | 12.8–16.6 s | "But when a driver approaches from the correct angle," | The pattern starts to resolve. | **KEY MOVE**: one continuous swoop from overhead down and back to E. |
| 8 | 16.6–22.8 s | "…the shadows make the white stripes appear to rise off the road like solid blocks." | Arriving at E: the flat paint "rises" into solid floating blocks (it happens in the camera, from the geometry). | Lands exactly at E on "rise", then a slow on-axis creep. |
| 9 | 22.8–24.9 s | "And that's exactly the point." | The blocks look like a wall across the road. | A small push-in at E, with a gentle sway. |
| 10 | 24.9–28.2 s | "Drivers who might normally speed through a crosswalk" | Car2 roars past the camera from behind at speed (whoosh). | Whip to track alongside its left side. |
| 11 | 28.2–32.0 s | "…suddenly think there's something directly in front of them" | The driver's face through the open window: eyes widen, brows up, mouth opens, head jerks back. Hands at 10 and 2 on the wheel, checked in full-res crops (or framed out if they aren't clean). | Tracking at the window, chest-up. |
| 12 | 32.0–33.6 s | "…and instinctively slow down." | Brake: the nose dives, the body rocks, and the car stops with the driver's eye just behind E. | Pull back to a 3/4 front. |
| 13 | 33.6–37.8 s | "So instead of installing an actual barrier across the road," | The driver's-seat view: the hood at the bottom, the blocks a solid barrier ahead. | Rises over the hood to E. |
| 14 | 37.8–42.4 s | "…they created one that disappears the moment you look at it" | The blocks visibly collapse into flat skewed paint as the camera leaves the axis. | Slides sideways off-axis at low height. |
| 15 | 42.4–45.5 s | "…from anywhere except the driver's seat." | Car2 rolls forward and drives straight over the flat paint. END on the car crossing the plain stripes. | A low side view with a slow push. |

## Risk control (LESSONS_LEARNED)
- Hand contacts: 4 pole grips (2 painters × 2 hands, `wrap_grip`, Child Of the hand bones) and 2 wheel grips (driver). If the wheel hands aren't clean in full-res crops, they get framed out (window shot from chest up).
- No hands in the in-car opening POV.
- The windshield pass hides the glass for 8 frames with `hide_render` + `hide_viewport`, and the pillars and frame are checked against the frustum on every frame.
- No camera through bodies. The overhead uses a 3° tilt (no Track To flip). Horizon level.
- Paint reveal is keyed to the roller position (no Scene Time). The tyre smoke is hand-keyed puffs (no volumes).
- One instance of each car, the van and each painter.
