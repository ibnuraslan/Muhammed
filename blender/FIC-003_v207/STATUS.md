# FIC-003_v201 "The Astronaut Who Found a Suburb Floating in Space": build status log

## 20:30 UTC, Dec 23 (T+0:25)
- Read CLAUDE.md, LESSONS_LEARNED, sheet_dec23/BRIEF + SCRIPTS, batch3_nl/CAST_AND_BRIEF.
- Director plan written and self-audited (pass 2 PASS): `blender/director/plans/AstronautSuburb_PLAN.md`
  (19 shots, 18 beats, MAIN = astronaut lead ~73%, WOMAN = mother ~13%, ~56% close-ups). No VO yet: timed from the script
  (2.7 words/s + 0.4 s per sentence break) → 55.5 s, f1–3331. Retime with retime_to_vo.py when the VO lands.
- Blender 5.2.2 installed. MAIN rig extracted from the packed C27 file; WOMAN rig from claude/cast-nl-rigs (READY).
- Assets: Poly Haven CC0 (interior props, textures, HDRI), Sketchfab CC-BY via the Objaverse mirror (ISS, houses, cars,
  mailboxes, CRT TV), Earth = NASA Blue Marble (public domain).
- Building first: the EVA suit overlay on MAIN (top build risk #1). No render timing measured yet.

## 22:10 UTC (T+2:05)
- EVA suit overlay on MAIN works (`scripts/suit.py`): inflated copies of his tee/trousers/shoes + arm/hand skin bound to his
  armature (follow every pose), white ripstop fabric, metal neck ring + collar, clear bubble helmet (transparent + rim-only
  gloss, no shadows: the face reads), detailed backpack, chest unit, wrist cuffs. Test sheet: `review/suit_sheet.jpg`.
- Sets built (`scripts/set.py`, ~80 s): NASA Blue Marble Earth + clouds + atmosphere rim, stars, sun; CC-BY ISS + hero
  module (MLI, handrails); 9 floating suburban lots + the MINT house (hollowed ground floor = real teal interior: dining
  table with pot/plates/food, sofa, armchair, TV cabinet, sideboard, plants, rug; picture window looks at the station);
  the CHILDHOOD home (house5 recoloured yellow, new teal door, porch light, warm hall, porch key light). Station dissolve and
  home build-up are shader node groups keyed by scene props (no Scene Time). `review/set_sheet.jpg`.
- Photo textures rendered from our cast (YOUNG/OLDER/SECOND headshots → vintage prints; family photo = MAIN + YOUNG in front
  of the yellow home, "JUL 15" stamp), cuff display "JUL 14", 1997 TV news + ticker, MISSING tags. `review/tex.jpg`.
- Next: film.py (MAIN performance, camera, devices), then the preview render.

## 21:35 UTC (T+1:30 since the brief) — clock check: the "20:30" and "22:10" headings above were estimates written
## ahead of real time; they were actually pushed at ~20:20 and ~20:58 UTC.
- film.py (MAIN performance, mother, props, devices) + cam.py (19 shots, one camera baked per frame) build in ~75 s.
- Three test-sheet rounds (review/tf1_a, tf1_b, tf3) fixed: visible helmet LED band across the face (removed; face key
  light kept, invisible to glossy rays); head pitched down so the face read as hair (pitch reduced, face cameras keyed to
  his eye line); cuff ECU camera inside the helmet (move cut: simplify rule); outline hulls filling objects (Solidify
  inner shell -> single displaced shell; planes excluded); TV 5 m in the air (cabinet helper mesh counted -> raycast top);
  car shot missing the car + pickups standing on end (pickups replaced); mint car blocking the window view (removed);
  mullion filling the Sh14 telephoto (window frame hidden f2353-2532); MISSING tags hidden in the sideboard (moved above
  the frames); family photo frame facing the wall; routes through the dining table/chairs (re-routed south of the table,
  chair 1 removed); ceiling lamp through the ceiling; pull-out clipping the house corner.
- Captions (52 chunks, client fixed style) from synthetic script timings (no VO yet); SFX mix (16 CC0 Freesound clips +
  synthetic room tone, visible sources only; exterior vacuum events silent).
- **Preview pass 1 started 21:26 UTC**: 540x960, every 2nd frame, 8 spp + OIDN, motion blur, 2 workers x 2 threads.
  Measured ~23 s/frame per worker (~5.2 frames/min combined) -> 1666 frames -> **ETA ~02:50 UTC**.

## 22:07 UTC
- Package built and size-fixed: **91.6 MB** (EXR data maps -> JPEG, shared-mesh outline hulls, unused grass lib removed, far-lot
  cars dropped, MAIN's hidden under-suit clothes removed, body normal maps 2k, JPEG q82). The preview now renders **from the
  packed file** (restarted 21:40 UTC; ~23-28 s/frame per worker, 2 workers; ETA ~03:15 UTC incl. checks).
- Checks on the package: limb check (MAIN arms vs torso/legs/each other + hands vs the door, every 6th frame) -> 6 hit
  frames: f577-595 (IK targets gliding to the next set-up across a camera-cut teleport), f955 (suit vs the opened door),
  f2005 (arms crossing in the spin). New furniture check (suit layers + mother vs every interior prop/wall, every 8th frame)
  -> visible hits f945-953 (doorway), f1049-1073 (knees at the table edge), f2105-2129 (front wall; to be verified by eye).
  All fixed in the scripts (relaxed-arm keys on both sides of every teleport, extra key mid-spin, door opens to 95°, path
  centred in the doorway, MAIN moved back from the table with less hip flex).
- Watching pass 1: hook f1-95 read as a downward stare at a fist on his chest; re-staged (arm raised to his left, open hand,
  eye-level 24 mm camera, Earth in the lower frame). Test: review/hook_v2.jpg. Changed ranges will be re-rendered from the
  rebuilt package and spliced (frame-diff check that nothing else changed).

## 23:27 UTC — client VO landed (23:13), film rebuilt to it
- VO verified: faster-whisper transcript = the script word for word (122 words, speech 0.00-49.22 s).
- Cut-aware retime (scripts/timemap.py anchors on each beat's first spoken word + lawns/cars/mailboxes; scripts/retime_fic.py):
  camera + MAIN root re-sampled per frame inside their own shot (no in-between frame at a cut), all other keys warped,
  motion blur held off every cut (no ghost frames), the mother's lip sync keyed from the VO word times. Range 1-3144.
  Bug found and fixed on test frames: Blender 5 slotted action shared by camera object + data was re-sampled twice.
- Fixes since the last entry (all in this build): hook re-staged; three-quarter wrist read instead of the confusing POV;
  the house reveal along his eye line (helmet foreground, 50-75 mm, house fills the frame); crane-up over the bright Earth;
  suburb glide split into hard cuts (no blurred lawn sweeps); mint porch camera + MAIN path through the column gap (a column
  was crossing the lens, MAIN's path clipped a column); Sh14 past his helmet with the build-up from its first frame.
- Split rendering (director protocol): FIC-003_v201_60fps.blend (92.4 MB) + render_range.sh + RENDER_READY.md pushed.
  Could not message the director session from here (cross-session messaging refused for this session); RENDER_READY.md is on the
  branch. Rendering range 1 (1-785) here now. Captions (from the VO words) and the VO+SFX mix are ready.

## 00:10 UTC
- Watching range 1 of the first render showed motion-blur smear on the first frame of each shot (the cut hold landed one
  frame early; sparse keys could also cross a cut). Fixed in retime_fic.py (holds on the true cut frame, every warped key
  clamped to its own shot), verified on motion-blur renders of 8 shot starts, repacked and pushed as **build v2**
  (commit a7d28c1; RENDER_READY.md says to use only this blend). Range 1 restarted 23:50 UTC from build v2.
- Measured: ~4 preview frames/min here (2 workers x 2 threads, EVA frames). No helper segments on the branch yet; if none
  arrive, ranges 2-4 are rendered here in sequence after range 1 (ETA then ~05:30 UTC).

## 00:59 UTC
- Build v3/v4 (pushed): the whip now arcs around his head (it had passed 0.28 m from it: helmet in the lens), longer lenses on
  the house reveal and on "Then another". Only film frames 161-517 changed; re-rendered in range 1 and watched (clean).
- No helper segments on the branch; ranges 2-4 are chained to render here after range 1 (chain.sh skips any range a helper
  pushes). Measured ~4-5 preview frames/min. ETA: range 1 ~01:20, all ranges ~05:00 UTC, then concat + VO/SFX/captions +
  watch + 2K.

## 01:25 UTC
- Range 1 (1-785) rendered and watched start to finish. Found: the Oldsmobile model's baked black ground plane rendered as a
  black panel under the car (Sh3, the suburb glide). Build v5 hides it (pushed, commit 305a0f8). Range 1 frames 441-785 are
  re-rendered from v5 at the end of the queue. Everything else in range 1 passed (hook, wrist read, whip, house reveal,
  crane over the bright Earth with MAIN small at bottom-left, lawn / car / mailbox glide).
- Queue (this container, 4 cores, ~4-5 preview frames/min): range 2 restarted from v5 at 01:27 (ETA ~02:50), range 3
  (~04:10), range 4 (~05:30), range-1 re-render (~06:10); then concat + VO/SFX/captions, the full watch and the 2K.
  The 4-hour director deadline (~03:13) cannot be met here without the helper sessions (none have pushed a segment).

## 02:17 UTC
- Range 2: 223/393 frames (v5). Watched 787-977: car shot clean (no black panel), mailbox, MAIN floating in between the
  porch columns to the door. Interior pages next. Rate ~4-5 frames/min; range 2 ETA ~02:55, then ranges 3, 4, range-1 redo.

## 02:31 UTC
- Watched range 2 frames 979-1287 (v5): the push through the doorway put his backpack + the door edge in the lens (f1059-1083),
  the TV shot opened on his backpack and then he drifted past the lens (f1165-1200), the steam was barely visible. Fixed in
  build v6 (pushed), verified on test frames; range 2 frames 1041-1301 re-rendering now. Queue continues after range 2.

## 03:01 UTC
- Range 2: 251/393 (v6 redo of 1041-1301 in progress). Interior frames ~3 frames/min. Revised ETA: range 2 ~03:50,
  range 3 ~05:40, range 4 ~07:30, range-1 redo ~08:20, then assembly + full watch + 2K. The 4-hour deadline (~03:13) is
  missed: no helper segments arrived and I cannot message the director session from here.

## 03:38 UTC
- Build v7 (pushed): the pan from his face to the TV was a 0.4 s blur -> hard cut. Range 2 re-rendering the whole TV shot
  (1163-1375); 290/393 done. Stale-frame audit after each build change (a camera key re-shapes its whole shot): queued
  fix-ups = range 2 frames 1023-1039, range 1 frames 333-785 (post.sh, after ranges 3-4).
- Final assembly script tested on segment 1 (captions synced to the VO words, credit line, logo, VO+SFX; 2K encode).

## 04:17 UTC
- Range 2 rendered and watched (porch, door, dinner + steam, TV hard cut to the 1997 broadcast, MISSING tags pop on the
  three photos). Found in the face ECU (f1521+): the open mouth showed a grey lump (lit mouth bag). Build v8 (pushed): dark
  mouth interior, softer jaw on fear/disbelief. Queue restarted 04:18: range 2 fills its re-render gaps (1023-1039,
  1137-1163, 1521-1571), then range 3, range 4, range 1 redo (333-785). ETA all ~09:30 UTC at ~3-4 frames/min.

## 04:46 UTC
- Range 2 segment re-encoded with all v6-v8 fixes (seg_787_1571.mkv), watched. A 26-frame survey of ranges 3-4 (v8) found
  the rush opening on a blurred chair in the lens and the window profile cut at the frame edge; fixed in build v9 (pushed)
  before range 3 started. Range 3 rendering from v9 (face ECUs ~60 s/frame/worker). ETA range 3 ~07:00, range 4 ~08:30,
  range-1 redo ~09:40.

## 05:45 UTC
- Range 3 watch (1573-1859, v9): the helmet orbit swept a backpack corner into the lens (f1681-1693) and the photo push held
  ~2.7 s. Build v10: orbit ends at his side + earlier cut to a stronger push; 1582-1856 re-rendering.
- Dense pre-render survey of 1857-3143 (40 frames): a window mullion split the over-shoulder at the window (pillar blocker)
  and the childhood-home door showed a hinge gap. Build v11 (pushed 05:45): window frame bars hidden while we look out
  (glass kept), wider door. Both in not-yet-rendered frames, so no extra re-render.
- ETA: range 3 ~07:25, range 4 ~09:15, range-1 redo ~10:15, then assembly + full watch + 2K (~10:45 UTC).

## 06:25 UTC
- Range 3 re-render of 1582-1856 (v10) watched: clean (orbit ends at his side, hard cut to the wall, the photo push grows).
  Range 3 at ~190/393; ranges 4 + range-1 redo queued.

## 07:28 UTC
- Range 3 watch (1913-2199, v11): JUL 15 macro OK; the rush reads; the window shot (the "station disappears" beat) was weak
  (static, him as a blurred arm sliver, small station) and white bars crossed the view. Raycast: glossy reflections of
  the room's lights in the window glass. Build v12 (pushed 07:28): over-the-shoulder on the station (fills the frame while
  it dissolves, cyan edge), hard cut to his profile reaction; glass reflections keyed off while we look out; lights
  outside the room invisible to the camera. Range 3 frames 2097-2357 re-rendering.
- ETA: range 3 ~08:10, range 4 ~10:10, range-1 redo ~11:10, then concat + VO/SFX/captions + full watch + 2K.

## 07:55 UTC
- Range 3 complete (seg_1573_2357.mkv) and watched: station large in the window, bottom-up cyan dissolve, profile reaction,
  the gold build-up begins. Range 4 rendering from v12 (ETA ~10:10), then the range-1 redo (~11:10) and assembly.

## 07:59 UTC: director rules applied (build v13)
- Old director messages (outline / credit / audio / hook rules) reached this session only now and are applied:
  outline hulls removed (HouseA/B, Pot, TV were the only ones built; the mother's ghost rim never existed in the package);
  credit line only on the 2 s end card with the logo; mix true peak -7.0 dBFS, SFX ~6 dB under the VO, room tone is low
  brown noise at -42 dB on interiors only (no hiss); hook checked: frame 1 is MAIN mid-action with a push-in (passes).
  Aqua sky rule: not applicable (the film is in orbit, with no sky).
- Re-render: range 1 redo from 333 (queued, from v13) covers 357-520; range 2 frames 1079-1247 queued for a patch from v13.

## 08:41 UTC: range 4 first half watched, mother fault found
- Watched 2359-2737 (v12): the home build-up and the porch/door push read well, but at 2607-2613 the opening door leaf
  sweeps THROUGH the mother (she stood 0.83 m from the hinge of a 1.16 m leaf), and she glides onto the porch with no leg
  motion, during "and his mother" rather than on "steps outside".
- Fix (build v14, scripts/patch_mother_walk.py on the retimed package): she waits 1.53 m from the hinge (clear of the
  arc), then walks three real steps from 2690, crossing the threshold on "steps outside" (2783-2823) and stopping on her
  old porch mark at 2800 (later framing unchanged). Test frames rendering now; range 4 frames from 2541 to ~2830 will be
  re-rendered from v14.

## 08:56 UTC: build v14 tested, queue restarted
- Test frames (motion blur) checked: the mother is clear of the door, visible deep in the hall, walks with real strides
  (2700-2720 stride frames checked close), reaches the porch on "steps outside"; the hall-glow card is behind her; the
  grief insert is tighter (face fills the frame, no collar hole).
- Queue (v14): range 4 from 2583 (281 frames, ~1.7 h at the measured ~2.8 frames/min), then range 1 redo 333-785
  (outlines gone), then the range 2 patch 1079-1247. Rough ETA for all segments: ~13:00 UTC; then assembly and the full watch.

## 2026-12-24 10:45 UTC — range 4 (v14) rendered and watched
- seg_2359_3143 rebuilt (393 frames). Watched every page 2359–3143: door opens clear of the mother (2605–2690),
  she waits deep in the hall, then a real three-step walk 2690–2725 (legs, bob), 42 mm grief insert 2727–2769
  (face fills frame), cut back to her at the threshold, lip sync opens on "You took longer than the others"
  (2853–2950), then the pull-out to the floating suburb over Earth to 3143. No outlines, no clipping.
- Queue continues: range 1 redo 333–785, then range 2 patch 1079–1247. Then assembly + full watch.

## 2026-12-24 11:05 UTC — checks on the v14 package
- Furniture/prop-cross check (suit layers + mother vs interior props, walls, MintDoor **and HomeDoor**; every 4th frame,
  1–3144): no hit in 2541–3143 (mother vs the home door: clean). Visible-flag frames 1053–1081 (suit beside the doorway
  frame, hidden by the frame), 1153–1161 (1–4 vertices at the table edge), 2077–2093 (legs at the window wall, hidden by
  his own back). All verified by eye on the rendered frames: nothing reads as a clip.
- Limb check (MAIN arms vs torso/legs/each other + hands vs both doors, every 6th frame): 1207–1237 and 2017 = his
  deliberately crossed arms (R forearm over L). Verified by eye: reads correctly.
- Repo is close to GitHub's size quota (5.7 GB packed): new render segments are no longer committed; only the final
  deliverables and scripts will be.

## 2026-12-24 11:55 UTC — build v14 assembled and watched start to finish
- Range 1 redo (333–785) and range 2 patch (1079–1247) rendered and watched on every-frame pages: no outlines left on the
  floating houses or on the pot/TV; nothing else changed.
- Assembled preview (540x960 30 fps, 52.40 s) + 2K (1440x2560, 73.2 MB). Watched the full preview end to end: cut
  order, captions in sync with the VO, mother's walk on "steps outside", lip sync on "You took longer than the others",
  end card 50.4–52.4 s with logo (top) + credit (bottom) only there. Audio true peak −7.0 dBFS after AAC.
- style_check PASS 5/5; grade_metrics in band except colourfulness 37.2 (band 38–70). Package opens with factory startup.
- Deliverables in the folder: FIC-003_v201_60fps.blend, _preview.mp4, _2K.mp4, _VO.mp3. **NOT client-approved; nothing
  sent to the client.** Ready for director review.

## v202 — 2026-12-24 12:50 UTC — director review fix (close-ups)
- Director review: everything passes except MAIN's close-ups through the helmet (0:25.25–0:26.0 and 0:45.5–0:46.0),
  which squash his face (big brows, wide face). The visor has no refraction (Transparent + Glossy shader, no IOR), so
  IOR 1.0 would not change it: the cause is camera distance (0.47–0.69 m) on a 32–42 mm lens.
- Fix (`scripts/patch_cu_lens.py`, from v201 build v14): camera pulled back x2.6 / x2.2 / x2.6 along its line to the head,
  lens x the same (shot 1521–1581: 83–88 mm at 1.2–1.5 m; shot 1582–1665: 70 mm at 1.45 m, the same problem one cut
  later, fixed too so the face doesn't change between the two adjacent shots; insert 2726–2770: 109 mm at 1.22 m). Same
  head size and position in frame. Focus kept on the face; motion-blur cut holds moved with the shots; Tag1979 and a
  clear panel hidden only where the new camera would look through them.
- Test frames (360 px, motion blur) checked at every shot start/end and mid-shot: natural proportions, sharp face,
  no smear at the cuts, nothing in front of the lens.
- Re-render of the 95 changed preview frames started 12:46 UTC (v201 frames hard-linked, v201 untouched).

## v202 — 2026-12-24 13:45 UTC — re-rendered, assembled, watched
- 95 changed preview frames re-rendered (12:46–13:35 UTC) and watched on every-frame pages (1515–1671, 2719–2777):
  natural face proportions in all three shots, sharp focus, clean cuts, nothing in front of the lens.
- Assembled preview + 2K. Frame diff vs v201: real changes only at 25.3–27.7 s and 45.4–46.1 s (PSNR ~12 dB); the
  rest is identical source frames (only x264 re-encode noise, PSNR ≥ 44 dB). Full preview watched start to finish.
- style_check PASS 5/5; audio unchanged (true peak −7.0 dBFS); package opens with factory startup (92.8 MB).
- **NOT client-approved; nothing sent to the client.** Ready for director re-review.

## v203 — 2026-12-24 21:20 UTC — director review of v202: insert still cartoonish
- Director: 0:25.25 fixed; 0:45.5–46.0 insert still distorted (huge brows, squashed nose/mouth). Already 109 mm at
  1.22 m in v202, so distance was no longer the cause: the dead-frontal eye-level angle and the heavy expression
  (brows_sad 0.7, pressed lips vis_M 0.6) were. Visor has no refraction (IOR not used).
- Fix (`scripts/patch_insert_v203.py` on v202): rigid orbit of the camera around the head, +25° yaw and to 9° above
  eye level (3/4 view, like the 0:25 close-up that passed), 85 mm at 0.94 m, focus on the face, cut hold kept;
  brows_sad x0.55, vis_M x0.25, sad x0.75 in that shot only. The −25° side was rejected (camera inside a wall).
- Test frames 2727/2748/2769: natural nose, mouth and brows. Re-render of the 22 changed preview frames started 21:19.

## v203 — 2026-12-24 21:50 UTC — re-rendered, assembled, watched
- 22 insert frames re-rendered and watched on every-frame pages (2715–2781): 3/4 portrait from slightly above, natural
  nose/mouth/brows, sharp, clean cuts on both sides.
- Assembled preview + 2K. Frame diff vs v202: changes only at 45.4–46.1 s. Full preview watched start to finish.
- style_check PASS 5/5; audio unchanged (true peak −7.0 dBFS); package opens with factory startup (92.8 MB).
- **NOT client-approved; nothing sent to the client.** Ready for director re-review.

## v204 — 2026-12-28 18:30 UTC — client rule: no logo / end card
- Director relayed the client rule (Dec 28) + updated MASTER_CHECKLIST (branch claude/beautiful-ptolemy-c5vrcq).
  The DA KRAS FILMS logo overlay (50.4–52.4 s) is removed; the film ends on the moving pull-out from the mother on the
  porch to the floating house over Earth. Credit = one line, 0.0072 x H (0.008 x H would need 98% of the width; the full
  creator list kept, "Sketchfab" dropped from the line, it stays in CREDITS.md), white 55%, soft shadow, ~60 px above the
  bottom, over the last 2 s of that final shot only.
- Re-composite only (no re-render): frame diff vs v203 changes only at 50.4–52.4 s. Ending watched; full film otherwise
  identical to the v203 preview watched start to finish. style_check PASS 5/5; audio −7.0 dBFS peak.
- Checklist notes: ending is a moving camera with the mother in frame until ~51.5 s (then too small to read as the house
  pulls away); physical logic: the floating suburb is the story premise; no water, cars driving or half-sunk objects.
- **NOT client-approved; nothing sent to the client.**

## v205 — 2026-12-28 18:40 UTC — client rules: story order + highlight style
- Highlight rule: no rings/circles/outline highlights exist in FIC-003 (outlines removed in v13; the MISSING tags are
  labels, not rings). Nothing to replace.
- Story-order audit, every shot vs the VO word times (checks/FIC-003_VO.words.json):
  - FAULT: the mother was revealed by the opening door at 43.6 s, before 'his mother' (44.42 s). Fixed: door re-timed,
    a sleeve edge shows from 44.33 s (during 'and', 44.26 s), she is fully in view at 44.53 s.
  - FAULT: 'MISSING 1979' popped at 23.5 s and '1986' at 24.3 s, before 'reported missing' (24.22 s). Fixed: both at 24.22 s.
  - Within tolerance (<= 0.25 s before the word, or the VO already refers to it): first house on 'something impossible
    drifting' (3.8 s; 'suburban house' 5.9 s), second house on the cut at 7.33 s ('Then another' 7.56 s; 0.23 s early), table 18.0 s
    ('Dinner' 18.22 s), photos 23.0 s ('Family photos' 23.12 s), wall photo on 'something worse' (27.5 s), 'JUL 15'
    31.83 s ('taken tomorrow' 31.98 s), childhood home on 'materializes' (40.3 s).
- Re-render of the 93 changed preview frames started 18:38 UTC.

## v206 — 2026-12-28 19:20 UTC — director full audit (11 points), from v205
Director's times were read off the v203 preview (they run 1–3 s early); mapped to film frames by shot:
1. Hair near-black: Main_Hair base colour x0.16 (strand sheen/bump kept). Probe 25/395/1350/1550/2748 ok.
2. 4.5–12.5 s: MAIN intercuts — face reaction 371–420 ('a suburban house'), over-shoulder 531–575 ('Soon, an entire'),
   over-shoulder 671–710 ('in orbit'); no stretch > 2 s without him.
3. 'mailboxes' 815–874: mailbox in the foreground, MAIN floating down to his porch behind it.
4. TV close-up 1272–1331 (1.0 s), then MAIN watching from the TV side 1332–1375.
5. MISSING tags removed; newspaper clippings ('THE DAILY COURIER — MISSING — LAST SEEN 1979/1986/1992') tucked into
   the lower corner of each photo frame.
6. 'who died years ago' insert 2726–2770: 60 mm medium close-up (camera 1.4x further back), helmet ring and suit in frame.
7. 'something worse' 1666–1775: over his left shoulder onto the family photo, blended into the original push.
8. Window 2097–2255: MAIN's helmet and shoulder in the left foreground, station dissolving through the window.
9. Build: no glowing edge (the ring), patchy dust reveal + gold sparkle build-up (2364–2465); MAIN watching 2371–2420.
10. Ending 2970–3144: MAIN on the porch facing his mother in the doorway, over his right shoulder, slow push + arc, both
    in frame to the last frame; no logo; one small credit line over the last 2 s (from v204).
11. Audio unchanged: true peak −7.0 dBFS.
- Probes (360 px, motion blur) checked for every point. Full re-render started 19:18 UTC (ETA ~05:00 UTC Dec 29).
- v205 re-render was stopped (superseded); v205 package stays as built.
- 20:30 UTC, watching the first rendered range (1–785): the hair still read silver-grey from above (white sheen 0.35 +
  specular 0.55 on the darkened strands), and the 671–710 over-shoulder showed only the helmet rim and backpack.
  Fixed in the same package (scripts/patch_hair_v206b.py, scripts/patch_insertC_v206b.py): hair sheen 0.04, specular
  0.30, multiply (0.11, 0.095, 0.085) — dark brown, strands visible; 671–710 re-framed: MAIN in profile in the lower left,
  the floating house above him, 24 mm. Old frames discarded; full re-render restarted 20:35 UTC (ETA ~06:30 UTC Dec 29).

## v206 — 2026-12-29 02:45 UTC — RENDERED, WATCHED, CHECKED (NOT client-approved)
- Local CPU render of all 4 ranges done (02:32 UTC). Watched every contact-sheet frame of ranges 1–4 (step 2):
  dark brown hair everywhere; 671–710 over-shoulder shows MAIN in profile with the house beyond; 'worse' shot,
  window over-shoulder (station + mailbox + lawn), build + sparkles, MAIN profile, 60 mm insert and the doorway
  ending all read correctly.
- Assembled preview (540x960 30 fps, 52.40 s, VO+SFX+captions) and 2K (1440x2560, 73.0 MB). Watched the full
  preview at 4 fps (210 frames, all), per director: captions sync, credit line only over the last 2 s, no logo.
- style_check PASS 5/5; audio true peak −7.0 dBFS; package opens with --factory-startup (1080x1920, 60 fps,
  frames 1–3144, Cycles, 0 external images; 92.66 MB).
- Deliverables in this folder: FIC-003_v206_60fps.blend, _preview.mp4, _2K.mp4, _VO.mp3.
  **NOT client-approved; nothing sent to the client; no paid renders.**

## v207 — 2026-12-29 10:20 UTC — director final review of v206 (NOT PASSED) → fixes
Source: FIC-003_v206 (untouched). Patch: scripts/patch_review_v207.py.
1. MAIN close-ups re-shot as 60 mm three-quarter medium close-ups (~1.4–1.55 m, eye level, slow push):
   371–420 ('a suburban house'), 1521–1582 ('decades ago'), 1583–1665 ('then he notices'). Natural face, no glass squash.
2. 'the station disappear / in its place / another house' 2285–2370 and 2421–2465: long lens (72→88 mm) over MAIN's
   shoulder; his helmet + shoulder stay in frame while the island and the house materialize beyond him.
3. Ending 2970–3144: camera pushes from the two-shot to the mother's face (35→48 mm, 2.3→1.25 m); MAIN steps in
   (0.16 m) and offers his hand, she reaches up and takes it with both hands (IK targets keyed).
4. Mother visibly older: grey/salt-and-pepper hair, dusty-rose top, taupe slacks.
- Test frames checked (390, 1550, 1620, 1660, 2300, 2365, 2440, 2700, 2800, 2975, 3040, 3090, 3143).
- Re-render of changed frames only (369–423, 1519–1667, 2283–2373, 2419–2467, 2569–3143; 462 frames), other frames
  reused from the v206 render (identical scene there). Started 10:21 UTC.

## v207 — 2026-12-29 13:05 UTC — RENDERED, WATCHED, CHECKED (NOT client-approved)
- Watching the first render's contact sheets caught a fault: shot C (1583–1607) had the camera inside the ceiling lamp
  (flat beige / black frames). The patch now picks shot C's angle automatically with a clearance ray-cast (yaw −20°,
  clear on every frame); a near-camera geometry check over all re-shot frames now reports 0 hits.
- The island over-the-shoulder shot was reframed: the camera starts tight on MAIN's helmet + backpack (50 mm, 1.0 m) and
  pulls back (62 mm, 2.1 m) as the island forms; it aims between his helmet and the island so they never overlap. The
  window head above him stays in frame as foreground architecture.
- Re-rendered 1581–1667, 2283–2373 and 2419–2467 again; watched every contact-sheet frame of all re-shot ranges
  (371–423, 1519–1667, 2283–2467, 2565–3143).
- Assembled preview (540x960, 30 fps, 52.40 s) and 2K (1440x2560, 73.2 MB). Watched the full preview at 4 fps
  (210 frames) against MASTER_CHECKLIST: story order matches the VO; 60 mm natural close-ups; no empty or blocked
  frames; the ending moves (push in, MAIN steps in, hands meet); the mother has grey hair and older clothes; MAIN's hair dark;
  credit line only over the last 2 s, no logo.
- style_check PASS 5/5; audio true peak −7.0 dBFS; 4 kHz highpass mean −43.4 dB; the package opens with
  --factory-startup (1080x1920, 60 fps, frames 1–3144, Cycles, 0 external images; 92.66 MB).
- Deliverables: FIC-003_v207_60fps.blend, _preview.mp4, _2K.mp4, _VO.mp3.
  **NOT client-approved; nothing sent to the client; no paid renders.**
