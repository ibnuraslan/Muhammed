# ESC-005_v201 "One Year's Airline Passengers in One Line": build status log

## 20:20 UTC, Dec 23 (T+0:15)
- Read CLAUDE.md, LESSONS_LEARNED, PRODUCTION_RULES, STYLE_ANIMATED, sheet_dec23 BRIEF + SCRIPTS (ESC-005), batch3_nl CAST_AND_BRIEF.
- Director plan written and audited (pass 2 = PASS): `blender/director/plans/ESC005_OneLine_PLAN.md` (31 beats, f1–4270, MAIN ≈85%).
  Corrected by the build session: MAIN keeps his fixed costume (mustard tee, off-white chinos), not the orange tee the plan proposed.
- No VO yet: timed from the script (TIMING.md). Retime when ESC-005_VO.mp3 lands.
- Blender 5.2.2 installed in the container. MAIN rig extracted from the packed C27 file (animation/constraints cleared, recentred).
  WOMAN/OLDER/SECOND rigs (cast-nl-rigs, READY) fetched for the queue crowd as baked, posed, recoloured instances.
- Assets fetched: Sketchfab CC-BY (airliner, Earth, sailboat, bicycle, conveyor, 3 suitcases, stroller) + Poly Haven CC0
  (marble, floor tiles, plaster, 2 potted plants, trash can, armchair, sky HDRI).
- Next: set + crowd + counters, then the film script. No render timing measured yet.

## 20:45 UTC (T+0:40)
- Rig work: MAIN extracted with his helper constraints (twist/shoulder/arm-swing) kept; new planted-foot leg IK
  (`scripts/main_char.py`): feet locked in stance (max 4.5 mm drift measured over a 3 m walk), knee pole angles solved per leg
  (L 135°, R 0°), turn-on-the-spot with two steps (no slide-turns), treadmill walk for the turning globe (globe spin matched
  to the stance speed, 0.88 m/s). DA KRAS FILMS printed on his chest (UV projected from the rest pose, moves with the shirt).
- Crowd: 27 baked static variants of WOMAN/OLDER/SECOND (2 poses × 3 shirt colours, near + far LOD), instanced with
  Geometry Nodes along the queue path (312 near in the hall, 3,600+ far to the horizon, near-LOD again at the tail).
  Five more RIGGED passengers (cast_nl) step up one slot per second and walk through the arch (crossings f1264–1504).
- Set (`scripts/set.py`): bright teal terrazzo hall, glass wall onto the apron, checkpoint (arch with pass light, x-ray belts
  + trays, flap barrier, green button), counter tower (double-sided), stanchion serpentine, open hangar doors, road + verge
  + trees to the horizon, 100-gate concourse, globe stage (CC-BY Earth) with its own gradient sky.
- Film (`scripts/film.py` → `acting.py` → `camera.py`, rebuilds in ~1 min): 31 beats from the plan, one camera in
  8 PCHIP segments, joins hidden in fast pans to sky (max pan 30°/frame), counters as flap-spin text states.
- Blocking pass rendering now (216 px wide, every 10th frame, ~5 s/frame/worker, 2 workers): ETA ≈ 21:10 UTC.
