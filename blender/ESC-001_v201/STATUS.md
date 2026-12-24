# ESC-001_v201 "Print Every Email Sent in One Day": build status log

## 21:20 UTC, Dec 23 (T+1:10)
- Read CLAUDE.md, LESSONS_LEARNED, PRODUCTION_RULES, STYLE_ANIMATED, FINAL_PACKAGES, the sheet_dec23 BRIEF + SCRIPTS,
  batch3_nl CAST_AND_BRIEF. Director plan written and audited (pass 2 PASS): `blender/director/plans/ESC-001_PLAN.md`.
- No VO yet: timed from the script (2.7 w/s + 0.4 s per break) → frames 1–3979 (TIMING.md).
- MAIN rig extracted from the C27 package (claude/c27-fortyfruit-v201), C32 hair/skin fix applied (scripts/hairfix.py).
- Assets: Sketchfab CC-BY via Objaverse (printer, semi truck, pallet, desk, chair), Poly Haven CC0 (textures, sky, 11 props),
  Natural Earth (PD) for both maps. Freesound CC0 SFX (34 clips, 95 cues on visible sources).
- Film built by `scripts/film.py` (set → props → perf → devices → camera, ~90 s). Four test-sheet rounds (48, 38, 22, 12 frames)
  fixed: lens blockers (hanging lamps, a steel column over the TALLY board, a flipping calendar page, the over-shoulder head),
  empty frames (crane start, printer macro, top-down convoy, dock pull-back), the hook (laptop red-X screen now shown over
  his shoulder), a hidden counter showing early ("0 YEARS"), miniature trucks hidden under the trail, desk dust reading as granite.
- **Preview render started 21:10 UTC**: 540×960, every 2nd frame (30 fps), 6 spp + OIDN, motion blur, compositor;
  2 workers × 2 threads. Measured ≈ 24 s/frame per worker (≈ 12 s/frame overall) → 1990 frames → **ETA ≈ 04:00 UTC Dec 24**.
- Running alongside: Mixamo-rig limb check (arms/hands vs torso/head/legs, L vs R, hands vs props), every 6th frame.

## 23:45 UTC (T+3:35)
- Director notices: SEATING RULE + NATURAL POSTURE RULE, VO arrived (55.33 s, transcript matches the script word for word;
  "tonnes" is spoken "tons"), SPLIT RENDERING protocol. A reply to the director session could not be sent (this session is not
  allowed to message other sessions), so status goes here.
- SEATING fix: the desk chair was sideways (GLB imports in quaternion mode, so the euler rotation was ignored) and the pelvis sank
  4–5 cm into the seat. Chair turned (backrest behind him), seat lowered to 0.378 m. Measured on every seated set-up
  (f300, f2200, f2660, f3800): 0 clothing vertices under the seat top, feet on the floor (toe z ≈ 0). Front/side/3/4 stills checked.
  POSTURE: no kneeling anywhere (the DC beat is a heels-down squat).
- Rig limb check (every 6th frame, 664 frames): hand paths through the button pedestal / podium (f1183, f1219, f3259, f3301,
  f3337) and the ream approach (f427) fixed (lift-over keys, fist pump closer to the body).
- Retimed to the VO (anchors per beat; segments play 0.8–1.5× of the script timing, B21 face push 1.7×). Captions rebuilt from
  the transcript (56 chunks), SFX cues warped onto the VO timeline (95 cues, mix with the VO).
- Render speed: the 2,000 yard trucks and 2,541 reader units are now ONE geometry-nodes instancer each (sync cost).
- Packed `ESC-001_v201_60fps.blend` (93 MB) + `render_range.sh` + RENDER_READY.md pushed. Range 1 (f1–843) rendering here now;
  ranges 2–4 for the helper sessions. Then: concatenate, VO+SFX+captions, watch every frame, fix, 2K.

## 23:50 UTC
- No helper sessions available (account session limit): this session renders all 4 ranges back to back from the packed file
  (`render_range.sh`, chained). Measured 12.2 s per preview frame overall (2 workers × 2 threads, 6 spp) → 1687 frames ≈ 5.7 h
  → all segments ≈ 05:00 UTC Dec 24, then join + VO/SFX/captions + full watch + 2K (≈ 45 min) → ≈ 06:00 UTC. The 4-hour
  deadline cannot be met on this CPU.
- Watched f1–237 (range 1): hook, red-X laptop over the shoulder, rise over his head, wall map + envelope streams, printer,
  flip clock 23:59 → 1 DAY. No faults found.

