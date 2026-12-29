# SUR-001_v201 "A Knife Went Through His Eye and Brain — And He Was Still Talking": build status log
Branch `claude/sur-001-v201`. Nothing has been sent to the client. No paid renders. No VO yet (script-timed, see TIMING.md).

## 21:35 UTC, Dec 23 (T+1:30)
- Read CLAUDE.md, LESSONS_LEARNED, PRODUCTION_RULES, STYLE_ANIMATED, the sheet brief + batch3_nl CAST_AND_BRIEF.
- Director plan written and audited (pass 2 = PASS): `blender/director/plans/SUR-001_PLAN.md` (17 shots, f1–5301, ~60% close-ups).
  MAIN = the patient (lead, ~74% on screen), OLDER = neurosurgeon, SECOND = assisting doctor. WOMAN not used.
- Cast: MAIN extracted from the packed C27 file (C32 hair/moustache fix re-applied), OLDER + SECOND from claude/cast-nl-rigs (READY).
- Assets: Sketchfab CC-BY via Objaverse (hospital room scan used as the ward, IV stand, cabinet, kitchen knife, skull, brain),
  Poly Haven CC0 (tiles, terrazzo, tool cart, stool, medical box, ceiling lights, plant, hospital HDRI), Freesound CC0 SFX. CREDITS.md.
- Built (`scripts/set.py` → `film.py` + `perf.py` + `devices.py` + `camera.py`, `section.py`, `portal.py`; rebuild ~1 min):
  Set A hybrid OR (teal tiles, hinged OR table, mobile CT gantry on rails, portrait boom monitor, vitals monitor, surgical lights),
  Set B ward (scanned room recoloured mint, window + blinds, ward monitor, pillow, heightfield blanket),
  Set C cross-section stage (skull + brain cut through the right eye, knife on the section, artery, bone flap, dotted cut line).
  Knife on MAIN's head bone (gauze ring + convex pad), the free knife drawn back along its axis by OLDER's gloved hand
  (hand solved onto the handle every 3 frames), nitrile gloves, scrub caps (OLDER cap recoloured, SECOND bouffant), masks,
  monitors with a slice-by-slice CT reveal, two pixel-matched monitor portals (pre-rendered Set C stills, EXR linear), brain-function
  graphics on the ward monitor, highlight devices (yellow knife outline, white eye ring, red artery rings/flash, red ghost blades,
  green blade path, mm ruler, cyan skull-window dots, flap lift, green access ring), logos on the gantry and the bedside table.
