# FakeDrainRescue v004 (B29): the animated-style rebuild

**Status: READY.** The director approved the picture from the full preview, accepted the hand-landing call, and signed off after the texture check (2026-12-10) on this exact file: md5 `664fac0f31d29050cb9b28a256dc3a7f`. No paid render has been submitted. The client never rendered v003.

**Texture check: CLEAN.** The packager does no image de-duplication by name. f300, f1336 and f1600 were rendered at full resolution from this exact file, with 0 pink samples and no wrong textures by eye.

She faked a child-in-the-drain emergency so the city would finally clear a storm drain choked with trash.
v004 rebuilds v003 in the new look (`../STYLE_ANIMATED.md`: bright, clean CGI, not photoreal and not cartoon). It is one continuous camera, on the client's VO with its timing unchanged. `../FakeDrainRescue_v003/` is untouched.

- **Package:** `FakeDrainRescue_v004_60fps.blend`, frames **1–1752** at 60 fps, 1080×1920, Cycles. All textures and the VO are packed, and the VO is also here as `FakeDrainRescue_v004_VO.mp3` (the same file as v003).
- **Beats:** `beats.json` is v003's, unchanged. Every beat starts on its VO word, `1 + round(s × 60)`. Nothing is retimed or time-warped (0 % stretch).
- **Preview:** `review/preview.mp4` has every 5th frame at 270×480, Cycles 4 spp, with the VO. The contact pages are in `review/pages/` (8 pages, all 351 preview frames). It was rendered from this exact package and watched page by page.
- **Settings:** `SETTINGS.md`. **Credits:** `CREDITS.md`.
- **Build:** `build.sh` rebuilds the package from the untouched v003 file:
  - `scripts/10_stage.py`: re-stages the beats that had nobody on screen
  - `scripts/11_onecam.py`: one camera
  - `../pipeline/anim_look.py`, then `scripts/12_look.py`: the look
  - `scripts/14_fingers.py`: fingertip contacts
  - `scripts/13_package.py`: packaging

## What changed from v003
1. **Look (STYLE_ANIMATED).**
   - Colour and backdrop: AgX Punchy, and a clean sky gradient (cyan `#4FC3F7` overhead to near-white at the horizon) with a few soft world-fixed clouds. Lighting still comes from the original HDRI.
   - Materials: saturation ×1.25, bump and normal strength ×0.35, roughness at least 0.35.
   - Scanned surfaces flattened toward clean colours, with no displacement: warm sand coping, light slate drain walls, blue-grey asphalt, a light-grey culvert.
   - Water: the murky water is a clean olive with real reflections and ripples, and the clean-state water is a deep teal.
   - Office walls are deep teal, so there are no neutral grey walls.
   - Shapes, models and MakeHuman garments are unchanged: real MPFB/MakeHuman clothes (`female_casualsuit01`, `male_casualsuit01/03/04`, `male_worksuit01`, MH shoes).
2. **One continuous camera.**
   - The 23 marker-switched shot cameras are baked, frame by frame, into one camera, `CAM_Film`, and the per-shot cameras are gone. Every beat change is a **whip-pan of 0.20 s** (19 of them) or a **white flash of 0.22 s** (2: into and out of the office).
   - Each whip hides its camera jump under a 2-frame white cover, so no jump is ever visible (`qa_check` CAMJUMP rule).
   - S23 flows into S25 as one move: the logo read, then a crane-up over the clean drain.
3. **No more than 0.7 s without a person.** v003 had four stretches with nobody on screen: S09 (0.5 s into the culvert), S14 (2.7 s), S17 (1.75 s) and S23–S25 (3.7 s). In v004:
   - **S09:** the camera keeps the wading rescuer, torch in hand, at the culvert mouth.
   - **S14 and S17:** the woman stands on the coping above the jammed culvert, looking down at it. She gets slow head and neck keys (frustrated head shake, sigh), and her pose is held there rather than left to drift.
   - **S23:** a rescuer stands by the garbage truck while the logo reads. The truck waits until f1650, then drives off.
   - **S25:** both rescuers stay on the clean drain's edges.
4. **Fingertips (FINGER SCAN).** On the 128 frames where the clerk's fingertips hovered 3.5–10 mm over the form and desk (S15 and S16), and where the woman's thumb and middle finger hovered off the phone body (S19 and S20), the last two finger joints are flexed within limits. Each fingertip now sits 0–3 mm above the surface (`scripts/14_fingers.py`).
5. **Framing fixes from watching the preview:**
   - S16 is tilted up 7°, so the clerk's head stays in frame.
   - The S14 and S17 cameras are placed so the woman and the jam share the frame, with no bag near the lens.
6. **Render speed:** 24 samples (v003 used 48) with OpenImageDenoise, and 6/3/3 light paths. The 24-sample frames match 32 and 48 in side-by-side full-resolution crops.

