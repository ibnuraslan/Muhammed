# LakeSword_v005: director's check round on v004 (v004 kept untouched)

**Status: AWAITING DIRECTOR REVIEW.** Not sent to the client, no render submitted.

v005 is v004 plus the fixes from running the four older checks (`clip_scan`, `qa_check`, `limb_check`, `body_prop_cross`)
and the texture check the director asked for. Everything else (look, restaging, VO, timing, camera) is v004: see
`../LakeSword_v004/README.md`.

- **File:** `LakeSword_v005_60fps.blend`: compressed, every texture and the VO packed, opens in factory-startup Blender 5.2.2.
- **Frames 1–1826** at 60 fps (30.4 s), identical to v003/v004. `LakeSword_v005_VO.mp3` is the client VO byte for byte
  (md5 4d3026c2550bb3ab28c2a04cfa509cb2); `beats.json` and `shots.json` unchanged.
- Settings: `SETTINGS.md`. Credits: `CREDITS.md`. Build: `scripts/` (on top of v004). Review: `review/`.

## Render check: PASS
```
Render check: PASS
File:          LakeSword_v005_60fps.blend (md5 062d134480ede7ab2983a89e846587d7, 56 MB)
Opened with:   blender 5.2.2 --factory-startup -b: no linked libraries, no unpacked images/fonts/sounds, no errors
               (only Cycles' "CUEW initialization failed": no GPU on this machine)
Scene:         one camera CAM_Film, 1080x1920 at 100 %, 60 fps, frames 1-1826, PNG to //render/LakeSword_v005_####.png, VO strip at frame 1
Render:        Cycles CPU, 24 samples adaptive 0.05, OIDN; 8 full-resolution frames from the packed file, 4 threads
Frame times:   f1 75 s, f290 65 s, f380 71 s, f430 68 s, f900 66 s, f1254 74 s, f1590 83 s, f1696 74 s
Worst frame:   83.1 s (f1590); limit 120 s. Render settings are v004's: its 19-frame check measured worst 98.5 s.
Textures:      CLEAN (no pink, no wrong texture; packed images byte-identical to v003/v004)
Person check:  longest stretch without a person 0.00 s (every frame; limit 0.7 s)
Finger scan:   0 fingertips inside any surface on every frame 1-1826
Status:        AWAITING DIRECTOR REVIEW (no paid render submitted)
```

## Texture check: CLEAN
- The packager (`scripts/50_package_v005.py`, same as v004) does **not** de-duplicate images at all: it packs, purges
  orphans and saves. No name-based merging, no `user_remap`.
- All packed images in v005 are byte-identical (md5 of the packed data) to v003's and v004's and are used by the same
  materials and node groups; the only difference from v003 is the 11 images of the removed companion (no other user).
  Report: `review/texture_audit.json`.
- Full-resolution frames from the exact packed file (`review/render_check_frames.jpg`): no pink (missing) and no wrong
  textures; checked by eye on every frame and by the pink-pixel test in `scripts/60_render_check_v005.py`.
- Noted, not changed (it is in v003 too): Poly Haven's pine_tree_01 and fir_tree_01 ship the same trunk textures
  (identical pixel data under both names).