- Plan deviations (plan's own fallbacks): S3 ghost slump → MAIN sags and recovers (real acting, no double exposure);
  the anaesthesia drape screen dropped (it blocked the lens); the knife is laid on no tray: OLDER lifts it clear and shows the full length.
- Test sheets (5 rounds) fixed: knife material wiped by the outline device, olive portal frames (screen transform), crown-shaped caps,
  spiky blanket, boxy drape, OLDER's straight-arm reach (moved closer + lean), blurred fist in the S12 macro (70 mm f/16),
  ward portal exit inside the wall (monitor turned to face the room), boom arm crossing the screen, lights visible to camera,
  a persistent-data render glitch (persistent data is OFF in the preview and the package).
- **Preview render started 21:24 UTC**: 540×960, every 2nd frame (2651 frames, 30 fps), 6 spp + OIDN, motion blur, 4 workers × 1 thread.
  Measured ~63 s/frame per worker → ~15.8 s/frame overall → **ETA ≈ 09:00 UTC Dec 24**. Watching frames as they land.

## 22:35 UTC (T+2:30)
- Watched the first 172 preview frames (S1 hook, S6 monitor, S11 withdrawal, S15 ward). Fixed and restarted the render on the fixed file
  (affected frames deleted, the rest kept):
  - the yellow knife outline painted over the whole handle (the Solidify shell kept a copy of the surface) → displaced shell, back faces
    only: a clean rim; the knife's clear coat removed (it mirrored the ceiling light as a cream handle);
  - S6–S7 held ~5 s on a finished CT image → the slice-by-slice CT reveal (scan bar + cyan frame + rotor hum) now runs on camera, f1290–1400;
  - S11–S13 the tee showed above the drape and fingertips poked through it → drape extended to below the chin, 3 cm clearance.
- Cast-rig limb check (arm/hand vs torso/head/legs, left vs right arm, every 6th frame, in-frustum): **MAIN 0, OLDER 0, SECOND 0 hits**
  (`checks/limb_*.json`).
- Package trial: 94.6 MB packed (scan meshes welded + decimated, never-used shape keys removed, textures capped/JPEG), under 95 MB.
- Render restarted 22:31 UTC: 52/2651 frames valid, 4 workers × 1 thread, ~63 s/frame per worker (≈15.8 s/frame overall) → **ETA ≈ 10:00 UTC Dec 24**.

## 23:25 UTC (T+3:20): VO arrived, retimed, split render
- VO fetched (`blender/director/vo/SUR-001_VO.mp3`, commit 93d117d9), transcribed (faster-whisper small.en): 182 words, 0.00–59.30 s.
  **It matches the script word for word up to "...and he could still move his arms and legs." The last two script lines are NOT in the
  recording** ("The knife had passed straight through his eye and deep into his brain... without taking away his ability to talk, think,
  or move."). A reply to the director session was refused by the platform, so this is flagged here and in RENDER_READY.md.
- Retimed with `pipeline/retime_to_vo.py` (anchors = each beat's first word in the VO, `timing/SUR-001.anchors.json`): f1–3745
  (62.4 s). S17 is now a 2.8 s tail; the S17 ghost-knife callback (it illustrated the missing lines) is removed (`scripts/post_retime.py`).
  Portal stills re-rendered at the warped switch frames (portal 1: f1410/1411, portal 2 out: f1941/1942, ward: f2808/2809).
- Fixes from the retimed sheet: the scan's own wall TV stood in front of our ward monitor (hidden); the S16 feet shot showed only blanket
  (blanket shortened + a foot-of-bed angle); DA KRAS FILMS print added on MAIN's ward gown (reads across the chest in the last ~2 s
  close-up) — the gantry logo in S6 is small.
- Seating / natural posture rules: not applicable (nobody sits or kneels; MAIN lies on the table/bed, contact checked from the side).
- Packed `SUR-001_v201_60fps.blend` 94.7 MB (factory-startup load OK, 0 libraries, all images + VO packed, f1–3745, 1080×1920 60 fps).
- Split render per the director protocol: `render_range.sh` + `RENDER_READY.md` pushed. Range 1 (f1–937) rendering here since 23:23,
  measured 12–14 s/frame (4 threads) → ETA ≈ 01:05 UTC. Captions rebuilt from the VO transcript (65 chunks + CC-BY line at end−10…end−5 s),
  SFX re-cued through the anchors (108 cues, visible sources only), `scripts/assemble_segments.sh` ready for the 540 preview and the 2K.

## 23:58 UTC (T+3:53)
- Range 1 (f1–937): 130/469 frames, ~12–14 s/frame (4 threads) → ETA ≈ 01:15 UTC. No helper segments on the branch yet.
- Watched range-1 frames 1–259 (S1 hook, S2): hook, yellow knife rim (f13–75), eye ring pop (f97–117) clean. Fault: the S2 cross-section
  sticker panel sat behind MAIN's head (parented 0.7 m in front of the camera, his face is closer) → panel moved to 0.25 m (same size on
  screen). Frames f171–313 re-rendering from the fixed build (spliced into range 1 before encoding). Helper ranges 2–4 are unaffected.

## 00:26 UTC Dec 24 (T+4:21)
- Range 1: 246/469 frames (12–15 s/frame) → ETA ≈ 01:20 UTC. **Still no helper segments on the branch** (segments/ holds only .gitignore).
  Without helpers, ranges 2–4 render here after range 1 (~1.6 h each) — the 4-hour deadline cannot be met by this container alone.
- Watched range-1 frames 1–469 (S1–S4 start): clean. The S2 sticker-panel fix first covered his face (panel too large at 0.25 m) →
  re-staged to the upper-right corner, 0.25 m from the lens (in front of everything, clear of the face; checked on f190/250/300).
  f171–313 re-rendering from the fixed package for the splice.

## 00:55 UTC (T+4:50)
- Range 1: 327/469 frames → ETA ≈ 01:25 UTC; the S2 panel splice (f171–313) is 27/72 frames in. No helper segments yet.
- Ranges 2–4 are queued to render here automatically after range 1 (each is skipped if a helper has pushed it first).
- Watched range-1 frames f471–653 (S3 wide + talking close-up, S4 face → hands): clean. Note: f617–621 the forearm lift is quick after the
  retime (a short motion blur on the rising arm, no lens sweep); hands open/close read; arms connect to his body in frame.

## 01:37 UTC (T+5:32)
- Watched range-1 frames f654–821. Faults → fixed in the build (scripts + package re-pushed; ranges 2–4 are unchanged by these fixes):
  - S4 feet close-up (≈f655–709): SECOND stood behind with his head out of frame (a headless torso) → SECOND waits at the CT gantry
    from frame 1 (where he presses start in S6), and the feet shot is a steady top-down view (pad + floor behind);
  - S5 (≈f789–860): the frontal angle foreshortened the handle so it seemed to lie across his nose → 3/4 angle (handle reads).
- SECOND's move touches 435/469 range-1 frames, so range 1 is re-rendered in full from the new package (the old range-1 frames are
  discarded). Queue here: range 2 (rendering since 01:34, ~15 s/frame) → range 1 → range 3 → range 4, each skipped if a helper
  pushes it first. Still no helper segments on the branch.

