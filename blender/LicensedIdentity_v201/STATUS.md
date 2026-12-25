# LicensedIdentity_v201: build status log (from-scratch redo)

## 12:25 UTC, Dec 23 (T+0:45)
- Read CLAUDE.md, LESSONS_LEARNED, HQ_V2_BRIEF, COMPETITOR_DEEP_ANALYSIS (NL-*, F1–F13), the negative README and the v2 plan.
- Watched the old v101 full_cut_v2 (1 fps sheets). It failed on flat teal sets, doll faces and empty walls; none of its assets are reused.
- VO word timings fetched (v101 review/words.json, 285 words). The last word ends at 101.50 s, so the film runs f1–6113 with no logo tail.
- Director re-plan done and audited (pass 2 PASS): `blender/director/plans/LicensedIdentity_v201_PLAN.md`
  (21 shots, 127 framings, ~80% CU, devices every ≤2.7 s, POV proof cascade, logo on the booth flight case).
- Main character extracted from the packed C27 file (Grafter, Tripo 01a29ec3, Mixamo rig, 22 face keys), with the C32 hair/skin fix applied.
  DOUBLE wardrobe built (`scripts/wardrobe.py`): charcoal suit jacket with lapels, white shirt and tie, sleeves + cuffs, charcoal trousers,
  black shoes, glossy slicked hair. LEAD: mustard tee, off-white chinos, grey slides.
- Assets downloading: Poly Haven CC0 (≈70 models, 22 textures, 7 HDRIs), Sketchfab CC-BY/CC0 via the Objaverse mirror (40 models).
- Next: booth + office sets → 4 test stills to `review/sets/` → remaining sets → film. No render timing measured yet.

## 13:50 UTC (T+2:05)
- Sets built from free assets (all in `scripts/set_*.py`):
  - Booth: black truss capture rig, 44 DSLRs + speedlights, LED bars, ring lights, softboxes, velvet drapes with a cool wash, epoxy floor, flight cases (logo case), cables, monitor cart.
  - Office: herringbone parquet, oak ceiling baffles, 17 desk clusters with monitors, chairs, plants, a glass meeting room with ECHOSELF on frosted glass, the screen wall of his ads, the elevator + thumb pad, a lobby, a city view.
  - Street: scanned facades, storefronts, the arcade window with cabinets, a café terrace, the AURA billboard, parked/moving cars, lamps, trees, hydrants.
  - Apartment: teal plaster, painted brick, sofa, bookshelf, string lights, kitchenette, window with an exterior brick face.
  - Bank: marble, teller counter + glass, stanchions, chandelier, ATM, CCTV.
  - Rally: plaza, stage, banners, placards.
- 4 test stills in `review/sets/`:
  - `01` booth macro (1080, older booth light);
  - `02` booth rig wide (540 test);
  - `03` office MCU (1080);
  - `04` office wide (1080).
  The booth light and skin pores have since been reworked; final booth stills will come from the film file.
- UI/ad/document textures generated (61 files: ads with his portrait, tablet contract + permission rows, phone pay counter, bank app, licence, passport, FINDFACE grid, police bulletin, verdict panels, CCTV/phone HUDs).
- Film script written (`film.py` → f_setup, f_perf (21 shots), f_extras, f_cam (112 framings), f_dev, f_final). The first full build is running.
- No render timing yet. Next: the build → test sheets of every framing → fixes → preview render (540×960, 30 fps).

## 14:16 UTC (T+2:30) (correction: the previous entry was labelled 13:50, but it was actually pushed at about 13:00 UTC)
- The full film builds end to end: `film.py` with stages f_setup, f_perf, f_extras, f_cam, f_dev, f_final, about 15 min per build.
  - 21 shots, 112 camera framings with blurred whip joins.
  - 76 baked extras: rally crowd with placards, street people, office workers, booth technicians, teller, the arcade kid.
  - Devices: holo copies, rings, verdict panels, scan grids, floor pulse, lime screen-wall fill, ghost reflection, compositor outlines.
  - HUD overlays for the CCTV and phone-video clips.
