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
