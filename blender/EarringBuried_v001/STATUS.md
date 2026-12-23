# EarringBuried v001: build status (appended hourly)

## 20:43 UTC: status 1 (build start 19:46 UTC)
- Tripo bust 01a29ea0 exported (glb, 4096 textures) and downloaded. glTF split UV seams were merged; the head is trimmed to the
  left-ear region (never shows the flat-cut right side) and decimated away from the ear; the lobe is subdivided 2x and the
  piercing channel rebuilt as a clean round tunnel with flat openings.
- Built (scripts/02_build.py, 03_anim.py): Geometry Nodes sink/swell/seal rig (one rig drives skin, section and fat lobules),
  macro skin shader (pores, wave wrinkles, roughness breakup, random-walk SSS, inflamed halo), our gold stud with a teal-green
  cabochon, butterfly back with two scroll loops, peel cutaway (Manifold boolean every frame) with dermis/fat/vessels,
  inverted-hull yellow outlines (14 events, one per named word), 9 000 hair curves, aqua backdrop, AgX grade, camera path.
- Test stills: system works; fixing now: cut-box gap at the top of the section, boolean breakage on the sealed fold,
  blocked rear-3/4 camera (hair), framing too tight, outline glow strength, lobule density.
- Measured: 270x480 @16 spp = 21-40 s/frame (4 CPU cores). Preview 540x960 @30 fps (707 frames) is estimated at
  ~45-60 s/frame => ~9-11 h at full quality; the preview will use fewer samples to keep it to ~4-5 h.
- ETA: first full moving preview ~05:00 UTC; package + 2K upscale after the watch-through.

## 21:52 UTC: status 2
- Fixed since status 1: cross-section now a clean planar cut (lobe copy bounded by planes, Manifold boolean, dermis cap + epidermis
  rim + packed fat lobules + vessels + dark pocket lining); seal rebuilt as an "iris" (skin rises over the back from the rim inward,
  left loop then right loop) so the cut never breaks; Tripo hair cards no longer shaded as skin; camera views the section slightly
  from above (no horizontal cut face visible); focus on the near skin surface with an animated f-stop (f/16 side, f/32 rear macro);
  saturated yellow outlines with compositor fog glow; grade: AgX -0.3 EV, focused key (spread 55), S-curve, vignette.
- Checks so far: camera_check.py (package) PASS: longest near-static run 0.13 s, no 2 s window without a framing change.
  style_check on test stills: side/section frames 3/5, rear macro 3/5 (teal backdrop is rarely in frame; tuning highlights).
- Package: EarringBuried_v001_60fps.blend, 1080x1920 60 fps, frames 1-1413, 24.7 MB packed.
- Full preview render started 21:47 UTC from the exact package: 540x960, every 2nd frame (30 fps), 8 spp + OIDN, motion blur.
  Measured: 22-23 s/frame on side shots (rear macros ~35-40 s). 707 frames => ETA ~02:30 UTC.
- Next: watch every frame as pages come in, fix, re-render changed ranges, captions, NEG test, style_check, clip_scan, 2K upscale.

## 22:35 UTC: status 3
- Watching preview page 1 (frames 1-99) found a rejection-level fault: the side->rear whip (f45-f87) flew the camera through the
  hanging hair (fog/blur frames). Render stopped. New `scripts/clearance_check.py` measures camera distance to skin and hair on
  every frame: whips now route under the lobe on the stud side, the rear camera looks from below (away from the neck), and
  1 044 hair strands that came within 2.5 cm of the camera path are hidden. Result: no frame closer than 1.17 cm to skin
  (only the rear macro push onto the lobe) and 0 hair frames. Low-res whip test frames confirmed clean.
- Grade (NL-K, test stills): luma 115 (90-120 ok), sd 50 (>=48 ok), colourfulness 60 (38-70 ok), p98 201 ok; key light lowered
  further so the lobe no longer reads milky.
- Full preview restarted 22:33 UTC from the exact package (md5 1358bf18...), 540x960 30 fps, 8 spp: measured 21-38 s/frame
  (avg ~28 s) => ETA ~04:00 UTC. I keep watching pages as they render and will stop early for any further fault.

## 23:22 UTC: partial review (requested by the director)
- `review/partial_now.mp4`: every preview frame rendered so far in film order, 540x960 30 fps, captions burned, no audio.
  36 frames = film frames 1-71 (0.00-1.17 s, 1.2 s of 23.55 s). From the package md5 daa9f34d (render restarted 23:08 after
  lighting/glow fixes). NOT a full watch-through and not for delivery; the render keeps running (ETA ~04:30 UTC).

