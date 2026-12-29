# ESC-004_v201: build status log

**SHEET MISMATCH FLAG (brief):** the sheet title is "Line Up Every Cigarette Made in One Year", but the script text is about
digging a 1 km² pit on the Moon and filling it with every discarded cigarette filter. This film follows the SCRIPT text as
written (brief instruction). The client should confirm the title, or send the intended script.

## 20:30 UTC, Dec 23 (T+0:25)
- Read CLAUDE.md, LESSONS_LEARNED, PRODUCTION_RULES, STYLE_ANIMATED, FINAL_PACKAGES, the sheet brief and batch3_nl CAST_AND_BRIEF.
- Director plan written and audited (pass 2 PASS): `blender/director/plans/ESC004_PLAN.md` (16 beats, f1–6889, MAIN on screen ~62 %).
- Timing from the script (no VO yet): `TIMING.md`, `words.json`. Speech ends 113.04 s (f6783); the logo tail runs to f6889.
- MAIN rig extracted from the packed C27 file (`scripts/extract_rig.py`); the C32 hair/skin fix is applied at build time.
- Assets: Poly Haven moon scans (CC0), Solar System Scope Earth textures (CC BY 4.0), Sketchfab CC-BY via Objaverse
  (shovel, cargo spaceship, astronaut, moon rover, dump truck).
- Next: sets (Moon pit + iron ring, Earth yard, space diorama), then the film script, test frames, preview.
- Nothing has been sent to the client.

## 21:20 UTC (T+1:15)
- Sets built (`scripts/set.py`, 4 s): the Moon (1 km² pit with sinking floor, soil berm, 10-course iron ring 360 m high
  with a walkway lip, horizon ring, rocks, rover, sky Earth), the Earth yard (filter mountain, 5 conveyors, work heap,
  dial, launch pad + chute, 40×25 fleet field, truck, DA KRAS FILMS sign) and the space diorama (Earth + Moon spheres).
- Film (`scripts/film.py`, ~2 min): MAIN with a clear bubble helmet, collar and backpack on the Moon (helmet off on Earth);
  the shovel is his only grip (right fist on the D-grip, left fist sliding along the shaft to a reachable point; fist
  centres measured on this rig, see `checks/`); 6 rigged astronaut diggers; boundary line, 5 FT pole, berm slumps with
  dust, iron courses dropping, holo order card, ruler, ships/fleet (GN wave launch), Moon mountain, pit fill, rising pile;
  camera-locked HUD counters (GN string, keyed values, no scripts); one camera (PCHIP, constant jumps at 8 whips).
- Test sheets: 2 rounds (46 + 55 frames) fixed HUD string order, float-precision garble on far sets (sets moved closer),
  hook framing, collar over the mouth, edge-on card, mirrored ruler labels, black look-up frame, shadowed berm, B10/B14
  framing, stream "poles", hand close-ups: left hand off the shaft (arm 0.53 m; fixed with a deeper lean + reach search).
- Measured preview cost: ~5.5 s/frame at 540×960, 4 spp + OIDN, 4 threads.
- SFX: 357 visible-source cues (CC0 Freesound) in `scripts/mix_sfx.py`; captions auto-chunked (99 chunks, fixed style).

## 21:35 UTC (T+1:30)
- Hand close-ups (`checks/` at packaging): both fists on the shaft in every dig phase. The dig keys are now solved offline
  (`scripts/solve_dig.py`: wrists <= 0.46 m from the shoulders, hands 0.30 m apart, blade tip to the ground on the bite);
  measured on the rig: IK targets reached exactly (left hand = target at f19/f35).
- First preview pass (v1) stopped after ~250 frames: review found a visibility-helper bug that made every keyed channel
  constant (counters stepping, launch/pile/mountain jumping), plus: hook opened before the bite and without Earth, collar
  ring read as a white "U" on the chest (removed), black blade interior (metal reflecting space), tiny static space wide
  (Moon now above Earth, 9-step camera chain), missing B09 swarm (40 ships added), dump streams reading as posts (now
  speckled filter curtains under 2x ships that rise with the pile), launch follow ending on empty sky.
