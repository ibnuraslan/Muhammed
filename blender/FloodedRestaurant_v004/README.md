# FloodedRestaurant_v004 (batch 3, C16): "He Flooded His Own Restaurant To Save It"

**Status: READY — v004 signed off by the director on commit 457afc2 (.blend md5 90b6e8262512c8def3ead276e4d991af). Frames 1–2260 (37.7 s), synced to the client VO, packaged and render-checked.**
The `.blend` is pushed only after the VO retime, the moving preview with the VO, and the render check (batch 3 brief).
`review/preview.mp4` is the moving preview rendered from the exact package (every 5th frame, 270×480) with the client VO + the SFX bed (`review/sfx_mix.wav`).

One character (the owner, MPFB, one model), one continuous camera (`CAM_Film`), built to `beats.json`. Scripts in `scripts/`:
`01_build` (sets, owner, props, water, look) → `02_animate` (+ `02c_camera`) → `03_package` → `render_check`.
Assets: `CREDITS.md` (one CC-BY model: the motor pump).

## VO sync
The film was built on a 2.4 words/s blocking (`beats_blocking_2.4wps.json`, 1–2700) and then warped per beat onto the client VO with `pipeline/retime_to_vo.py` and `anchors.json` (first-word frames from faster-whisper, `review/vo_words.json`). `beats.json` holds the VO frames: b1 1, b2 278, b3 458, b4 577, b5 645, b6 947, b7 1193, b8 1672, b9 1898, b10 1966. The SFX cues follow the same warp (`scripts/04_sfx.py ... anchors.json`). Every animated value (water levels and fronts, lights, visibility, camera, acting) is keyframed, so it all follows the warp; there is no Scene Time and there are no particles. Note: compressing the blocking to the VO speeds the slow idle acting up to ~1.4× in b1/b5 (no walks or foot plants are affected).

## The film (frame numbers below are on the 2.4 w/s blocking timeline; map them through anchors.json)
1. **b1 f1–393** OPEN in motion: clear water gushing from a hose into the dining room, chairs floating, the owner calm with the red pistol nozzle (one wrap grip, nozzle Child Of `wrist.R`); teal water volume, rippled surface, animated caustics on the tiles; his jeans darken below the waterline.
2. **b2 f394–543** along the jet to the foaming impact.
3. **b3 f544–718** through-object move #1: out through the open east window over the raging brown river (logs), reveal of the building with the **DA KRAS FILMS** sign (readable ~f690–790).
4. **b4 f719–843** down along the river and into the mud water (a ≤0.3 s mud veil over the lens = the hand-off).
5. **b5 f844–1193** the memory: the same room dry, he watches from the kitchen doorway at the back (shocked, hand to chest, face in frame from ~f906), a brown surge with foam crest and spray bursts the doors, tables tip, chairs tumble and drift, lamps flicker out; the water rises over the lens.
6. **b6 f1194–1518** back: he fills it first (level 1.0 m), satisfied smile, drops the nozzle into the water (f1472).
7. **b7 f1519–2118** the cross-section (front cut away), re-cut with close beats on his face (pointing at the walls ~f1670–1735, knowing smile ~f1950–2050): blue clean water inside (semi-transparent face, he stands in it), brown floodwater outside (higher), blue arrows push OUT and orange arrows push IN, meeting at the walls; soil strata close the cut.
8. **b8 f2119–2393** the river drops into its bed; the motor pump on the patio drains the room (suction hose through the window, discharge into the river).
9. **b9 f2394–2468** through-object move #2: in through the doorway; floor dries, lamps flicker back on.
10. **b10 f2469–2660** welcome gesture with a smile, then pull back out through the doorway to the facade and the full sign (f2596–2700, 1.7 s, him visible inside) over a sunny wet street with puddle reflections.

## v004: river reveal (director's note on v003 e720d9e). v003 is untouched.
- The river wide was on screen only ~0.25 s (f2150–2170), after a whip past the brick. Now (VO frames):
  - **f1988–2030** welcome, close.
  - **f2030–2150** he walks 2.6 m out to his front door (arms swinging, feet planted); the camera retreats ahead of him, out through the doorway, face readable.
  - **~f2100–2170** the camera cranes up and back straight in front of the door, so no pass by the brick. He stays in frame as a figure in the doorway; at ~f2150–2170 he turns toward the river.
  - **f2170–2260** the wide holds 90 frames (1.5 s): the restaurant with the full DA KRAS FILMS sign, him at the door, and the brown river beside it filling the right side. The camera drifts slightly.
