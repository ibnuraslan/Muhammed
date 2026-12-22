# Competitor deep analysis: 13 reference reels + negative example (Dec 22 2026)

Client brief: the competitor has "a very solid style close to realism", colour that is "not too saturated, not too
bright, lively", a camera that "changes every ~0.5 s", highlight devices (the glowing outline where the missing
daughter was), insane animation, solid skin, constantly changing faces, exaggerated readable acting, and next-level
scene planning. Our C32 HighwayHouse reads "lame, boring, cartoonish" next to it. This document measures every claim.

Builds on `references/REFERENCE_BATCH_02_MOTION_60FPS.md` (branch claude/ref-motion-60fps): it holds the
per-frame **animation** numbers (blinks, head turns, expression rate, gesture strokes). They are summarised in §6 and
not re-measured here. This pass adds **camera cadence, colour/grade, scene density, devices, and our own films**
measured with the same tools.

## 0. Sources and method
- Drive folder 19QofhPpKqy1Qun3k90_KPrFEHJddks7P: **all 13 files downloaded**. "Experience (1)" is byte-identical to
  "Experience", so there are **12 unique films**. All are 720×1280 at 29.97 fps (two are 30.00), H.264 at about 1.0–2.0 Mb/s.
- Ours, measured the same way: C32 HighwayHouse_v102 preview (no captions, 540×960 at 60 fps, from branch
  claude/c32-highway-v102), finals2k PaperclipHouse and BalconyToddler. The negative example is
  `reference/negative/PimpleSqueeze_LOW_QUALITY_example.mp4` (23.2 s, 30 fps).
- Tools (scripts kept out of the repo because the disk is full; the method is reproducible from this description):
  every native frame decoded with OpenCV, downscaled to 180×320.
  - **Camera:** LK optical flow on 300 features, then a RANSAC partial-affine fit giving zoom (log scale/s),
    translation (frame-widths/s) and roll. A frame counts as "moving" if zoom >0.03/s, pan >0.03 fw/s or roll >1°/s
    (5-frame smoothing). Move segments are runs of one dominant type (Hold / push-In / pull-Out / Pan or orbit /
    Whip >0.6 fw/s), with blips under 6 frames merged.
  - **Set-up changes:** a composition change is counted when the frame differs strongly from the frame 0.4 s earlier
    (HSV histogram Bhattacharyya >0.35 or 9×16 thumbnail correlation <0.3). The 0.4 s window floors the median, so
    use the mean "every X s" figure.
  - **Colour:** every 5th frame at 360×640: HSV mean S and V, Rec.709 luma mean, standard deviation, p2 and p98,
    clipped (>250) and crushed (<8) fractions, Hasler–Süsstrunk colourfulness, teal fraction (hue 160–220°, S>0.15)
    and warm fraction (hue <50° or >340°).
  - **Detail and depth of field:** Canny edge density, plus Laplacian-variance ratio between the sharpest and softest
    tiles (log10; above 0.8 means visible depth of field), both computed above the caption band.
  - **Visual:** 1 fps timestamped contact sheets for all 12 films and C32, read shot by shot, plus a 6 fps strip
    of the Taxi "vanished" device (one sheet is committed: `reference/sheets/V01_ghost_strip.jpg`).
- **Caveat:** the skin mask (YCrCb) also catches orange or yellow shirts, sand and pink tissue, so skin *coverage*
  numbers are unreliable and not used. Skin *tone* medians are only used where faces dominate.

Video key (Drive order): V01 Taxi/daughter · V02 Attic $45k · V03 Gumbo · V04 Egg/blowtorch · V05 Experience/fishing
(V06 duplicate) · V07 Piranha · V08 Hollow mask · V09 Chipotle · V10 Dinner surprise · V11 Vet cat · V12 Dirty soap ·
V13 Moms finding things. (Batch 02 used v01–v12 without the duplicate: V07→v06 … V13→v12.)

## 1. Pooled measured numbers

