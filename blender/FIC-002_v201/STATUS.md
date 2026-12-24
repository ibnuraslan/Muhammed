# FIC-002_v201 (The Restaurant That Serves Your Final Meal): build status log

## 20:25 UTC, Dec 23 (T+0:20)
- Read CLAUDE.md, LESSONS_LEARNED, PRODUCTION_RULES, STYLE_ANIMATED, sheet_dec23 BRIEF + SCRIPTS, batch3_nl/CAST_AND_BRIEF.
- Director plan written and audited (pass 2 PASS): `blender/director/plans/FinalMeal_PLAN.md` (20 beats, 58.49 s, f1–3510,
  provisional timing at 2.7 words/s + 0.4 s per sentence break; retime when the client VO lands).
- Cast: MAIN = the young man / father (lead, ~70%); WOMAN = soup woman (copy A, recoloured) and grown daughter (copy B);
  OLDER = chef; SECOND = police officer. YOUNG is NOT READY on claude/cast-nl-rigs, so the plan's party guest (YOUNG) is
  re-cast: SECOND in a party hat at the party (the officer later is seen in cap + torch light). Flag for the director.
- Blender 5.2.2 installed. MAIN rig extracted from the packed C27 file (C32 hair fix); WOMAN/OLDER/SECOND rigs pulled from
  claude/cast-nl-rigs. All four load and render together (`scripts/cast4.py`).
- Assets: Poly Haven CC0 (31 models, 9 textures, 4 HDRIs) and Sketchfab CC-BY via the Objaverse mirror (15 models: soup,
  cakes, Volvo, traffic lights, police car, balloons, party hat, glassware, candle holder, place setting, pendant lamp).
- No render timing measured yet. Next: sets (restaurant, living room, car + intersection, wreck) → test stills.

## 21:45 UTC (T+1:40)
- Sets built (`scripts/sets.py`): teal chef's-counter restaurant (marble counter, brass, pendants, wine shelves, warm kitchen pass, dining
  tables with candles, booths, plants, frames, sconces); blue party room (banner, string lights, balloons, sofa, red-runner table,
  window, door + wall switch); night junction (VAZ with full interior = MAIN's car, red Volvo, traffic lights, lit facades, streetlights,
  dusk sky dome). The Pachira asset (3 plants, 6.9 m wide) blocked shots and was replaced.
- Film builds end to end in ~6.5 min (`scripts/film.py` → f_setup, f_perf, f_dev, f_cam): 4 actors (MAIN, WOMAN A→B, OLDER, SECOND
  guest→officer), baked prop carries (plates/cloches from the chef's hands, the cake from the daughter's hands, the fork pinch/fist),
  11 outline devices, one camera (20 beats, PCHIP keys, orbit-wipe at 1367, whip at 2575–2583, time jump on the airbag at 2898).
- 4 test-sheet rounds (216 px) fixed: hook framing (logo upright over his shoulder), giant plant blocker, rose buried in the cake,
  top-down text rotated (degenerate up vector), party wide shot from behind, white-on-white cake (runner now red), blotchy grey hair,
  fork hand inside the cake, Volvo 50 m away (double parent inverse), headlamps on the car's side, car camera behind his head.
- SFX: the studio CC0 sfx_library (Freesound API refused by the proxy after a burst); 61 cues + 3 beds, visible sources only.
- Captions: 50 chunks (1–4 words, fixed client style) from the provisional timing; CC-BY credit line 48.49–53.49 s.
- Preview pass 1 starting now (540×960, odd frames, 6 spp, 2 workers × 2 threads). Speed not measured yet.

