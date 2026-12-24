# WTF-004_v201 "A Seed Actually Sprouted Inside His Eye": build status log

## 22:55 UTC Dec 23 (T+0): start
- Read CLAUDE.md, LESSONS_LEARNED, PRODUCTION_RULES, sheet_dec23/BRIEF.md, batch3_nl/CAST_AND_BRIEF.md (incl. SPLIT RENDERING).
- VO `blender/director/vo/WTF-004_VO.mp3` (32.68 s) transcribed with faster-whisper (`WTF-004_v201_VO.words.json`):
  it matches the WTF-004 script word for word ("...a 3 millimeter root into the tissue covering his eyeball", last word ends 32.46 s).
- Director plan run first: `blender/director/plans/WTF-004_PLAN.md` (pass 1 failed, pass 2 PASS on all tests).

## 00:00 UTC Dec 24 (T+1:05): preview build final, RENDER READY
- Base: the packed C25 CantBlink v201 file (MAIN + WOMAN rigs, exam room, bedroom, eye macro); C25 story stripped
  (`scripts/base.py`), new CC0 Poly Haven riverbank (shrubs, ferns, grass, mossy rocks, riverbank HDRI, water, far bank).
- Performance + macro + devices (`scripts/anim.py`), camera + compositor + grade (`scripts/camera_grade.py`). Built to the VO from frame 1.
- Cast: MAIN = the fisherman/patient (lead, on screen in 10 of 15 shots; his eye carries the macro shots), WOMAN = the doctor
  (the VO says "she"), white top.
- Deviations from the plan (simplified for the 4 h deadline, VO still shown literally):
  jetty -> grassy riverbank; slit lamp -> penlight exam; swab eversion -> the lid opens wide; anaesthetic drop dropped;
  MAIN stays lying in bed (hand to his forehead) instead of sitting up; ending = pull back to the healed eye blinking.
- 4 test sheets watched and fixed (rod/branch bound before the root was keyed, boulders blocking the lens, calendar behind the wall,
  MAIN out of frame in the clinic, blank eye chart, root across the cornea, cluttered ruler, pressed hand on the face).
- Packed file 89 MB (tree swapped for scaled CC0 shrubs to fit < 95 MB). 4 spp checked equal to 6 spp at preview size.
- Measured from the packed file, 4 threads: 8–10 s/frame river, 14–16 s clinic, 13 s eye macro. 1005 preview frames.
- Split render: see RENDER_READY.md. This session renders range 1–503 now (ETA ~00:40 UTC).
- Captions (34 chunks, fixed style), SFX mix (29 cues on visible actions + river / room beds) and the CC-BY credit line are ready.

## 00:13 UTC (T+1:40)
- Watching range 1 frames from the PACKED file showed the river with the hospital HDRI: package.py wrote both HDRIs to the same temp
  name. Fixed (unique names), re-packaged (90.7 MB), verified 5 frames rendered from the package (river, pain beat, wide, calendar, clinic).
- Pain beat: the palm now covers the eye only f48-66, then drops, so his face reads.
- No helper segments on the branch yet. This session renders range 1 now, then queues 1509-2010, 1007-1507, 505-1005 (skipping any range a helper pushes).

## 00:59 UTC (T+2:05)
- No helper sessions are available (a helper session I tried to start was refused by the account session limit and archived),
  so this session renders all four ranges with two 2-thread workers (~7 frames/min). Preview vignette blur switched to Fast Gaussian (same look, ~6 s/frame cheaper).
- Watched f1-271 and f1509-1703: the pour shot (f145-262) hid his face behind his arm and the bottle, and the stream was invisible.
  Re-staged: bottle above his eye from a low front-left camera, light-blue stream onto the eye. Re-packaged (only S3 changed);
  f145-262 will be re-rendered and spliced into segment 1-503. ETA all frames ~02:45 UTC.

## 01:50 UTC (T+2:55)
- Watched f145-243 (re-staged pour: face visible, stream onto the eye) and f263-447, f1705-1871 (rinse macro, ruler + 3 mm reveal: OK).
- Fixed and re-packaged: S5 "thought nothing more of it" (open-palm shrug from the bright angle instead of a fist wave over the dark
  overhang); bottle cap now off while pouring. Ranges f145-435 are re-rendered from the final package.