### 1a. Camera and cadence
| Film | Dur s | Hard cuts | Set-up change every | Frames moving | Longest still | Move segment median | Move changes/s | Median image flow (px/f @180w) | Zoom p90 (log/s) |
|---|---|---|---|---|---|---|---|---|---|
| V01 Taxi | 48.4 | 8 | 0.68 s | 98% | 0.37 s | 0.53 s | 1.28 | 1.14 | 1.39 |
| V02 Attic | 43.8 | 2 | 0.86 s | 99% | 0.23 s | 0.70 s | 1.00 | 0.75 | 0.86 |
| V03 Gumbo | 36.5 | 0 | 0.69 s | 100% | 0.03 s | 0.57 s | 1.37 | 1.56 | 0.96 |
| V04 Egg | 36.5 | 1 | 0.70 s | 100% | 0.13 s | 0.53 s | 1.26 | 2.12 | 1.32 |
| V05 Fishing | 45.0 | 0 | 0.75 s | 99% | 0.47 s | 0.53 s | 1.18 | 3.14 | 1.23 |
| V07 Piranha | 25.8 | 0 | 0.65 s | 100% | 0.00 s | 0.50 s | 1.39 | 3.01 | 1.95 |
| V08 Hollow mask | 34.3 | 7 | 0.98 s | 100% | 0.10 s | 0.80 s | 0.90 | 0.91 | 1.20 |
| V09 Chipotle | 59.2 | 1 | 0.67 s | 100% | 0.00 s | 0.63 s | 1.23 | 2.72 | 1.13 |
| V10 Dinner | 64.7 | 1 | 0.95 s | 100% | 0.03 s | 0.62 s | 1.17 | 1.22 | 1.21 |
| V11 Vet cat | 31.5 | 7 | 0.64 s | 97% | 0.80 s | 0.47 s | 1.72 | 1.80 | 1.57 |
| V12 Soap | 30.4 | 0 | 0.84 s | 100% | 0.00 s | 0.70 s | 0.92 | 2.01 | 1.36 |
| V13 Moms | 43.5 | 1 | 0.71 s | 100% | 0.00 s | 0.47 s | 1.40 | 2.64 | 2.39 |
| **Reference median** | | **1** | **0.72 s** | **100%** | **0.08 s** | **0.55 s** | **1.25** | **1.9** | **1.3** |
| C32 HighwayHouse (ours) | 42.9 | 5 | 0.67 s | 100% | 0.15 s | 0.54 s | 1.35 | 1.60 | 2.13 |
| PaperclipHouse (ours) | 33.3 | n/a | 0.90 s | 90% | 0.40 s | 0.47 s | 1.41 | 0.25 | 0.20 |
| BalconyToddler (ours) | 29.2 | n/a | 0.77 s | 87% | 1.07 s | 0.50 s | 1.58 | 0.25 | 2.17 |
| **NEGATIVE PimpleSqueeze** | 23.2 | 5 | **1.22 s** (max hold 6.0 s) | 85% | 0.63 s | 0.67 s | 0.91 | **0.30** | **0.41** |

**Verdict on claim 3 ("changes every 0.5 s").** Confirmed in substance: a new composition every **0.64–0.98 s** (median
0.72 s), with the camera-move type changing **1.25 times/s** (one move every ~0.55 s), the camera moving 100% of the
time, and a longest still of under 0.5 s in 11 of 12 films. **Important honest finding:** C32 already matches the
cadence numbers (0.67 s, 1.35/s). Cadence alone is not why C32 reads lame. The reference's every new framing
**delivers a new piece of information** (a hand, a prop, a face reaction, a device), while C32's moves sweep over empty
grass, sky and grey boxes (see §9). PaperclipHouse, BalconyToddler and the negative have **5–8× less image motion**
(0.25–0.30 px/f vs 1.9). That is the "static, boring" feel the client describes.

**Hard cuts and dissolves exist in the reference.** Measured hard cuts per film: 0–8 (V01 8, V08 7, V11 7). By eye there
are also many 4–8 frame **cross-dissolves and blurred whips** between set-ups (V01 3.9→4.1 s "vanished" dissolves into
the search; V02 0.2 s dissolves). The reference is **not** one continuous camera; it is "continuous-feeling" at about
one set-up per caption phrase. Our studio rule (one continuous camera) is stricter than the benchmark. See rule NL-C6.

Move-type mix (segments, pooled): pan/orbit about 38%, whip-speed reframe about 33%, push-in about 13%, pull-out
about 9%, hold about 1%. Typical patterns: **push-in on a face or prop on the key word**; an **orbit or arc of 10–30°
around a subject** while it acts; a **whip or blurred swish to the next subject** (6–12 frames of motion blur); a
**pull-back reveal** of a new space (12 frames); and a **tilt that follows the action** (lean, pick-up).