- **Frame range extended to 1–2260.** The VO speech ends at f2095; f2171–2260 is the permitted silent hold past the VO end. anchors.json: last anchor 2802 → 2260 (blocking end 2802); the b10 scale is unchanged.

- **v004 checks** (on the exact v004 package, made with the pixel-hash packager):
  - finger scan 0 hits, 0 near-contacts (every 2nd frame, f1–2260)
  - **texture check CLEAN** (f700, 1300, 2110, 2260: 0.0 % pink, every texture on the right object)
  - render check PASS; worst frame 94 s (v003 f1300), all v004 test frames ≤85 s
  - preview: the changed range f1986–2260 was re-rendered from the v004 package, spliced into the v003 full preview and watched

## v003: client pull-back (feedback on v002 at f721)
Client: "What nonsense is he doing here? And also we don't zoom out enough to show the river." v003 starts from v002; v002 is untouched (PULLED BACK).

**1. Memory restaged on the VO** (VO frames; hand-off in at f645, out at f947). He now stands in his own open front door, the doors propped open for business. The camera is in the street facing him, so his face and full body read; nothing hides him. Each phrase is acted literally:
| VO | Words | What we see |
|---|---|---|
| ~645–690 | "and whenever the river overflowed" | Wide-ish on the facade and the open door, him in the doorway. Muddy river water runs down the street toward the door. He turns to look up the street, worried. |
| ~690–775 | "dirty water filled with mud" | The camera pushes in (medium) as a brown mud film rolls over the threshold and across the floor round his shoes. He looks down and takes two steps back. |
| ~775–809 | "and debris" | Logs and branches float up to the doorway; one slams the right jamb. He flinches, arms up, jaw open. |
| ~809–891 | "would force its way into the restaurant" | A surge wave runs down the street and pours through the doorway. It shoves him back ~1.3 m into the room, arms flung up. The camera rides in through the doorway with the water (medium-close on him), and tables and chairs tip behind him. |
| ~891–947 | (into "So instead of waiting…") | He wades, horrified, as the water climbs to his chest and over the lens. Mud veil, back to the clean flood. |
Technical: the B water is now two keyed GN surfaces, `B_Surge` (the thin mud film) and `B_SurgeWave` (the wave, a copy of the same setup). The idle arm swing keys were purged inside the memory, replaced by keyed FK poses per phrase. Feet are keyed for the two steps and the push.

**2. The ending pulls out to the river.**
- After the welcome, the camera dollies back out through the doorway while the lens lengthens (32 → 85 mm), so his face stays readable to ~VO f2127.
- Then it cranes up and out (85 → 16 mm) to a high wide from the south-east, held to the last frame: the DA KRAS FILMS restaurant on the left and the brown river right beside it filling the right two-thirds of the frame.
- No person readable for ~0.6 s only (≤0.7 s rule).

- **Finger scan, v003** (final package, every 2nd frame, f1–2170): **0 hits, 0 near-contacts** (nothing within 3 cm) against every solid mesh. Water surfaces are excluded: he wades with his hands in the surge water in the memory, which is not a contact surface. No contact frames, so no crops are needed.