- **Preview v2 started 21:33 UTC**: 540×960, every 2nd frame (30 fps), 4 spp + OIDN, no motion blur, 2 workers × 2 threads,
  ~4.6 s/frame overall → 3445 frames, **ETA ≈ 02:00 UTC**. Rig limb check running at low priority.

## 22:40 UTC (T+2:35)
- Rig limb check (cast-rig, every 6th frame): arm vs torso / legs / other arm = 0, except f2767 (right arm swept across while
  the wave IK faded in) -> fixed (target held at the wave pose). "Hand inside shovel" flags on every grip frame were traced to
  the probe's normal test on the imported shovel (fist centres measured exactly on the shaft axis); grips judged visually.
- Watched preview v3 f1-300: fixed the black scoop (a leftover second material slot + an unlit soil clump), diggers facing
  away and raising their arms (biped axes measured: corrected), an empty camera slide (f133-155), and the invisible
  boundary line from altitude (now a 4 m glowing ribbon). B16 dig now starts at the set jump (no shovel pop).
- **Preview v4 started 22:37 UTC** (changed ranges only; 207 unchanged frames kept). ETA ≈ 02:40 UTC.

## 23:00 UTC (T+2:55)
- Director message: new SEATING and NATURAL POSTURE rules (verified in CAST_AND_BRIEF.md @2369d772). ESC-004 has no seated
  or kneeling poses (MAIN and the diggers stand, bend at the hips and crouch on their feet), so both are met.
  Deadline about 3 h: the preview now renders every 4th frame first (15 fps coverage, 4 workers, ~5 s/frame → ≈01:10 UTC),
  then the odd frames in between if time allows.
- Fixed since 22:40: fleet ships ×3 with the "1,700 t" stencil and the DA KRAS FILMS logo on the camera side (readable
  ~2 s), new B09 camera, Moon crater relief.

## 23:15 UTC (T+3:10): the client VO landed
- `ESC-004_v201_VO.mp3` (99.24 s, speech ends 98.84 s, from claude/beautiful-ptolemy-c5vrcq @93d117d9). Transcribed with
  faster-whisper (`vo.words.json`): it matches the script (Moon pit + cigarette filters; "manage" for "managed").
- Retimed: `scripts/anchors.py` aligns script words to VO words (286/289 matched) → 31 sentence start/end anchors
  (`ESC-004.anchors.json`) → `pipeline/retime_to_vo.py` warped 234,646 keys. **Frame range now 1–6037** (VO + 1.76 s logo tail).
  Overall 0.876×; sentences B01/B07/B15/B16 play at 0.66–0.72× (brisker dig cycle, ~0.9 s). No Scene Time nodes in the film.
- Captions rebuilt from the VO words (98 chunks); the SFX cues are warped through the same anchors (357 cues).
- The previous preview (script timing) is void. **VO preview started 23:08 UTC**: every 4th frame first (15 fps,
  1510 frames, 4 workers, ~5 s/frame → ≈01:15 UTC), then the in-between frames for 30 fps.
- Could not message the director session (cross-session messaging is not permitted from this session).

## 23:45 UTC (T+3:40): split render
- Director's SPLIT RENDERING protocol (CAST_AND_BRIEF @d05f9ff1): packed VO-timed `ESC-004_v201_60fps.blend` (38.9 MB,
  frames 1–6037), `render_range.sh`, `RENDER_READY.md` pushed. Helpers: R3 (3021–4530) running; R2/R4 could not start, so
  this session renders R1, then R2, then R4 unless a helper has pushed that segment first (checked on the branch).
- Watched the VO-timed frames rendered so far (f1–415 and samples of all four quarters). Fixed and re-packed: the B01
  crane-up was ~3 s of near-static empty wide (now a moving rise with the line racing out and the diggers in frame), and
  the 4 m boundary ribbon flooded the frame at low angles (now 1.5 m, dimmer). The new package renders identically outside
  B01 (frame 3069 new vs old: RMSE 2.7 = JPEG noise), so R3's segment stays valid.
- R1 restarted 23:40 (~5 s/frame → ≈00:45 UTC), then R2 (≈01:50).