## 02:06 UTC (T+6:01)
- Range 2 (f939–1873): 147/468 frames (~13 s/frame) → ETA ≈ 03:15 UTC; then range 1 (new package), range 3, range 4 here.
  No helper segments on the branch.
- Watched range-2 frames f939–1231 (S6 wide with the gantry and SECOND at the panel, the whip f1019–1021, the slice-by-slice CT reveal
  f1023–1100 under the cyan frame, the slow push on the scan with the red artery rings): clean.

## 02:45 UTC (T+6:40)
- Range 2: 328/468 frames → ETA ≈ 03:15 UTC. No helper segments on the branch.
- Watched range-2 frames f1232–1551 (S7 monitor + artery rings, whip, S8 OLDER's reach stops short of the handle, S9 push into the
  monitor, portal 1 f1409/1410 match, the red ghost-blade wobble and artery flash): clean except **f1385–1407: the camera rose right
  under the surgical lamp dome (white dome over the top third, ~0.4 s)** → approach re-routed under the lamp on the screen axis
  (checked f1371/1385/1395/1405/1409). Package updated (re-pushed with the next commit); range-2 f1329–1409 re-render automatically
  from it once range 2 is encoded; range 1 (queued next) renders from it.

## 02:55 UTC (T+6:50): director rules (Dec 24) applied
- 1) Outlines: only the plan's named highlights (knife rim on its words, artery, skull window, blade path); no rims on people. OK.
- 2) The CC-BY credit line is no longer over the film: it is on a **2 s end card** appended after f3745 (aqua gradient, DA KRAS FILMS
  logo, credit line) in `scripts/assemble_segments.sh`; the audio gets 2 s of silence.
- 3) Mix normalised to **peak −6.5 dBFS** (mean −27.5 dB); SFX sit ~11 dB under the VO peaks; no beds or constant tones.
- 4) Sky: interiors only (window = plain light sky, no clouds).

