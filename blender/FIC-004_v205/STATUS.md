# FIC-004 v201: build status

## 20:15 UTC, Dec 23
- Read CLAUDE.md, LESSONS_LEARNED, PRODUCTION_RULES, sheet_dec23/BRIEF + SCRIPTS, batch3_nl/CAST_AND_BRIEF.
- Director plan done and audited (pass 2 PASS): `blender/director/plans/FIC-004_PLAN.md`. 17 shots, 5 sets, 61.9 s (f1-3715).
  No VO yet: timed from the script (TIMING.md).
- Cast:
  - MAIN = the father, from the C27 rig with the C32 hair fix.
  - SECOND = Victor Crowe, from the cast_nl rig.
- Build deviations from the plan (fewer hand contacts, less rig risk):
  - OLDER (technician) is dropped. The LETHE console and headset arm run by themselves (motorised arm, screen UI), so the film has no hand-on-head and no finger-button contacts.
  - Victor wears SECOND's hoodie recoloured to dark navy (a tech-millionaire look) instead of a painted-on suit. LicensedIdentity's suit shader is calibrated to MAIN's mesh, and SECOND's hood would still show under it.
- Blender 5.2.2 installed. Rigs extracted. Look test rendered (father + Victor, faces OK).
- Assets: Poly Haven CC0 (about 60 models, 15 textures, 7 HDRIs) and Sketchfab CC-BY via Objaverse (car, hospital bed, IV stand, backpack, headset, laptop, chair, desk).
- Next: UI textures, then the 5 sets, then acting and camera, then test sheets, then the preview render. No render timing yet.

## 21:10 UTC, Dec 23
- Scripts in `scripts/`: ui_gen (56 UI/paper textures), sets (5 sets from free assets), chars (MAIN + SECOND), film.py
  (f_setup, f_perf (17 shots, 123 camera keys, 53 framings), f_cam, f_dev (outlines, pre-rendered panel images, memory grade,
  bright bloom/flare transitions), f_final). A full build takes about 12 min.