## 00:10 UTC Dec 24 (T+4:05)
- Watched R1 f1–481: B01 crane still had a ~2.6 s slow wide over the square, the ribbon flooded the frame at rim level and
  f461–465 cropped MAIN's helmet → camera shortened/descends earlier, ribbon hidden after the "1 km²" beat (f470 script
  time), B02 framing fixed. Package rebuilt (changes only before script f600 = VO f520). R1 restarted 00:05 (≈01:06 UTC).
- No helper segment on the branch yet (R3 is said to be running). Chain: R1 → R2 (≈02:10) → R4, which renders at 15 fps
  if it starts after 02:00 UTC (time limit); `render_range.sh` gained a STEP option.

## 00:25 UTC Dec 24: helper R3 (3021–4530)
- `segments/seg_3021_4530.mkv` pushed (755 frames, 540×960, 30 fps FFV1, `render_range.sh 3021 4530` unchanged, the
  pre-23:45 package; per the 23:45 note it is identical after VO f520). ~2.8 s/frame. **Stored in Git LFS** (132 MB > GitHub's
  100 MB limit; `.gitattributes` now tracks `blender/ESC-004_v201/segments/*.mkv`), so R2/R4 segments will go to LFS too.
- **Faults seen in this range (B09/B10 camera path, needs a fix in the .blend):**
  - f4125: a black frame with only the caption ("SAME MONTH"); f4127 the camera is inside MAIN's body/arm (skin + yellow suit
    filling the frame).
  - f4441: camera clipping a wall/ship (flat grey + orange planes), then **f4443–4507 black (~1.1 s)** with only "+375 BILLION",
    back to the iron-ring shot at f4509. Breaks "no camera in mesh / never an empty black frame" (LESSONS_LEARNED, plan l.39).
  - Spot checks f3403 / f3453 (fleet "862/998 SHIPS") look clean. Mean-luma scan of all 755 frames flagged only the two
    dark runs above.
- helper R3 done

## 00:40 UTC Dec 24 (T+4:35)
- Helper R3 segment pulled (LFS) and its fault notes confirmed and fixed at the source:
  - f4125–4127 camera inside MAIN: the B11 move crossed his body → the look-up stays on the same side.
  - f4441–4507 black: the camera was inside the Earth filter mountain, which should be hidden after it moved to the Moon.
    Root cause: `ranges_visible` merged new visibility keys with earlier ones (set-level + object-level calls) → it now
    replaces them. The same bug left the wall-top lip floating at 360 m before the wall existed (thin line in the B01
    wide), now gone. Also fixed: B02 camera passing through the 5 FT sign (f515–519, lens blocker).
- Package rebuilt and swapped. Re-render queue (this session): R1 frames 199–421 + 495–1510 (≈00:38–01:25), then R3 fix
  range 4101–4530 (spliced into R3), then R2, then R4 (15 fps if after 02:00). Helper R2/R4 still welcome: check segments/.

## 01:25 UTC Dec 24 (T+5:20)
- Watched R1 to f845: the B02 "GIANT WALL" push looked at the berm's shadowed inner face (~2.5 s of a near-black slab)
  and B03 looked up at a featureless slab → both now filmed from the sunlit outer side and from above the berm top (pit,
  diggers and MAIN in frame); berm segments got end caps (a slumped neighbour exposed an open end = black dome).
  Package rebuilt and swapped (R3 check frame unchanged, RMSE 2.7). R1 re-rendering from f701 (≈02:00 UTC).
- Queue after R1: R3 fix 4081–4530 (30 fps, ≈02:20), then R2 and R4 at **15 fps** (every 4th frame) to land near the
  deadline unless a helper pushes them first. The preview will then play R2/R4 at 15 fps (frames repeated) — flagged.

## 01:55 UTC Dec 24 (T+5:50)
- Watched R1 f701–1333 (new package): fixed the B04 push that flew through the order card and an empty-ground wait before
  the first iron course (camera now pulls back and finds the falling course); patch render f1229–1339 running.
- Known limits in R1 (honest list): the B02/B03 berm reads as a plain brown soil wall for ~4 s (lit, growing, slumping,
  but low on detail); the "1 km²" wide is ~1 s of slow drift over the marked square; ~0.4 s of near-empty sky at f1297–1309.