## 03:05 UTC (T+7:00): client HOOK rule applied
- Opening: now a clear push-in from a medium (0.85 m) onto MAIN's face + the knife handle over the first 2 s (character on screen,
  camera moving; f1/30/60 checked).
- Info screens only as <=1 s inserts: the S6–S7 stretch held ~4 s on the CT monitor alone → restaged as a 3D shot from MAIN's
  right-foot side: his face and the knife handle in the foreground, the boom monitor (scan reveal, artery rings) behind
  (f1030–1290 checked; an intermediate path went through OLDER → moved clear).
- Package updated + re-pushed. Range 2 (463/468 frames) finishes now; its f969–1409 re-render from the new package automatically.
  Range 1 starts next from the new package. No helper segments on the branch.

## 03:20 UTC (T+7:15)
- Watched range-2 frames f1552–1873 (S9 cross-section push, S10 skull window): **S10 failed**: the camera sat in front of the face,
  so the knife handle filled the lower half and the flap close-up read as overlapping cream shapes → restaged from the patient's right,
  behind the face and above (skull top, cyan dotted cut line, the flap lifting away, the open window; f1600–1942 checked, the portal
  back out still matches at f1941/1942).
- Render state (all here; no helper segments): range 1 (new package) started 03:05; range-2 f969–1409 re-rendering (S7 restage +
  S9 lamp route); then range-2 f1585–1873 (S10) from the newest package; then ranges 3 and 4. Running two renders at once,
  ~30 s/frame each. Realistic finish of all frames ≈ 10:00–10:30 UTC; then assembly, a full watch with VO, the 2K, the push.

## 03:50 UTC (T+7:45)
- Range 1 (new package): 73/469; range-2 fix f969–1409: 81/221 (two renders sharing the CPU,
  ~30 s/frame each). No helper segments.
- Watched new range-1 f1–99 (hook push-in onto his face, yellow rim on the handle, eye-ring pop; SECOND in the background) and new
  range-2 f969–1127 (S6 wide, the swing to S7 with a one-frame lamp blur, then the 3D composite: MAIN's face in front, the CT reveal on
  the monitor behind, SECOND at the left): clean.

## 04:25 UTC (T+8:20)
- Watched new range-1 f100–293 and range-2 f1128–1273 (S7 composite). **Fault: range-1 f163–239 show a solid black area (bottom-left):
  the table back-pad renders black.** A fresh render of the same frame is correct, so it is a Cycles *persistent data* glitch in the
  sequence render (stale state). Those frames (f151–241) re-render with persistent data OFF (`render_range_clean.sh`) right after range 1
  is encoded. Every frame from the persistent-data renders is being watched for this (only this one stretch so far).

## 04:52 UTC (T+8:47)
- The persistent-data glitch in range 1 did not stop at f239: **the table back-pad stays black from f163 to the end of what had rendered**
  (it never recovered inside that render process). Range 1 f151–937 is being re-rendered with persistent data OFF
  (`render_range_clean.sh`, started 04:51); f1–149 are clean and kept.
- Range-2 S7 fix (f969–1409) done and watched (the 3D composite, S8 reach, the push into the monitor under the lamp): clean. The S10
  re-render (f1585–1873, newest package) is running. Range 3 started 04:49 (persistent data on; the table is static there — watched
  frame by frame for the same glitch, any stretch with it re-renders clean).

## 05:22 UTC (T+9:17)
- Range 1 clean re-render: 46/394 (f151–937) — watched f151–239: the table pad is blue again (glitch gone).
- Range-2 S10 re-render: 96/145 — watched f1585–1773: the new angle reads (skull top, dotted cut line,
  flap lifting); the gap under the lifting flap shows as a dark shadow for ~0.5 s (f1745–1761: the shadowed space between bone and brain).