## The four checks on v004, and what v005 fixed
| Check | v004 | v005 |
|---|---|---|
| `clip_scan.py` (forearms/hands into bodies) | 0 bad ranges | 0 bad ranges |
| `limb_check.py` | 493 ARMBODY raw: all on characters parked 400+ m off set (the tool's `seen()` ignores the camera clip range) or the documented shoulder false positive (LESSONS §4) | **0** with those two filtered (`scripts/limb_check_cliprange_v005.py` = limb_check with the camera clip range respected and the LESSONS §4 shoulder false positive removed; `review/limb_check_v005.json`) |
| `body_prop_cross.py` | 61 visible frames (details below) | only hidden MPFB helper geometry left: **0 skin crossings** |
| `qa_check.py` | 3 new CLAW ranges from the v004 finger fix | new ones gone; remaining flags all listed below |

### body_prop_cross
- **05, f425–449, pommel inside the girl's hip** (inherited from v003): the level hold had the grip end in her body.
  `scripts/70_fix_grip05_v005.py` pushes hand + sword out until the grip end clears her body by >= 1.5 cm (f392–450, up to 17 cm).
- **05, f360–399, pommel inside her wrist/forearm skin by 1–2 cm** (inherited from v003): her grip runs only 20–30 deg
  off the forearm. `scripts/72_fix_pull_v005.py` tilts the hand at the wrist (with the sword in it) about the grip centre
  by the least angle that leaves no skin crossing (max 25 deg). Re-gripping the sword in the fist was tried first and
  made it worse (grip through the wrist).
- **05, middle finger 3–5 mm into the grip** (inherited from v003): `finger_scan.py` read it as outside because the
  Sketchfab sword has a tang mesh inside the grip. `scripts/71_fix_grip_fingers_v005.py` measures against the grip's
  outer profile instead and opens the finger; it is now 1.2 mm clear.
- **04, f283–300, forearm across the stuck sword's grip** (added by v004): a v004 push had chased a palm false positive
  (the metacarpal bones were only excluded later). v003's hand keys are back for f262–333.
- **17, belt sword vs its own scabbard / the falling copy**: the tool counts the belt sword (parented to the warrior) as a
  body part; the blade is meant to be in its scabbard. Not a fault (it no longer appears in the v005 run).
- **Left in the report, not faults:** `lowerarm01.R` (f361–395) and `finger4-3.R` (f361–449) vs `Sword_Found_05`.
  Every one of those crossing edges belongs to MPFB helper geometry (joint cubes) that the body's "Hide helpers" mask
  removes from the render; body_prop_cross switches masks off. Skin-only re-test: 0 crossings on all those frames.

### qa_check: every remaining flag and its reason
| Flag | Frames | Reason |
|---|---|---|
| CAMJUMP | the 14 shot starts | v003's approved hard cuts, baked into the one camera CAM_Film (no camera switching). |
| EMPTY | f1–25 | shot 02's opening framing: the girl fills 7–10 % of the frame with the lake around her (v003 framing; she is in frame). |
| EMPTY | f1669–1774 | 17's push down to the sword in the water; the warrior stays in frame (person check 0.00 s). v003 flagged the whole shot. |
| CLAW | ExpF R f961–1018 | inherited from v003 (her hand at the sword, mostly behind the crossguard). |
| CLAW | Girl R f337–340 | inherited from v003 (closing on the hilt under water, 4 frames). |
| FAN | ExpF R f964–994; Girl R f352–358 | inherited from v003 (v003 Girl R f349–364). |
| BACKHEAD | f361 | inherited: she is bent over the hilt as 05 starts; the face shows from f366. |
| PROPMOVE | Sword_Warrior_17 f1657–1705 | intended: the sword slips off the belt and falls into the lake. |
The CLAW ranges the v004 finger fix had added (girl L f712–718, warrior R f1666–1678, girl R f412–448) are gone: those
hands are back on the relaxed preset (pushed clear of the clothes), and the 05 grip fingers are even (ring and little
finger match the middle finger).

### FINGER SCAN (every frame 1–1826, exact file)
inside: **0** (in view 0) on all 1826 frames; touching 0–3 mm: 4457 tip-frames. Grip gaps (not inside, 3–8 mm):
girl's middle and little fingers on the grip in 05 (f385–450, up to 4.4 / 4.6 mm by the mesh measure; the middle finger's
phalanx rests 1.2 mm off the grip's outer profile) and ExpF's thumb at f967–983 (up to 6.8 mm, behind the crossguard).

## Build (on top of v004)
```
B=/opt/blender/blender-5.2.2-linux-x64/blender
$B -b ../LakeSword_v004/LakeSword_v004_60fps.blend --python scripts/70_fix_grip05_v005.py -- r1.blend
$B -b r1.blend --python scripts/71_fix_grip_fingers_v005.py -- r2.blend
$B -b r2.blend --python scripts/72_fix_pull_v005.py -- r3.blend
$B -b r3.blend --python scripts/50_package_v005.py -- LakeSword_v005_60fps.blend
$B -b LakeSword_v005_60fps.blend --python ../pipeline/package_for_farm.py -- LakeSword_v005_60fps.blend
$B --factory-startup -b LakeSword_v005_60fps.blend --python scripts/60_render_check_v005.py -- review/render_check.json <frames>
```

## Review
- **Moving preview:** `review/preview.mp4` (every 5th frame + VO, from the exact file); all 8 pages (`review/p01–p08.jpg`) read.
- **Hand close-ups** of the changed hands at full resolution: `review/hand_crops_v005.jpg`.
- Check outputs: `review/finger_scan_final.json`, `review/body_prop_cross.json`, `review/qa_check.json`,
  `review/limb_check_v005.json`, `review/clip_scan.json`, `review/texture_audit.json`, `review/person_check_final.json`.