- No helper segments for R2/R4 on the branch yet.

## 02:55 UTC Dec 24 (T+6:50)
- R1 complete (30 fps), R3 fix 4081–4530 done (30 fps; B11 now clean: no camera in MAIN, no black frames), R2 done at
  15 fps (02:49), R4 rendering at 15 fps (≈03:20).
- Director rules (Dec 24) applied: no outlines (none used); CC-BY credit only on the last 2 s; audio SFX 6 dB under VO,
  master peak −6 dBFS, hum/energy beds removed; Earth sky is a cloudless cyan gradient. Hook rule: the opening is MAIN
  digging with a push-in to his face (dynamic, character on screen) — met.
- Watched R2: fixed the dial→pad camera move that cut through the filter mountain and passed the pad edge (f2245–2289);
  patch re-render follows. Accepted: ~0.6 s of sky as the launched ship exits frame (f2433–2453).

## 03:40 UTC Dec 24 (T+7:35)
- The 2:2289 dial→pad patch (f2229–2301, 15 fps) and the B13 reframe patch (f4733–4901, 15 fps: MAIN no longer
  cropped, pole + counter to 1.5 TRILLION read) were rendered and watched.
- R4 complete (03:34, 15 fps, ~4.1 s/frame at 540×960). Watched f4533–6037: the B14 mountain beyond the wall, the B15
  ruler 33→260 m with "MOST OF THE WALL", the B16 Earth yard, "THE NEXT PILE" and MAIN shovelling at the Da Kras sign. No
  new faults.
- Assembling the preview (540×960 30 fps) and 2K (1440×2560) from all segments + captions + mix. **The ~03:05 deadline was
  missed by ~45 min.**

## 03:55 UTC Dec 24 (T+7:50) — DELIVERY FILES PUSHED (internal; nothing sent to the client)
- `ESC-004_v201_preview.mp4`: 540×960, 30 fps, 100.6 s, 45.2 MB, client VO + SFX + captions. Assembled from
  all segments (R1, R3 at 30 fps; R2, R4 + patches at 15 fps, frames doubled).
- `ESC-004_v201_2K.mp4`: 1440×2560, 30 fps (same 15 fps segments upscaled), 89.3 MB (2-pass 6.9 Mb/s; the crf-20
  encode was 146 MB).
- **Watched the assembled preview start to finish** (3 fps contact pages, 0–100.6 s): story order and VO sync hold;
  captions never cover a face; the CC-BY credit appears only on the last ~2 s; hook = MAIN digging + push-in at 0 s.
- Audio: max −5.8 dBFS after AAC (mix master −6.0), mean −25.4 dB; no constant bed.
- Known limits (also in README): R2 (25–50 s) and R4 (75–100 s) are 15 fps in the preview/2K — the packed .blend
  renders all of it at 60 fps; ~0.4 s near-empty sky at 21.7 s; the berm wall is plain for ~4 s (12–16 s); the B11
  Earth yard wide (69–70 s) is fairly empty; one caption brushes the ruler label at ~23 s.
- **The title mismatch stays flagged**: the sheet title "Line Up Every Cigarette Made in One Year" ≠ the script (Moon
  pit + filters). Built to the script.
- Deadline (~03:05) missed by ~50 min.

# ESC-004_v202 (new folder; v201 untouched)

## 09:15 UTC Dec 24: director review of the v201 preview = FAIL; v202 fixes
- Review points: (1) audio peak −5.8 dB, hot 4 kHz; (2) near-empty frames with no subject; (3) long orbit diagram;
  (4) credit strip over the action at the end. Several review timestamps don't match the 100.6 s cut (e.g. the orbit
  diagram is at 41–52 s, not 1:01–1:13; 31.5–33 s is a MAIN close-up), so each point was fixed by content.
- (1) SFX −6 dB more (12 dB under the VO), sample peak −7.5 dBFS. The 4 kHz band of the mix (−40…−44 dB at 3/10/34/60 s)
  equals the raw client VO (−37…−45 dB): it is VO sibilance, so the VO is untouched.