- Range 3: 62/468 (newest package) — watched f1875–1995: window close-up with the green access ring,
  portal back to the OR (f1941/1943 match), the prepped OR with OLDER's gloved grip on the knife. No persistent-data glitch.

## 05:52 UTC (T+9:47)
- **Range 2 complete** (both fix passes spliced, segment re-encoded) and watched f939–1873.
- Range 1 clean re-render 105/394; range 3 123/468; range 4 queued. Watched range-1 f240–357
  (S2 corner panel, the pull back as the table back reclines, the gantry comes in) and range-3 f1997–2117 (S11: OLDER's gloved grip
  drawing the knife back, yellow rim, MAIN draped and asleep): clean. No helper segments.

## 06:30 UTC (T+10:25)
- Watched range-1 f358–505 (S3 wide, reclined beside the gantry): clean. Range-3 f2118–2267: S11 clean; **S12 macro start (~f2259–2267):
  OLDER's glove sat beside the handle with the thumb up (reads as a thumbs-up, not a grip)** → simplify rule: the macro is now a 120 mm
  close-up of the gauze ring, the blade sliding out and the mm ruler, the hand framed out (only the arm's glove edge at the frame
  edge); his grip stays visible in the mid shots either side (f2255, f2400 checked). Range-3 f2245–2425 re-render clean after range 3.
- Progress: range 1 clean 191/394, range 3 208/468.

## 06:58 UTC (T+10:53)
- Range 1 clean 263/394, range 3 283/468. Watched range-1 f506–673 (S3 wide with SECOND at the
  gantry, S4 talking close-up, arms lift + hands open/close, the top-down feet shot): clean (both earlier fixes hold).

## 07:35 UTC (T+11:30)
- Watched range-1 f674–807 (feet, swing up, the yellow knife rim close-up, the S5 3/4 angle): clean. Range-3 f2427–2599: **S12's crane held
  ~3 s on wall + monitor with MAIN squeezed into a corner** → restaged as a slow mid-shot push on OLDER's grip + MAIN (the red ghost
  blade on the eye reads; f2420–2600 checked). Range-3 re-render after range 3 widened to f2245–2605 (package v9).
- Progress: range 1 clean 341/394, range 3 377/468.

## 08:20 UTC (T+12:15)
- **Range 1 complete** (clean re-render spliced, segment encoded) and watched f1–937. **Range 3 rendered**; its fixes run now
  (f2245–2605 S12, then f2615–2809 S13). Range 4 started 07:59.
- Watched range-3 f2606–2809: **S13: OLDER showed the knife on a near-straight arm; the portal-2 push passed under the lamp (dome over the
  top ~0.3 s)** → a small upward lift (elbow bent) and the push re-routed under the lamp (f2700–2808 checked). (A broken edit to the lift
  expression was caught on the test sheet and repaired before any render.)

## 09:12 UTC (T+13:07)
- Watched range-4 f2811–3041 (portal-2 exit, the pull back to OLDER at the bed, the window light change): clean.
- **OLDER's knife grip read as a thumbs-up beside the handle all through S11–S13** (also in the mid shots). Root cause: the wrap preset
  rotated this rig's thumb the wrong way (−X raises it; +X folds it over the fingers — measured on a 7-way axis test). Fixed in
  `char.py` (thumb folded over), palm moved closer to the handle; the hand now reads as a fist round the handle (f2100/2249/2255/2405/
  2600/2750 checked). The S12 macro also whips in/out quickly. **Range 3 f1943–2809 is re-rendering clean** from the new package
  (started 09:10); range 4 continues (its frames have no knife grip).

## 10:00 UTC (T+13:55)
- Found and stopped an orphan render (a killed fix pass had left its Blender child running, writing old-grip frames into range 3);
  its 46 frames were deleted so the clean range-3 pass (73 frames in) re-renders them with the thumb fix.