## 23:33 UTC: director note on partial_now (blown-out skin) applied
- Director: skin blown out / milky / plastic. Applied: exposure -0.35 -> -1.2 EV; key light 2 cm -> 14 cm (soft) with warmer colour;
  specular 0.62 -> 0.40, roughness +0.12; highlight curve eased; warmer, pinker albedo toward #CC7F5C; less cool rim/ambient;
  f/32 on the under-lobe whip. Test stills (review/teststills_2330/, f1/f49/f61/f751): luma 109-125, no clipping, pores
  visible in the rear macro, lobe no longer white. Skin samples #B98968 (side) / #B05F39 (rear macro).
- Full preview restarted 23:33 UTC from package md5 4b9676ea..., same 540x960 30 fps 8 spp; ~23-30 s/frame => ETA ~05:00 UTC.

## 00:36 UTC: status 4 (render stopped by client order; VO received)
- Preview render stopped at 104 frames (film 1-207). Watched pages 1-2: clean except the earlobe outline in the rear macro
  (f137-175: shell intersecting the crater + filled wedge at the frame edge). Fixed: the earlobe outline is now a silhouette rim
  glow in the skin shader (no geometry); test stills in review/teststills_lobe_rim/. review/partial_now.mp4 updated (frames 1-207,
  still shows the old faulty outline at 2.25-2.9 s).
- Package pushed for safekeeping: EarringBuried_v001_60fps.blend (md5 36f7aefc..., 24.7 MB) — ON HOLD, not watched in full.
- Next: client VO (24.11 s) arrived -> word timings, retime, skin/exposure confirm, full preview with VO + captions.

## 00:43 UTC: status 5 (retimed to the client VO; full preview running)
- VO: vo/EarringBuried_VO.mp3 (24.11 s, from claude/beautiful-ptolemy-c5vrcq a9fd430a). Word timings: faster-whisper small.en
  -> vo/EarringBuried_VO.words.json (transcript matches the script word for word). vo/anchors.json maps each caption-chunk start
  to its spoken word; retime_to_vo.py warped all 545 keys; frame range now 1-1448; captions.json rebuilt on the VO timings.
- Checks on the retimed file: camera_check PASS (longest near-static 0.05 s, no 2 s window without a framing change);
  clearance_check 0 frames under 1.1 cm; test stills (review/teststills_vo/) show each outline on its word; grade luma 107-120,
  colourfulness 56-70 (ok), saturation 0.57-0.65 (above 0.48 target, noted).
