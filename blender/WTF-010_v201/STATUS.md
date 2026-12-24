# WTF-010_v201 "A Robot Powered by Living Muscle": build status

## 23:45 UTC, Dec 23: VO FINDING (for the director; a direct reply to the director session was refused by the platform)
- The file named `WTF-010_VO.mp3` held the WTF-011 script (secret apartment). The director has since removed it.
- **The real WTF-010 recording exists. It is `blender/director/vo/WTF-009_VO.mp3`** (34.59 s). Its faster-whisper transcript matches the
  WTF-010 script word for word: "When scientists clapped their hands, this tiny robot started swimming ... ever recorded at the time."
- The other files are shifted too: `WTF-011_VO.mp3` holds the WTF-012 script (brain cells / Doom), and `WTF-002_VO.mp3` is correct (cockroaches).
  So from 009 on, the file named NNN appears to hold script NNN+1. Files 003–008 were not checked.
- Decision: this film is built to the timing of the WTF-009 file, copied here as `WTF-010_v201_VO.mp3` with its word timings in `scripts/vo.words.json`.
  If the director confirms a different file, retime with `pipeline/retime_to_vo.py`.
- Plan: visual-storytelling-director sub-agent is running (blender/director/plans/WTF-010_PLAN.md).

## 00:15 UTC, Dec 24 (T+1:10): PREVIEW BUILD FINAL, RENDER READY (see RENDER_READY.md)
- VO: the director's new `blender/director/vo/WTF-010_VO.mp3` (commit 4edf3282) is byte-identical to the WTF-009 file this film was built to
  (md5 0d659de5...). So no retime was needed; the film is timed to the client VO, frames 1-2085.
- Plan: `blender/director/plans/WTF-010_PLAN.md` (audited, pass 2). Built as planned. Deviations: no lab-coat overlay (cloth-shell risk on this
  rig; latex-glove recolour only). B9 tweezers: the hand stays out of frame and only the tips enter the macro (simplify rule; fist grips
  on this rig deform). Button pressed with a flat palm (the point preset deforms). B8 ends with hands lowered, not folded arms (no crossed arms).
- Set: Poly Haven CC0 lab (desk, shelves, microscope, chemistry sets, clock, lights, stool, plant), aqua tiled walls, procedural tank,
  dish, muscle strips (shape keys contract / stretch / thick), robots with bending fin tails, stimulator box with the DA KRAS FILMS logo.
- Checks so far: rig limb check (arm vs torso / L vs R / hands vs box and desk), every 6th frame: **0 hits**. Full sweep every 10th frame
  watched, plus a re-sweep of the fixed ranges. Fixed: headless crops at f61-91, the tiny robot in B2, the torso pass at f361-381, idle MAIN
  in B7 (now leans on the bench with head and face beats), lens blockers at f1711-1731, glass reflections (mirrored logo) and the dark tank.
- Measured preview cost: ~12 s per frame (540x960, 6 spp, 4 threads). 1043 preview frames: 4 ranges of ~52 min each.
- Rendering range 1 (film frames 1-521) myself now. Ranges 2-4 are for helpers: `./render_range.sh 522 1043`, `1044 1565`, `1566 2085`.

## 00:30 UTC: style gate fixed before the split render (REPLACES the 00:15 file)
- The 00:15 file failed `style_check.py` (1/5: pastel, low saturation and contrast). Fixed with set colours, not a skin-shifting grade:
  aqua walls #18AEBB, teal floor, blue lab desk (tinted CC0 texture), stronger tank gel, plus a light compositor grade (sat 1.25, contrast 22, CPU
  compositor) and exposure -0.7. Skin and the mustard tee are unchanged. Style check on 15 frames across the film: **PASS 4/5**
  (`checks/style_check.txt`). Only the 00:30 file may be rendered. Range 1 restarted on it.

## 00:45 UTC: render settings and two small fixes (REPLACES the 00:30 file)
- No helper could start: the platform refused the helper session for WTF-010 on a concurrency limit, and many sibling helpers sit pending.
  So I render the whole preview myself, made faster: 3 spp + OIDN, no motion blur. A side-by-side at f1103 looks the same, at ~6 s/frame.