- Watched range-4 f3042–3231: **the push from the ward wide to his face passed behind OLDER's head (blurred cap filling the frame, ~0.2 s)**
  → the path cranes up over OLDER (top-down on the bed and face); f3096–3120 checked. Range-4 f3001–3185 re-render clean after range 4.
- Range 4 (persistent data on) 236/468.

## 10:30 UTC (T+14:25)
- Range-3 clean 140/434 (from f1943); range 4 309/468. Watched range-3 f2040–2223 (S11: the fist now
  reads as a grip on the handle, no thumbs-up) and range-4 f3186–3423 (S15–S16: asleep → eye opens → talking close-ups): clean.
  Note: the ward morning frames are very bright/soft; the style/grade check runs on the assembled preview.

## 10:58 UTC (T+14:53)
- Range-3 clean 199/434; range 4 379/468. Watched range-3 f2224–2339 (quick whip into the S12 macro: blade
  sliding out past the gauze ring and the mm ruler, only a glove edge at the top) and range-4 f3424–3565 (S16 talking close-up,
  arms lift with the hands opening, the feet flex at the blanket edge, the logo on the gown): clean.
- Expected: all frames ≈ 12:45 UTC, then assembly with VO/SFX/captions/end card, the full watch, the 2K and the final push.

### 11:45 UTC
- Watched r4 f3566–3689 and r3 f2340–2447. FAULT found: in the ward S16→S17 swing (f3612–3624) the camera passed through OLDER's head (0.05 m; f3619 is a full-frame skin blur).
- Fixed in package v13: the baked camera path is lifted over him with a cos² bump (+0.70 m at f3619). Focus point and DOF are kept, so the move re-aims and refocuses. Clearance is now ≥0.71 m. Test frames f3605–3633 are clean: the camera passes over his cap.
- fix_r4b queued: once range 4 and range 3 finish, it re-renders f3001–3185 (ward crane) and f3585–3655 clean from v13.
- Noted, not a blocker: the foot end of the scanned bed looks slightly faceted in close ward shots.
- Renders: r4 at f3721/3745, r3 clean 269/434.

### 13:30 UTC
- All 4 segments rendered and watched frame by frame. fix_r4b re-rendered f3001–3185 (ward crane) and f3585–3655 (ward swing) clean from v13; both checked.
- Assembly bug fixed: `assemble_segments.sh` sorted the segments lexicographically when given an absolute path (1875, 1, 2811, 939). It now sorts numerically on the start frame.
- **Style gate:** the ungraded render failed (2/5). Added the STYLE_BIBLE post grade to the .blend (v14): compositor `SUR_Grade` with HueSat 1.25 / value 1.07 and BrightContrast +6. The compositor device is saved as CPU; GPU-less headless Blender exits silently otherwise.
  The preview applies a fitted ffmpeg emulation of that grade. **style_check: PASS 5/5.**
- Audio: peak −6.5 dB, mean −27.6 dB.
- Full watch of the assembled 540 preview (VO, SFX, captions, end card), contact pages at 10 fps over the whole film: order, sync and captions OK; the end card has the credit line only.
- Checked and accepted: a dark slit as the bone flap lifts (f1749–1761). Ray-cast shows it is the unlit skull cavity, not a missing material.
- 2K made: 1440×2560, 85 MB. Full-res test frames from the final file: f203 clean (804 s on a shared CPU); f1753 and f3619 rendering.
- Status: **ON HOLD for director review.** Nothing sent to the client.

### v202 (Dec 24, after the director's review of v201: FAIL)
- Review: "0:23.25–0:32.25 is ~9 s of a full-screen skull/brain cross-section with no character on screen."
- Fix: f1411–1941 now cuts between cross-section beats of 2 s or less and two OR reaction shots:
  - f1531–1650: MAIN profile close-up with the knife; he talks.
  - f1771–1840: the surgeon full-figure in front of the boom monitor, which shows the cross-section, with MAIN on the table.
  Hard cuts with CONSTANT keys. Only the baked camera changed (`scripts/patch_cutaways_v202.py` on the v201 file).
