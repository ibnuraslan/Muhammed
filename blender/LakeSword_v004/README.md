# LakeSword_v004: animated-look rebuild of Batch 2 film B34 (from v003, kept untouched)

**Status: AWAITING DIRECTOR REVIEW.** Not sent to the client, no render submitted.

Film B34 "She Found A 1,500-Year-Old Sword In A Lake". The client never rendered v003; this is the same film, same
voiceover and same timing, restyled to `blender/STYLE_ANIMATED.md` (bright, clean CGI: not photoreal, not cartoon;
references HeadsetBullet v004, PrisonKeyCake v004), with the two person-less beats restaged and every hand contact fixed.

- **File:** `LakeSword_v004_60fps.blend`: compressed, every texture and the VO packed, opens in factory-startup Blender 5.2.2.
- **Frames 1–1826** at 60 fps (30.4 s), identical to v003. `LakeSword_v004_VO.mp3` is the v003 VO byte for byte
  (md5 4d3026c2550bb3ab28c2a04cfa509cb2); beat frames in `beats.json`, shot clips in `shots.json`, both unchanged.
- **Camera:** one camera, `CAM_Film`, keyed every frame; no markers, no camera switching. No time warp anywhere
  (every action plays at 1x), no whips and no white flashes (0 s, limit 0.25 s).
- Settings: `SETTINGS.md`. Credits: `CREDITS.md`. Build scripts: `scripts/`. Review material: `review/`.

## Render check: PASS
```
Render check: PASS
File:          LakeSword_v004_60fps.blend (md5 f4ab334d45dcb21e6386ccccb4a47709, 56 MB)
Opened with:   blender 5.2.2 --factory-startup -b (no add-ons): no linked libraries, no unpacked images/fonts/sounds,
               no errors; the only console warning is Cycles' "CUEW initialization failed" (no GPU on this machine)
Scene:         one camera CAM_Film (scene camera), 1080x1920 at 100 %, 60 fps, frames 1-1826, PNG to //render/LakeSword_v004_####.png,
               VO sound strip at frame 1
Render:        Cycles CPU, 24 samples adaptive 0.05, OIDN; 19 frames at full resolution from the packed file (one per shot + first,
               last and the camp fire), 4 threads (4-core Xeon 2.1 GHz)
Frame times:   f1 97 s, f49 95 s, f159 93 s, f290 91 s, f405 98 s, f523 95 s, f652 88 s, f738 78 s, f800 97 s, f900 89 s, f1014 94 s, f1139 86 s, f1254 98 s, f1372 87 s, f1500 90 s, f1590 95 s, f1696 82 s, f1801 80 s, f1826 79 s
Worst frame:   98.5 s (f1254); limit 120 s
Content:       no black, empty or pink (missing texture) frame (mean luminance 0.34-0.52)
Person check:  longest stretch without a person 0.00 s (every frame 1-1826; limit 0.7 s)
Finger scan:   0 fingertips inside any surface on every frame 1-1826
Status:        AWAITING DIRECTOR REVIEW (no paid render submitted)
```
Sheet of the 19 check frames: `review/render_check_frames.jpg`; numbers: `review/render_check.json`.

## What changed from v003

