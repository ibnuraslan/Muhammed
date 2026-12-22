# FortyFruitTree_v201 (C27): build status log

## 17:56 UTC, Dec 22 (T+0:30)
- Director plan done and audited (pass 2): `blender/director/plans/FortyFruitTree_PLAN.md` (18 set-ups, frames 1–2345, VO 39.0 s).
- Grafter (Tripo 01a29ec3, HD v3.5) downloaded: 2.5 M verts, 4K PBR.
- **Tripo auto-rig (mixamo spec) FAILED** (task 01a29ed0, status fail at 17:49). Fallback used: the cast_v2 Blender pipeline from
  `claude/cast-v2-rigs`, with a new colour+geometry part labeller (`scripts/rig/s0_labels.py`, `lab.py`) replacing the Tripo
  parts export. Result: 191 k-vert body, Mixamo skeleton (52 + helper bones), bone-heat skinning (0 unweighted verts),
  real eyes, lip slit cut under the moustache, 22 face keys (blink L/R, brows, smile, visemes A/E/O/M, composites).
- Checks: `checks/grafter_face_sheet.jpg` (all expressions read), `checks/grafter_pose_sheet.jpg` (T-pose, arms up, squat,
  turns, fists: no tears, no melted joints). Hands: Tripo fingers are partly fused, so finger bones come from the main-hand
  template; close-up hand check is pending with the actual grips.
- Next: orchard set + shots, then the preview render. No render timing yet (no s/frame measured).

## 18:05 UTC (T+0:38)  (entry first pushed with a wrong 19:00 label; corrected)
- Set built (`scripts/b1_set.py`): Poly Haven CC0 orchard (island_tree_02 GN instances in 8 rows, 3 depth layers), dense GN ground
  scatter (grass, celandine, dandelion, fern, shrub, bark debris), textured ground, pure-sky HDRIs (noon → late-afternoon mix),
  props (ladder, crates, basket, watering can, trowel), 40 procedural stone-fruit varieties, procedural bark branches.
- Hero tree rotated so the work side is open to the sun; the graft branch sits at chest height in the open.
- Grafter in the scene: IK arms with keyable targets, knife-in-fist grip checked from 4 sides, right-hand pinch solved
  (thumb tip meets index tip within 2.4 mm), mustard tee via the ShirtSwap node.
- Test stills: s/frame at 360×640, 24 spp ≈ 8–10 s (whole orchard + character). Preview estimate not measured yet.
- Now writing the film script (props, cross-section, root cutaway, growth, devices, camera).

## 18:55 UTC (T+1:28)
- Film script complete (`scripts/film*.py`, rebuilds the whole film in ~8 s from `set.blend` + the rig):
  knife T-cut with sap beads, bud-shield pinch insert (thumb + index solved to 2 mm), tape wrap under the thumb, transverse
  cross-section with glowing vein fusion, time-lapse peach/cherry/almond shoots + 3 canopy shoots, 280 fruits in 40 varieties
  under the hero canopy, root cutaway set with a glowing root network, sap pulses, old T-scar loop, logo stamp on the crate,
  devices (compositor outlines/fills by object index, ring pops, dotted arc + Prunus leaf icon, GN "40" counter),
  18 set-ups on one camera with whips / leaf lens-wipes / push-throughs, DOF + motion blur.
- Four test-sheet rounds (54 frames each) fixed: hidden-before-first-key visibility bug, sun from behind (faces dark),
  macro hands blocking the lens (re-staged knife/pinch/tape from the tip side, f/9 on macros), S15 landing between fruits.
- Grade measured on the latest test frames (NL-K): luma 124–127 (one stop down applied after, target 90–120), p2 8,
  p98 208, SD 50–54, colourfulness 42–43, HSV S 0.40. Final numbers will be taken on the preview.
- **Preview render started 18:54**: 540×960, every 2nd frame (30 fps), 6 spp + OIDN, motion blur.
  Measured 11 s/frame at 4 threads; 1173 frames → **ETA ≈ 22:30 UTC**. Then: watch every page, checks, fixes.