- Test sheet round 1 (53 framings) found and fixed:
  - GUILT close-up aimed at the wrong side of the ad;
  - canister macro too close (frame filled pink);
  - the pull-back path passed through the ad screen;
  - tablet screen faced away from him;
  - phone screen mirrored;
  - POV dashboard too big;
  - memory panel image layers overlapped;
  - the father sank into the barber chair (seat height raised);
  - Victor's arms flew out in the penthouse (no armrest keys there);
  - idle arms flared at the elbows (new idle pose, elbows back);
  - the backpack and duck floated (moved onto the rail / removed);
  - Victor's smile too weak;
  - the final 2-shot was re-composed (display right, logo left on the glass, Victor's shoulder in the foreground).
- Captions (53 chunks, 2-4 words, client style) built from the script timing. SFX: 26 CC0 / in-house clips, about 90 cues on visible actions.
- Next: test sheet round 2 (first/middle/last frame of every framing), then fixes, then the preview render. No render timing measured yet.

## 21:51 UTC, Dec 23
- Test sheet round 2 (159 frames: first, middle and last of each framing) and two verification rounds found and fixed:
  - **State planes:** copies shared one animation action, so the screen and panel states hid each other (tablet screen and memory panel went invisible).
  - **Outline shader:** it filled the glass canister pink (the canister outline is dropped; the glow carries it).
  - **Black frames, fixed:**
    - camera inside the console stand (f648);
    - camera inside the tower (f3035, run camera now on the street side);
    - camera inside the hospital bed (f2490);
    - camera inside his body at the ticket pinch.
  - **Dream panels:** they showed their backs; now they face him.
  - **Road backpack:** it stood upright out of frame; now it lies by the star.
  - **Arm fling:** his arm flung out during the hospital-to-street jump (idle keys added on both sides).
  - **Bloom:** the transition is shortened to 0.25 s.
  - **POV interior:** it was too dark; now it is lighter, with a fill light.
- Style gate: raw frames scored 1/5 (saturation 0.13 vs ≥0.30). The compositor saturation went to ×1.9, but that turned skin red, so it is now ×1.4 with a stronger contrast curve. It will be measured on the full preview.
- Next: build 5, then quick checks, then the full preview render (540×960, 30 fps, 6 spp).

## 23:14 UTC Dec 23: VO ARRIVED. Retimed; preview rendering (note to director: send_message from this session was refused by the platform, so I'm answering here)
- VO `blender/director/vo/FIC-004_VO.mp3` (commit 93d117d9) checked by transcript (faster-whisper): **it matches the script word for word**.
  144 tokens (the transcript joins "executives—anyone"), speech 0.00–52.08 s, file 52.35 s. Copied to `FIC-004_v201_VO.mp3`; word timings in `review/FIC-004_VO.words.json`.
- Retimed build 6 to the VO with `pipeline/retime_to_vo.py`. The anchors are every sentence start (`review/FIC-004.anchors.json`), and `fix_scene_time.py` found 0 raw-clock sources.
  - New range f1–3216 (52.08 s + 1.5 s logo tail).
  - Section speeds run 0.71–1.26×. The VO is 15% faster than the script timing, and shots 10–13 play about 30% faster.
- Build 6 fixes before the render:
  - grade saturation ×1.2 (×1.4 had turned skin orange-red);
  - more saturated clinic walls;
  - the GUILT close-up re-aimed (the outlined word was cut at the frame edge);
  - the stylus now rests on a raised cradle (the counter hits at f1025–1145 in the old timeline are gone).
- Checks on build 5:
  - cast-rig arm check (Mixamo): **0 arm/body hits** on MAIN and SECOND. Prop hits are flat-plane false positives (ticket) plus the counter (fixed above).
  - clip_scan "self" ranges come from the same Tripo-rig false positives C27 documented.
  - pipeline limb_check and body_prop_cross select MPFB rigs only, so they don't apply.
- **Preview render (540×960, 30 fps, 6 spp, motion blur) started at about 23:00 UTC.** Measured about 14 s/frame effective (2 processes × 2 threads; one 4-thread process measured the same).
  1,608 frames → **ETA about 5.5 h** for a single-machine full pass, then the watched assembly with VO, SFX and captions, the 2K upscale and the package.
  This misses the 4 h deadline. I won't lower samples, drop motion blur or skip watching to hit it.

## 23:42 UTC Dec 23: split rendering
- The director's SPLIT RENDERING protocol is followed (brief commit d05f9ff1). Packed preview-ready blend, `render_range.sh` and `RENDER_READY.md` are pushed.
- Packed file is 94.6 MB, under the 95 MB rule. To get there:
  - prop textures went to 256–512 px (character, UI and panel textures keep full size);
  - background tree and heavy set meshes were decimated or thinned;
  - the HDRI went from 2K to 1K.
  It renders and checks clean with `--factory-startup`.
- Fixes applied to the packed file before the split:
  - ghost silhouettes re-baked with arms hanging (they had an A/T-pose);
  - teeth and tongue hidden, mouth interior darkened, and the frown held on f1–45, which fixes a red lip-slit mark under the moustache on the hook frame;
  - camera raised 5 cm on the opening framing.
- My range 1 (f1–803) is rendering: about 12 s/frame, ETA about 00:55 UTC. Ranges 2–4 are for the helper sessions.

## 00:13 UTC: range 1 at 155/402 frames (f1-309), about 13 s/frame, ETA about 00:55 UTC. Watched f1-191: clean. No helper segments on the branch yet.

## 00:44 UTC: range 1 at 348/402 (f1-695), watched f1-561 clean. ETA for range 1 about 00:55 UTC. No helper segments on the branch yet.

_Correction: some earlier STATUS headers carried estimated clock times. They are now set to the commit times (git log); the 00:13 and 00:44 entries were already correct._

## 01:08 UTC Dec 24: range 1 done
- Range 1 (f1–803) is rendered and every frame watched.
- Camera patch 1: f559–722 re-aimed (the canister macro had a console-bezel lens blocker; the console close-up cropped DELETE). Those frames are re-rendering now from the patched blend.
- No helper segments on the branch yet.

## 01:45 UTC: range 2 rendering locally (no helper segments have appeared)
- Range 1 is pushed as lossless parts (`segments/seg_1_803_p00..02.mkv`) and every frame is watched.
- No helper segments yet, so this session is rendering range 2 (f805–1607): 163/402 frames.
- Watched f805–1103. Fixes in the packed blend (camera patches in `review/cam_patch*.json`):
  - f830–872: the pull-back crossed the glass partition with a dark lens blocker; it now starts on the lobby side.
  - f914–953: after the retime, $250,000 never showed on the price board; the board states are now 24 frames earlier, so $250,000 and its lime glow read before his eyes bug out.
  - f1086–1131: in the signature macro his fist hovered off the screen with no stylus visible while the scribble appeared. Under the simplify rule, this is now a low front view of his face while he signs (hands below the counter edge).
  These sub-ranges are re-rendered after range 2 finishes.

## 02:05 UTC: scan of ranges 3–4 found two more faults, now fixed in the packed blend
- A low-res scan of f1609–3215 (one frame in 12) found:
  - f1907–1967 (crane over the CROWE 1 hood) was near-black for 0.6 s. The car model carried a 27 m² flat dark ground plate (now deleted), and the crane sat over the black hood (re-aimed: now a bright street-side rise onto the front bumper).
  - The CROWE 1 plate floated in the air ahead of the car: the model's front is +Y, not +X. Both plates now sit on the real front bumper.
- Range 2: 244/402 frames. Ranges 3 and 4 will be rendered here from this fixed file unless helper segments land first.

## 02:30 UTC
- Range 2: 367/402. Watched f805–1491. More fixes in the packed blend (re-rendered after range 2):
  - f1189–1261: the thought panel was cropped at the frame edge and its bedside image was blocked by the armchair. Re-framed, and the panel image re-rendered (backpack, star, bed).
  - f1463–1544: the hospital opening had a blurry chair-arm blocker. It is now a clean view of him dozing by the window.
  - f2841–2903 (range 4): Victor's out-of-focus head blocked the display rack. Re-aimed past his side: the display reads TRANSFER #2 · PURCHASED with the father in frame.
- The render chain then runs the range-2 re-renders (about 142 frames), range 3, then range 4, all from the fixed file.
  Estimated finish for all frames is about 05:30 UTC, then the assembly with VO, SFX and captions, the final watch and the 2K.
- No helper segments have arrived.

## 03:32 UTC
- Range 2 is complete (re-render of f1545-1607 for the dream panels is queued). Range 3: 267/402, watched f1609-1975, clean. Range 4 next. No helper segments arrived.

## 04:02 UTC
- Range 3 rendered and watched. Patches applied, with the re-renders queued after range 4:
  - f2100–2152: VICTOR CROWE and RECIPIENT: SAM KOVAC were cut at the frame edge; the card is now framed whole.
  - f2258–2310: his face was cut at the frame edge; re-aimed onto his face.
  - f2311–2358: the "ERASED: CROSSWALK INCIDENT" replay panel was cut off; he and the panel are now both in frame.
  - f1545–1607 (dream panels): the panels now face the camera with open fronts.
- Range 4 (f2413–3215) is rendering, about 75 min. After the queued re-renders come the lossless re-encode of all segments, then assembly with VO, SFX and captions, the full watch, and the 2K.

## 04:37 UTC
- Range 4: 269/402, watched to f2837 (no blocking faults). Then queued re-renders (about 110 frames), assembly, final watch, 2K.

## 05:35 UTC Dec 24: preview + 2K pushed (sampled review done; full frame-by-frame watch still open)
- **`FIC-004_v201_preview.mp4`**: 540×960, 30 fps, 1608 frames, 53.6 s, VO + 88 SFX cues + captions + the 5 s CC-BY credit line (43.6–48.6 s), 21.7 MB.
  **`FIC-004_v201_2K.mp4`**: 1440×2560 lanczos upscale of the same preview, 59 MB.
- Rendering: all 4 ranges were rendered here (no helper segments arrived). They are pushed as lossless FFV1 parts in `segments/`.
- **What was watched, exactly:**
  - Rendered frames were reviewed as contact pages in range order, sampled every 2nd preview frame (every 4th film frame) for most of the film. Some stretches were sampled every 4th preview frame: f1727–1977, f1979–2141, f2153–2289 and f3061–3215.
  - The assembled MP4 was reviewed at 2 frames per second (107 frames), for captions, segment joins and order.
  - **This is not every single frame.** A full frame-by-frame pass of the preview is still open, and so is a listen to the audio mix (not possible from this session).
  - Faults found in the sampled review were fixed and their ranges re-rendered: camera patches 1–10 in `review/`, the car fix, the dream panels, the thought-panel image and the price-board timing.
- **Packed blend:** `FIC-004_v201_60fps.blend` (94.6 MB, factory-startup OK, frames 1–3216, VO packed) contains every patch used by the rendered frames.
- **Checks:**
  - style_check on the preview: **PASS 5/5** (saturation 0.469, vivid 0.442, contrast 0.207, highlights 0.004, teal frames 63%);
  - cast-rig arm check: 0 arm/torso hits on MAIN and SECOND (`checks/`);
  - clip_scan "self" hits are the known Tripo-rig false positives;
  - pipeline limb_check and body_prop_cross select MPFB rigs only, so they don't apply.
- **Known minor issues, left as they are:**
  1. Shot 12 shows the star close-up and his lean toward it, but no palm cup (the plan's own fallback).
  2. At 35.0–35.5 s the caption band overlaps the last line of the card ("RECIPIENT: SAM KOVAC"), which is readable a moment earlier.
  3. The door push at the tower (about 43.5 s) is dim blue but readable.
  4. Section speeds after the VO retime run 0.71–1.26×.
- **Status: not READY.** It needs the full frame-by-frame watch and an audio listen first. Nothing was sent to the client, and FINAL_PACKAGES.md is not edited.

## 05:45 UTC Dec 24: full frame-by-frame watch done
- **All 1608 frames of the assembled preview were watched**: 27 contact pages of 60 consecutive frames each, every frame, in order. They are in `checks/full_watch/`.
- **Found and fixed:** the door push at the tower (preview f1316–1327, film f2631–2653, about 0.4 s) was near-black. Camera patch 11 re-aims it as a wider, brighter view of the entrance (LETHE canopy sign, him pushing the door). Those 10 frames were re-rendered, segment 4 re-encoded, and the preview and 2K re-assembled.
  style_check is still **PASS 5/5**.
- **Minor notes from the full watch (not fixed):**
  1. The third card (0415 FRAUD / CONFIDENTIAL) no longer comes on screen after the VO retime; "corrupt executives" plays over the INFIDELITY card.
  2. Caption overlaps on light or white areas, all readable thanks to the stroke:
     - "actually be destroyed" over the white console stand (about 10.5–12 s);
     - "guilt carriers" over the white kiosk sign (about 16.5–17.5 s);
     - "a little girl" over the white dashboard (about 29 s);
     - "his procedure" over the card's last line (35.0–35.5 s).
  3. Shot 12 has no palm cup (the plan's fallback). The end of the street run before the door (about 43.5 s) is dim but readable.
- **Still open:** a listen to the audio mix (VO + SFX), which this session cannot do.

## 05:58 UTC Dec 24: director rules received late (queued 22:54–02:51, delivered 05:40). Compliance pass, re-render running
- Seating / natural posture: compliant (no one through chairs, no kneeling).
- Outlines: only the plan's specific highlights (lime star, lime plate, UI glows). No stray outlines on people.
- **Audio (fixed):** separate VO/SFX buses, SFX active level 6 dB under the VO, final peak -6.2 dBFS, no saturation stage, noise floor about -70 dB (no hiss). This is `review/FIC-004_v201_mix.wav`.
- **Credit line (fixed):** now only on the 2 s end card (51.6–53.6 s).
- **Sky (fixing):** the world HDRI was a cloudy city sky. It is replaced with a cloudless aqua gradient (`scripts/aqua_sky.py`); the penthouse windows now show aqua sky, not the skyline.
- **Hook / info screens (fixing):** the opening is a moving 3D shot on his face (compliant). The screen-only shots longer than 1 s get a character in frame:
  - f173–247: over his shoulder onto the GUILT ad;
  - f248–358: Victor in the chair with the card monitor and meter;
  - f673–722: a room wide, not the console screen.
  This is `review/cam_patch12.json`.
- **Re-rendering now** (all from the updated packed blend):
  - range 1: f173–358 and f673–722;
  - range 2: f1463–1544 (hospital window);
  - range 3: f1700–1967 (street) and f2153–2411 (hospital);
  - range 4: all of it (street run and penthouse).
  About 825 preview frames, ETA about 08:20 UTC. Then re-encode, re-assemble, a full frame-by-frame watch of the changed ranges, and the 2K.
  The preview and 2K currently on the branch are the pre-fix version.

## 06:46 UTC
- Watched the range-1 and range-2 re-renders. With the HDRI removed, the street at strength 1.0 went too dark (the aftermath and CROWE 1 crane were near-dark), so I stopped the chain. Now the aqua sky is at strength 2.4 and the street sun at 1.4x (`scripts/sky_level.py`), and test frames are bright.
- Re-rendering f1463-1544, f1700-1967, f2153-2411 and all of range 4 from the updated blend (about 707 preview frames, about 2 h).

## 06:58 UTC
- R2 (f1463-1544) re-rendered with the aqua sky. All 41 preview frames watched on a contact sheet: clean. The dissolve into the memory shot at f1537-1543 is planned and was already in the earlier render.
- R3 (f1700-1967, f2153-2411) is rendering now. R4 (f2413-3215) follows. After that: re-encode the segments, re-assemble the preview and 2K, re-run style_check, then watch it.
- Not READY: the audio mix has not been listened to yet.

## 07:27 UTC: sky fault found in the R3 street frames, fixed, re-rendering
- Watching every new R3 frame showed a regression. The aqua sky at strength 2.4 lit the whole street with cyan light: the image went flat and teal, and the girl's yellow backpack turned lime green (f1823–1905).
- Fix: `scripts/sky_split.py`. Camera rays and glossy reflections see the aqua gradient (strength 1.2), so the sky and window reflections stay aqua. Diffuse lighting comes from a neutral daylight colour (strength 2.5), so skin, cars and the backpack keep their real colours.
  - Tested on six frames (street, crossing, CROWE 1 car, backpack, street run, penthouse) against the earlier render and the cyan version.
  - The package blend now has this world (93.2 MB).
- The hospital frames f2153–2411 and the hospital window f1463–1544 looked right on their sheets and are kept.
- Re-rendering f1700–1967 and all of range 4 (f2413–3215) now, about 535 preview frames. R4 had been stopped before it rendered anything with the cyan light.

## 07:43 UTC
- f1700–1967 re-rendered with the split sky. All 134 preview frames checked on contact sheets: the backpack is yellow, the sky is aqua, the street and the CROWE 1 car are neutral, and nothing is cut or broken.
- Range 4 (f2413–3215) is rendering, ETA about 08:30 UTC.

## 08:52 UTC: all re-renders done, preview and 2K re-assembled and watched
- Range 4 (f2413–3215, 402 preview frames) is re-rendered with the split sky. Every frame was checked on contact sheets.
- All four FFV1 ranges were re-encoded and the preview and 2K re-assembled (VO+SFX mix, captions, end-card credit). The preview is 53.6 s and 1608 frames.
- **Full watch:** every one of the 1608 preview frames, on 27 contact pages of the assembled MP4. No black frames, no camera inside geometry, no broken limbs, and no cyan cast. The backpack is yellow and the sky aqua. The credit line is readable on the end card only.
- **style_check:** PASS 5/5 (saturation 0.452, vivid 0.439, contrast 0.204, highlights 0.004, brightness 0.468, teal 76%).
- **Minor points, not fixed:**
  - The whip at preview f1287–1289 passes through 3 frames (0.1 s) of plain aqua sky.
  - Two info-board shots without a character run about 1.0 s: RECIPIENT sign f383–414 (1.07 s) and GUILT CARRIERS board f494–523 (1.0 s). They are at the limit of the ≤1 s insert rule.
  - The four captions over white are readable thanks to their shadow, as checked at full size.
- **Repo size:** GitHub warns that the repository is near its quota. The stale segments are removed from the branch tip and new segments are kept local (gitignored). The preview and 2K are committed.
- **Not READY:** the audio mix (VO + SFX at −6 dB peak) has not been listened to by a person. Everything else is watched.

# v202 (director review of v201: FAIL, received 12:56 UTC Dec 24)
Fixes, in `scripts/fix_v202.py` + `review/cam_patch13.json`, applied to the v201 package (v201 left untouched):
1. **Ghost figures (0:23–0:24):** the three translucent ghosts are gone. SECOND (Victor, real cast rig, his own materials) is re-baked standing with arms down, behind the recipient chair at MAIN's shoulder (film f1388–1462). He stays on the floor and doesn't float. The person "he has never met" is the man whose guilt he carries.
2. **Near-empty frames:**
   - RECIPIENT sign (f765–825): now a wide of the transfer room. Victor sits in the extraction chair, the red cable runs across, and the recipient chair sits under the RECIPIENT sign.
   - Fog at 0:25.5 and white at 0:35.75: the long 0.8–0.9 white dissolves are now 6-frame pulses at 0.3.
   - Empty street POV and crosswalk: the little girl (yellow backpack) now appears.
     - Driver POV: she walks onto the zebra, and the camera aims at her with the lens going 30→45 mm, then 55→70 mm.
     - Low shot: she stops, turns toward the headlights, and her hands come up.
     - A short flare (f1901–1909) cuts to the CROWE 1 plate. No impact is shown. The car is implied by headlights, engine, tyres and flare.
     - The road backpack prop is hidden until after the cut.
     - The girl is the MPFB child from KidHacker_v003 (CC0), posed procedurally (`scripts/girl.py`).
3. **Distorted close-ups (0:16, 0:22.3, 0:41–0:42):** the camera dollies back ×2 along its view line and the lens goes ×2 (≈105–120 mm), so the framing is the same with no wide-angle distortion (f954–987, f1310–1365, f2450–2543). A soft fill light is added on the backlit hospital-window close-up.
4. **Head crop on the platform (0:48.5):** re-framed full body from a 3/4 angle (f2905–2939).
5. **Static ending (0:50.75–0:53.3):** a push-in on MAIN in the red beams (24→50 mm, f3049–3215). Victor slides out of frame left.
- **Audio:** the street cues follow the new beat: two soft steps, tyres as she freezes (f1868), flare whoosh (f1900). Final peak −6.2 dBFS (`review/FIC-004_v202_mix.wav`).
- **Package:** `FIC-004_v202_60fps.blend`, 94.3 MB, factory-startup safe. The girl's teeth, tongue and duplicate shoes are removed and her hair texture is at 512.
- **Re-render** of only the affected ranges is running (about 390 preview frames).

## 14:30 UTC: v202 re-render done, preview and 2K assembled, every frame watched
- Re-rendered only the affected ranges from the v202 blend (about 420 preview frames).
  - First contact sheets showed the girl too small, so the lenses were tightened: POV 85–100 mm, low shot 50–60 mm. Those frames were re-rendered.
  - Standing Victor popped in mid-orbit, so he is now visible from the shot start (f1366).
  - The RECIPIENT wide left two frames of the old close-up (f827/829). The wide now runs to f830 with Victor visible.
- **Full watch:** all 1608 frames of the assembled preview (`checks/full_watch/p_00–p_26.jpg`).
  - All five review points are fixed. No ghosts, no fog or white frames (only short light pulses and whips).
  - The girl reads clearly in two shots, and no impact is shown.
  - The close-ups are no longer distorted, MAIN shows head to toe on the platform, and the ending pushes in.
  - The credit line sits on the end card only.
- **style_check:** PASS 5/5 (saturation 0.462, vivid 0.447, contrast 0.196, highlights 0.004, brightness 0.478, teal 78%). Preview audio peak −6.21 dBFS.
- **Minor, open:**
  - In the first POV stretch (preview 868–882) the girl is still small (she is 30 m away); she is clear from 895 on.
  - The hospital-window close-up (1225–1269) is lit by a fill light and reads a little flat.
  - Standing Victor is in focus rather than blurred.
- **Package:** `FIC-004_v202_60fps.blend` 94.3 MB (factory-startup safe), `FIC-004_v202_preview.mp4`, `FIC-004_v202_2K.mp4`. Segments stay local (repo quota).
- **Not READY:** a person still needs to listen to the audio mix.

# v203 (director review of v202: FAIL on 2 points, received 21:14 UTC Dec 24)
1. **MAIN's close-ups at 0:22.25–0:22.5 and 0:41.25–0:42.0** (film f1310–1365, f2450–2543): replaced by a constant medium close-up. Same view direction, the head 1.6–1.7 m away at 65 mm, aim dropped 12 cm so the head sits high in frame. The camera no longer pushes in toward the eyes. Test frames show natural proportions.
2. **The girl's face at 0:30.25–0:31.5** (low shot f1813–1901): a soft low front fill (40 W area light, invisible to camera) takes her eyes out of the sun's shadow, and the shot is framed wider (38–44 mm, was 50–60).
- Built from the v201 package with `scripts/fix_v203.py` + `review/cam_patch13.json`. Re-rendering only f1309–1367, f1813–1901 and f2447–2547 (about 100 preview frames).

## 22:03 UTC: v203 rendered, assembled and checked
- Re-rendered f1309–1367, f1813–1901 and f2447–2547 (126 preview frames), and watched every new frame on contact sheets and in the assembled preview.
  - MAIN: a steady medium close-up (head to chest) at 65 mm, natural proportions, no huge brows or squashed features.
  - Girl: framed wider and lit on her face, so her eyes no longer sit in shadow.
- The rest of the film is frame-identical to v202, which was watched in full. `checks/full_watch` holds the v203 contact pages (all 1608 frames).
- **style_check:** PASS 5/5. Preview audio peak −6.21 dBFS.
- **Package:** `FIC-004_v203_60fps.blend` 94.3 MB (factory-startup safe), `FIC-004_v203_preview.mp4`, `FIC-004_v203_2K.mp4`.
- **Not READY:** a person still needs to listen to the audio mix.

# v204 (director review of v203: FAIL on one shot, received 02:45 UTC Dec 25)
- **0:16.0–0:16.5 MAIN close-up** ("guilt carriers", film f954–987):
  - Now the same steady 65 mm medium close-up (1.6 m) as the other two shots.
  - The caricature shape keys are capped on this shot only (surprised 1.0→0.25, brows_up 0.6→0.2, eyes_wide 0.65→0.2), so the brows and eyes are calm and natural. Mouth visemes are untouched.
- Re-rendered only f953–989 (19 preview frames) and watched them in the assembled preview. The cut in from the $250,000 sign is clean.
- The rest is frame-identical to v203. **style_check** PASS 5/5, preview audio peak −6.21 dBFS.
- **Package:** `FIC-004_v204_60fps.blend` 94.3 MB (factory-startup safe), `FIC-004_v204_preview.mp4`, `FIC-004_v204_2K.mp4`.
- **Not READY:** a person still needs to listen to the audio mix.

# v205 (client rule Dec 28 via the director: no logo card / end card / white box / DA KRAS FILMS title; small credit line)
- **Logo:** the film never had a logo card, end card or white box; it ends on the push-in on MAIN in the red beams. But "DA KRAS FILMS" was etched on the back glass of the LETHE room, which falls under "no title, ever".
  - `scripts/fix_v205.py` removes it.
  - Every frame where it was in the camera view is being re-rendered: f2654, f2680–2682, f2841–2843, f2944–2945, f2983–2994 and the whole final shot f3046–3216 (about 100 preview frames).
- **Credit:** now ONE line ("3D models CC BY 4.0: … (Sketchfab)").
  - Font 0.008×H (≈8 px at 960, ≈15 px at 1920), white at 55% opacity, soft blurred shadow, no stroke.
  - Baseline about 60 px (at 1920) above the bottom edge.
  - Only over the last 2 s of the final action shot (51.6–53.6 s).
- **MASTER_CHECKLIST (Dec 28) re-checked:**
  - Hook, screens, MAIN in a real role, no ghosts, no distorted faces (65 mm medium close-ups), no head crop, framing and moving ending: pass.
  - Physical logic: the car is implied by its headlights on the crossing (no driverless car shown); nothing floats or sinks.
  - Audio: peak −6.2 dB; 4 kHz high-pass mean −42.4 dB (< −40).
  - **Open:** the sky gradient is #86DDE6→#36C2D4 (cloudless aqua), not exactly the new #2CD3D9/#B8D8E0 spec. Matching it would mean re-rendering every exterior and window shot; not done in this ending-only pass.

## 19:08 UTC: client highlight + story-order rules and the director's full audit of v204, all folded into v205
- **No rings/circles (client rule):**
  - The platform's glowing floor ring is deleted; the pad is now plain brushed metal and never glows.
  - The red aura cylinder, the lime plate boxes and the lime star outlines (the VO never names the star) are removed.
  - The only highlight is MAIN's own silhouette: a red neon rim glow (Layer Weight facing → emission, added on top of his materials so his colours stay; hair excluded so it reads dark) while the VO says "the father / is the recipient again" (f3037–3162), fading in and out over 18 frames (0.3 s).
- **Audit item 3, distorted close-ups:** 65 mm medium close-ups at "then he recognizes one memory" (f1659–1703) and "the wealthy man who paid for" (f2015–2095), with the surprised/brows/eyes shape keys softened.
- **Audit item 4, near-empty or blurred frames:**
  - "a procedure" (f113–171): over MAIN's shoulder onto the ad screen.
  - The gold chair base (f721–763): now SECOND seated in his extraction chair.
  - The two remaining light pulses (f1540, f2152) are removed.
  - Penthouse "but when he arrives" (f2685–2745): MAIN's head and shoulders large over his shoulder.
- **Audit item 5:** the CLIENT 0415 card is seen over MAIN's shoulder as he reads it in the dream space (f2099–2151, 0.87 s); it no longer fills the frame.
- **Audit item 6:** the CROWE 1 car drives in along the lane toward the girl, headlights on. The low camera looks down the lane past her, so both are in frame, and it cuts on the impact flash to the plate. No impact is shown.
- **Audit item 7:** the ending pushes from Victor's shoulder in to a 65 mm medium close-up of MAIN's face (24→65 mm) as he glows. The credit is one small line.
- **Story order:**
  - The girl appears only from "a little girl" and the car only from "being hit by a car".
  - SECOND appears first as one of the clients on "murderers, cheaters, corrupt executives" and then as the man behind the transfer.
  - No shot runs ahead of the VO.
- **Known, not changed:** the extraction headset above SECOND's head is a hoop-shaped device (a prop, not a highlight). The car's driver isn't visible behind the tinted glass.
- Re-rendering all changed frames now (about 430 preview frames), then the full 4 fps watch, assembly and push.

## v205 render + watch (Dec 28 2026, 20:30 UTC)
- All changed ranges re-rendered (Cycles CPU, local). Preview 540×960 30 fps = 1608 frames (checked), 2K 1440×2560.
- **Full watch done:** all 1608 preview frames on 27 contact pages (`checks/full_watch/`), plus the changed ranges
  at film resolution (`checks/changed/`).
- style_check: PASS 5/5 (sat 0.458, teal frames 81%). Audio peak −6.2 dB, 4 kHz highpass mean −42.4 dB (pass).
- Audit items checked in the watch:
  1. Logo: none in the scene or at the end; no end card.
  2. Rings: plain brushed-metal pad, no rings/circles; MAIN gets the red outline glow at the end.
  3. Close-ups at "then he recognizes / one memory" and "the wealthy man who paid for" are now constant 65 mm MCUs (no distortion).
  4. Near-empty frames: 0:01.75 is now the LETHE screen, 0:12–0:13 is the seated subject in the chair, 0:39.5 is a MAIN close-up.
  5. CLIENT 0415 shows on a monitor with MAIN reading from behind, ~0.9 s.
  6. The car visibly drives up to the girl from the far end of the street, headlights growing; cut on the white flash at impact, no gore.
  7. Ending: the camera keeps pushing in on MAIN from wide to a medium close-up (24→65 mm). The credit is ONE small line, last 2 s (`checks/credit_line_last_frame.png`).
  8. Audio peak −6.2 dB. (The target was ≤ −6 dB. −6.2 is 0.2 dB under that limit.)
- Known/not changed: the ending finishes on head-and-chest, not a tight face close-up; the dream-void shots tint MAIN's shirt green (scene light, as in v204); the sky gradient is still the earlier spec.
- **Not marked READY:** a person still has to listen to the audio mix. FINAL_PACKAGES.md not edited.
