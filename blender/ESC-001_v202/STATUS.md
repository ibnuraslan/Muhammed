# ESC-001_v202: director review fixes (from v201, which stays untouched)

## 21:30 UTC Dec 24
Director review of v201: FAIL on a truck field with no character, near-empty frames, a static ending and heavy blur. The
timestamps were mapped to the v201 cut (only the ending matched directly). Fixes:
- B07 yard aerial: after ~1 s it cuts to MAIN's reaction at the dock (looks up and out, awe) for the rest of the beat.
- B09 ground-level miniature road: MAIN crouches by the DC pin in the background, framed head to toe.
- B11 "it could stretch": the camera is in front of MAIN from the start of the walk (face + trail).
- Tail: a slow push-in on him at the desk; the 2 s credit end card zooms in slowly (no static frames).
- Blur: shot-join whips cut from 8 to 2 frames; motion-blur shutter 0.5 → 0.18 over the fast desk/tower/pallet-bay moves.
- The breathing drift was made independent of the new keys, so every other frame matches v201 exactly. A per-frame state diff
  (camera, root, 10 bones, face keys, shutter) found 505 changed preview frames; only those are re-rendered (ETA ≈ 23:10 UTC).

## 22:50 UTC: v202 done (NOT sent to the client)
- 505 frames re-rendered (21:25–22:39); segments re-encoded; preview + 2K assembled and WATCHED start to finish (699 contact
  frames at 12 fps). Every director note is visibly fixed (see README). style_check PASS 5/5; rig limb check = intended contacts only.