### 1. Look (`scripts/10_look_v004.py`)
| Area | v003 | v004 |
|---|---|---|
| Ground | scanned forest sand + leafy grass (photo grit) | 72 % clean flat colour (golden sand `#E2B65E`, fresh green `#5A9E3A`), scan detail kept at 28 %, normal maps 0.12 |
| Water | clear glass over golden sand, read as an olive sheet | light cyan surface tint; the bed under the waterline fades from pale cream to turquoise with depth (no volumes) |
| Sky | HDRI clouds, natural blue | same soft clouds, blue saturated x1.45 |
| Sun | hard shadows | soft (7 deg disc), slightly warm |
| Museum | grey-white walls, mint felt | saturated teal walls behind the red DA KRAS FILMS banner, royal-blue felt, honey floor; panel lights x0.85 (ExpF's face no longer bleaches) |
| Wardrobe | grey, beige, dull | solid saturated colours: dad orange shirt + navy trousers, girl magenta + denim blue, warrior green tunic + brown trousers |
| Skin, sword | pores, gritty rust | skin bump <= 0.08, sword crust a clean moss/olive/rust ramp, bump 0.22 |
| Colour | AgX Punchy | AgX Punchy, exposure +0.1 |

### 2. Person on screen in every beat (`scripts/20_restage_v004.py`)
`pipeline/person_check.py` on v003: **3.90 s** (f1219–1450) and **2.65 s** (f1618–1774) with nobody in frame. Now **0.00 s**.
- **13–14, f1218–1452** ("What looked like rust was actually part of an ancient leather sheath"): the lakeshore spot of
  shot 08. Dad kneels and the girl stands on either side of the crusted sword; the camera looks down about 30 deg, the blade
  diagonal across the lower frame, both faces above it, a slow push while the crust turns into tooled leather (same keyed
  morph as v003). Dad looks up to her on "leather sheath", she looks back at him, both return to the sword. Dad now kneels on
  the real ground height (v002c's `kneel()` assumed ground 0 and sank his knees ~0.19 m into the shore in 08/09).
- **17, f1616–1775** ("had somehow remained hidden"): the warrior stands shin-deep in the camp shallows looking out over the
  lake; at f1652 the sheathed sword slips off his belt, splashes (three expanding rings) and settles on the sandy bottom
  beside him. He never notices. The camera pushes from a full shot down to the sword in the clear water, his face in frame
  throughout.
- **12, f1061–1217** ("experts ... a thousand years old"): same camera path as v003, aim centred between the two experts
  and a 30 mm lens, so ExpM's face is no longer cut by the right edge when they nod to each other.
- The companion (Comp) is removed: he is in no frame of v003 or v004 (he walked behind the tents, off camera).

### 3. Hands: FINGER SCAN (`pipeline/finger_scan.py`, fix `scripts/40_finger_fix_v004.py`)
`pipeline/finger_scan.py` measures, on every frame, the signed distance from each fingertip (distal-phalanx skin of every
finger and thumb, every character on set) to every nearby renderable surface: props, table, felt, ground, other people,
the character's own clothes and body and the other hand. Inside/outside uses ray parity for props and parity + face
normal for bodies and clothes (open hems fool parity alone). Geometry helpers: `pipeline/contact_lib.py`.

| | inside a surface (tip-frames) | of them in view | grip gap 3–8 mm (tip-frames) | touching 0–3 mm |
|---|---|---|---|---|
| Before the fix (v003 animation + v004 restage, every 2nd frame) | 5286 | 3514 | 505 | 873 |
| **Delivered file, every frame 1–1826** | **0** | **0** | 78 | 4495 |

What was wrong in v003 (all now fixed): hands resting on the thighs sank 1–4 cm into the loose jeans/trousers (girl, dad,
experts, warrior); dad's two hands overlapped in front of his knee in 08; the girl's gripping hand pressed into her thigh in
05; fingertips inside or hovering off the held swords in 05, 06, 07, 09 and 11.
How: `scripts/40_finger_fix_v004.py` bakes the IK hand target per frame and moves the hand out along the exit direction of
its deepest tip until that tip sits 1.5 mm off the surface (smoothed over 7 frames, re-measured every pass); fingers on the
held swords are re-curled by bisection to sit 1.5 mm off the grip; anything still inside after a push is opened finger-wise.
Four passes (`review/finger_fix_log.txt`), hands run in parallel and merged with `scripts/41_merge_fix_v004.py`.

**Remaining grip gaps (not inside, not visible):** the girl's little finger 3–7.5 mm off the grip in 05 (f379–450; already
at its 90 deg joint limit, behind the grip from this camera) and ExpF's thumb 4.7–6.8 mm off the grip at the start of 11
(f967–983, behind the crossguard). Both checked in full-resolution crops.
Close-up crops at full 1080x1920 resolution of every in-view hand contact (first, middle and last frame of each contact
range, 73 crops): `review/hand_crops_*.jpg`. Report: `review/finger_scan_final.json`; before: `review/finger_scan_before_fix.json`.

### 4. Render speed (`scripts/30_render_speed_v004.py`)
v003's settings measured 294–437 s per 1080x1920 frame on 4 cores (10.5 s per sample on the camp frame 1590). Profiling:
the pine/fir twig cards and the light tree. Now: trees visible to camera and reflections only (no shadow or bounce rays
through the canopies; evenly lit, which suits the look), twig shader diffuse + alpha, light tree off with each set's lights
keyed on only in that set's shots, the unused macro dome and its 3 lights deleted, 24 samples adaptive 0.05 + OIDN
(albedo + normal).

## Shots (unchanged frames and words)
| Shot | Frames | Words | Picture |
|---|---|---|---|
| 02 | 1–97 | A girl stepped on something hard | Girl steps; her foot comes down beside the hilt in the sand |
| 03a | 98–220 | while playing in shallow water. | Playing in the shallows, a look down at the hilt |
| 04 | 221–359 | At first, she thought it was just a stick, | She bends and closes her hand on the hilt under the water |
| 05 | 360–450 | but when she pulled it out, | She pulls the 'stick' out |
| 06 | 451–594 | she realized she was holding a sword. | She holds it upright at her side and looks up |
| 07 | 595–708 | It looked rusty and damaged, | Close: crusted blade beside her face |
| 08 | 709–766 | but her father thought it | Dad kneels on the grass; the sword lies between them |
| 09 | 767–833 | might be important, | Dad holds it upright beside his face |
| 10 | 834–966 | so they brought it to a museum. | Museum wide, sword on the felt, logo banner |
| 11 | 967–1060 | Experts examined it and discovered the | Expert holds it over the table; colleague leans in |
| 12 | 1061–1217 | sword was more than a thousand years old. | Experts look at each other and nod (**both faces now in frame**) |
| 13 | 1218–1290 | What looked like rust was | **new:** dad and girl by the crusted sword on the shore |
| 14 | 1291–1452 | actually part of an ancient leather sheath. | **new:** the crust becomes tooled leather; they look at each other |
| 15 | 1453–1546 | The weapon dated back to before | Camp long ago: the warrior walks up to the fire, sword on his belt |
| 16 | 1547–1615 | the Viking Age and | He warms his hands at the fire |
| 17 | 1616–1775 | had somehow remained hidden | **new:** in the shallows the sword slips off his belt into the lake |
| 18 | 1776–1826 | She found it. | Today: the girl wades along the shallows |

## Logo
DA KRAS FILMS, white on the red museum banner (shots 10–12, f834–1217, 6.4 s, full and sharp in 10) and dark on the museum
crate (shot 10). Nowhere else; no other text or brands.

## Build
```
B=/opt/blender/blender-5.2.2-linux-x64/blender
$B -b ../LakeSword_v003/LakeSword_v003_60fps.blend --python scripts/10_look_v004.py -- a.blend
$B -b a.blend --python scripts/20_restage_v004.py -- b.blend          # uses scripts/lib_shots.py (v002c) + pipeline/anim_lib.py, hand_poses.py
$B -b b.blend --python scripts/30_render_speed_v004.py -- c.blend
$B -b c.blend --python ../pipeline/finger_scan.py -- scan.json 2       # (split in 3 frame ranges and merged)
$B -b c.blend --python scripts/40_finger_fix_v004.py -- scan.json d_part.blend <hands> all part.json   # 4 runs in parallel
$B -b c.blend --python scripts/41_merge_fix_v004.py -- d.blend part1.json part2.json ...
$B -b d.blend --python scripts/50_package_v004.py -- LakeSword_v004_60fps.blend
$B -b LakeSword_v004_60fps.blend --python ../pipeline/package_for_farm.py -- LakeSword_v004_60fps.blend
$B --factory-startup -b LakeSword_v004_60fps.blend --python scripts/60_render_check_v004.py -- review/render_check.json <frames>
```

## Review
- **Moving preview:** `review/preview.mp4` (every 5th frame, 270x480, Cycles 4 spp + OIDN, frame numbers burned in, with the VO;
  `pipeline/preview.py` + `pipeline/watch_pages.sh` on the exact delivered file). All 8 contact pages (`review/p01.jpg`–`p08.jpg`,
  366 frames) were read. The first watch found three faults, all fixed before this build and re-watched:
  shot 12 cut ExpM's face (aim re-centred), the girl drifted off the left edge late in 13–14 (camera re-aimed), and the falling
  sword spun upright for one key interval at f1712–1724 in 17 (Euler-compatible keys).
- **Person check:** `review/person_check_final.json` (v004, every frame) and `review/person_check_v003.json` (v003: 3.90 s and 2.65 s gaps).
- **Finger scan:** `review/finger_scan_final.json`, `review/finger_scan_before_fix.json`, `review/finger_fix_log.txt`.
- **Hand close-ups:** `review/hand_crops_01.jpg`–`04.jpg` (73 full-resolution crops; 3 more were skipped because the hand was outside the frame).
- **Not run on this version:** `clip_scan.py`, `qa_check.py`, `limb_check.py`, `body_prop_cross.py` (the v003 ranges passed them;
  v004 moved hands by up to 8 cm and restaged 13–14 and 17, checked here by the finger scan, the person check and the preview).
- **Known and unchanged from v003 (approved staging):** the girl holds the sword level at her hip at the end of 05 before 06 cuts
  to the upright hold; the warrior's hands reach toward the tent side while warming them in 16.