- (2) MAIN added to B02/B03 (berm), B04 (wall), B11 (Earth refill: he shovels onto the new heap), B14/B15 (east wall top,
  then the inner edge over the rising fill). Test stills checked (scratch sheets) before the render.
- (3) B08: three MAIN reaction inserts at the pad cut the diagram into 1.5–2 s pieces.
- (4) The credit strip is gone from the action; a clean 2 s end card is appended.
- Re-render of only the changed ranges at 30 fps: 445–1139, 1245–1591, 2523–3135, 4143–4509, 4951–5701 (1,384 frames).
- Could not message the director session (cross-session send refused: untrusted device). Reported to the user instead.

## 11:05 UTC Dec 24: v202 PREVIEW + 2K DONE (internal; nothing sent to the client)
- Patch renders (30 fps, local CPU, ~4 s/frame): 445–1139 (twice: berm cameras tightened after the first watch),
  1245–1591, 2523–3135, 4143–4509, 4893–4949, 4951–5701 (B13 end + B15 end re-framed after the first watch).
- `ESC-004_v202_preview.mp4`: 540×960 30 fps, 102.6 s (100.6 s film + 2 s end card), 44.4 MB.
  `ESC-004_v202_2K.mp4`: 1440×2560, 62.6 MB. Audio true peak −7.5 dBFS, mean −27.4 dB.
- **Watched the assembled v202 preview start to finish** (3 fps contact pages 0–102.6 s): MAIN in every flagged stretch;
  orbit diagram in 0.5–2 s pieces between three pad reactions; no credit strip over the action; clean end card.
- Package check (factory startup): frames 1–6037, 60 fps, 1080×1920, 0 libraries, 0 unpacked images, VO packed, 39.0 MB.
- Remaining limits are listed in README (15 fps stretches outside the patches, back views in B02–B04, a few
  MAIN-less transitions by design).

# ESC-004_v203 (new folder; v201/v202 untouched)

## 12:50 UTC Dec 24: second director review (of v202) = FAIL; v203 fixes
- Points: near-empty shots (1 km², Earth-in-sky moments, launch end, Moon mountain start, B12 corner, B13 hole); full-screen
  order card + black frame; orbit diagram repeated 5×; ship field without MAIN; long back views (berm, B15).
- Fixes: see README "v203 changes". Framing verified by projecting MAIN into the camera for every 3rd frame of the
  re-staged ranges (3 single marginal frames left) and by test stills.
- Audio unchanged in level (peak −7.5 dBFS); cues adjusted (no space whips at the removed space cuts, fleet thrusters
  run to the Moon cut).
- Rendering patches at 30 fps: 179–377, 521–1657, 2359–2452, 2559–4143, 4639–5075, 5279–5700 (≈1,940 frames, ETA ~15:00).

## 15:10 UTC Dec 24: v203 rendered, watched, assembled (internal; nothing sent to the client)
- Patch renders done (30 fps): 179–519, 521–1657, 2359–2452, 2559–4143, 4639–5075, 5279–5700; redo passes after the
  first watch: the B01→B02 swoop over MAIN (now a cut), ~0.3 s empty sky after the launch (cut moved earlier), the
  hero-ship flame (smaller), the pad profile framing, and one camera-flip frame (f4869, solver fixed, spike scan clean).
- Watched the full v203 preview (3 fps contact pages, 0–102.6 s) plus every patch range at 10–15 fps.
- `ESC-004_v203_preview.mp4` (540×960, 102.6 s) and `ESC-004_v203_2K.mp4` (1440×2560, ≤95 MB); audio true peak −7.5 dBFS.
- Package: `ESC-004_v203_60fps.blend` 38.9 MB, frames 1–6037, 60 fps.
- Director messages from this session are still refused (untrusted device); reported to the user.

# ESC-004_v204 (new folder; earlier versions untouched)

## 15:45 UTC Dec 24: third director review (of v203) = FAIL; v204 fixes
- See README "v204 changes". Framing check over the re-staged ranges: only the intended object shots (dial, chute) and
  1–2 edge frames fail. Re-rendering 8 ranges at 30 fps (~1,570 frames).