- **Packager fix (director's mandatory note)**: `03_package.py` no longer de-duplicates images by base name. It merges only images whose pixel data hashes identically (SHA-1 of the size, the channels and all pixels). On this film the old name-based code had merged exactly the same 4 pairs, all byte-identical copies of one source file each: the logo and the dining table's diffuse, normal and roughness maps. No texture was ever swapped. Re-packaged with the hash version from the same animated file.
- **Texture check CLEAN**: 4 full-res frames from the exact packed file (f700, 1300, 2000, 2170): 0.0 % pink pixels, every texture on the right object (shirt stripes, denim, wood tables, tiles, brick, leather chairs, the logo).

## v002: finger scan (director's new mandatory check)
- **Scan** (every 2nd frame, 1–2170, on the packaged file): all 40 hand, finger and thumb bones of the owner (tails and heads) against every solid mesh nearby. Water, effects, the gripped hose and nozzle, and his own body/clothes are excluded. A point counts as a hit if it is more than 0.5 mm below the nearest surface along its normal.
- **v001 result**: 174 hits, one cause. In the memory scene (f671–919, 8 short bursts during the idle hand swing) the left-hand fingers went up to **19 mm into `B_Wainscot`**, the 4 cm teal panel across the kitchen doorway he stands behind. No other surface was touched anywhere in the film.
- **Fix** (`scripts/02_animate.py`, `OFFB`): in the memory scene he stands 9 cm further back in the doorway (y +0.09), so the swinging hand stays behind the panel. Nothing else changed: same camera, acting, timing and anchors.
- **v002 result: 0 hits.** 17 near-contacts, all 11–23 mm clear, all the same left hand behind the panel (f811–815, 843–849, 877–883, 911).
- **Full-res crops** from the film camera at f673, 709, 745, 777, 811, 845, 881, 913 (`review/finger_crops.jpg`): the fingertips stay above and behind the panel edge; nothing sinks in.

## Fix round 2: flood exterior (director notes on 5498507; VO-timeline frames)
- The old exterior (window exit → river → logo → empty floodwater → memory facade with a log → him as a speck inside, ~4.5 s) is replaced:
  - The camera pulls back from his face, out through the front window (he stays visible through the glass to ~f515).
  - It tilts up to the **DA KRAS FILMS** sign and holds it (~f526–636, 1.8 s), with the flooded street below.
  - It plunges straight into the street flood.
  - No person in frame outside the logo hold: ~0.5 s (the window pass ~f505–525 and the dive ~f636–645).
- The memory hand-off moved to f645 ("whenever the river overflowed"; anchors.json b5 844→645). The memory now opens framed on his face in the kitchen doorway, readable from ~f651, within 0.1 s of the plunge. The surge rushes past the lens toward him. The memory acting now plays nearer real speed (×1.16 instead of ×1.36).
- **"Orange wall" at ~f941–946**: that was the mud veil over the b6 hand-off. The scene lights lit it flat tan. It is now a self-lit, dark swirling mud (both hand-offs) and shorter (b6: 10 blocking frames).
- The front-window glass pane is hidden for the ~0.3 s the lens crosses it (it bent the image into a dark ring).
- `review/sfx_mix.wav` was regenerated through the new anchors so the old bed stays in sync in the preview (still the synthesised placeholder; the director replaces it).
- Step 3 of "The film" below (window exit, river, sign) and the start of step 5 (memory facade) are superseded by this.

## Fix round: no-person stretches (director notes on 3ba8f0a; VO-timeline frames)
- **Memory doorway** (VO ~800–940): camera pushed in on the kitchen doorway (32 mm at ~2 m), so his shocked face reads for the whole shot (~f811–931) instead of a tiny figure in the opening.
- **Arrow cross-section**: cut to ~1.3 s with no person in frame (VO ~f1391–1471), with his face before it (pointing, to ~f1386) and after it (from ~f1481). The orange arrows now grow in during the shot.
- **River/pump section**: the old wide + outdoor loop (~2.3 s) is replaced by one ~1.25 s move with no person in frame (VO ~f1711–1786). It goes from his face out through the open east window and down onto the patio pump as the river drops and the pump comes up out of it, then back in through the window to his face while the room drains. His face holds the stretch between the arrows and the pump (~f1481–1705). The river drop moved to blocking b8+30..b8+115 so it happens on screen. The floor hose and nozzle now disappear while the camera is outside.
- The section reveal pullback (VO ~f1236–1296) stays at about 1 s.
- SFX unchanged (`review/sfx_mix.wav` is the old bed; the director redoes it with recorded SFX at the final stage).

## Rules applied
- Idle arms are FK (relaxed, slightly bent); IK only for the nozzle grip, the point and the welcome (the IK solve twisted the upper arm and ballooned the sleeve).
- Water levels, wave fronts and flow are keyed Geometry-Nodes modifier inputs (they follow a VO retime); spray drops are hand-keyed objects; no particles, no Scene Time.
- Quality bar: DOF focused on the look-at point (f/2.8 close-ups → f/16 wides), motion blur (shutter 0.1, opens on the frame), key + cool rim + blue fill.
- Two scene hand-offs happen behind a swirling mud veil on the lens (≤0.3 s); everything else is one continuous move.

## SFX (review/sfx_mix.wav, SFX only, 45.0 s, aligned to frame 1)
Every sound is synthesised by `scripts/04_sfx.py` (numpy noise/oscillators, no samples: CC0 by construction, no third-party sources):
room tone, the hose gush and splash bed, water lapping, window whoosh, river roar with log knocks, the plunge, the surge roar, door burst,
table/chair knocks, light buzz and bulb pop, the section's muffled water and two pressure swells, the river receding, pump coughs + motor
hum + discharge, lamp clicks, and the street (distant traffic, drips, birds). No music. Peaks are normalised to -18 dBFS (about 12 dB under a
VO peaking near -6 dBFS) and the bed is ducked 4 dB more under the speech span.

## Known limits (honest)
- The VO is ~22 % shorter than the blocking, so slow idle acting in b1/b5 plays up to ~1.4× (no walks or foot plants affected).
- He is small in the section wides (the close beats carry his face).
## Render check: PASS
Run on the exact delivered file, `FloodedRestaurant_v004_60fps.blend` (48 MB), opened with `blender --factory-startup -b` (Blender 5.2.2, no add-ons):
- **Opens cleanly**: no errors from the file; the only console lines are Cycles' "no CUDA library" notice (no GPU here) and a deprecation notice from the check script itself.
- **Packing**: no linked libraries, no unpacked or missing images, the VO sound is packed, the VO strip starts at frame 1.
- **No code**: no drivers and no Python text blocks.
- **Camera and output**: one camera, `CAM_Film`, no camera markers; 1080 × 1920 at 100 %, 60 fps (fps_base 1.0), frames **1–2260**; PNG to `//render/FloodedRestaurant_v004_####.png`.
- **Look**: AgX Punchy; Cycles 14 adaptive samples (threshold 0.08), OIDN, short light paths, persistent data, motion blur shutter 0.1.
- **Test frames** at full resolution with the file's own settings on a 4-core CPU, no GPU (all within the 120 s budget; none black, empty or pink; `review/render_check_frames.jpg`):

| Frame | Time | Content |
|---|---|---|
| 700 | 72 s (includes first-frame scene sync) | the memory: him in his open front door as the mud film rolls in |
| 1300 | 85 s | the clean flood, him wading |
| 2110 | 51 s | v004: he walks out to his front door |
| 2260 | 29 s | the last frame: the river wide holding, the full DA KRAS FILMS sign, him at the door |

(Earlier packages: f150 94 s, f1300 94 s, f1760 45 s. Worst known frame: 94 s, within the 120 s budget.)

- **Moving preview**: `review/preview.mp4` (every 5th frame, 270 × 480, client VO + SFX bed) rendered from this exact package and watched start to finish (`review/pages/`). v003: the FULL film (f1–2170) was rendered from the v003 package and watched start to finish. The memory range f641–950 and the end f2116–2170 were then re-rendered from the final v003 package (framing tweaks) and spliced in; the earlier whip-fix range f466–660 is also from the final package.

## Checks on this build (before packaging)
- **Moving preview**: `review/preview.mp4` (with the SFX bed) + `review/pages/` — the full film was rendered from this build and watched page by page; the section return path (f1846–1975, chair cleared from the lens) was re-rendered from the fixed build and spliced in.
- **clip_scan** (step 12): 0 bad ranges.
- **limb_check** (step 10): 1 hit, ARMBODY f1681 (2 points of the left upper arm at the shoulder during the FK→IK blend into the point; matches the documented shoulder false-positive pattern; full-res crops clean).
- **qa_check** (step 12): CAMJUMP f844/f1194 and FILL f841/f1189 = the two intended mud-veil hand-offs; EMPTY = the beats with no person by design (river, memory, pump, section close-ups); PROPMOVE = floating chairs, logs, spray (water moves them); CLAW f1–373 = the nozzle wrap grip, FAN f1669–1717 = the pointing hand — both checked in full-res crops (`review/hands_*.jpg`) and clean; INSIDE f1237/f1249 = rays from just above the water surface (frames clean in the preview).
- **Full-res hands**: nozzle grip now held to the release (it used to drift open by f1300 — fixed), point, idle and welcome hands.