## 23:30 UTC (T+3:25)
- Watch pass on build 4 (every 5th frame, 270×480, ~560 of 702 frames read on contact pages) + cast limb checks (every 10th frame,
  all 4 rigs). Fixed in build 5:
  - limb check: MAIN forearms 2 cm inside the counter/table (rest height raised), torso twist into the counter (B3), hands in the
    cake's landing spot, the bite forearm inside the chest, finger/fork contacts under the rim; WOMAN: plate pressed into her body
    during the carry (plate now offset in her facing frame), dropped arm through the table (hand now rests on it); OLDER: pinch
    fingers inside the plate rims (grip moved out); SECOND: arms crossing for one frame at the stop (3011).
  - watch pass: dishes popped into the chef's hands at f206 (now carried from frame 1), chef mannequin arms after the set-down (hands
    rest on the counter), his face hidden by the cap on "die" (camera below the eye line), the pan through the chef's body (722),
    MAIN's head in the top-downs, the fork popping in at 1770 (rides on the plate), the laugh too weak (open-mouth laugh keys),
    car framing, airbag size, the camera starting inside the shifted door (2898), the bare grey seat wander, and hard jumps at
    every beat boundary (the camera is now ONE continuous PCHIP path; hard reframes only at the orbit swap 1366/1367, the whip
    landing 2582/2583 and the time jump 2897/2898).
  - render speed: each set's static meshes merged into one object (92 / 62 / 215 objects -> 3) so per-frame sync is cheap.
- **Measured: 540×960, 4 spp + OIDN, no motion blur, 4 threads: ~13 s/frame** (6 spp + motion blur: ~22 s/frame).
- **Preview pass started 23:28 UTC** on build 5 (`film5.blend`): odd frames 1–3509 (30 fps), 2 workers × 2 threads →
  1755 frames × ~13 s ≈ **6.3 h, ETA ≈ 05:45 UTC**. Changed ranges will be re-rendered and spliced as fixes land.

## 23:15 UTC (clock check: the entries labelled 21:45 / 23:30 were stamped ahead of real time; real ≈ 21:00 / 22:25)
- **Client VO arrived** (blender/director/vo/FIC-002_VO.mp3, 44.67 s). Transcribed (faster-whisper): matches the script word for word
  (132 words, speech 0.00–44.34 s). Provisional timing was 56.49 s → ×0.79 overall.
- Build 6 (all watch/limb fixes) retimed to the VO with per-sentence anchors (`scripts/FIC-002.anchors.json`, 24 anchors):
  **frames 1–2781** (44.34 s VO + 2.0 s moving tail), 73,894 keys warped, VO strip in. Captions rebuilt from the VO word times
  (50 chunks), SFX cues warped through the same anchors, CC-BY line 36.35–41.35 s.
- Limb check on build 5 (every 10th frame): WOMAN 0, SECOND 0, MAIN 6 small (fork grab/put-down into the plate → fixed in build 6),
  OLDER right-hand pinch 2 cm into the plate rim during the carry (→ grip moved out in build 6).
- Speed: ~11 s/frame at 540×960 regardless of samples (per-frame deformation of the 4 high-poly cast meshes + 2 s compositor).
- **VO-timed preview started 23:13 UTC** on `film7.blend`: odd frames 1–2781 (1391 frames, 30 fps), 3 spp + OIDN, preview bounces,
  2 workers × 2 threads. **ETA ≈ 02:15 UTC.** Watching pages as they land; the 2K is an upscale of the watched preview.
- Retime risk to watch: some beats compress up to ~0.5× (B12 "Everyone laughs", B18 the wreck reveal).

## 23:30 UTC
- SPLIT RENDERING (director protocol): **RENDER_READY.md + render_range.sh pushed** (commit 02243b6). The packed .blend is 172.6 MB
  (4 cast rigs ≈ 160 MB of it after 2K/JPEG textures + set decimation), so it is stored as `.part0/.part1` + `.sha256`;
  render_range.sh reassembles it to /tmp, verifies the checksum, renders and writes `segments/seg_S_E.mkv` (ffv1). Smoke-tested
  end to end (2779–2781: checksum OK, 2/2 frames, ffv1 540×960). Package check: factory startup clean, frames 1–2781, 60 fps,
  1080×1920, nothing unpacked, VO strip packed; a frame rendered from the package matches the build (mean diff 1.45/255).
- **Deviation to flag:** the package exceeds the 95 MB plain-git rule (multi-character film); split parts used instead of LFS.
- This session renders range 1 (1–695) locally (2 workers); ranges 2–4 are for the helper sessions. Range-1 ETA ≈ 00:40 UTC.