## 00:15 UTC Dec 24
- Watched f239–505 (VO timeline). Faults fixed in the camera (the camera passed through MAIN's body on the move to the ream
  shot and through his head on the move to the tower; the printer side filled the lens for ~0.4 s; the crane swing over the
  partition blurred for ~0.6 s): every move now goes round behind him through open air, slower over the partition, the jaw-drop
  face shot later. New pack pushed (same everywhere except range 1's camera); f237–521 will be re-rendered and segment 1
  re-encoded after the chain.

## 00:45 UTC
- Range 1 rendered (422 frames, seg_1_843.mkv); range 2 (845–1687) rendering since 00:39 (≈ 85 min per range).
- Watched f507–843: board count-up to 392,000,000,000, the scale walk-on and "2,000,000 t", the whip to the dock, pallets rolling
  into the trailer. Fault: at the dock MAIN shows only his back for ~1 s → head/chest now turn 60–70° toward the lens (3/4 face)
  while the pallets roll in. Redo list after the chain (one pass, new pack): f237–605, f791–905.

## 01:15 UTC
- Range 2 at ≈ 9.4 s/frame overall. Watched f845–1205: logo door pat (DA KRAS FILMS + MAX 20 t readable ~1.3 s), the 100,000-truck
  grid aerial, the button press, the truck pulling away. Faults: the crane through the gap between the trailer roof and the dock
  lintel filled the lens with the trailer for ~0.6 s, and f1005 rendered black (lens inside geometry on that path) → shot split:
  a whip out of the dock lands on a new shot already above the yard. Verified at low res (f800–1025 clean, 3/4 face at the dock).
  Redo list: f237–605, f791–905, f880–1115.

## 02:15 UTC
- Range 2 done (seg_845_1687, 01:51); range 3 (1689–2531) rendering. Watched f1207–1787: truck pulls away, B09 ground-level
  miniature road, the floor-map reveal (heels-down squat by the DC pin, posture rule OK), the trail, the gap at Miami + "almost"
  pinch, the shrug, the board rack. Faults fixed: the top-down walk showed only the back of his head for ~1.3 s (camera now in
  front of him, face + trail), and his face sat half off the left edge in the board rack (reframed). Both verified at low res.
  Redo list: f237–605, f791–905, f880–1115, f1515–1610, f1715–1800.

## 02:45 UTC
- Range 3 at ~200/422. Watched f1789–2051 (the lone reader: front 3/4 reading, the timer). Fault: the move to the desk timer
  put the lens beside his right arm (forearm swept across the frame, face cropped) and the timer only read from his side →
  timer turned to face north, bigger readout, macro shot from the open side; verified ("0:05 → 0:00" readable).
  Redo list: f237–605, f791–905, f880–1115, f1515–1610, f1715–1800, f1900–2045.

## 02:55 UTC: director rules (outlines, credit card, audio levels, sky)
- New director rules (message 02:38): no glowing outlines; credit line only on a 2 s end card; audio peak ≤ −6 dB with SFX
  ~6 dB under the VO and no constant hiss; aqua cloudless sky. Applied: compositor outline devices OFF; the camera sees an aqua
  gradient sky (the HDRI still lights the scene); the room-tone bed removed, SFX bus levelled to the VO peak −6 dB, final peak
  −6 dBFS; credit line moved to a 2 s end card (last frame held). Verified on test frames (dock, yard, field, mountains).
- New pack (v15) swapped in before range 4. Frames in ranges 1–3 that change (outline visible by frustum test 341, sky visible
  by ray test 241, plus the fixed ranges, plus the desk-timer continuity frames) = 942 preview frames, re-rendered after range 4
  by a second chain, then the four lossless segments are re-encoded. ETA: range 4 ≈ 04:30, redo ≈ 07:10, assemble + full watch
  + 2K ≈ 08:00 UTC.

## 03:00 UTC: client HOOK rule
- Opening rebuilt per the HOOK rule: f1 is a medium shot over the laptop glow (MAIN on screen, logo box in the foreground) that
  pushes in to an ECU on his widening eyes by ~0.9 s, then the over-the-shoulder red-X screen is a ~0.5 s insert. The tail pulls
  back to the exact frame-1 framing (loop). Verified (f1, 21, 41, 61, 81, 3374). Pack v16 swapped in before range 4; f1–121 added
  to the redo list (987 frames).

## 03:25 UTC
- Range 3 done (03:17); range 4 (2533–3374) rendering from pack v16. Watched f2053–2531: side reading + spinning clock,
  year counter to 60,000 YEARS, stand-up from the rolled-back chair, the back wall opening on the field of readers, the low
  dolly down the aisle. Fault: the dust/cobweb planes read as see-through overlays near the lens (f2217–2289, f2353–2361) →
  removed (no see-through layers; the year counter, clock and his exhausted acting carry the beat). Pack v17 for the redo pass
  (992 frames).

## 04:00 UTC
- Range 4 at ~250/421. Watched f2533–2915: aisle dolly, calendar 1→23 DAYS, podium button + fist pump, READ ✓, push on the frozen
  smile. Faults fixed: the aisle dolly read static for ~3 s (now pans across the readers' faces); the whips to the calendar and to
  the podium flew through reader figures (now routed above their heads); the calendar page flaps were still visible (a stale
  visibility key in props.py overrode the hide: removed); the READ ✓ shot was mostly ceiling (now board + MAIN at the podium).
  Pack v18; redo list 1,145 preview frames incl. f2501–2905.

## 04:25 UTC
- Range 4 at 393/421. Watched f2917–3291: frozen smile, dock door rising on the paper mountains, hands on head (temples, clean),
  the avalanche, REPLY untouched, the slump. Faults fixed: the 9,000,000,000,000 TALLY never appeared (it sat above the frame) →
  camera pulled back and tilted so the board counts up over the doorway with the mountains through it; the move from the REPLY
  over-shoulder to his face passed through his head → routed in front over the desk; the slump showed only the top of his head
  → head lifted. Pack v19. Redo list now 1,302 preview frames (the 04:00 note said 1,145; the real count then was 1,179).
  ETA: redo ≈ 08:10, then join + VO/SFX/captions + full watch + 2K ≈ 09:00 UTC.

## 05:15 UTC
- All four ranges rendered (range 4 done 04:25). Redo pass running from pack v19 since 04:25: 234/1,302 at 05:11 (~5 frames/min)
  → ETA ≈ 08:40 UTC, then join + VO/SFX/captions + full watch + 2K ≈ 09:30 UTC.
- Watched the redone frames f1–565: the new push-in hook (MAIN on screen, camera moving from frame 1, red-X insert ~0.5 s), the
  printer from a step back, the move round behind him to the ream, the tower crane, the pallet bay, the jaw drop. No outlines,
  no faults.

## 06:15 UTC
- Redo pass at 559/1,302 (through f1573) — faster than planned as it reaches already-clean stretches; ETA ≈ 08:15.
- Watched redone f567–1687: scale + 2,000,000 t, dock with his 3/4 face, logo door pat, whip out to the yard (aqua sky), the
  100,000-truck grid, button, floor-map reveal, the new front-facing walk, Miami gap, shrug. Fault: the old cloudy sky still showed
  through the dock door at f1121–1265 (the sky ray-test grid missed the narrow door gap) → a pixel scan of every frame for the old
  saturated sky found 36 frames, all in the dock; the whole dock stretch (51 more frames) is queued as a third pass after the redo.

## 07:10 UTC
- Redo pass 874/1,302 (through f2257), ETA ≈ 08:20; then the 51-frame dock-sky pass (≈ 10 min) and segment re-encode, then the
  assembly + full watch + 2K.
- Watched the redone f1579–2259: front-facing walk, shrug with the board, the reading shots, the timer counting 0:05 → 0:00
  (readable), the spinning wall clock, the year counter; no dust/web overlays. No new faults.

## 08:45 UTC: preview + 2K delivered to the branch (NOT sent to the client)
- All redo passes done (1,302 + 51 frames); a pixel scan of every preview frame finds no old sky; segments re-encoded losslessly.
- `ESC-001_v201_preview.mp4` (540×960, 58.2 s incl. the 2 s credit end card) assembled with the VO, 95 SFX cues and captions,
  and WATCHED start to finish (699 contact frames at 12 fps, captions burned in). Soft point left as is: at 16–18 s the
  "100,000" caption sits over the painted "100,000" on the yard (legible, busy).
- `ESC-001_v201_2K.mp4` 1440×2560 (93.9 MB): a lanczos upscale of the 540 render, not a native 2K render.
- style_check PASS 5/5; audio peak −6.0 dBFS. Final rig limb check on the packed file: 3 frames, all intended contacts.
- Full-res render check (1080×1920, final settings, packed file): f2, f1700 and f3300 all OK (488–543 s each). Render check: PASS.