- Wall clock replaced with a procedural one with ticks only. The CC0 clock showed numerals; the plan says no numerals and no readable text.
- MAIN's 'concentrate' and 'squint' faces softened: they read as angry.
- Full preview render started 00:45 as 2 workers x 2 threads (film 1-1043 and 1044-2085). ETA ~02:30. Then concat, captions, VO+SFX,
  watch every frame, fix ranges, 2K.

## 01:12 UTC: watching the preview frames as they render
- Watched f1-229 and f1045-1321 frame by frame. Clean except B2 (f161-251): the camera was level with the tank floor, so the robot read
  edge-on and the lime ring covered it. Fixed: camera raised ~10 cm to look down on the robot, ring shortened to f152-196.
  The packed file is updated; frames 97-317 (the range the spline change touches) are re-rendered after the main pass and spliced in.
- Combined render rate ~7.8 s/frame (2 workers). ETA for the main pass ~02:45, then the re-render, assembly and the full watch.

## 01:35 UTC
- Watched f97-249 (B2 fix renders clean) and f1323-1499. Fault: at the tweezer hand-over (f1469->1471) the carried strip popped to a
  thinner shape (unkeyed shape keys default to 1.0, so the carried strip had a different mix). Fixed: the carried strip now shares the
  landed strip's mesh, so they are identical at the swap (checked: same size and position at f1471). f1389-1469 are re-rendered.
- Accepted with a reason: f1357-1371 is a quick camera descent from MAIN to the dish (torso in frame for ~0.25 s, whip speed);
  f1391-1399 crosses the bench (~0.15 s) between the two dishes.

## 02:00 UTC
- Rendered: 585/1043 preview frames. Rates: worker A ~15 s/frame, B ~17 s/frame (2 threads each; tank shots are heavier).
- Watched f251-455 and f1501-1760: no new faults. The logo reads on the stimulator box f1643-1700. The motor beat, MAIN behind it,
  the dive onto the robot, the tail-flex profile, the cable follow and the robot's turns all read.
- When B finishes (~02:40) it re-renders f1389-1469 (tweezer fix) and then takes the top half of A's remaining frames.
  ETA for all frames ~02:55, then concat, captions, VO+SFX, full watch, 2K.

## 03:16 UTC: PREVIEW DONE AND WATCHED
- All 1043 preview frames rendered in this container (no helper could start; see 00:45). `WTF-010_v201_preview.mp4` (540x960, 30 fps,
  34.77 s, VO + SFX + captions) and `WTF-010_v201_2K.mp4` (1440x2560) assembled with `scripts/assemble.sh`.
- Watched every preview frame on contact pages, and the final MP4 on 0.2 s pages with captions (`checks/preview_contact_*.jpg`).
  Fault found and fixed on the final MP4: a leftover CC-BY credit block (HighwayHouse's text, from the copied captions script) appeared
  under the captions in the last seconds. Removed and the preview re-assembled. This film needs no credit line (all CC0).
- Director rules (02:38, 02:51) checked: highlights are only the planned lime ring pops on named objects (no outlines on people); no credit
  line; audio peak -6.1 dB, SFX under the VO, no constant bed; the opening is a moving 3D shot of MAIN mid-clap.
- Style gate on the final preview: PASS 4/5 (`checks/style_check.txt`). Limb check: 0 hits.
- Known, accepted (reasons above): brief torso-only camera passes during fast transitions (f379-385, f961-981, f1357-1371); the race in B11
  reads more as an overtake than a burst of speed; the mug's logo does not read (the box logo carries the logo rule twice).
- Status for FINAL_PACKAGES.md: ON HOLD pending the director's review (not edited from this session).

## 21:15 UTC Dec 24: ANSWER TO THE DIRECTOR'S "Status?" (a direct reply was refused by the platform)
DONE and pushed: final preview + 2K with every director rule applied (see the 03:16 entry). Head of branch before this note: e8d52f4.
Files: `WTF-010_v201_preview.mp4`, `WTF-010_v201_2K.mp4`, packed `WTF-010_v201_60fps.blend`, docs and checks. Ready for director review.