- Re-rendered: preview frames 1531–1649 and 1771–1839 (95 frames, ungraded like every other segment). The first framing of reaction 2 cut the surgeon in half at the frame edge; reframed at 24 mm and re-rendered.
- `render_range*.sh` now switch compositing off, so segments aren't graded twice (the .blend carries the grade).
- Watched the changed span every 2nd preview frame from the assembled MP4 with captions: clean. style_check 5/5. Audio unchanged.
- Full-res test frames from the v202 file: f1591 and f1801, clean. 2K: 87 MB. Status: **ON HOLD for director review (v202).**

### v203 (Dec 28, client rule passed on by the director: no logo card / end card, ever)
- End card removed; the film ends on the final ward shot at 62.43 s (1873 preview frames). Audio trimmed with a 0.4 s fade; peak −6.5 dB.
- One-line CC-BY credit per MASTER_CHECKLIST: 0.008×H, white at 55 %, soft shadow, about 60 px from the bottom, last 2 s only.
  It is shipped as `credit_overlay_1080x1920.png` for the farm render (frames 3626–3745).
- .blend unchanged (byte-identical to v202). Gown logo decal kept (PRODUCTION_RULES: in-scene logo is mandatory; the new rule bans cards and overlays).
- Self-check at 4 fps over the whole v203 preview against MASTER_CHECKLIST (Dec 28):
  - PASS:
    - The hook: a moving 3D shot with MAIN.
    - Ending: on a character, camera moving, no card.
    - Credit: one small line, last 2 s only.
    - Audio peak −6.5 dB.
    - No near-empty frames.
    - Physical logic: no water or cars. Nothing floats except the diagram flap in the cutaway.
  - Open for the director's ruling (not changed in this ending-only fix):
    1. Cross-section beats run up to 2.0 s; that was your v202 instruction, but the new checklist says full-screen diagrams ≤1 s.
    2. Planned highlights: the yellow knife outline (0.25–1.0 s and 12–13.2 s), the yellow ghost knife (33.5–35 s), the red path (40–41.5 s), and the cyan cut dots plus the green access ring in the cutaway. The checklist allows only a single deliberate ring.
    3. MAIN's hair reads dark brown, with lighter highlights in close-ups. The checklist asks for near-black.
    4. In the ward wide shot (47–51 s) OLDER stands still for about 4 s while the camera moves.

### v204 (Dec 28): director full audit of v202 + the client highlight / story-order rules
Built on the v203 file with four scripts, in order:
1. `patch_highlights_v204.py`: rings, circles and monitor frames out; outline glows in the compositor; doctors hidden until "Doctors".
2. `patch_audit_v204.py`: hair, knife roll, mouths, ward acting, plain gown.
3. `patch_audit_v204_b.py`: cross-section on the OR monitor, and the ending.
4. `patch_audit_v204_c.py`: OLDER stops looking at the monitor before he reaches for the knife.
5. `patch_audit_v204_d.py` (faults found in the full-preview watch): the OTS shot started inside the anaesthesia pole (black + blurred pillar for 0.5 s at 26 s), so the camera move now starts clear of it. The drape popped on at f1939 and is now on from the cut into the OR (f1351). MAIN's right elbow poked through the drape (orange dot in every OR wide), so the drape is inflated 12 mm.