## 01:30 UTC Dec 25: v204 rendered, watched, assembled (internal; nothing sent to the client)
- Patch renders (30 fps, local CPU): 1431–1499, 1501–1869, 1899–2309, 2311–2359, 2559–3133, 3647–4050, 4143–4509,
  4733–4951, 4953–5073, 5075–5700, 5701–5873.
- First full watch of the v204 assembly found three shots still weak (MAIN small): B13 at the pole (1:19–1:22), the pit
  wide after it (1:22.7–1:24.3) and the B16 opening (1:35–1:37). All three re-staged and re-rendered. The first try at the
  pit wide put MAIN off the left edge; the framing check caught it and it was re-aimed (check now 0 failures).
  One stale preview frame (5075, old pit wide) was re-rendered so the cut into "300 trillion left" is clean.
- **Watched the assembled v204 preview start to finish** (3 fps contact pages 0–102.6 s), then 1:14–1:28 at 6 fps and
  the 1:24 cut frame by frame. Every point of the third review is addressed; object shots without MAIN are ≤1.5 s.
- `ESC-004_v204_preview.mp4`: 540×960 30 fps, 102.6 s, 42.7 MB. `ESC-004_v204_2K.mp4`: 1440×2560, 60.7 MB.
  Audio true peak −7.5 dBFS (unchanged mix).
- Package check (factory startup): frames 1–6037, 60 fps, 1080×1920, Cycles, 0 libraries, 0 unpacked images, VO packed,
  38.9 MB. Camera spike scan: none.
- Director messages from this session are still refused (untrusted device); reported to the user.
- Known limit (unchanged from v203): the wall-rise wide at 0:22–0:25.7 keeps MAIN small for scale (not in the review list).

## 02:20 UTC Dec 25: fourth director review (of v204) = FAIL; v205 fixes
- Review: (1) grey/silver hair through the helmet in the red-wall shots (~1:20–1:23); (2) MAIN frozen front-on, arms
  down in the holds at ~0:16.75–0:19, 0:21–0:25, 0:45–0:50, 1:22–1:27, 1:28–1:31. "Keep the same shots; just animate him."
- Fixes: see README "v205 changes". Hair: the sheen, not the glass, read grey (diagnostic with the helmet hidden); matte,
  low-specular hair keyed for script frames 5330–5639 only. Acting: shrugs, points, head shakes, "whoa" spreads and a fist pump.

## 04:55 UTC Dec 25: v205 rendered, watched, assembled (internal; nothing sent to the client)
- Patch renders (30 fps, local CPU): 997–1153, 1327–1505, 2817–2975, 4729–5467. Base: v201–v204 segments.
- Test stills first: the first shrugs were near-T-poses (targets too far) and were rebuilt with bent arms. After the range
  render the FULL fist pump crossed his chest (elbow out sideways); its IK pole was lowered and 4885–4965 re-rendered.
- Hair stills at 4885/4923: dark brown. Range pages (every 2nd–4th frame) for all four ranges: gestures fade in and out
  without pops or clipping; the head shake at 1:29 reads frame by frame.
- **Watched the assembled v205 preview start to finish** (3 fps contact pages 0–102.6 s): seams clean, no stale frames.
- `ESC-004_v205_preview.mp4`: 540×960 30 fps, 102.6 s, 42.8 MB. `ESC-004_v205_2K.mp4`: 1440×2560, 60.9 MB (≤95 MB).
  Audio true peak −7.5 dBFS (unchanged mix).
- Package check (factory startup): frames 1–6037, 60 fps, 1080×1920, Cycles, 0 libraries, 0 unpacked images, VO packed,
  camera FilmCam, 38.9 MB. Camera spike scan: none.
- Director messages from this session are still refused (untrusted device); reported to the user.

## 18:40 UTC Dec 28: client rule (no end card, small credit line) → v206 (internal; nothing sent to the client)
- Director message (Dec 28): no logo card, no end card, no 'DA KRAS FILMS' title, ever; the film ends on the final
  action shot with ONE small CC-BY line (0.008×H, white 55%, soft shadow, ~60 px from the bottom) over its last 2 s.
  Also read the updated `blender/briefs/MASTER_CHECKLIST.md` (branch claude/beautiful-ptolemy-c5vrcq).