### 1b. Colour and grade
| Film | HSV S mean | HSV V mean | Luma mean | Luma SD (contrast) | p2 black | p98 white | Crushed <8 | Colourfulness | Teal % | Warm % |
|---|---|---|---|---|---|---|---|---|---|---|
| V01 Taxi | 0.24 | 0.47 | 101 | 49.7 | 11 | 187 | 1.3% | 37 | 20 | 20 |
| V02 Attic | 0.37 | 0.44 | 97 | 52.0 | 19 | 215 | 0.1% | 40 | 5 | 53 |
| V03 Gumbo | 0.40 | 0.39 | 82 | 54.0 | 4 | 196 | 3.0% | 38 | 28 | 26 |
| V04 Egg | 0.57 | 0.48 | 87 | 56.3 | 2 | 214 | 6.6% | 67 | 0 | 69 |
| V05 Fishing | 0.41 | 0.40 | 88 | 52.9 | 2 | 193 | 3.6% | 45 | 31 | 16 |
| V07 Piranha | 0.37 | 0.45 | 94 | 48.9 | 22 | 206 | 0.1% | 49 | 37 | 24 |
| V08 Hollow mask | 0.41 | 0.68 | 123 | 51.5 | 23 | 217 | 0.1% | 81 | 19 | 64 |
| V09 Chipotle | 0.30 | 0.54 | 118 | 56.5 | 10 | 219 | 1.3% | 39 | 0 | 49 |
| V10 Dinner | 0.46 | 0.30 | 61 | 60.4 | 0 | 208 | 22% | 40 | 9 | 53 |
| V11 Vet cat | 0.38 | 0.49 | 106 | 45.9 | 24 | 199 | 0.2% | 51 | 29 | 32 |
| V12 Soap | 0.35 | 0.58 | 119 | 50.4 | 28 | 199 | 0.1% | 70 | 24 | 37 |
| V13 Moms | 0.49 | 0.59 | 127 | 47.9 | 19 | 213 | 0.3% | 72 | 14 | 18 |
| **Reference median** | **0.39** | **0.47** | **99** | **51.8** | **15** | **207** | **0.8%** | **47** | **20** | **35** |
| C32 HighwayHouse | 0.37 | 0.61 | 139 | 47.4 | **50** | 218 | 0.0% | **84** | 19 | 17 |
| PaperclipHouse | 0.46 | 0.61 | 116 | 42.6 | 16 | 185 | 0.9% | 64 | 23 | 24 |
| BalconyToddler | 0.37 | 0.71 | 146 | 37.3 | **53** | 204 | 0.7% | 65 | 17 | 64 |
| **NEGATIVE** | 0.48 | **0.86** | **152** | **38.6** | **69** | 221 | 0.1% | **86** | 4 | 85 |

**Verdict on claim 2 ("not too saturated, not too bright, lively").** Confirmed and quantified. The reference sits
at **mid-key (luma about 100/255, V 0.47)** with **real blacks (p2 about 15)**, **strong contrast (SD about 52)** and
**moderate colourfulness (about 47)**. Our films and the negative are the opposite: **too bright (luma 139–152), lifted
milky blacks (p2 50–69), flat contrast (SD 37–47) and over-colourful (65–86)**. C32 is about 40 luma levels brighter,
with blacks about 35 levels higher, colourfulness about 1.8× and lower contrast. That combination is exactly what reads
"cartoonish/cheap". The "lively" feel comes from contrast and local colour accents (a red shirt, a green glow, pink
prop rims) against a neutral, darker field, **not** from global saturation. Highlights still reach p98 about 207
(lamps, speculars, sky), so the image is never dull.

Skin (face-dominant films): hue 18–28°, S 0.33–0.47, V 0.54–0.68, internal V SD 0.13–0.18 (strong modelling: lit
side vs shadow side). C32 skin V 0.80 and the negative 0.88: **overexposed, flat skin = "waxy doll"**.

### 1c. Detail and depth of field
| | Edge density | DOF separation median (>0.8 = visible DOF) | Share of frames with DOF |
|---|---|---|---|
| Reference median | 6.4% (2.9–12.5) | 1.30 | 84% (66–100) |
| C32 | 5.8% | 1.10 | 81% |
| PaperclipHouse | 7.1% | 0.72 | 40% |
| BalconyToddler | 6.1% | 0.98 | 83% |
| Negative | 4.9% | 1.43 | 100% |
Global edge density does not separate good from bad, because C32's numbers are inflated by grass-instance noise.
DOF exists in all reference films (shallow, f/1.4–2.8 look on macros). What differs is **what** is in focus and what the
detail is: the reference's detail is **story props and textures** (cash rolls, brick, menus, cutlery), ours is uniform
low-poly grass, flat walls and sky. This is a by-eye finding (§9).