Audit items:
1. **Hair:** MAIN's hair is near-black (base colour value 0.18, sat 0.8; sheen 0.35 → 0.03).
2. **Highlights:** every ring and circle is gone (eye-ring pop, CT artery rings, cut-dot circle, green access ring, cyan/red/green monitor frames, the artery's red fill glow).
   Highlights are now a neon outline on the subject's own silhouette, keyed to the VO word with 0.3 s fades: knife ×4, eye pad, bone flap, artery.
   The outline is screen-space, made in the compositor from object-index masks, so the subject keeps its colours.
3. **Knife angle:** the camera rolls in the overhead move (f811–907) and the millimetre macro (f2246–2392), so the knife keeps the ~20° sideways screen angle of the opening (measured).
4. **Cross-section:** no full-screen diagram over 1 s. f1351–1968 is the OR, with OLDER turned to the boom monitor (head track, scanning) and the camera moving (wide arc, then over his shoulder).
   The monitor shows the cross-section stills; it switches to the opened skull at f1766.
   Three inserts of ≤1 s: artery on "the artery open", flap on "part of his skull", artery on "blood vessels beside it".
5. **Static holds:**
   - Ward OLDER checks the wall monitor (47.6–49.5 s), then leans in toward the patient (49.6–53 s).
   - MAIN opens his eye, talks (53.8–55 s) and looks around (55–57.3 s).
6. **Gown:** plain; the logo decal is removed.
7. **Talking:** MAIN's mouth moves (visemes) for "the man kept talking… he could answer questions" (4.6–10 s).
8. **Ending:** no end card. MAIN keeps raising his arms and kicking his legs to the last frame; the camera pulls back and rises from the feet close-up so the whole body is in frame. One small credit line over the last 2 s.
9. **Audio:** peak −6.5 dB; 4 kHz high-pass mean −42.9 dB. Portal whooshes and the eye-ring pop removed; cloth cues added for the new actions.

Also:
- Story order: OLDER and SECOND are hidden until the VO says "Doctors" (f904). Parts hidden in the original file (teeth, tongue, masks) keep their own visibility.
- Limb check: Main 0 hits, Older 0 hits.
- Full preview re-render running (all 1873 frames, about 10.5 s per frame).

### 20:18 UTC
- v204 preview render at film frame 805/3745 (about 10 s per frame). f1–439 watched: doctors hidden before 'Doctors', knife and eye-pad outlines are thin neon rims, hair dark.
- f441–2725 watched. Three faults found and fixed (patch D); the affected shots (f1351–2561 OR wides and OTS) were re-rendered from the patched file. MAIN's mouth moves at 4.6–10 s; the knife is sideways in the macro (f2246–2392).
- **v204 READY for director review (Dec 29).** Full preview rendered and watched start to finish (contact pages of every 2nd frame, then the assembled MP4 at 4 fps with captions, grade and credit). Preview 62.43 s, audio peak −6.5 dB, style_check PASS 5/5, 2K 88.7 MB. Full-res test frames 1531/1631/3700 clean. Files: `preview/SUR-001_v204_preview_540.mp4`, `preview/SUR-001_v204_2K.mp4`.

### v205 (Dec 29): director final review of v204 (FAIL, close)
1. 5.75–8.75 s: steady medium shot, MAIN talks (mouth, eyes, blinks, head turns, right-hand gesture).
2. 22.5–25 s and 29.5–31.25 s: OLDER leans in, hovers his hand over the knife, points at the monitor.
3. 37.75–39.75 s macro: 60 mm at 0.5 m instead of 120 mm at 0.55 m.
- Only the changed frames were re-rendered (337 preview frames: 329–549, 1351–1505, 1766–1879, 1939–1968, 2243–2393); the rest are the watched v204 frames.
- Limb check on v205 (step 6, Older with drape): Main 0 hits, Older 0 hits (625 frames each).
- **v205 READY for director review (Dec 29).** Re-rendered spans checked on contact pages; the assembled preview watched start to finish at 4 fps with captions, grade and credit. Preview 62.43 s, audio peak −6.5 dB (4 kHz high-pass mean −42.8 dB), style_check PASS 5/5, 2K 86.9 MB. Files: `preview/SUR-001_v205_preview_540.mp4`, `preview/SUR-001_v205_2K.mp4`.