- v206 = v205 re-composited: end card removed, credit line over 98.62–100.62 s (`scripts/credit.py`). No 3D re-render.
- Checked in the 2K: credit absent at 98.4 s, present from 98.62 s to the end; one line, 15 px at 1920 scale.
- **Watched the full v206 preview at 4 fps** (contact pages 0–100.6 s): ends on MAIN shovelling, camera moving.
- `ESC-004_v206_preview.mp4`: 540×960 30 fps, 100.6 s, 42.8 MB. `ESC-004_v206_2K.mp4`: 1440×2560, 60.8 MB.
  Audio true peak −7.5 dBFS.
- Package check (factory startup) on the repackaged `ESC-004_v206_60fps.blend`: frames 1–6037, 60 fps, 1080×1920,
  Cycles, 0 libraries, 0 unpacked images, VO packed (`ESC-004_v206_VO.mp3`), camera FilmCam, 38.9 MB.
- Farm overlay command in RENDER_READY tested on a 1080×1920 stand-in render (credit only in the last 2 s).
- Checklist notes: the in-world DA KRAS FILMS yard sign and ship livery are kept (set dressing, not a title card); flag
  for the director if the rule covers those too. MAIN's hair reads dark brown, not near-black, in the red-wall shots.

## 00:35 UTC Dec 29: director full audit + Dec 28 highlight/story-order rules → v207 (internal; nothing sent to the client)
- Inputs: the director's full audit (fix everything in one version), the Dec 28 rules (no logo or end card; highlights =
  the subject's own outline glowing only while the VO names it, no rings; nothing shown before the VO introduces it) and
  `blender/briefs/MASTER_CHECKLIST.md`.
- Fixes (details in README "v207 changes"):
  - Story order: no shovel before "a shovel" (it pops into his hand at s205), MAIN holds it while the area is marked,
    digging starts on "now start digging" (s512). The diggers follow the same order.
  - Flat HUD titles removed. The numbers live on the in-world yard board (0→300 TRILLION, +375 BILLION) and the dial.
  - DA KRAS FILMS yard sign and ship logos removed. No end card; ends on MAIN shovelling with the CC-BY line over 2 s.
  - Moon: black sky with stars and Earth; regolith on the wall top; MAIN in a white spacesuit (gloves, boots, chest pack,
    backpack, bubble helmet, face visible) on every Moon shot, tee/chinos only on Earth.
  - Reframed tiny/empty shots (over-the-shoulder slump, wall close-ups, pad look-back, closer wall top); static
    stretches (0:44.5–0:52, 1:24.5–1:27.75, 1:31.25–1:32.25) broken into ≤2 s beats with gestures and camera moves.
  - Found in the watch: a whip through ~0.4 s of empty black sky at 1:08.4 → now a hard cut to MAIN + Earth;
    output frames 4091–4149 re-rendered.
- Renders (local CPU, standing approval): full 30 fps re-render 19:44–23:58 UTC, then the 1:08.4 range.
- **Watched the full v207 preview start to finish at 4 fps** (contact pages 0–100.6 s) plus the fixed range at 8 fps:
  no flat titles, no logos, no rings, MAIN present in every shot longer than 1.5 s, credit line only in the last 2 s.
- `ESC-004_v207_preview.mp4`: 540×960 30 fps, 100.6 s, 43.6 MB. `ESC-004_v207_2K.mp4`: 1440×2560, 62.4 MB (≤95 MB).
  Audio peak −7.3 dBFS.
- Package check (factory startup): frames 1–6037, 60 fps, 1080×1920, Cycles, 0 libraries, 0 unpacked images, VO packed
  (`ESC-004_v207_VO.mp3`), camera FilmCam, 49.6 MB. Camera spike scan: none.
- Known/accepted: FRAMECHECK flags script 130–229 (the slide along the diggers, MAIN far; unchanged camera). The
  Earth–Moon diagram at 0:41 keeps its thin orbit line (a diagram line, not a highlight ring); flag if the rule covers it.
  Brief note: MAIN wears the spacesuit on the Moon per the audit; the brief's mustard tee/chinos are kept on Earth.
- Render segments are not pushed (repo near its GitHub size quota).