- Progress: 472 / 1005 preview frames (range 4 nearly done, range 3 at 52/251, range 2 starts next). Measured ~7 frames/min with
  2-3 local workers. ETA all frames ~03:15 UTC, then join, mix, captions, watch every frame, 2K. About 30 min past the 4-hour target.

## 02:35 UTC (T+3:40)
- Watched f505-611 (calendar, bed), f1007-1105 (POV chart, penlight two-shot) and f1873-2009 (ending): fixed the mirrored month name on
  the back of the flipping calendar pages and the 0.3 s empty tilt to the pillows (hard cut to MAIN at f575). Re-packaged; verified the
  file is identical to the rendered frames from f596 on (camera / rig < 1 mm).
- Segment 1509-2010 pushed. Range 1 is being re-rendered for the cap fix (f145-261). The two queue workers were stopped by the 2 h
  background limit; restarted (they resume from the frames on disk). Remaining ~425 preview frames, ETA ~03:45 UTC, then assembly.

## 02:56 UTC (T+4:01): deadline reached, not finished yet
- Watched f361-459 from the re-rendered range: the open-palm shrug flung his LEFT arm up over his head (f387-397) and the recast shot
  ended on ~0.4 s of empty water. Fixed (no shrug hand move: shoulders + face only; recast = wide with MAIN, rod, line, bobber),
  re-packaged, f365-473 re-rendering. Watched f595-633 (bed) and f761-793 (clinic squint): OK.
- Remaining ~300 preview frames on 4 local processes; ETA all frames ~03:40 UTC, then join, VO/SFX/captions, watch every frame, 2K, push.
- The preview is NOT delivered yet; nothing is approved until the full moving preview has been watched.

## 04:12 UTC (T+5:17): preview DONE and watched
- All 4 segments rendered here (no helper sessions were available), joined losslessly (1005 frames, 33.5 s), VO + 29 SFX cues +
  river/room beds, 34 caption chunks (fixed style), CC-BY credit line 23.5-28.5 s only, assembly grade.
- Watched EVERY frame of the assembled preview (14 contact pages, 72 frames each). Found and fixed one more fault: the POV shot opened
  with ~0.5 s of black (camera inside MAIN's head, f865-895) -> camera 30 cm in front of his eyes; f865-1017 re-rendered, re-assembled,
  that range watched again. Frame scan: no black/empty frames (the only low-mean frames are the two river wides, which have a dark
  canopy at the top but MAIN, rod, water and grass are bright).
- style_check on the final preview: PASS 5/5 (checks/style_check.txt). limb_check: only expected contacts (fist on the bottle, legs
  under the blanket, seated hands resting on the thighs, out of frame).
- Delivered: WTF-004_v201_preview.mp4 (540x960 30 fps), WTF-004_v201_2K.mp4 (1440x2560, 78 MB), packed WTF-004_v201_60fps.blend
  (90.7 MB, matches the watched preview), segments/ (lossless). Nothing sent to the client.
- Known soft points (not faults): S10 the doctor's penlight hand is held toward him from ~40 cm (reads as examining, not a close
  slit-lamp exam); the river wides have a darker canopy at the top; plan deviations listed at T+1:05.
- Process notes for LESSONS: (1) package.py wrote every HDRI to one temp name -> wrong sky in the package; always render a test frame
  from the PACKAGE before splitting. (2) A POV camera at the eye point sits inside the head mesh -> black frames. (3) Background
  queue jobs die at the 2 h background limit; restart them (range_render skips finished frames).

## 04:20 UTC: director rules (messages of 02:38 / 02:51, read after delivery)
- Credit line moved to the last 2 s only (31.5-33.5 s); preview + 2K re-assembled (video frames unchanged, checked).
- Audio: mix peak -6.3 dB, SFX cues 15+ dB under the VO, beds at -33..-37 dB, silent tail: compliant.
- Outlines: only the plan's highlight devices on the seed / root / bark / needle; none on people: compliant.
- Hook: frame 1 = MAIN mid-action on the riverbank, camera pushing in, branch strikes on "struck" (f42): compliant.
- NOT compliant: "aqua no-cloud sky". The river shots use the Monbachtal riverbank HDRI (forest with a pale, partly cloudy sky
  through the trees). Fixing it means a new sky on the world and re-rendering the river ranges (f1-262, f364-474, ~185 preview
  frames, ~30 min here). Left for the director's call.