## 2. Per-video breakdown (by-eye from 1 fps sheets + measured rows above)
- **V01 Taxi/daughter.** Hook 0.0 s: a market stall packed with produce and props, the child in the foreground and
  the father turning away (story in frame 1). **Device:** at "vanished" (3.6–4.2 s) a **translucent green ghost of
  the girl with a bright outline** appears on the crate where she sat, holds about 0.5 s, then **dissolves upward**
  (about 0.3 s), followed by a dissolve to the search. Missing-person posters age on a wall (weathering as time
  passage, leaves blowing), a taxi with an insert of the hand passing flyers, a POV through the windshield with the
  rear-view mirror, a **sketch being drawn on paper** in macro, a phone social feed, a **map UI with pins and a
  "12 mi" route**, a DNA machine with a "Scanning → Match" screen, eyes → hand to mouth reaction, a hug with flowers.
  About 55% of frames are prop/hand inserts or over-shoulder shots.
- **V02 Attic $45k.** Low-key attic with volumetric light from a pendant. The dusty box is wiped by a hand (macro).
  **Device: lime-green solid glow/fill** on the cash rolls (9 s) and on the 7 other boxes on the shelf (15 s).
  **Bug-eyed shock face** pushed to caricature in close-up (6–7 s). A cash-counter LED readout "$45,000". **Thought
  bubble = a cut-out panel with a thick white sticker border on a flat cyan backdrop**, with the man below holding
  cash, cycling 5 imagined vignettes. **Holographic blue ghost of the previous owner** + calendar flipping
  1970→2003. A **diagonal split-screen** phone call. The ending is a hug over the boxes.
- **V03 Gumbo.** Continuous camera (0 cuts), 19 head turns (the most), the smile forms during the turn, whip arrival
  with 6 frames of blur. Dark warm kitchen interiors (crushed 3%).
- **V04 Egg/blowtorch.** Opens on an **extreme macro** of a brush applying paste (frame 1 = texture + action). A
  **floating digital timer** 00:08:32 → 00:12:00 (time passing). The egg cracked in a pink bowl (macro, yolk raw). A
  thought cloud (inventor imagining a coated plane) → a **full-screen imagined sequence** on a cyan studio backdrop
  → **cutaway through the fuselage** with a green translucent heat-shield layer between fire and passengers. Crowd
  of lab coats, a $$$ contract board, a yellow FORMULA folder, a coffin. Strong red curtain + black suit palette.
- **V05 Fishing.** Fish leaping out of the water at 0.0 s. A lush pond with flower bushes, chairs and tackle boxes.
  Crowds rush over (5+ extras, all acting). **Device: a bullseye ripple ring** on the water marking "the best areas"
  (30 s). A tackle-box macro with photo prints ("for decades") and a finger picking "the right hook". Fastest
  camera in the set (flow 3.1).
- **V07 Piranha.** No humans. Macro creature, staggered teeth, swim-in at the lens. Continuous motion, longest still 0.
- **V08 Hollow mask.** 73% face close-ups. A **god hand** rotates a head and the head settles. A presenter with a
  blink on the caption change and a hand to the cheek.
- **V09 Chipotle.** Opens on a **gloved hand grabbing a bowl** at a dense steel prep line. Food macros dominate (rice,
  chicken cubes falling with scatter), a **POV through the sneeze-guard glass**, the customer's **"peace sign"/praying
  hands/"no" palm** gestures, a red glow ring under the empty bowl, a receipt screen "$14.75", a mountainous bowl, foil
  tortillas, a **thought bubble with a sweat drop**, and the burrito rolled into a "massive log" with cut lines. Low
  saturation (0.30), mid key.
