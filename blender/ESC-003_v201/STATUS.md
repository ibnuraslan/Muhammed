# ESC-003 v201 "Pour One Year of Human Urine Over Manhattan": build status log

## 21:25 UTC, Dec 23 2026
- Read CLAUDE.md, LESSONS_LEARNED, PRODUCTION_RULES, STYLE_ANIMATED, FINAL_PACKAGES, the sheet_dec23 BRIEF + SCRIPTS, batch3_nl CAST_AND_BRIEF.
- Director plan written and audited (pass 2 = PASS): `blender/director/plans/ESC003_PLAN.md` (f1-5916, 98.6 s, MAIN ~58% screen).
- No VO yet: timed from the script at 2.7 words/s + 0.4 s per sentence break (TIMING.md). Retime with retime_to_vo.py when
  `blender/director/vo/ESC-003_VO.mp3` lands.
- MAIN rig extracted from the C27 package (claude/c27-fortyfruit-v201), C32 hair/skin fix applied at append (scripts/hairfix.py).
- Assets: 13 free Sketchfab CC-BY models (ESB, NYC buildings, taxi, bus, traffic lights, hydrant, manhole, RIB boat) + Poly Haven CC0
  textures/HDRI (CREDITS.md). Procedural: the island city (30k buildings, window-grid shader), the 500 m wall, the yellow sea, panels.
- Taste: nobody is ever shown urinating; the liquid is a clean stylised amber "yellow sea"; MAIN never enters it (the dive is a panel diagram).
- Build: `scripts/set.py` (sets, 10 s) -> `scripts/film.py` (+ film_devices.py, film_camera.py; 25 s). One float level(f) drives the sea,
  the boat, the counter pill and the gauge rings.
- 8 test-sheet rounds fixed: boat lost its import scale (MAIN floated on the sea), MAIN seated on the outboard motors, dark/milky grade,
  the roof deck seen from below as a floating plate, empty-sky transfer at S14 (now a horizon whip), MAIN out of frame in S2/S9/S12,
  the S4 wall-vs-ESB comparison (now from above the ESB with the wall rising behind it), static 7 s pool hold (now moving), deck halo.
- **Preview render started 21:24** (540x960, every 2nd frame = 30 fps, 4 spp + OIDN, motion blur, 2 workers x 2 threads).
  Measured ~7-9 s/frame per worker at this size on test frames -> ~2958 frames -> ETA ~03:30-04:30 UTC.

## 23:20 UTC: VO arrived, retimed, new rules applied, preview restarted
- VO `blender/director/vo/ESC-003_VO.mp3` (79.57 s, commit 93d117d9) transcribed (faster-whisper): **matches SCRIPTS.md word for word**
  ("one and a half" is spoken as "1.5"). Could not send this confirmation to the director session (cross-session messaging is
  blocked from this session), so it is recorded here.
- Retimed with `scripts/make_anchors.py` -> `scripts/anchors.json` (34 anchors: sentence starts + key words, smoothed so every segment
  plays at 0.63-1.26x) and `pipeline/retime_to_vo.py`. VO strip starts at f19 (0.30 s pre-roll keeps the frame-1 hook). Range **1-4843**.
  SFX cues and captions use the same warp / the VO word times.
- SEATING RULE: the boat seat failed (feet 13-16 cm through the hull floor, a hand pose pushing into the tube). Fixed: seated legs re-posed
  (thighs on the tube top 0.57 m, feet on the 0.28 m floor), tube-rest hand pose removed (hands on thighs). Checked in front, side, 3/4 and
  top stills at 540x960.
- NATURAL POSTURE RULE: the S3 kneel at the drain is gone; he now stands and stamps the seal mat flat with his right foot, hands on hips
  (front/side/3/4 stills checked).
- First preview pass (old timing) found and fixed: camera skimming the ESB facade in the rewind, camera dropping through the taxis on landing,
  oversized cyan dash slabs and an invisible trickle in S2. The limb check (793 frames) had 1 hit (f1711, parapet), which looked clean in a
  side still (open-mesh false positive).
