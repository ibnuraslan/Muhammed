# WTF-016 "Their Own Photo Was Hanging in the Vacation Rental": Production Plan (FAST)
VO: `blender/director/vo/WTF-016_VO.mp3`, 35.0 s, matches the script word for word (WTF2_SCRIPTS.md, WTF-016).
Film: frames 1–2100 are timed to the VO. A 2.0 s end card follows (frames 2101–2220), so the film runs 37.0 s and the camera keeps moving behind the card.
Timing rule: frame = 1 + round(s × 60), from the word timestamps. Plan v1, fast track. **Status: AUDITED (pass 1, PASS with fixes applied)**

## Phase A: research (short)
- Real case (2026): sisters from Utah stayed at a San Diego-area rental. The dad spotted himself in a large aerial beach canvas.
  The host said the decorator was a local photographer who shoots aerial beaches and enlarges them as rental art.
  The family believes it was shot about 10 years earlier at Mission Beach or Imperial Beach, on a trip for the brother's soccer tournament.
  Sources: [FOX LA](https://www.foxla.com/news/family-discovers-photo-themselves-san-diego-airbnb),
  [Fox News](https://foxnews.com/travel/sisters-viral-video-reveal-truth-eerie-family-photo-discovered-rental-home),
  [View from the Wing](https://viewfromthewing.com/a-family-checked-into-a-san-diego-airbnb-then-dad-spotted-himself-in-the-giant-beach-photo-on-the-wall/).
- **Accuracy rules:**
  - The figures in the print are TINY and faceless from above. The family recognised them by build and **swimsuits**, never by faces. So the photo figures have no readable faces, and the match is carried by colour and silhouette: the mustard top, the dark hair and the same build.
  - The daughters are adult sisters now. In the photo, 10 years earlier, they were kids.
  - Sky over the beach: clear aqua with no clouds (director rule). This is California daylight.
- **Needed:** MAIN (the father, rigged), WOMAN (an adult daughter), CHILD_TEE and CHILD_OVERALLS (static, used ONLY inside the photo and the flashback, waist-deep in the water, so no limbs need animating), a rental living room with an open front door (a view of palms and aqua sky), a large framed canvas, a phone, a drone, and a beach set (sand, turquoise water, a few umbrellas, a row of beach houses).

## Phase B: approaches (scored 1–5: originality / clarity / retention / feasibility)
| # | Idea | O | C | R | F |
|---|---|---|---|---|---|
| 1 | **Photo portal:** the canvas is a window. The camera pushes INTO the print and becomes the drone that took it, then pulls back OUT of the print to the family in the room | 4 | 5 | 5 | 4 |
| 2 | Split-screen comparison board (photo vs family portrait) | 2 | 4 | 3 | 5 |
| 3 | Start on the drone flashback, then reveal the rental | 3 | 3 | 3 | 3 (slow hook, MAIN late) |
**Chosen: 1.** It gives one continuous camera feel, the push-through and pull-out are motivated by the photo itself, and there are only 2 sets.

## Phase C: architecture
- **Hook (0–2 s):** frame 1 is bright and low on the DA KRAS FILMS doormat in a sunlit doorway. MAIN's grey slides step over it at 0.3 s, and the camera rises up his body to his face as he strides into the rental.
- **Primary line:** arrival → he notices the photo → "that's me" match → the daughter matches the brother and the swimsuits → the call to the owner → INTO the photo (the drone, the photographer's method) → the drone captures the family a decade earlier → OUT of the photo, back to the room: the same house.
- **Secondary line, background, DCU:** NONE (client rule). Only the narrated story is shown.
- **Escalation:** one figure matches (ring 1) → a second match (the brother) → a third (the swimsuits) → the photographer is revealed → the full loop (they are IN the house's own photo).
- **Anticipation:** "Who is that?" opens at 7.6 s and pays off at 10.2 s. "How did it get there?" opens at 18 s and pays off at 25–29 s.
- **Highlight device (the only deliberate outlines):**
  - A soft **yellow glow ring** (emissive torus card, 2 px soft edge, pops in over 6 frames with a scale overshoot) goes round a photo figure.
  - A **matching ring** pops round MAIN's face in a side-by-side framing.
  - Viewfinder **corner brackets** appear in the drone POV.
  - Nothing else gets an outline.
- **Callback and loop:** the doormat logo from frame 1 returns in the final pull-back. The mustard-top ring from 7.6 s returns at 33.4 s.

## Global build spec (lean)
- **Render:** 1080×1920, 60 fps, Cycles CPU, 64–96 spp + OIDN, AgX Medium High Contrast. Preview at 540×960, 30 fps. Motion blur 0.5.
- **Look (STYLE_BIBLE):** cool teal/cyan environment with warm subjects.
  - Room walls in pale aqua (#BFE6E4), a white oak floor, a teal sofa against the wall that is NEVER sat on, and warm sun through the door.
  - Beach: turquoise water (#2CD3D9 to #13A9B8 deep), warm sand (#F2D9A6), and a clear aqua sky gradient with no clouds.
  - style_check.py must PASS.
- **Sets:**
  - **(A) RENTAL LIVING ROOM.** Base it on a Poly Haven/Sketchfab CC0 interior, or build it procedurally: walls, a door frame, a doormat, a sofa, a side table and a lamp. The canvas hangs above the sofa, 1.6 × 1.0 m, with a thin natural-wood frame. Through the open door you see 2 Quaternius CC0 palms and an aqua sky.
  - **(B) BEACH, live in shots 7–8.** The same scene is rendered once, straight down, to make the PHOTO TEXTURE (4K still) used on the canvas, so the canvas and the flashback match exactly.
- **The photo (one 4K still from set B, top-down, 35 mm, from 40 m):**
  - The family stands in the turquoise water about 6 m from the shoreline. Waist-deep water hides the kids' legs, and a gentle foam ring sits round each body.
  - The MAIN rig stands in his mustard tee, posed with one arm half-raised. He is the "younger MAIN": same model, and age can't be read at that size.
  - Two "daughters": CHILD_OVERALLS and CHILD_TEE recoloured as swimsuits. Girl 1 wears red and cream stripes, which echo WOMAN's rugby shirt, a deliberate match. Girl 2 wears coral.
  - The "younger brother": a CHILD_TEE duplicate in a blue tee, smaller (scale 0.85).
  - About 8 other bathers as distant static low-poly figures (Quaternius CC0) for realism, never rung.
  - Place the MAIN figure on a rule-of-thirds point of the print so the ring is clear of the caption band when the canvas is framed.
- **Caption band:** y 1150–1450 px. Every ring, face and hand stays above y 1100 or below y 1500.
- **Logo:** DA KRAS FILMS printed on the coir doormat (natural surface). It is readable 0.0–1.8 s (shot 1) and 33.6–37.0 s (shot 9).
- **Hands:** only 2 contacts in the film.
  1. MAIN points at the photo (an open point, no contact, 20 cm clear of the canvas).
  2. MAIN holds a phone (Child Of the right hand, fist round it, camera on the right side).

  WOMAN has no hand contacts and does a short point at most. The kids are never animated.
- **Audio:** peak ≤ −6 dBFS. SFX only for visible actions. The VO stays on top, with the SFX 10–14 dB under it.

## Phase D: shot list
Format: time in s (start frame–end frame) · VO · set · framing and camera · MAIN · other bodies · props · highlight · SFX (frame).

**S1 · 0.00–3.10 s (f1–186) · "A family checked into a vacation rental in California when…" · Set A doorway**
- **Camera:** opens ground-level on the doormat logo, bright with sun from behind. At f19 MAIN's slide steps onto the mat. A rising dolly goes up his body (knee at f61, chest at f100), then a slow dolly back as he walks in. At f122 ("California") it is a medium-wide, with the palms and aqua sky in the doorway behind him. New angle about every 1 s: low mat → rising → 3/4 front walk.
- **MAIN:** mocap walk in (foot-locked) with a relaxed, happy look round the room. His hands are empty and swing naturally; no luggage, to avoid contacts.
- **Other bodies:** WOMAN walks in 1.5 m behind him, partly in focus, from f90 (a short walk, or a static GLB on a path with a gentle sway if her rig isn't ready).
- **Props:** doormat, door, palms.
- **Highlight:** none.
- **SFX:** slide steps f19, f52, f86, f120, f154 (soft footsteps on coir, then wood). Door creak f1–30 only if the door visibly swings (it does: it ends its swing open behind them).

**S2 · 3.10–7.18 s (f187–431) · "…the father noticed something strange about a photograph hanging on the wall." · Set A**
- **Camera:** a medium close-up of MAIN from 3/4 front. At f211 ("noticed") his head snaps right and the camera whip-pans past his shoulder (motion blur, whoosh) to find the canvas over the sofa (f253, "strange"). A slow push toward the canvas follows, with the photo filling 70% of the frame by f375.
- **MAIN:** stops mid-step and does a double take (head turn, brows up, then a slight squint). In the push his shoulder stays in the left frame edge, filling under 20% of it (no lens blocker).
- **Other bodies:** WOMAN is soft in the background, turning to look.
- **Props:** canvas, sofa, lamp.
- **Highlight:** none.
- **SFX:** foot scuff stop f205. Whoosh on the whip f215–245.

**S3 · 7.18–10.96 s (f432–658) · "One of the men standing in the water looked exactly like him." · Set A (photo)**
- **Camera:** pushes into the print surface (canvas weave visible) toward the MAIN figure. At f457 ("men") **yellow ring 1** pops round the mustard-top figure. At f524 ("looked exactly") the camera slides left and rises so that MAIN's face leans into the left half of the frame, with the ringed photo figure on the right: a side-by-side framing at matching sizes (the photo region is magnified by the push). At f614 ("him") **ring 2** pops round MAIN's face.
- **MAIN:** leans in (he bends at the hips) with wide eyes and his jaw slightly dropped. At f560 his right hand points (open point, finger 20 cm from the canvas, no contact). He turns his eyes to the camera at f630.
- **Other bodies:** none.
- **Props:** canvas.
- **Highlight:** ring 1 (photo figure) and ring 2 (face). The rings fade out by f650.
- **SFX:** soft "pop" ring tick f457 and f614 (a UI-style highlight sound tied to the visible ring; keep it subtle). Cloth rustle on the lean f535.

**S4 · 10.96–14.46 s (f659–868) · "When his daughters looked closer, they recognized their younger brother…" · Set A**
- **Camera:** an over-shoulder two-shot from behind, between MAIN (left) and WOMAN (right), looking at the canvas, framed on the photo figures. WOMAN steps in beside MAIN at f670–720 and leans in (bends at the hips) at f691. The camera then pushes past their heads (no head merge: 25 cm clear) into the print. At f803 ("younger brother") a **yellow ring** pops on the small blue-tee boy next to the MAIN figure.
- **MAIN:** turns his head to her, then back.
- **Other bodies:** WOMAN (a daughter, adult) steps in with brows up, then an open-mouthed laugh of recognition at f760.
- **Props:** canvas.
- **Highlight:** brother ring.
- **SFX:** WOMAN steps f670, f700. Ring tick f803.

**S5 · 14.46–17.98 s (f869–1079) · "…and even remembered the swimsuits they owned ten years earlier." · Set A (photo macro, then reveal)**
- **Camera:** a macro track across the print from the brother to the two girls. At f917 ("swimsuits") a ring pops round the red/cream striped swimsuit. The camera rack-pulls out at f973 ("ten years") to reveal WOMAN's face on the right with her red/cream rugby shirt, so the stripes visibly echo, then continues to orbit round to the front of the pair.
- **MAIN:** at frame left, nodding.
- **Other bodies:** WOMAN gives a short point at her own shirt, a hand-open gesture with no contact.
- **Props:** canvas.
- **Highlight:** swimsuit ring.
- **SFX:** ring tick f917. Cloth on the gesture f990.

**S6 · 17.98–21.60 s (f1080–1296) · "Confused, they contacted the owner, who explained that a local photographer…" · Set A**
- **Camera:** a front medium close-up on MAIN's right (hand) side. At f1080 he lifts the phone from his chinos pocket area: the phone is Child Of the right hand, with a fist round it the whole time it is visible. Through f1080–1135 a close-up insert move on the phone screen shows a clean call UI reading "HOST" (no ring sound). At f1171 ("owner") the phone is at his ear and the camera arcs round to a 3/4 profile with the canvas behind him. At f1251 ("local photographer") MAIN's eyes go up to the canvas and the camera tilts and pushes toward it to set up S7.
- **MAIN:** confused frown, listens, then a slow "ohhh" of realisation. His left hand stays at his side, apart from the right arm.
- **Other bodies:** WOMAN is soft in the background.
- **Props:** phone (Sketchfab CC0 smartphone).
- **Highlight:** none.
- **SFX:** phone-out cloth rustle f1085. Screen tap f1120 (visible thumb on screen). Phone-to-ear cloth f1165.

**S7 · 21.60–25.22 s (f1297–1513) · "…took aerial photographs of beaches to decorate vacation homes." · PUSH-THROUGH into Set B**
- **Camera:** the push continues THROUGH the print surface at f1297–1315 (the canvas weave dissolves into real water, no blank frame) into the live beach set. It follows a **drone** (Sketchfab CC0 quadcopter) from above and behind as it rises over turquoise water and the bright beach. At f1371 ("photographs") the drone's gimbal tilts down. At f1419 ("decorate") the camera banks right along the shoreline to reveal the row of pastel beach rental houses, for "vacation homes" (f1463).
- **MAIN:** not on screen in this shot (2.6 s only).
- **Other bodies:** distant bathers (static).
- **Props:** drone, houses, umbrellas.
- **Highlight:** none.
- **SFX:** whoosh through the print f1297. Drone rotor hum (the drone is visible) f1315–1513, low. Gimbal servo tick f1371.

**S8 · 25.22–29.76 s (f1514–1786) · "The photographer had apparently captured their family on a previous vacation a decade earlier," · Set B**
- **Camera:** pushes into the drone's lens (f1514–1560), becoming the drone POV looking straight down. The family is in the water: young MAIN (rigged, an idle sway and a small arm wave at f1626), the two girls and the brother (static, waist-deep, gentle bob via an object-level up/down of 1 cm). At f1586 ("captured") **viewfinder corner brackets** close in round the family. At f1626 ("family") there is a shutter blink: a 2-frame 15% darkening vignette, never black. The POV keeps drifting up slowly. At f1734 ("decade earlier") the image settles exactly into the composition of the photo texture.
- **MAIN:** the young MAIN in the photo pose, waving.
- **Other bodies:** 3 static kids.
- **Props:** water, foam rings.
- **Highlight:** viewfinder brackets.
- **SFX:** rotor hum continues. Shutter click f1626 (the drone's camera is the visible source in the previous beat; keep it soft). Soft water lap f1560–1786.

**S9 · 29.76–37.00 s (f1787–2220; VO ends at about f2083, end card f2101–2220) · "…and without knowing it, they had booked the very house with their own photograph hanging inside." · PULL-OUT back to Set A**
- **Camera:** pulls back from the matched aerial frame. The canvas frame edges enter the shot at f1817 and the room appears round it (a match-move pull-out). MAIN and WOMAN stand in front of it, looking at each other. The camera keeps pulling back and arcing toward the doorway (f1891 "booked", f1938 "very house"). At f2003 ("own photograph") **the yellow ring** from S3 re-pops round the mustard figure in the print, as a callback. MAIN turns from the photo to the camera and shakes his head with a disbelieving grin (closed mouth, no teeth grimace). By f2053 the camera is low in the doorway with the doormat logo readable in the lower foreground. The end card (2 s, credits only) overlays from f2101, while the camera continues a slow rise and dolly-out through the door. It never holds still.
- **MAIN:** reaction, head shake, grin.
- **Other bodies:** WOMAN laughs and turns to him.
- **Props:** canvas, doormat.
- **Highlight:** callback ring.
- **SFX:** soft whoosh on the pull-out f1787. Ring tick f2003. Shoe scuff on MAIN's turn f2010.

### MAIN screen share
MAIN is on screen in S1–S6 (0–21.6 s, with only his face or shoulder in parts of S3), in S8 (the young MAIN in the water) and in S9. That comes to about 27 of 37 s, roughly **73%**, against a target of ≥50%. He is the lead: the father.

### Asset list
| Asset | Source |
|---|---|
| MAIN rig | existing (claude/c27-fortyfruit-v201 + c32 hair/skin fix) |
| WOMAN | cast_nl rig (static GLB fallback with whole-body moves) |
| CHILD_TEE ×2, CHILD_OVERALLS | existing static GLBs, recoloured, waist-deep in water |
| Drone, phone, palms, beach umbrellas, houses, sofa, lamp | Sketchfab CC0/CC-BY, Quaternius CC0, Poly Haven (record in CREDITS.md) |
| Water, sand, sky, canvas weave, doormat | procedural |
| Tripo | none needed |

## Phase E: audit, pass 1
| Test | Result | Note / fix applied |
|---|---|---|
| Hook: moving 3D with MAIN in the first 2 s, bright frame 1 | PASS | The sunlit doormat and MAIN's step at 0.3 s. |
| MUTE | PASS | Rings and the side-by-side framing tell "it's him" without the VO. The portal in and out of the photo tells the drone origin. |
| CLARITY | PASS | One subject per beat. The rings carry the matches. |
| PREDICTABILITY | PASS (after fix) | S4 and S5 both pushed into the print in the same way. **Fix:** S5 now starts as a lateral macro track and ends on a rack-pull reveal of WOMAN's shirt echo, not a push. |
| CONTINUITY | PASS | The canvas texture is a still rendered from set B, so the flashback matches the print exactly. Daylight is consistent throughout. |
| PERFORMANCE | PASS | Double take, lean, point, listen, realisation, grin. The static kids appear only inside the print or the flashback, waist-deep with a bob. |
| PAYOFF | PASS | "Who?" is resolved at 10.2 s and "how?" at 29 s. The callback ring and the doormat close the loop. |
| REWATCH | PASS | (1) The striped swimsuit echoes WOMAN's rugby shirt. (2) The row of beach houses in S7 includes the rental's pale-aqua facade with the same doormat. |
| PRODUCTION (≤120 s/frame, 2 sets, 2 hand contacts) | PASS | The photo is one 4K render. Water is a simple shader with no simulation. |
| Accuracy | PASS (after fix) | The first draft gave the photo figures readable faces. **Fix:** the figures are faceless at print scale, and the match is by build and clothing, as the real family described. |
| Studio gates: no static hold >2 s, no dark/blank frames, no camera in meshes, no lens blockers | PASS (after fix) | S8 shutter: a full white or black flash was banned. **Fix:** a 2-frame 15% vignette only. S2 shoulder limited to under 20% of the frame. |
| Caption band clear (y 1150–1450) | PASS | Rings and faces are placed above or below the band. Check in the blocking render. |
| No side gags / SFX visible-source only | PASS | No ring sound for the phone. Rotor hum only while the drone is on screen (S7). The S8 shutter is tied to the drone camera that was just shown. |
| Sky clear aqua, no clouds | PASS | Gradient world, no cloud texture. |
| Logo ≥1.5 s on a natural surface | PASS | Doormat 0–1.8 s and 33.6–37 s. |
| Credits only on a 2 s end card; last shot moving | PASS | End card f2101–2220 over a moving dolly-out. |
| Seating/posture | PASS | Nobody sits or kneels. Leans are bends at the hips. |
| Hands | PASS | Point with no contact. Phone Child Of the right hand, with the camera on the hand side. No crossed arms. |

**Pass 1 verdict: PASS** (four fixes applied above). Open risks:
1. The WOMAN rig may not be ready. The fallback is a static GLB with a path and sway, and a lean via a whole-body tilt.
2. Ring 2 on MAIN's face must stay out of the caption band in S3. Frame his face at y 500–900.
3. The push-through texture-to-3D handoff at f1297–1315 needs a test render to avoid a visible pop.