## FINGER SCAN: PASS
`scripts/finger_scan.py` measured every frame (1–1752, step 1) on the exact package (`review/checks/finger_scan.json`). It covers every fingertip of every visible character against every nearby surface that is not their own body, clothes or hair.
- **598 fingertip contacts** in total: the clerk on the form (S15–S16), the clerk on the desk, and the woman on the phone (S19–S20).
- **470 settled contacts, all 0.00–2.97 mm above the surface. 0 inside a surface. 0 hovering 3–10 mm.**
- **128 approach frames.** These are the clerk's hands landing on the desk (f1040–1061) and lifting off it (f1095–1116), with the fingertip still moving 0.6–0.9 mm per frame toward or away from the surface. They are counted as motion, not contact, and listed in the JSON.
- **Exclusions:** water surfaces (the rescuers' hands are meant to be in the water), and the phone-screen and logo decals, which are measured through the phone and truck bodies instead.
- **Close-up check:** full-resolution crops of every hand contact (360×640 windows of the 1080×1920 frame, every 6th frame) are in `review/finger_crops/`. The fingertips sit on the form and the desk, and the phone grip wraps the phone body.

## Other checks (exact package, `review/checks/`)
| Check | Result |
|---|---|
| `person_check` (step 2) | **0 stretches over 0.7 s without a person.** The longest gaps are the 0.2 s whip covers and white flashes. |
| `body_prop_cross` (step 3: Phone, Form_Slide, torch) | **0** visible crossings |
| `clip_scan` (step 6) | 1 range, f13–19 (0.1 s): the woman's right arm, which is hidden behind the officer in S05. The crop shows nothing visible. |
| `limb_check` (step 2) | 878 ARMBODY hits. In 835 of them, every point that hits is an upperarm01 axis point within 4 cm of the shoulder (the LESSONS §4 false positive). The other 43 are the woman's left upper arm resting against her side (f47–53, 4 hits) and her raised phone arm at the armpit, 5.5 cm from the shoulder (S19–S20, 39 hits). The crops show no arm through a body. The 118 PROPHEAD hits are the officers' caps sitting on their heads (worn items). v003's own `limb_check` run looked cleaner only because the script keeps the first shot camera for every frame. |
| `qa_check` (step 6) | CAMJUMP 21: the 19 covered whips and 2 flashes, all fully covered. EMPTY 73: cover and flash frames, plus wide frames where the people cover under 15 % of the picture. PROPMOVE 17: the officers' caps moving with their heads. FAN 15 and CLAW 1: the woman's deliberate point (S02, unchanged from v003) and the phone grip. BACKHEAD 1: S05's foreground officer, while the woman's face is the one on the beat. |

## Render check: PASS
Run on the exact file `FakeDrainRescue_v004_60fps.blend` (71 MB, md5 `664fac0f31d29050cb9b28a256dc3a7f`), opened with `blender --factory-startup -b` (Blender 5.2.2), using `scripts/render_check.py`.
- **Packing:** no linked libraries, no unpacked images, sounds or fonts, no drivers and no text blocks. The only console warning is the machine's own `CUEW` notice (no CUDA library on a CPU-only box), which isn't from the file.
- **Camera and frames:** camera `CAM_Film` (the only camera, and no camera markers), 1080×1920 at 100 %, 60 fps, frames **1–1752**, PNG to `//render/FakeDrainRescue_v004_`.
- **Render settings:** Cycles 24 samples, adaptive 0.05, OIDN, AgX Punchy, motion blur off, persistent data on.
- **VO:** the `VO` strip starts at frame 1 (`FakeDrainRescue_v004_VO`, packed).
- **Test frames:** 28 frames rendered at full 1080×1920 on a **4-core CPU, no GPU**, each in a fresh Blender process (cold start): start, middle, end, one frame from every beat, a white-flash frame and a whip-cover frame. None is black, empty or pink.
- **Worst frame time: 98.3 s (f1336, S20 phone close-up)**, or 100.7 s including file load. Every measured frame is at or under 120 s. Times are in `review/checks/render_timing_cold.log`.
- **Earlier run:** an earlier build at 32 samples measured f1336 at 121.2 s (and 126–131 s on reruns), over the limit. That is why the package now uses 24 samples. Side-by-side full-resolution crops of f190 and f1336 at 48/32/24 samples show no visible difference after denoising.
- **Coverage:** these are measured samples, not all 1752 frames at full resolution. They include the heaviest content: the top view with about 900 bags, the water close-ups, and the hair and skin close-ups.

| Frame | Beat | Render time |
|---|---|---|
| f1 | start, S05 police | 71.3 s |
| f876 | middle, S14 jam | 48.0 s |
| f1752 | end, S25 top view | 58.7 s |
| f32 | S05 | 69.5 s |
| f84 | S01 | 61.5 s |
| f126 | S02 | 56.9 s |
| f190 | S03 full-trash top view | 58.2 s |
| f273 | S06 | 64.2 s |
| f377 | S07 | 62.5 s |
| f467 | S08 rescuer close | 81.8 s |
| f549 | S09 | 76.3 s |
| f628 | S10 | 76.4 s |
| f689 | S11 | 65.4 s |
| f764 | S12 | 40.2 s |
| f831 | S13 | 50.9 s |
| f942 | S14 | 51.7 s |
| f1022 | white flash | 9.8 s |
| f1048 | S15 | 68.9 s |
| f1098 | S16 | 70.4 s |
| f1174 | S17 | 51.4 s |
| f1249 | S18 close-up | 80.1 s |
| f1270 | whip cover | 9.5 s |
| f1288 | S19 phone | 64.5 s |
| f1336 | S20 phone close-up | 98.3 s |
| f1406 | S22 | 46.5 s |
| f1487 | S24 | 54.3 s |
| f1572 | S23 logo | 45.7 s |
| f1684 | S25 crane | 55.6 s |

## Known issues (all carried from v003, visible at full resolution only)
- **Woman's top-to-trouser colour line:** stepped at the hip (S05 and S01). The fix would be a smoothed colour split on `female_casualsuit01`.
- **Shoe collars:** they poke slightly through the trouser cuffs at the ankles.
- **Clerk's hair:** short MPFB hair that reads close to a cap.
- **S03:** a high top-down hold of 1.4 s in which the woman is small, but in frame on the edge.