- First test sheet found and fixed two problems:
  - The S1 booth hook rendered 50 m under the world: a parking stance won the frame-1 key.
  - Rendering ran out of memory (>14 GB). Each Poly Haven tree is 1.56 M faces, and 678 images (839 MPix) were held as float EXRs.
- Fixes:
  - Per-shot set visibility (`vis.py`): only the set in view is synced.
  - A slim pass (`slim.py`): textures to 1024 px (2048 for the character), EXR to 8-bit, heavy meshes decimated.
  - The render queue runs one set range per process.
- **Measured render speed (540×960, 6 spp + OIDN, motion blur, persistent data, 4 threads):** street 11.2–11.4 s/frame after the first frame.
  - Preview ≈ 3057 frames × ~12 s ≈ **10 h**. That ETA is not committed yet: the test sheet of all 112 framings is rendering now.
- SFX: 42 CC0 clips (BigSoundBank and OpenGameArt; Freesound's API is blocked by the proxy) and a 202-cue mix script, tied to visible actions only.
- Captions: 101 chunks, all 2–4 words, in the fixed client style.

## 15:20 UTC (T+3:35)
- Third build done. Test-sheet round 2 (121 framings at 216 px) fixed:
  - Booth: holo copies no longer pop on his head; wider stool-grip framing; the logo decal can't be seen mirrored from behind.
  - Street: facades aligned to the building line; in-house brick shopfront around the arcade (scans no longer cover the window); billboard low angle re-aimed; thief wide no longer blocked by a trash can.
  - Café / street phones: both phones attached, palms toward the viewer, face kept above frame; the lead's phone sits out of the palm with flat fingers.
  - Apartment: laptop within reach; laptop screen no longer mirrored; window push avoids the mullion; side view of the slam.
  - CCTV and phone HUDs moved into the compositor (a 3D plane at the lens was lost in DOF).
  - Fill lights on dark faces (arcade, thief, rally).
- Speed investigation (540×960, 6 spp, office): ~18 s/frame. Persistent data, motion blur, set visibility and corrective smooth were each tested and are not the bottleneck. Sampling itself is ~1.5 M rays/s on this CPU.
- Memory: an office frame peaks at ~13 GB of the ~14 GB limit, so one render process at a time.
- **Preview ETA:** ~3057 frames × ~15 s ≈ 12.7 h on one 4-thread process. It starts as soon as the office half of this sheet is reviewed and the next build is in.

## 16:25 UTC (T+4:40)
- **Preview render started 15:38** on build 4: 540×960, odd frames (30 fps), 6 spp + OIDN, motion blur, one 4-thread process per set range.
  - Measured: booth **17.5 s/frame**, street ~11.5 s, office ~18 s.
  - 3057 frames ≈ 13 h → full pass **ETA ≈ 04:40 UTC**. Changed ranges are re-rendered and spliced as fixes land.
- Test-sheet round 3 (121 framings) fixed:
  - scanner prop: its placement was overwritten by the frame-1 key, so it sat 100 m under the floor;
  - pad screen and elevator floor numbers mirrored;
  - elevator cab model blocked the doorway (removed);
  - guards now wear caps + dark glasses (never read as the lead's face); black shoes;
  - drag pose (no flung arm); buttoning hands no longer overlap;
  - two black framings (camera inside a body/chair) re-aimed;
  - permission rows at f/16 so FACE/VOICE/FINGERPRINTS/NAME read;
  - WANTED panel ends with the lid.
- Watching the preview as it renders. Booth f1–131 checked and fixed in the scripts (next build):
  - the flashes barely lit his face: now 6× stronger, from cameras in front of him;
  - the rig-camera macro was a dark abstract blur: now over a rig camera onto his face;
  - holo copies crossed in front of his face: now only behind and beside him;
  - a white tooth sliver flickered in the parted lips: removed.

## 17:25 UTC (T+5:40)
- Preview pass 1: 215/3057 frames done (booth f1–316 complete, office S2 in progress). Measured 17.5 s/frame (booth) and 18 s/frame (office); remaining ≈ 2840 × ~15 s → **ETA ≈ 05:10 UTC** for pass 1.
- Watched every rendered frame (contact pages of all odd frames). Fixed in the scripts; these ranges will be re-rendered from the next build and spliced in:
  - S1 end: the push to the booth monitor was mostly black → practical cart lights added.
  - Portal joins (booth→office, ad→billboard, laptop→CCTV, …) were losing the screen to the whip swing → straight pushes now.
  - S2b: the tablet turned by itself while EMP's hand hovered out of reach → EMP's chair moved in; he slides the tablet under a flat palm (hand on it every frame); the lead's chair moved in so he can reach the signature.
  - S2a over-the-shoulder raised so EMP's monitor no longer cuts the lead's face.
- The booth→office monitor match (S1g → S2a) works as planned.

## 18:00 UTC (T+6:15) (clock check: the 16:25/17:25 entries were labelled ahead of real time and were actually pushed at ~15:55 / ~16:55 UTC)
- Build 5 done. **Preview pass restarted 17:37 UTC on build 5** (dir prev2). Nearly every range changed (expressions, focus rule, portals, booth, S2, street), so pass-1 frames are kept only as reference.
  - Measured: booth 17.5 s/frame, street 8–14 s, office ~17–18 s.
  - **ETA ≈ 06:30 UTC** for the full 3057 frames.
- Fixes found by watching pass 1 + a street test sheet (in build 5 or queued for build 6):
  - Happy faces read as scowls: the Tripo "happy" key squints and lowers the brows. Every smile/grin/laugh is now smile + brows_up (face-key test sheet confirms).
  - Prop/screen close-ups were too soft: f/14 minimum below 0.6 m.
  - Billboard: the Sketchfab rig's pole crossed the face → in-house steel frame; emission lowered (was washed out).
  - A storefront model's awning hid the walking and low-angle shots → storefronts aligned to the building line, the one at the billboard removed.
  - Build 6 (queued):
    - fingers kept curling over phone screens → phone grip with fingers back;
    - the street man's phone kept facing away → he accuses with an open palm (simplify rule), red alarm ring on "thief";
    - low-angle billboard shot less steep;
    - arcade palm shot from inside, so it's no longer black.

## 18:27 UTC (T+6:40) (clock check: the entry labelled 18:00 was actually pushed at 17:41)
- Preview pass (prev2): booth f1–316 rendered (build 5) and watched. The flashes now visibly hit his face, holo copies stay behind him, and the top-down halo works.
- Build 7 is in and is now the render source for S2 onward:
  - expression caps (an extreme surprise mix pushed the brow into the eye: dark patch at f113);
  - the over-the-rig-camera framing pulled back (the DSLR was a big black blob);
  - all build-6 fixes (phones, street man, billboard angle, arcade).
- Booth f41–125 will be re-rendered from build 7 and spliced.
- Measured: booth 17–23 s/frame (23 while a build shared the CPU). Remaining ≈ 2900 frames × ~15 s → **ETA ≈ 06:40 UTC** + ~15 min for splices.

## 20:52 UTC (T+9:05): SEATING RULE pass (no render running right now)
- Build 10: a seat fit for every seated set-up:
  - booth stool (lead, stranger);
  - office visitor chair (lead, double) and employee chair;
  - café chairs (lead, friend);
  - apartment sofa;
  - 7 seated office extras.
- Each fit turns the seat so its backrest is behind the sitter and slides the seat under the pelvis.
- Front/side/3-4 stills (24) checked by eye:
  - the backrest is behind the sitter on every chair and the sofa (the visitor chair and the sofa had faced the wrong way before);
  - the café chairs were 1 m off and are now under the sitters;
  - the stool stills were hidden by the truss, so seat_stills.py now hides occluders between lens and pelvis.
- New seated-only crossing check (scripts/seat_cross.py, every 6 frames, body edges against seat meshes):
  - the stool **fails**, with ~500 crossings per frame (trousers/shirt);
  - probe: the body sat 4–6 cm into every seat, because the fit assumed a 10 cm hip-bone-to-skin offset where the real offset is 14–16 cm;
  - fix: seatfit and the extras fit now put the *measured lowest body vertex* under the pelvis on the seat top (+6 mm).
- Next: build 11 → seat_cross must report 0 → stills again → re-render every range with a seated person (booth 1–316, office 317–703, café 1025–1250, 1631→end).
- Measured: booth ~20 s, office ~18 s, street ~11 s per frame. Re-render ≈ 5700 frames, odd frames only ≈ 2850 × ~16 s → **ETA ≈ 10:00 UTC** (Dec 24) for the full preview.

## 22:40 UTC (T+10:53): SEATING RULE fixed in build 14 → full preview re-render started
Faults found and fixed in builds 11–14:
- **Contact:** the body sat 4–6 cm into every seat. The fit now puts the measured lowest body vertex under the pelvis on the seat top.
- **Hip slide:** the hips slid down 10 cm through the booth shot, because the leg drop interpolated from the stool pose to the next sit pose 300 frames later. Static leg poses now HOLD until the next key.
- **Feet in the air:** feet floated 7.5 cm on the office chairs and sat 6 cm into the café pavement.
  - The thighs are re-angled until the soles meet the raycast floor.
  - The gas-lift office chairs are lowered (×0.85), so thighs stay level.
- **Shins through the seat front** (sofa, chairs): a clearance loop slides the seat back until 0 crossings.
- **Shared visitor chair:** the double's fit moved the chair the lead uses. Every seat is now keyed per shot (constant interpolation).
- **Double sitting down:** he stood at the seated position, so his shins were inside the chair. He now stands in front of it and steps back as he sits.
- **Extras (big, beyond seating):** the extras' source rig was in no collection, so it was never evaluated. All 76 extras were rest-pose clones: office "seated" workers standing inside chairs, a rally crowd not holding placards. Now fixed: real seated / cheer / sign / phone / talk poses, plus an assert in the build. Each seated extra's chair slides back until its backrest clears the back.

Checks:
- seat_cross (body edges against seat meshes, every 6 frames, sit-down transitions included) on build 13: **0 crossings** for:
  - booth stool (lead, stranger);
  - visitor chair (lead, double);
  - employee chair;
  - café chairs (both);
  - apartment sofa (both shots).
- Build 14 is being re-checked now, including the seated extras.
- Front/side/3-4 stills checked by eye for every seated set-up (booth, office ×4 including the double's sit-down, café ×2, sofa ×2): pelvis on the seat, backrest behind, feet on the floor.

Render:
- Every range re-renders from build 14: the extras changed everywhere and the seat fits changed in all seated ranges.
- Queue: booth → office S2 → street → apartment → bank → rally → apartment → office → booth, 540×960, 6 spp, odd frames.
- Measured earlier: booth ~20 s, office ~18 s, street ~11 s per frame. 3057 frames × ~15.5 s ≈ 13 h → **ETA ≈ 12:00 UTC Dec 24**, then SFX, captions, assembly and checks (~1 h).

## 23:45 UTC (T+11:58): split rendering ready (director protocol, commit d05f9ff1)
- **RENDER_READY.md is pushed**, with:
  - the packed build-15 blend (5 parts + join_blend.sh, sha256 checked; opens with --factory-startup);
  - render_range.sh START END → segments/seg_START_END.mkv.
- Ranges: 2 = 1767–3215, 3 = 3217–4665, 4 = 4667–6113 for helpers (an 8-way split is listed too). Range 1 (317–1765) is rendering here.
- f1–316 (booth opening) is already rendered at full spec.
- **Office frames need ~14 GB: one Blender per container.** Here a parallel process OOM-killed the office range twice; render_range.sh resumes and re-checks.
- Build 15 fixes:
  - in S11–S19 the lead stood inside the visitor chair (seat_cross, 1,866 visible crossings), so the chair is rolled aside from f2503;
  - in S20 the chair waits 30 cm back and rolls in under the double as he sits.
  - Verification on build 15 is running.
- NATURAL POSTURE RULE: no kneeling or other low poses in this film (only stand/sit/stool/walk), so nothing to change.
- Deadline note: a quarter range is ~725 frames × ~16 s ≈ 3.2 h on 4 cores. With helpers in parallel, all segments ≈ 03:00 UTC. Then concatenation, VO/SFX/captions, watch, 2K: ~45 min.
- Size: the packed blend is 395 MB (146 MB textures, plus meshes, shape keys and animation). Cutting it to the ≤95 MB deliverable is next, while the segments render.
- A cross-session reply to the director was blocked by this session's permission classifier, so this file is the status channel.

## 00:32 UTC (T+12:45): watching range 1 + booth, fixes, build 16
Faults found by watching, and fixed (several were already in build 8):
- **f853–865 black frames:** the moving car drove through the low street camera. Its lane moved to the far side.
- **f977–1021 black arc:** the lens sat 5 cm from the arcade game screen and bezel. Both are hidden for that shot.
- **f131–159 head cut off:** after the seat lift, the stool close-up cropped at the chin. Re-framed higher.
- **f299–315 dark monitor body filling the frame:** the push aimed at the GLB origin, beside the monitor. It now aims at the bounding-box centre, with the screen flush on the front.
- **f317–337 shoulder blob:** the portal pull-back went straight through the employee's shoulder. It now moves up and out over the shoulder.
- **f471–505 blue blur:** the face push-in started inside the employee's monitor. It now starts beside it (the f661/688 framings too).

Render notes:
- render_range.sh renders 24-frame chunks per process: memory creeps up inside one process and office was OOM-killed after ~35 frames. Pushed for the helpers.
- None of these fixes touch helper ranges 2–4: the pushed build-15 package is still valid for f1767+.

Plan:
- Build 16 (all fixes) is running now. Then:
  - re-render booth f127–169 and f261–315;
  - re-render the S2 shots;
  - finish range 1 (street, apartment).
- Then concatenate with the helper segments, add VO/SFX/captions, watch, and make the 2K.
- Range 1 ETA ≈ 02:45 UTC. No helper segments on the branch yet.

## 01:33 UTC (T+13:46)
- Build 16 + patch (16p) is the source for my renders and the deliverable. It contains every fix so far, and the source scripts match it.
- Watched after the fixes:
  - booth f1–315 complete: segment `segments/seg_1_315.mkv` encoded (stool close-up with head in frame; monitor push ends square on the screen, matching the S2 portal);
  - S2 pull-back is a clean over-the-shoulder reveal;
  - face push-in and grin shots clear of the monitor.
- Range 1 (317–1765): 382/725 frames. Office done; street, café and apartment rendering at ~12–17 s/frame. **ETA ≈ 02:50 UTC.**
- Helper segments for ranges 2–4: none on the branch yet. RENDER_READY.md and the chunked render_range.sh are pushed.
- Deliverable blend: the packed final (309 MB, with unused shape keys, the hidden source rig and PNG bulk removed) goes up as parts + join script. The ≤95 MB limit applies to the 2K video.

## 02:25 UTC (T+14:38)
- **Packaging bug found and fixed.** package.py (inherited from C27) changed the look of the delivered file:
  - it de-duplicated images by file name/path, which swapped GLB-packed textures that share names;
  - it re-encoded textures to JPEG.
  - Result: character close-ups rendered differently from the build (mean 6.8/255 on face/eyes).
  - Found by rendering f1131 from the packed file against the build and bisecting every package step.
  - Now: no dedupe and no re-encode by default; the packed file renders identically (0.01/255).
  - **The build-15 parts pushed at 23:42 had this fault. They are replaced by the faithful build-16q package (8 parts, join_blend.sh verified, sha256 in RENDER_READY.md).** Any helper segment rendered from the old parts must be re-rendered.
- Fixed by watching: the café phone shot cut the friend's face at the eyes. It now uses a wider lens with his whole head in frame.
- Range 1: 566/725 frames, ETA ≈ 03:00 UTC. Booth segment seg_1_315.mkv pushed.
- No helper segments on the branch. Unless segments appear, this session continues with range 2 after range 1.
  - Ranges 2–4 alone = ~2170 frames × ~15 s ≈ 9 h on 4 cores.
- The client's 3-hour window (~02:05) has passed without a full watched preview. Nothing will be delivered before every frame is watched.

## 03:00 UTC (T+15:13)
- Fixed by watching:
  - **f1361–1381:** the lead's arm wrapped behind his hips while he turned on the spot. The turn was 36° snaps with world-fixed hand targets; it is now smooth, with the hands re-keyed every 4 frames.
  - **f1393–1433:** a flat navy block (the 'storefront' model is a blank box from 1.4 m up) filled half the frame. Both copies are removed; the brick facade behind shows.
- **Build 17b** is the single source (`scripts/` rebuilds it). The packed blend from 17b is pushed: 8 parts, join_blend.sh verified, same package.py that verified 0.01/255 on build 17.
- Renders (all from 17b):
  - range 1 rest: f745–817, 877–885, 1339–1765;
  - then ranges 2, 3, 4 chained in this container.
- Range 1 ETA ≈ 03:50; full film alone ≈ 13:00 UTC Dec 24.
- No helper segments on the branch yet.

## 03:45 UTC (T+15:58)
- Fixed by watching: **f1486–1530, the lens was inside a street lamp** (grey blur filling the frame). The lamp stood between the lead and the street man.
  - The lamp moved 2.2 m down the street.
  - The two-shot is re-framed from the facade side at 16 mm so both men are in frame (the old 0.95 m / 30 mm framing showed only the wall between them).
- Build **17d** = source (`scripts/`); every range-1 frame after these fixes renders from it. Ranges 2–4 render from 17d in this container, chained.
- Range 1 is nearly complete (685/725, last chunk running). Watched: booth, office S2, street, café, thief scene.
- No helper segments on the branch. Ranges 2–4 alone ≈ 2170 frames × ~15 s ≈ 9 h → full preview ≈ 13:00 UTC.
- The final packed blend is re-made from the final build once all frames are watched (package.py now verified identical to its build).

## 04:45 UTC (T+16:58): draft scan before full render
- Range 1 is complete and pushed (`segments/seg_317_1765.mkv`).
- Apartment, from watching:
  - his knees had reached the laptop after the seat fit, and the typing hands couldn't reach the keys;
  - moving the laptop broke the screen close-ups (the camera ended up inside his body), so that move is reverted;
  - fix: deeper lean for the typing shot, hands on the near-edge keys, and both laptop close-ups from a low side angle (one camera sat inside his knees).
  - Build 20 is running.
- New step: a **draft scan** (270 px, 2 spp, every 12th frame) of ranges 2–4 before the full render, so camera/framing faults are fixed in one batch instead of after hours of rendering.
  - The first office drafts (f2503–2700) already show 3 faults to fix:
    - a white glare over his eyes through the glass at f2503–2515;
    - one arm out sideways at f2527–2539;
    - the top of his head cropped at f2599–2623.
  - The office section f2503–6005 (58% of the film) has not been watched yet in any build.
- Honest ETA: draft scan + fixes ≈ 2 h, then ranges 2–4 ≈ 9 h of rendering here → full watched preview ≈ 16:00 UTC Dec 24, unless helper segments arrive (none on the branch).

## 05:48 UTC (T+18:01): draft scan done, faults fixed, build 22
The draft scan of ranges 2–4 (270 px, every 12th frame) found these faults; all are fixed in the scripts and in build 22:
- **Apartment** (the seat fit put him at the sofa's front edge): the low/front laptop close-ups ran into his knees and hands (frames of trousers and skin). The typing, results-grid and trackpad shots are now over his shoulder onto the screen.
- **Office entrance:** a glare on the closed glass door sat across his eyes (the door is now already open); a held door-push read as a flung arm (removed); the close-up cropped the top of his head (pulled back).
- **Hidden-button shot:** the camera looked into the back of a chair. It is now from the desk end, with his hand under the desk edge.
- **Thumb pad:** the lens sat inside his hand (black frames), so the camera moves to the side. His face was a silhouette, so a soft pad-screen glow is added.
- **Passport (POV):** it was held open with the covers toward him, showing reversed "PASSPORT" text. It now opens to the inner page.
- **Double's close-up:** a 70 mm ECU cropped his forehead; widened to the whole head.
- **Ending:** it was dark and ended pushing into a black camera body. Now: inside the ring on the stranger as the flashes fire, then a push onto the lit ECHOSELF logo on the flight case.

Next:
- test frames on build 22;
- re-render the apartment shots in range 1;
- render ranges 2–4 from build 22.

Repo note: GitHub warns that the repo is near its size quota (four packed-blend versions in history). Only the final blend will be pushed, once.

## 06:30 UTC (T+18:43): build 23 = final source, full render of ranges 2–4 started
- More faults found by test frames, fixed:
  - **Duplicate laptop** (and the office monitor's old screen, and unused rally placards): replaced set objects were only *hidden*, but the per-shot visibility (in the preview renderer *and* in the delivered file's keyed visibility) re-showed them. They are now deleted.
  - **Ending:** the flight case's logo faced the drapes, so it could only be seen from outside the booth. The case is now inside the post ring, facing in; the camera is 35° off its axis (the stool sits on the axis) and the whole DA KRAS FILMS logo is in frame.
- Build 23 renders all checked shots correctly: single laptop, over-the-shoulder typing, passport page, logo end card.
- Rendering from build 23 now:
  - range 1 apartment f1631–1765 again (duplicate laptop), then re-encode seg_317_1765;
  - ranges 2–4 chained.
- Measured ~15 s/frame on average → **all segments ≈ 15:45 UTC**, then concat + VO/SFX/captions + watch + 2K + final packed blend (~1 h).
- No helper segments on the branch.

## 07:50 UTC (T+20:03): build 24b, ranges 2–4 rendering
- Watched range 2 so far (bank, rally); fixed:
  - **Every extra had blank white eyes** (zombie look): the eye shader builds the iris from object coordinates, which break when an extra's eyes are joined into the body. Extras now get a plain dark eye.
  - **Rally phone video:** the push aimed at a fixed point and landed on a crowd face, with the double walking out of it. It now tracks the double, and the crowd corridor between camera and double is clear.
  - **Results-grid shot:** it started with the camera inside his head. It now starts further back.
- Range 1 is final (seg_317_1765.mkv, re-encoded with the apartment fix).
- Ranges 2–4 render from build 24b; ≈2090 frames left at ~14 s → ≈16:00 UTC. Then assembly + watch + 2K + final packed blend.

## 07:55 UTC: director/client rules received 02:38/02:52 (delivered here 07:49)
- **No glowing outlines:** the billboard showed a yellow-green glow outline (f817–881) and the double had a cyan one (range 4).
  - All outline indices are removed (f_dev.py) and the render file is patched; ranges 2–4 render without outlines.
  - Range 1 billboard shots (f705–745, 817–881) will be re-rendered before assembly.
- **Credit line only on a 2 s end card:** it is a caption overlay (it was planned end−10 s…end−5 s). It moves to the last 2 s at assembly.
- **Audio:** peak ≤ −6 dBFS, SFX ~6 dB under the VO, no constant hiss. This will be measured and set at assembly.
- **Hook:** the first 2 s are a push-in on his face (85 mm) while the flashes fire, then over a rig camera onto his face, so a character is on screen with the camera moving. Already compliant.
- **Aqua no-cloud sky:** the street sky is cloudless but a deep blue, not aqua. Changing the world sky now would mean re-rendering the whole street (range 1). It is flagged here for the director's decision rather than changed silently.

## 13:05 UTC (T+25:18)
- Range 1 is final and pushed (billboard without outline). Range 2 is rendered and watched; three of its shots get a last re-render from the final build (laptop slam framing, head-pitch fold in the signing beat).
- Fixed by watching range 2:
  - extras' white eyes, rally camera onto the double;
  - apartment screen shots: fingers in frame, blown-out bulletin, pull-out through his arm;
  - laptop slam, and a forehead fold at high head pitch.
- Range 3: from about f3500 the office scene (guards, several characters) OOM-killed every 24-frame chunk after 8–18 frames. It now runs in 8-frame chunks with no kills, but slower (~25 s/frame including reloads).
- **ETA: ranges 3–4 ≈ 21:30 UTC**, then the final build 27, the few re-renders, assembly with the director rules (2 s credit end card, audio peak ≤ −6 dB), full watch, 2K, packed blend (~1.5 h).

## 21:12 UTC (T+33:25)
- Ranges 1 and 2 rendered; range 3 rendered except 4 frames; range 4 half rendered.
- Fixed by watching:
  - the POV passport now starts open on the photo page (the opening showed covers with upside-down text);
  - the signing beat's head pitch is reduced (forehead folded);
  - the laptop slam is framed on his face and hands;
  - in the drag, a bent pleading reach replaces the straight outstretched arm.
  - A swing into a dark area gives 2–3 near-black frames at f4993: all near-black frames are held at assembly.
- Heavy office frames ran out of memory even in short chunks. Persistent render data is now off for them, which keeps memory flat (~10 GB), with no kills since.
- Director rules applied:
  - no outlines;
  - SFX ~6 dB under the VO;
  - office room-tone hiss removed;
  - peak −6.5 dBFS;
  - credit line only on the last 2 s.
- **Build 27 = final source** (building now). Everything still missing renders from it: the rest of range 4 and the fixed shots in ranges 2–3. The packed blend will be build 27.
- ETA: all frames ≈ 02:00 UTC Dec 25, then assembly + full watch + 2K + package (~1.5 h).

## 01:50 UTC Dec 25 (T+38)
- **All 3057 preview frames rendered.**
- First full preview assembled: 101.9 s, mix3, audio peak −6.6 dB, credit only on the last 2 s.
- I watched it whole at 6 fps on contact pages. Two near-black swing frames (f4993/4995) are held on the previous frame.
- style_check: PASS, 5/6 metrics. The teal-sky share is low because the film is mostly indoors.
- Faults found in the full watch, being fixed:
  - Arcade shot f977–1023: the window glass, seen from inside, mirrored the black back of the game screen as a big black arc. Glass is now invisible to the camera.
    - The re-frame showed his head cut at the edge and a side-reaching arm.
    - He now stands closer, palm on the glass in front of his chest, whole head in frame.
  - Apartment close-up f2349–2393: an edge-on picture frame ran through his head like a rod. Frame removed; re-rendered and checked.
- Build 28 = final source (running now). Then re-render the arcade f887–1023 from it, re-assemble, re-watch, and run the remaining checks. After that: 2K, package.

## 02:55 UTC Dec 25
- v201 delivered in-repo: preview MP4 (fixed arcade + apartment) and all segments. 2K built (89 MB, not committed; superseded by v202).
- The director review (via the orchestrator) FAILED v201 on 4 face/framing faults, all confirmed by eye:
  - f2209–2241 broken moustache tip;
  - f3165–3177 crushed brows;
  - f3773 eyelid crescent;
  - f3545–3565 empty corner after the guards walk out.
- limb_check, ported to the Mixamo rigs (scripts/limb_check_mixamo.py), also found the guard's cap cutting into the lead's head at f3907–3931 (G1 placed on his path to the pad).
- All five are fixed in **blender/LicensedIdentity_v202/** (build 29). Only the affected frames are re-rendered. v202 gets the final preview, 2K and packed blend.

## 05:55 UTC Dec 25: v202 complete
- v202 (build 30) has the four director fixes plus the guard/head fix. Preview, 2K and packed blend are in `blender/LicensedIdentity_v202/`.
- Measured at final settings: booth 4:38/frame, street 10:37/frame.
- An office frame at full spec ran out of memory in this 15 GB container. It renders in 10:26 with only its set loaded. The farm needs 32 GB+ nodes; see v202/SETTINGS.md.