- **V10 Dinner surprise.** The darkest (luma 61, crushed 22%): a moody restaurant with warm practical bulbs and
  bokeh, vignetted (corner/centre luma 0.50). **Devices:** an **X-ray cutaway of the chest showing an anatomical heart
  with a blue neon outline** ("beating so hard"); **neon rim outline** on the ring box (pink), the glass ("knocked
  over", red), the dress ("the blue dress", cyan) and the ring (pink). Constant **foreground occlusion**:
  over-shoulder shots, a hand in the extreme foreground, a dessert plate in front of the lens. Extreme close-ups of
  tear-filled eyes. About 45% of frames are hand/prop macros.
- **V11 Vet cat.** Door-frame lens wipe, jog cycle with 4.3 steps/s, blink carries the expression change.
- **V12 Dirty soap.** A red-shirt presenter in front of a cyan seamless backdrop and a steel sink (a "studio"
  set). Hook: hands under a splashing tap in macro. **Device: a green glow** on the soap in its dish ("is the only"),
  then a **micro-scale dive onto the skin surface** with cartoon-real bacteria and blue soap molecules. Disgust
  faces, open-palm shrug at the end ("worth the wash").
- **V13 Moms.** Hook: inside-the-fridge POV, the boy's face lit by the fridge. **Devices:** a **pink X mark** on the
  shelf where the ketchup "wasn't", a "10 m" pink measuring line on the ground, a **map in a cloud-bordered circle**
  with a target, a **white glowing ring** around a plant ("where things are growing"), a **perspective grid** across the
  terrain ("larger areas"), a **dotted pink path with map pins** along a river. Lush photoreal grassland with huts.
  Thumbs-up, pointing and squint expressions.

## 3. Claim-by-claim verification and Blender recipe
1. **Solid, close-to-realism style.** Confirmed. Stylised-real characters (slightly enlarged eyes, real proportions,
   real cloth with wrinkles, real hair cards) in **photoreal environments** (scanned or PBR materials, bevelled edges,
   dirt in crevices, dense props). Blender: Poly Haven/Quixel-grade PBR on every surface (roughness variation maps,
   never flat roughness), bevel modifier or shader on every hard edge, AO baked into the grime, HDRI plus area
   lights, Cycles with ≥128 samples + OIDN. Ban flat-colour materials and untextured planes in camera.
2. **Colour.** See §1b. Recipe in NL-K below.
3. **Camera.** See §1a. Recipe in NL-C.
4. **Highlight devices.** Confirmed; catalogue in §4.
5. **Animation.** Confirmed by Batch 02: head turns 16 frames at 60 fps (eyes lead by 6–8 frames, shoulders follow),
   2 gesture strokes/s, jog 4.3 steps/s, walk about 2 steps/s, every fast move gets a 10-frame settle, idle hands
   always fidget.
6. **Skin.** Confirmed: skin V 0.54–0.68 with SD 0.13–0.18, so faces are *modelled by light* (key on one side, fill
   about 2 stops down, rim). Blender: Principled BSDF subsurface weight 0.15–0.3 with radius (1.0, 0.35, 0.2) × scale
   0.005–0.01 m, roughness map 0.35–0.55 (T-zone shinier), a pore normal map, a slight redness in cheeks, nose and ears.
   Never expose the face above V 0.70.
7. **Expressions.** Confirmed (Batch 02: 3.0 expression changes/s of face time, 21 blinks/min, blinks carry
   expression changes). The reference *pushes* faces to caricature at key words (V02 bug-eyes, V12 disgust, V10 tears).
8. **Acting gestures.** Confirmed: shrug with open palms, "no" palm, praying hands, peace/two fingers, thumbs-up,
   pointing, hand to mouth, hand to cheek, cupped-hand shout, both hands on the head. Each lands **on the caption
   word**, rises in 6–8 frames at 60 fps and holds 20+ frames with drift.
9. **Scene planning and richness.** Confirmed; C32 comparison in §9.

## 4. Highlight and graphic device catalogue (how to build each in Blender)
| # | Device | Seen in | When used | Build |
|---|---|---|---|---|
| D1 | **Ghost silhouette of the absent person** (translucent fill + bright outline, then dissolves upward) | V01 green girl, V02 blue hologram owner | "vanished", "the previous owner", the past | Duplicate the character (pose held); shader = Emission (fresnel-driven) + Transparent mix, alpha 0.35 fill / 1.0 rim; Solidify-flipped-normals outline in emission; dissolve with a noise-texture mask animated upward over 18 frames at 60 fps; add bloom (glare node). |
| D2 | **Neon rim outline on a named prop** | V10 box/glass/dress/ring, V09 bowl ring | The caption names the object | Inverted-hull outline (Solidify 2–4 mm, flip normals, emission 8–20 in pink/cyan/red) + Fresnel emission on the object; ramp 12 frames in / hold / 12 frames out. |
| D3 | **Solid lime glow fill** on a set of objects | V02 cash, boxes, V12 soap | Counting or quantity ("seven more") | Override material: emission lime (0.6, 1.0, 0.1) strength 3 mixed with the original by a driver; staggered on per object (3 frames apart). |
| D4 | **X-ray / cutaway window** into a body or object | V10 heart, V04 fuselage, earring reel | Internal state, mechanism | Boolean or alpha-mask circle on clothing/skin with a soft emissive edge; an anatomical or interior model inside; a blue neon outline on the inner object. |
| D5 | **Sticker-border thought/imagination panel** | V02, V04, V09 | "he imagined", "thought" | Render the vignette to an image texture or a second scene on a plane; cut-out mask with a 12 px white border + drop shadow on a flat cyan backdrop; pop in 6 frames with overshoot. |
| D6 | **Floating UI/readout** (timer, counter, price, Match) | V04, V02, V09, V01 | Numbers in the VO | Text object or image plane parented in 3D space, emissive, digits animated by driver. |
| D7 | **Ground or map graphics:** X mark, measuring line, dotted path, pins, grid, bullseye ripple | V13, V05, V01 | Places, distances, "where" | Emissive curves with dash geometry-nodes; pins as low-poly meshes with emission; grid = wireframe plane with emission, fading at the edges. |
| D8 | **Glowing ring/lens circle** around a small target | V13 plant, V09 bowl | "where things are" | Torus with emission and a soft glare, scale 0→1 in 6 frames. |
| D9 | **Split-screen diagonal** | V02 phone call | Two places at once | Two cameras composited with a diagonal mask and a white separator; **conflicts with the one-camera rule** (client decision). |
| D10 | **Micro-scale dive** | V12 bacteria, earring reel | Invisible processes | A push-in through a dissolve to a macro set (skin plane with displacement + instanced bacteria). |
| D11 | **Time-passage aging** | V01 poster fading, timer | "for months/years" | Animated texture mix (fresh → faded, torn) + leaves blowing + a clock or timer device. |
| D12 | **God hand** | V08 | Demonstrations | A large realistic hand entering the frame to manipulate the subject. |
Colours: green and lime for "this one", pink or red for alarm and romance, cyan and blue for hologram, past and
science. Exactly **one** device per beat, timed to the named word ±6 frames at 60 fps.

## 5. Other observations
- **Hooks (0–2 s):** every film opens **mid-action on its subject in close or medium framing**, with no establishing
  wide: a hand on a bowl, a brush on an egg, a fish mid-leap, a hand opening a ring box, a face in the fridge light, a
  hand wiping a dusty box. Frame 1 holds a human hand or face in 10 of 12 films. C32 opens on a wide empty highway with
  toy trucks.
- **Pacing vs VO:** captions are 1–4 words and change every 0.91 s (Batch 02), and **each caption gets its own
  picture**. Literalism is extreme: "beating so hard" = the heart, "in his throat" = the throat, "knocked over" =
  the glass. The action leads the word by 6–12 frames.
- **Transitions:** blurred whips (6–12 frames), push-throughs, 4–8 frame dissolves, hard cuts on action, a door
  frame or foreground object wiping the lens, and a pull-back into a thought panel.
- **On-screen SFX cues:** splashes, falling food, flame, paper, clinking glass, cash counter, phone. Every SFX is
  generated by a visible macro action, and the macro shots **exist to carry sound**.
- **Captions:** white, bold rounded sans, soft dark drop shadow (no box), centred at about **77% of frame height**,
  1–4 words, sentence case, no word highlighting. The action stays above about 70%.
- **Set dressing density:** interiors are packed (attic: rafters, boxes, wheel, crates, pendant lamp; restaurant:
  curtains, framed pictures, bulbs, plates, cutlery, glasses, ice bucket). Exteriors have crowds of 10–30 extras, parked
  cars, street furniture, foliage at three depth layers. The empty areas are deliberate studio backdrops (cyan
  seamless) used only for presenter or imagination beats.
- **Lighting:** motivated practicals (pendant bulbs, fridge light, windows) + volumetric haze in interiors; exteriors
  at sunny midday with crisp shadows; consistent warm-key/cool-fill; vignette in low-key scenes (V10 corner/centre 0.50).
- **Depth of field:** in 84% of frames; macro inserts very shallow; **foreground occluders** (shoulders, plates,
  hands) out of focus in about a third of shots.
- **Motion blur:** strong on whips and fast hands (shutter about 0.5); the camera blur itself sells speed.
- **Props:** hero props are oversized and read at thumbnail size (ring box, ammo box, cash rolls, soap bar,
  tackle box), always in a hand, with visible grip.
- **Story staging:** the hero is a recurring "everyman", with physical cause → effect at macro scale and a
  reaction close-up after every reveal (reveal → face within 1 s). Crowds react in sync (fist pumps, pointing).

## 6. Animation summary (from Batch 02, all 12 films)
Blinks 21/min (8–9 frames at 60 fps), head turns 16 frames at 60 fps (24° median, eyes lead by 6–8 frames, shoulders
lag by 6–8 frames), 3.0 expression changes/s of face time, gesture stroke 8 frames at 60 fps (about 2/s), a 10-frame
settle after fast moves, walk about 2 steps/s, jog 4.3 steps/s, longest frozen face 0.1 s. Face on screen 46% of the
time, close-up 12%.

## 7. NEGATIVE example (client: "the content we are making at the moment") vs reference
| Metric | Reference median | Negative | C32 (ours) | Fail criterion (F) |
|---|---|---|---|---|
| Set-up change | 0.72 s | 1.22 s | 0.67 s | F1: mean set-up interval >1.0 s, or any framing held >2.0 s |
| Longest hold of the same framing | ≤3.9 s (one beat) | 6–7 s (cross-section 2.5–9.5 s) | 2.4 s | F2: any same-framing stretch >2.5 s |
| Median image flow | 1.9 px/f | 0.30 | 1.60 | F3: median flow <0.8 px/f @180w (camera barely moves) |
| Zoom p90 | 1.3 log/s | 0.41 | 2.13 | F4: no push or pull above 0.8 log/s in any 5 s window |
| Luma mean | 99 | 152 | 139 | F5: mean luma >125 or <60 |
| p2 black level | 15 | 69 | 50 | F6: p2 >30 (milky blacks) |
| Luma SD | 51.8 | 38.6 | 47.4 | F7: SD <45 (flat) |
| Colourfulness | 47 | 86 | 84 | F8: colourfulness >75 (garish) |
| Skin V | 0.62 | 0.88 | 0.80 | F9: face-skin V >0.72 (waxy, overexposed) |
| Acting | 3.0 expr. changes/s, gestures on words | a squint + a side glance in 23 s | idle stand, crossed arms | F10: <1 expression change/s of face time, or a face held >0.5 s |
| Highlight device on named object | one per beat | one ring at 2 s | none | F11: a named object with no device or close-up |
| Subject clarity | one hero subject per frame | ball-pit particle clutter | empty grass/sky | F12: a frame whose subject cannot be named |
| Ending | payoff action | 3 s static texture | wide drone shot | F13: the last 2 s show no action |
The negative's skin, tissue and immune cells are untextured smooth blobs with no subsurface or detail. Same family as
our grass and plastic toys.

## 8. Ranked gaps: our films vs the reference (biggest first)
1. **Grade/exposure:** too bright (+40 luma), milky blacks (p2 50 vs 15), flat contrast, over-colourful (84 vs 47).
   Our STYLE_BIBLE "saturated, bright" direction is measurably wrong vs this benchmark.
2. **Materials and environment realism:** flat untextured walls and ground, low-poly instanced grass, toy-scale
   vehicles, a flat cyan sky gradient, grey box buildings with no detail. The reference uses photoreal PBR everywhere.
3. **Information per framing:** our moves sweep across empty space; the reference reframes onto **a new hand, prop,
   face or device** each 0.7 s. About 45–55% of reference frames are hand/prop inserts; C32 has about 5%.
4. **Acting:** our characters stand idle (arms crossed, arms at the sides, a walk); the reference shows 3
   expression changes/s, a gesture per caption, and caricatured peaks on key words.
5. **Highlight devices:** none in C32; the reference uses 3–8 per film (§4).
6. **Skin and lighting on faces:** overexposed (V 0.80), front-lit, flat. The reference models faces with key/fill
   ratio and rim, with SSS skin.
7. **Literal visualisation of the VO:** we illustrate the topic, they illustrate **each phrase** (heart for
   "heart", throat for "throat").
8. **Set density and extras:** our sets are near-empty; theirs are packed with props and reacting crowds at three depth layers.
9. **Hook:** we open wide and empty; they open close, mid-action, with a hand or face in frame 1.
10. **Foreground and depth layering:** they use foreground occluders, DOF and macro inserts; ours show subject and
    background in one flat plane.
11. **Transitions:** our strict one-camera rule forces long travel moves through empty space, which they replace with
    6–12 frame whips or dissolves (rule NL-C6).

## 9. Why C32 HighwayHouse reads "lame" (concrete, from its 1 fps sheet)
- 0–2 s: a wide road with toy-like trucks on an orange dirt strip and a flat cyan sky. No human, no hand, no story in frame.
- 2–3, 10–14, 41–42 s: drone views of low-poly grass with sparse instanced tufts and lollipop trees. About 30% of the film
  is landscape with no actor.
- 6–8 s: the owner stands with crossed arms and the same face for about 3 s; the developer holds a cheque with no
  device or close-up on the number.
- 15–19 s: the highway section is grey untextured boxes; the owner walks along a grey wall in profile (the
  "walk test" look).
- 27–35 s: an interior with flat cyan walls, blank floors, grey untextured pots, a cardboard box; the actor stands frontally.
- 36–37 s: a brick-floor close-up and a grey paper aircraft: frames whose subject can't be named.
- Grade: luma 139, p2 50, colourfulness 84 → milky, toy-like. Everything is lit front-on and evenly.
**Same script, reference style:** open on a macro of the developer's hand sliding the cheque across a porch rail
(the "$" readout glows), cut to the owner's squint and the "no" palm. Show the highway being built *around* the house
with dust, workers and machines in the foreground, and a ghost outline of the houses that were demolished. The
interior is packed with family photos, and he boxes them up in macro. End on the house at the bottom of the
ramp with a red ring device.

## 10. NEXT-LEVEL PRODUCTION RULES (build sessions must follow; these override older style guidance where they conflict)
### NL-C Camera cadence
- NL-C1: a new framing (new subject or new scale) every **0.6–0.9 s**; the camera-move type changes about every **0.55 s**; the
  camera is never still for more than **0.5 s**; any one framing ≤2.5 s.
- NL-C2: move mix per film ≈ 40% slow orbit/arc/pan on the acting subject, 30% fast reframes (6–12 frame whips at 60 fps
  with motion blur, shutter 0.5), 15% push-in on key words, 10% pull-back reveals, 5% tracking follows.
- NL-C3: median image flow 1.2–3.0 px/frame at 180 px width (≈0.7–1.7% of frame width per frame); a push of at least 0.8 log/s within every 5 s.
- NL-C4: the camera moves **with** the action (lean, pick-up, turn), starting on the same frame or slightly before.
- NL-C5: every reframe lands on **new information** (hand, prop, face, device). No moves across empty ground or sky.
- NL-C6 (client decision needed): the reference uses 0–8 hard cuts and many 4–8 frame dissolves per film. Until the
  client lifts the one-camera rule, emulate with blurred whips, lens wipes by foreground objects and push-throughs.
### NL-K Colour targets and grade (measure with the §0 method on the preview)
- Luma mean **90–120** (HSV V 0.42–0.58); p2 black **8–25**; p98 white **195–220**; luma SD **≥48**; clipping <0.6%;
  colourfulness **38–70**; HSV S mean 0.30–0.48. Face skin V **0.55–0.70**, hue 15–30°, S 0.33–0.47.
- Recipe: View transform **AgX** (or Filmic), Look **Medium High Contrast** (Filmic) / AgX "Punchy" applied at about 50%;
  exposure −0.3 to −0.7 relative to our current scenes; world/HDRI strength reduced so the key light does the work
  (key:fill ≈ 3:1–4:1). Compositor: RGB Curves S-curve (shadows −5%, highlights +3%), a black point so p2 lands at about
  15/255, Hue/Saturation saturation 0.9, vignette (ellipse mask, blur, multiply 0.85 at the corners), Glare Fog Glow on
  emissives only (threshold 1.0). Accent colour comes from props, wardrobe and devices, not global saturation.
- This supersedes the "saturated colour / bright" wording in STYLE_BIBLE.md and the cool-teal environment rule: teal
  is fine, but at mid-key with real blacks. `style_check.py` thresholds must be updated to these numbers.
### NL-E Expression density
- 3 expression changes/s of face time (≥2 minimum); blink every 2–4 s (8–10 frames at 60 fps); the blink carries
  expression changes; eyes lead head turns by 6–8 frames; no face is frozen for more than 0.3 s.
- One **caricature peak** per key word (bug-eyes, disgust, tears, jaw drop): shape keys pushed 1.2–1.5× beyond
  natural, held 12–22 frames, then settled.
### NL-G Gesture library (stroke 6–8 frames at 60 fps, hold ≥20 frames with drift, on the caption word ±6 frames)
Shrug with open palms + head tilt + brows up ("I don't know"), "no" palm to the lens, praying hands (apology),
two fingers/peace (double), thumbs-up, finger point at the subject, hand to mouth (shock → smile), both hands on the head
(disaster), cupped-hand shout, hand to cheek (thinking), fist pump (crowd), present-the-object-to-the-lens,
open-arms anticipation before a hug. Idle hands always fidget.
### NL-H Highlight devices
- At least one device from §4 every **4–6 s**, and on **every** VO noun that names a story object or a hidden state.
  One device at a time. Colour code: lime = "this one", pink/red = alarm/romance, cyan = past/science/hologram.
- Ghost silhouette (D1) is mandatory whenever the VO refers to someone absent, lost or in the past.
### NL-S Scene density and realism
- Every frame shows a nameable subject; ≥45% of frames are hand/prop/face close-ups.
- Every set has ≥3 depth layers (foreground occluder, subject, dressed background), ≥25 distinct props in interiors,
  and 5–30 acting extras in public exteriors (reacting to the beat, never their own story).
- No flat or untextured material in camera; no low-poly grass in close or medium shots (scatter real grass or cut the
  framing); no flat sky gradients (use an HDRI); every hard edge bevelled.
- Frame 1: a hand or face mid-action in close or medium framing. No establishing wide in the first 2 s.
- DOF on ≥75% of frames (f/1.4–2.8 on macros); motion blur on.
### NL-F Fail criteria
Any of F1–F13 in §7 fails review before the client sees it.
