# ESC-002_v201 "Turn One Year of Steel Into a 1 cm Wire": build status log

## 20:20 UTC, Dec 23 (T+0:15)
- Read CLAUDE.md, LESSONS_LEARNED, PRODUCTION_RULES, sheet_dec23 BRIEF + SCRIPTS (ESC-002), batch3_nl CAST_AND_BRIEF.
- Director plan written and audited (pass 2 = PASS): `blender/director/plans/ESC002_SteelWire_PLAN.md`
  (52.0 s, f1–3120; MAIN on screen ~62%, close-ups ~48%; logo on the spool flange 22.6–25.0 s and 50.5–52.0 s).
- No VO yet: timed from the script (2.7 words/s + 0.4 s per sentence break), see TIMING.md. Retime with
  `pipeline/retime_to_vo.py` when `blender/director/vo/ESC-002_VO.mp3` lands.
- Container had no Blender: installed 5.2.2 at /opt/blender. MAIN (Tripo 01a29ec3) extracted from the packed C27 file
  (`scripts/extract_rig.py`: animation cleared, IK/HandRot constraints stripped, rig helper constraints kept).
- C32 v201 pipeline fetched (hlib/char/hairfix/camera/devices/captions/mix_sfx/queue_render). Poly Haven CC0 assets fetched
  (foundry + stadium + sky HDRIs, metal/concrete textures, pliers, tape, tool chest, shelves, crate, lamp, cart, gloves, barrel).
- Next: sets (mill, wire die, orbit/Earth, stadium + pitch, bench), then the film script. No render timing yet.