## 23:50 UTC
- Watched range-1 preview frames as they rendered (VO-timed, 540, f1–153 + f349–509). Fault found: the cake's pink rose poked
  through MAIN's closed cloche (chef carry + set-down, ≈ f160–741 VO-timed). Also B1: the right fist rose to ear height while
  lifting the menu cover (f51–77). Fixed (cloche 0.205 m tall, rose moved inward/lower; the hand releases the cover at 62°).
- Both faults are inside f1–741 only, so the helpers' ranges 2–4 from the pushed package stay valid except 697–741, which this
  session re-renders. Build 8 → retime → film9 running; then this session renders 1–741 (≈ 370 preview frames, ETA ≈ 01:50 UTC).
- The packed .blend will be re-pushed from build 9 (same split-part scheme) before the client package is final.

## 00:20 UTC
- Build 9 package re-pushed (b57a4da; factory-startup check clean). Range 1 (1–741) re-rendering from build 9: 152/371 frames,
  ~6 frames/min (2 workers) → ETA ≈ 00:55 UTC. Watched so far: menu hook (arm now stays below the head), chef MCU, smirk.
- No helper segments on the branch yet. As a fallback this session also started range 4 (2089–2781) locally (third worker).

## 00:40 UTC
- Local render (build 9): range 1 at 245/371 frames, range 4 at 34/346. Measured throughput ≈ 6 preview frames/min with all
  4 cores busy. **No helper segments have arrived on the branch.** If none arrive, the remaining ≈ 1000 frames (ranges 2–4) need
  ≈ 2.7 h here → the full watched preview would land ≈ 03:50 UTC, past the 4 h deadline. Ranges 2/3 start locally the moment
  range 1 finishes (≈ 01:10). Helpers can still take ranges 2 and 3 with `render_range.sh` (package b57a4da).

## 01:12 UTC
- Watched range-1 frames (build 9). Two lens blockers found and fixed in build 10: MAIN's head filling the frame as the camera
  passed behind him (VO f247–263; new over-the-head key) and the soup woman's lifted cloche swinging into the lens (VO f597–607;
  it is now set down in front of the chef). Build 10 → retime → film11 in progress; then re-render VO f215–285 + f551–1391
  (range 1 tail + range 2) from film11. Ranges 3 and 4 are unaffected and are rendering locally from film9 (no helpers so far).

## 01:22 UTC
- film11 (build 10 retimed) ready. Rendering now (3 local workers, memory-limited): VO f215–285 + f551–1391 from film11
  (8 done), range 3 from film9 (35/348), range 4 from film9 (95/346). Throughput ≈ 6 frames/min → the full watched preview
  lands ≈ 04:10 UTC, about 1 h past the 4 h deadline, unless helpers take ranges 3/4 (`render_range.sh`, package b57a4da is valid
  for 1393–2781). No helper segments have arrived.

## 01:47 UTC
- Rendering continues (3 local workers): film11 VO f215–285 + f551–1391: 66/457; range 3 (film9): 93/348; range 4 (film9): 139/346.
  ≈ 6.5 frames/min → all frames ≈ 04:00 UTC, then assemble (VO + SFX + captions), full watch, 2K, package from build 10.
- Watched so far, all clean: the over-the-head move (no lens blocker now), chef carry/set-down, the matched cake top-down
  (no head intrusion), panic CU, car/red light/impact/airbag (ending pending).

## 02:00 UTC
- New SEATING / NATURAL POSTURE rules read (CAST_AND_BRIEF 2369d772). Seated set-ups checked with stills from the side, 3/4-back
  and front (`work/seat/`): restaurant (MAIN, soup woman), party table (MAIN), car (MAIN, passenger-side and rear views). All pass:
  chair fronts match the facing, the pelvis sits on the seat surface, the thighs are on the cushion, the back is clear of or touching
  the backrest (never inside it), the feet are on the floor. No kneeling anywhere in the film (the only low poses are seated).
