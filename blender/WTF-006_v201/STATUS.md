# WTF-006_v201 "Doctors Found 30 Keys and 2 Magnets Inside One Man's Stomach": build status log
Branch `claude/wtf-006-v201`. Nothing has been sent to the client. No paid renders.

## 00:20 UTC Dec 24 (T+1:00)
- Read CLAUDE.md, LESSONS_LEARNED, PRODUCTION_RULES, STYLE_ANIMATED, FINAL_PACKAGES, the sheet brief + batch3_nl CAST_AND_BRIEF (split rendering).
- VO checked: transcript (faster-whisper small.en) matches the WTF_SCRIPTS.md text word for word, 0.00–25.96 s. Built to the VO (no retime).
- Director plan: `blender/director/plans/WTF-006_PLAN.md` (audited, pass 2). Deviations, each for a written rule:
  - the plan's see-through **glass bust** → a **solid midline cross-section** of MAIN (LESSONS 2.13: no see-through/x-ray versions of solid
    things); the cut faces read as solid peach caps, the oesophagus/stomach are cut open, the camera never enters a mesh;
  - whip pans → two **monitor portals** (as SUR-001): the camera pushes into the X-ray monitor, which shows the matching stage still;
  - WOMAN endoscopist → **SECOND** (scrubs) and **OLDER** (doctor) from the SUR-001 cast (already in scrubs, caps, gloves); no scope handle grip
    (fewest hand contacts); the tee stays down (no rolled-up shirt);
  - C-arm → the OR's mobile scanner gantry (an X-ray CT) glides over his abdomen.
- MAIN = the patient (lead): live in the OR f1–366 and f1217–1640 (≈ 60% of the film), his own body is the cross-section f367–1216.
- Base: SUR-001 v201's packed OR set + cast (`scripts/clean.py` strips the SUR story). New: keys (3 procedural key types, brass/silver/nickel),
  disc magnets, the swollen belly (Warp on body + tee after the armature), X-ray + endoscope monitor images (`scripts/xray.py`), the stage
  (`scripts/stage.py`), the scope + forceps + the grab, the tray payoff (3×10 keys + 2 magnets + logo on the towel), highlight rings,
  the dashed incision line, acting (`perf.py`), one camera with 2 portals (`camera.py`). Rebuild: `scripts/build.sh` (~1.5 min).
- Test sheets (6 rounds) fixed: camera inside the gantry shell (gantry now parks back by f186), hand on the belly (palm flat, fingers across),
  SUR's old packed portal images (removed and re-rendered), OLDER cropped to a torso over the tray (macro now overhead, OLDER stands back),
  the end shot inside the surgical light, a fist-like thumbs-up (dropped: the hand stays on his flat belly), black frames.
- Packed `WTF-006_v201_60fps.blend` 88.4 MB. Split render kit: `render_range.sh`, `RENDER_READY.md`. Captions (30 chunks) + SFX mix
  (CC0 Freesound, visible sources only) ready: `scripts/captions.py`, `scripts/mix_sfx.py`, `scripts/assemble_segments.sh`.
- Limb checks on the packed file (arm/hand vs torso/head/legs, L vs R arm, body/hands vs tray, towel, table pads; every 4th frame, in-frustum): **MAIN 0, OLDER 0, SECOND 0** (`checks/limb_*.json`) after lifting MAIN's legs 2.5° + (his heels sank 3.7 cm into the leg pad).
- **Range 1 (f1–409) rendering here since 00:14 UTC.** Ranges 2–4 open for helpers (RENDER_READY.md).

## 00:26 UTC (T+1:00)
- Measured preview speed alone on this 4-core box: ~10 s/frame (OR), ~8.5 s/frame (stage); persistent data and motion blur don't change it.
- Three helper sessions created for ranges 2–4 ("WTF-006 split render helper: …"), but their start was refused for a session limit (pending).
  So this session renders everything itself, in the order 1, 4, 3, 2 (`segments/queue.sh`).
  820 frames × ~9.5 s ≈ 2 h 05 → **all segments ≈ 02:35 UTC**, then assemble (VO + SFX + captions), watch every frame, 2K.

## 00:55 UTC
- Range 1 done at ~7.3 s/frame; watched it (hook + scan, X-ray monitor + ring, OLDER, push into the monitor onto the stage): no faults found.
- Local speed makes helpers unnecessary (all ranges ≈ 02:10 UTC), so the three pending helper sessions were archived (no duplicate renders).

## 02:05 UTC
- 00:56: the render queue process died with no error (when a scheduled check fired); restarted 01:20 as a tracked job (lost ~25 min).
- Range 4 watched → fixed and rebuilt (packed file updated, 88.4 MB; ranges 1–3 frames unchanged):
  - the camera swung low over MAIN out of the monitor (blurred body filling the frame, f1279–1287) → slow pull-back via his left to a wide from
    the foot end, then onto OLDER and the tray;
  - the overhead tray macro showed OLDER's legs/torso without his head (f1327–1399) → OLDER moved to the tray's far side (−X, facing it),
    macro is straight overhead (tray, keys, magnets, logo only); his presenting hand removed (no hover over the keys);
  - the green "no incision" ring was parented to the bone before its transform updated (it sat at the world origin) → fixed, it reads.
  Frames 1231–1571 deleted; they re-render after ranges 3 and 2. ETA all frames ≈ 03:20 UTC (about 15–20 min past the 4-hour mark).

## 02:45 UTC: director rules (all films)
- Outlines: only the plan's named highlights (mass ring on the X-ray, tip/forceps cyan rings, pile ring, ulcer rings, tray row/magnet pings,
  green belly ring), each only on its word; no rim/outline on people. Sky: the stage cyc is a plain aqua gradient, no clouds.
- Credit line moved off the film onto a 2 s aqua end card (assemble_segments.sh). Mix peak capped at −6.4 dBFS; SFX sit ≥ 6 dB under the VO.
- Range 3 watched: clean. Range 2 rendering, then f1231–1571 again.

## 03:00 UTC: client hook rule
- Opening restaged: f1–150 is a dynamic push-in on MAIN (swollen belly, scanner sweeping), his face on "discovered", OLDER reacts (f170–290),
  then a ≤1.3 s insert into the X-ray (ring on the mass) and the portal; the X-ray is no longer a ~3 s hold. Camera kept outside the scanner
  shell (frustum check: 0 frames inside).
- Ranges 2 and 3 done (segments pushed). Range-4 redo (f1231–1571) running, then f1–365 re-render.
  **ETA all frames ≈ 03:50 UTC**, preview assembled + watched ≈ 04:05 UTC (≈ 40 min past the 4-hour mark, because of the late hook rule
  and the fixes from watching range 4).

## 04:30 UTC: preview watched, package final
- All 4 segments rendered here (f1–365 and f1231–1571 re-rendered after the hook rule and the range-4 fixes). Assembled with the VO, SFX,
  captions and the 2 s credit end card: `review/WTF-006_v201_preview_540.mp4`. **Watched every frame** (881 frames, 30 fps): no faults
  found; notes: the scanner shell fills ~1 s of the push-in (belly + hand stay the subject), the grab macro holds ~1.8 s with slow motion.
- 2K: `review/WTF-006_v201_2K_1440.mp4` (40 MB). Style gate PASS 4/5. Render check PASS (3 full-res frames from the packed file).
- Finished ≈ 65 min past the 4-hour mark (late client hook rule + the range-4 fixes + a dead render process at 00:56).