- Skin/exposure fix from the director is in this build (exposure -1.2, soft 14 cm key, specular 0.40, skin toward #CC7F5C).
- Package EarringBuried_v001_60fps.blend (md5 a7cb8d6c..., VO packed) — ON HOLD until watched in full.
- Full preview 540x960 30 fps (724 frames) started 00:40 UTC from that exact package; measured ~25-35 s/frame => ETA ~06:40 UTC.
  Then: watch every page, NEG/style_check/clip_scan, review/full_v1.mp4 (VO + captions) and the 2K upscale.

## 01:57 UTC: status 6
- 00:50 container restart stopped the render at 30 frames; resumed from the same package (no frames lost beyond the last one).
- Watched preview frames 1-233 (pages A/B): sink + iris seal + earlobe rim glow clean; whips under the lobe clean.
  Fault found at 3.60-3.73 s (f217-225): the section's epidermis rim tube and the cap edge showed as a thin line on the uncut skin
  before/ahead of the peel. Fixed: the rim tube now uses the skin's wipe mask (peel keyed on Section too), the dermis cap sits just
  behind the cut plane (top face nudged down), section objects appear a few frames into the wipe. Verified on test stills.
- Render switched to the fixed package (md5 40f19870...) at 01:55 UTC; frames 1-203 kept (they precede the first section and are
  unaffected), frames from 205 re-rendered. Measured 30-35 s/frame (rear macros up to 38 s); 622 frames left => ETA ~07:45 UTC.

## 02:52 UTC: status 7
- Watched preview frames 201-411 (0-6.85 s now watched): S3 section clean (back outlined on "much wider", hole outlined on
  "than the hole", peel open/close), S4 rear 3/4 back sliding up the post clean.
- Minor notes for the fix pass: a very faint cut line on the skin during the wipe (f221-225) and for ~0.1 s after the peel closes
  (f321-325); the S3 section framing is a slow push for ~2.8 s (camera_check passes, but it is close to the 2 s framing rule).
- Measured 32 s/frame over the last hour; 518 frames left => ETA ~07:25 UTC.

## 03:50 UTC: status 8
- Watched frames 413-623 (up to 10.4 s): S4 press rings + post outline clean. Two faults found, render stopped:
  (1) a hard tone seam across the ear above the lobe in every side shot (the hair mask behind the ear reached into the ear) ->
  hair zone now starts 6 cm behind the lobe and 5 cm away from it; (2) the S5 wide side read as a ~4.8 s near-static hold ->
  re-keyed: pull-back, push-in, swing under the lobe toward the back, push to the stud; S3 section also gets a push/orbit.
- camera_check PASS (longest near-static 0.05 s), clearance_check 0 frames under 1.1 cm (2 721 hair strands hidden near the path).
- Because the hidden-hair set changed, every frame is re-rendered: full preview restarted 03:50 UTC from package md5 77be6361...
  At ~32 s/frame x 724 frames => ETA ~10:40 UTC.

## 04:48 UTC: status 9
- New full preview (package md5 77be6361): 90/724 frames rendered; watched frames 1-179 (0-2.97 s): clean (no ear seam,
  whip under the lobe, sink + earlobe rim glow, iris seal starting).
- Measured 37 s/frame over the last hour (rear macros are the slow shots); 634 frames left => ETA ~11:15 UTC.

## 05:43 UTC: status 10
- 201/724 frames rendered; watched frames 1-379 (0-6.3 s): clean (iris seal to the post tip, reset under the lobe, S3 section
  with the new push/orbit, back + hole outlines, peel close, S4 rear 3/4).
- Measured 30 s/frame over the last hour; 523 frames left => ETA ~10:05 UTC.

## 06:39 UTC: status 11
- 299/724 frames rendered; watched frames 1-597 (0-9.9 s): clean. S4 press rings + post outline, then the re-keyed S5:
  pull-back to a wide side with the aqua backdrop in frame, push-in with the earlobe rim glow, swing toward the back.
- Measured 34 s/frame over the last hour; 425 frames left => ETA ~10:40 UTC.

## 07:34 UTC: status 12
- 409/724 frames rendered; watched frames 1-817 (0-13.6 s): clean. Stud outlined on "and the stud", S7 peel opens, pressure +
  skin-break with the earlobe rim glow on "the skin".
- Note for the fix list: the S7 section framing is a slow push for ~3 s (passes camera_check; reads calmer than the reference).
- Measured 30 s/frame; 315 frames left => ETA ~10:10 UTC.

## 08:30 UTC: status 13
- 496/724 frames rendered; watched frames 1-991 (0-16.5 s): clean. S8: back outlined on "letting the back" and sinking into
  the dermis in the section (fat lobules give way), peel closes, whip under the lobe into the S9 rear macro.
- Measured 38 s/frame over the last hour (rear macro section is the slow part); 228 frames left => ETA ~10:55 UTC.

## 09:26 UTC: status 14
- 566/724 frames rendered; watched frames 1-1131 (0-18.8 s): clean. S9 rear macro: the lobe swells and reddens, earlobe rim glow
  on "earlobe swells", loops outlined on "gold loops" while the skin starts closing over them.
- Measured 47 s/frame over the last hour (S9 swollen rear macro is the heaviest shot); 158 frames left => ETA ~11:25 UTC.

## 10:21 UTC: status 15
- 667/724 frames rendered; watched frames 1-1333 (0-22.2 s): clean. Loops covered one after the other, swollen pinhole with the
  post tip, whip under the lobe, final peel: stud outlined and pulled out while the back stays, whole back outlined in its pocket.
- Measured ~36 s/frame; 57 frames left => ETA ~11:00 UTC. Then: last page, NEG/style/clip checks, full_v1.mp4 + 2K + package.

## 11:20 UTC: status 16 (full preview done and watched)
- All 724 frames rendered (avg ~35 s/frame) and watched start to finish; no open picture faults.
- Pushed: review/full_v1.mp4 (VO + captions), the 2K upscale (59 MB), the package (md5 77be6361), NEG_TEST.md, README.md.
- Gates: style_check FAIL 3/5 (contrast 0.155, teal frames 4 %); NL-K luma 129, sd 39, S 0.52 out of target. clip_scan n/a (0 bodies).
  Package stays ON HOLD. Next: test a stronger-contrast, darker grade on stills; if it passes, full re-render (~7 h) as full_v2.

## 12:45 UTC: FINAL v1 (client order: v2 cancelled)
- Version 1 is final. v2 grade/back/skin tests were stopped; no v2 changes were kept (scripts reverted to the v1 source) and
  nothing was re-rendered.
- Final deliverables on this branch: EarringBuried_v001_60fps.blend (md5 77be6361..., 1080x1920 60 fps, frames 1-1448,
  VO + texture packed), review/full_v1.mp4 (540x960 30 fps, VO + captions, watched start to finish),
  review/EarringBuried_v001_2K_upscale_1440x2560_30fps.mp4 (59 MB), SETTINGS/CREDITS/README/TIMING/NEG_TEST.
- Open notes carried with the final: style_check 3/5 (contrast, teal presence), NL-K luma/sd/saturation out of target, no logo.