- **Preview render restarted 23:13 UTC on the retimed file**: 540x960, 30 fps (2422 frames), 2 spp + OIDN (side-by-side against 4 spp + motion
  blur: no visible difference), no motion blur in the preview (the package keeps it), 2 workers x 2 threads. ~3.8 s/frame overall
  -> **ETA ~02:05 UTC**, then watch every page, fix, captions + SFX, package + 2K, push (deadline ~03:05).

helper R4 done (frames 3637-4843 -> segments/seg_3637_4843.mkv, 604 frames, 540x960, 30 fps, ffv1, ~2.2 s/frame, exit 0). 3 random frames (f3841, f3909, f4603) checked by eye: no black, pink/missing-texture or firefly frames. NOTE: the segment is 240 MB, over GitHub's 100 MB limit (plain push was refused), so it is pushed via Git LFS: .gitattributes now tracks blender/ESC-003_v201/segments/seg_*.mkv. Run `git lfs pull` after fetching.
- helper R2 done (seg_1213_2423.mkv, 606 frames, LFS; spot-checked f1417/f1891/f2311 clean; rendered from the .blend before the 658d48a repack, which says R2 is unaffected)
- helper R3 done (seg_2425_3635.mkv, 606 frames, 540x960, 30 fps, ffv1, ~4.5 s/frame at default threads, exit 0, LFS 276 MB). 3 random frames (f2629, f2875, f3391) checked by eye: no black, pink/missing-texture or firefly frames. Rendered from the .blend before the 658d48a repack (its changes are at f150/220 and the manhole at f905; R3 unaffected). NOTE for the watch pass: at f3391 the "75 m DOWN" depth inset is cut off at the right frame edge (scale labels truncated), possibly mid slide-in; check it moving.

## 00:45 UTC Dec 24: split render done, watching + range fixes
- Split render (director protocol): R1 rendered here; helpers pushed R2 (1213-2423), R3 (2425-3635), R4 (3637-4843) as ffv1 segments (LFS).
  All 2422 preview frames present (606/606/606/604).
- Watched every contact page (R1 first-pass, R2-R4 from the segments). Fixed and re-rendered here from the repacked file:
  - f101-299 rewind: ~1.5 s of near-empty yellow sea -> the camera now frames the ESB facade on the way down.
  - f501-639 "sewers": the manhole cover sat 3 cm under the asphalt (invisible) -> on top, rim reads.
  - f1101-1611 S4/S5: a near-static 3 s aerial -> moving push/orbit; MAIN half out of frame at the START button -> full figure + button.
  - f3771-4215 S12 pools: tiny MAIN, pale pools, invisible litre counter -> higher moving camera over the 2x4 pool grid, dark-ink counter.
  Splice points checked for continuity (frame-to-frame RMSE has no spikes).
- Not changed (judged acceptable): brief whip frames (horizon at the roof transfer ~0.4 s, wall face ~0.25 s), the long rise holds
  (the facades scroll, so the frame is never static).

## 01:55 UTC: final fixes in progress (DO NOT USE the preview/2K pushed in commit 769ebbe; they are interim)
- Assembled preview watched end to end (every 6th frame from the MP4 + all frames earlier as contact pages): captions in sync,
  CC-BY credit line only 70.7-75.7 s. style_check PASS (4/5; contrast 0.161 low).
- Fixed after watching: the counter pill read "YEAR 0" for days 365-729 -> whole years from day 365 ("YEAR 1"); the pill layer was
  re-rendered alone (camera-locked, emission) and composited on every frame so it is identical everywhere.
- The full-res render check (f2422) caught a MIRRORED boat-logo decal (back face seen across the boat) -> one-sided decal; the 487
  affected preview frames (S8, S12-S13, ending) are being re-rendered now (ETA ~02:35), then the final preview + 2K (<95 MB) are pushed.
