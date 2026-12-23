# LoadedGloves_v201 (C33): build status log

## 12:45 UTC, Dec 23 (T+0:15)
- Read CLAUDE.md, LESSONS_LEARNED, CAST_AND_BRIEF (batch3_nl), HQ_V2_BRIEF, the C33 brief + VO (47.07 s, 142 words).
- Director plan written and audited (pass 2 = PASS): `blender/director/plans/LoadedGloves_PLAN.md` (13 shots, f1–2825, ~58% close-ups,
  MAIN = the father, ~39% screen share).
- C27 pipeline fetched (gh api raw) + C32 v201 hair/skin fix; MAIN rig extracted from the packed C27 file.
- Blender 5.2.2 was missing in this container: installed to /opt/blender.
- claude/cast-nl-rigs does not exist yet. YOUNG + SECOND GLBs downloaded from their existing exports (no Tripo credits spent).
  Sets + MAIN shots first; boxers rigged when the cast rigs land, or here with a simplified rig (hands are inside gloves).
- No render timing measured yet.

## 13:50 UTC (T+1:20)
- Supporting cast rigged here (claude/cast-nl-rigs still absent): `scripts/autorig.py` fits MAIN's Mixamo skeleton to each Tripo GLB
  (slab-centroid joints, MAIN's bone rolls, bone-heat weights, 0 unweighted verts) for YOUNG (son), SECOND (cheater, hoodie recoloured
  maroon), OLDER (trainer). Pose tests: guard / jab / arms-up deform cleanly. No Tripo credits spent (existing exports only).
- Sets (`scripts/set.py`): arena (teal plaster walls, navy ceiling + beams, 96 tribune units, light truss with 8 spot panels), the ring
  (Sketchfab CC-BY, restyled: blue canvas, red/white/blue ropes, red/blue corner pads, DA KRAS FILMS logo on the skirt), officials'
  table (lamp, magnifier on a stand, COMMISSION EXHIBIT A tag), aqua nowhere stage (#B8D8E0 -> #2CD3D9 screen-space glow, turntable),
  jail cell (teal plaster, bars, cot with mattress/blanket/pillow, glove hook).
- Film (`film.py` -> `devices.py` -> `camera.py`, rebuilds in ~40 s): all 13 shots staged to the VO; gloves Child Of the hand bones;
  MAIN face beats (22 keys) + blinks; bruise bloom; sweat spray; dent shape key for the squeeze; ghost "normal" glove; half-shell
  cutaway with the plaster wrap hardening; BANNED stamp; vision-blur POV; compositor outlines + NL-K grade.
- Two test sheets (40 frames each) found and fixed: overexposure, glTF quaternion rotation ignoring my prop rotations (table glove
  upright through the magnifier arm, turntable not spinning), the ghost inheriting the turntable animation, cameras inside the son's
  gloves / head (one black frame f680), mirrored BANNED, stool visible outside its shots, cell shots blocked by bars, floating cuffs.
- Still to do: crowd in the stands, 3rd test sheet, then the preview render. No preview s/frame measured yet.