- The car stills exposed a fault: the daughter and the guest stood visible 40 m away through the cross street during the car scenes
  (their room is hidden, the actors were not). Fixed in build 12: every actor is visible only in its own scenes. Re-render VO
  f2029–2297 from the rebuilt file (film13) once it is ready.

## 02:10 UTC
- film13 (build 12 retimed: + actors hidden outside their scenes) ready. An out-of-memory kill (seat stills + rebuild on top of
  3 renders) stopped two workers; restarted with exactly 3 workers on film13 (identical to film11 for 629–2027):
  629–1391 (pv11), 1393–2027 (pv9, 103 done), 2029–2297 car fix (pv13), plus range 4 2299–2779 from film9 (wreck/receipt; actors
  not in view there). ≈ 900 frames left ≈ 2.3 h → all frames ≈ 04:25 UTC, then assemble, full watch, 2K, package.

## 02:40 UTC
- Watched range 3 to f1759 (refusal, laughs, hurt: clean; whips pass one near-blank frame each, < 0.25 s) and range 4 wreck/receipt
  (f2299–2535). **Fault:** the camera descended through the car body on the way to the receipt (VO f2385–2397: a teal frame and a
  black frame). Re-routed (straight in through the open passenger-window gap) → build 14 / film15 in progress; range 4 from VO f2379
  will be re-rendered from film15. Other workers continue (629–1391, 1393–2027, then the car fix 2029–2297).
- Remaining ≈ 700 frames → all frames ≈ 04:30 UTC.

## 03:00 UTC
- Director rules applied: (1) outlines only the plan's single highlights, on objects (none on people); (2) credit line removed from
  the film, now a 2 s end card (blurred last frame + credits) appended in assembly; (3) audio: room-tone/traffic beds removed
  (hiss), SFX bus at VO peak −6 dB, master peak −6.0 dBFS (measured); (4) aqua, cloudless sky on the junction set. Client hook rule:
  stronger push-in over MAIN's shoulder from frame 1 (character + moving camera in the first 2 s).
- film15 (build 14: aqua sky, wreck camera through the window gap, hook push-in, actors hidden outside their scenes) rendering
  1–129 and 2029–2781; film13 workers finishing 629–1391 and 1393–2027. ≈ 800 frames left → all frames ≈ 05:00 UTC, then assemble,
  full watch, 2K, package from build 14.

## 03:25 UTC
- Hook re-render watched (f1–43: push-in over MAIN's shoulder onto the menu, character + moving camera from frame 1). Progress:
  629–1391 252/457 · 1393–2027 289/318 · film15 52 (1–129 nearly done, then 2029–2781). ≈ 620 frames left at ≈ 6/min →
  all frames ≈ 05:10 UTC, then assemble + full watch + 2K + package.

## 04:11 UTC
- Range 3 done. film15 car/wreck frames watched as they land (aqua sky reads; no stray actors). Progress: 629–1391 334/457,
  film15 203/442. ≈ 360 frames left → all frames ≈ 05:10 UTC.

## 05:55 UTC: DONE, pushed for director review (NOT client-approved, nothing sent to the client)
- All 1391 VO-timed preview frames rendered and merged (newest valid build per range) and WATCHED frame by frame on 10 contact pages
  + the moving MP4. Preview `FIC-002_v201_preview.mp4` (540×960 30 fps, VO + SFX + captions + 2 s credit end card, 48.37 s);
  2K `FIC-002_v201_2K.mp4` (1440×2560 upscale, 72.2 MB). style_check PASS 5/5; audio peak −6.0 dBFS.
- Package from build 14 (`.part0/.part1` + `.sha256`, 172.6 MB): factory startup clean, f1–2781, render check PASS (3 full-res frames).
- Deadline missed (requested ≈ 03:05 UTC; delivered ≈ 05:50 UTC): no helper segments arrived, the re-renders for the faults
  found while watching (rose through the cloche, two lens blockers, camera inside the car body, stray actors 40 m away) and the late
  director/client rules (aqua sky, hook push-in, end-card credits, audio) all had to run on this 4-core container.
- Open flags: YOUNG not ready (SECOND doubles as guest/officer); package > 95 MB; 0.79× retime compression; preview at 3 spp/no MB.
