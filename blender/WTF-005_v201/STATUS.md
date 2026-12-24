# WTF-005_v201 "Scientists Found a Creature That Gives Birth by Exploding": build status log
Branch `claude/wtf-005-v201`. Nothing has been sent to the client. No paid renders.

## 00:15 UTC Dec 24 (T+0:50)
- Read CLAUDE.md, LESSONS_LEARNED, the sheet brief, the batch3_nl cast brief (split rendering protocol).
- VO `blender/director/vo/WTF-005_VO.mp3` transcribed (faster-whisper small.en): 82 words, 0.00–28.10 s, **matches the script word for word**.
- Director plan written and audited (pass 2 = PASS): `blender/director/plans/WTF-005_PLAN.md`. Creature = Volvox.
  MAIN = the lead scientist (on screen in 4 lab shots, ≈ 34 % incl. the monitor feed shots), standing the whole film (no seats, no kneeling).
- Built (`scripts/build.py` + `lab.py`, `volvox.py`, `mperf.py`, `camera.py`; rebuild ≈ 25 s): bright teal lab (own bench, Sketchfab CC-BY
  microscope/cabinets/back bench/petri dishes, glassware), MAIN rig extracted from the SUR-001 package (C27/C32 hair fix, hair darkened),
  micro world (cyan water dome, drifting colonies, motes; mother → 8 daughters → granddaughters, translucent gel shells + somatic cells,
  8-petal rupture via a keyed tear threshold + rim flare + cell bands), rings + tags (MOTHER cyan / BABY yellow / GRANDBABY magenta),
  monitor feed = three stills rendered from the micro world (nested, crowding, GRANDMA), card flip on "grandmother".
- Test sheets (4 rounds) fixed: square light glints in the shells (disk lights), washed tags (saturated plates, tags float in front of
  the mother's shell), faint granddaughters (darker/denser), lens-blocking flask in S4, stretched straight arms (MAIN closer to the bench),
  S10 profile face (head turned to camera, jaw-bone laugh keys; face shape keys are only mm-scale), grey hair, package 99 MB → 27.8 MB
  (SUR-001 scene and cast that came along with the rig file removed).
- Split render per protocol: `render_range.sh` + `RENDER_READY.md`. Range 1 rendering here.

## 00:55 UTC (T+1:30)
- Motion proxy (270×480, every 4th frame) watched for f437–1740 and fixed: S3 static 3.5 s hold → push-in to the baby with readable
  1→2→4→8 division (bright dividing cells); S6 nearly static with the monitor off-frame → progressive lean, face visible, feed in frame;
  S10 punchline off-screen (the MOTHER→GRANDMA swap happened on a monitor out of frame, and a rotating card showed the black bezel) →
  MAIN + monitor framed together, hard swap + 4 % pop.
- Limb check (arms/hands vs torso/head/legs, arm vs arm, hands vs bench top/monitor; every 4th frame, in frustum): **0 hits** (`checks/limb_Main.json`).
- Style gate: raw lab frames fail (too bright/grey), micro frames 4/5. The per-shot grade in `scripts/assemble.sh` passes 4–5/5 on both.
- Split render: range 1 here (~13 s/frame), range 2 helper (started 00:48, ~17 s/frame), range 3 helper (started 00:51),
  range 4 here after range 1. ETA all segments ≈ 02:15 UTC, then assemble, watch every frame, 2K.
