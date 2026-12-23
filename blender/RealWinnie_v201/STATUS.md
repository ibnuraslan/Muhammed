# RealWinnie_v201 (C28, Batch 3 next-level rebuild): build status log

## 12:45 UTC, Dec 23 (T+0:15)
- Read CLAUDE.md, LESSONS_LEARNED, PRODUCTION_RULES, STYLE_ANIMATED, FINAL_PACKAGES, batch3_nl/CAST_AND_BRIEF, the C28 brief (IP NOTE: no Disney Pooh design).
- Director plan written and audited (pass 2 = PASS): `blender/director/plans/RealWinnie_v201_PLAN.md` (14 beats, f1–2760, MAIN 38 % screen share, ~68 % close-ups).
- Blender 5.2.2 installed. MAIN (Grafter) rig extracted from the packed C27 v201 file (animation and IK cleared, helper constraints kept).
- OLDER (hunter) GLB pulled from the existing Tripo export task (no credits spent); cast_nl rigs branch not yet available, so OLDER got the
  quick landmark rig from C28 v101 (`rig_char.py`, 0 unweighted vertices). Bear (WildMesh 3D, CC-BY, with its action library) and the v101 set assets
  are reused from the v101 packed file.
- Next: sets, then the film script. No render timing measured yet.

## 13:10 UTC (T+0:40)
- Assets: 19 Sketchfab CC-BY models via the Objaverse mirror (station, tents, crates, suitcases, iron fence, officer cap, bed, window,
  chair, desk lamp, inkwell, books, flag pole, lamp post, teddy pair...) + 32 Poly Haven CC0 items (5 HDRIs, 13 texture sets, 14 models).
- `scripts/set.py` builds the 7 sets side by side in 23 s (snowy pine forest, White River platform + locomotive + station, camp road with
  tents and flag, dock + troopship + gangway + bollards + logo crate, zoo gate + rail + enclosure, teal bedroom, sunlit study). One HDRI per
  set, switched by a keyed scene property (simple-expression drivers only, no auto-run needed).
- `scripts/film.py` builds the whole film in 20 s: MAIN as the 1914 soldier (khaki tunic recolour + sleeve, puttee and boot overlays shrunk
  onto his own weights, peaked cap Child Of head), OLDER as the hunter (rifle Child Of hand), 8 bear instances from one rig and its 80 clips,
  crows, the child, the plain beige teddy with the Edward→Winnie tag, ink reveals, ghost, logo stencil on the dock crate + ink stamp,
  compositor outlines, rings, $20 readout, route arc, one camera (C32 PCHIP solver), VO in the sequencer.
- Now: first test sheet (first/mid/last frame of every shot). No render timing yet.
