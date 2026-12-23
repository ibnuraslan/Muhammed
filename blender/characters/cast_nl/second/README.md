# SECOND (Tripo 01a2a2e3-fa13, HD v3.5): rigged, `Second_rig.blend`

Dark hair, maroon hoodie, grey joggers, white sneakers. Real scale 1.80 m, faces +X, A-pose rest. Append collection `Second`.

## What is in the rig
Same build as WOMAN (see ../woman/README.md):
- Mixamo skeleton, bone-heat skinning gated by part (re-gated after the un-fuse), 0 unweighted vertices.
- Sleeves un-fused from the torso below the armpit and from the legs, with tube skinning. Hands split from everything but
  their own sleeve.
- Real eyes (brown), lip slit, 22 face keys, jaw driver.
- IK targets/poles `Second_IK_L/R`, `Second_Pole_L/R` (influence 0), `GripL/GripR` sockets, finger presets plus helpers.
- Hair strand fix and skin SSS.

## Hoodie recolour (client: bright red → maroon ≈ #7A1F24)
In `Second_Shirt`, a node mixes saturated red texels to #7A1F24, scaled by each texel's brightness relative to the hoodie's
median, so folds and shading are kept. Low-saturation pixels (the white tee hem, grey drawcords) are untouched.
Node label: "Recolour (hoodie maroon #7A1F24)". Set its Factor input to 0 to see the original red.

## Checks (`checks/`)
`second_pose_sheet.jpg`, `second_face_sheet_front/q34.jpg`, `second_closeups.jpg`, `rig_checks.json` (unweighted 0, flung 0).

## Honest limits
1. **Arms overhead / T-pose:** the un-fused armpit shows a flat under-arm panel in close-up (baggy drop-shoulder hoodie).
   Keep the hands below the head in close shots.
2. **Deep squat:** the joggers stretch at the seat and crotch. Avoid low-angle deep squats.
3. **Fists:** a loose fist (template fingers).
4. The right-side armpit has one small opening that was not closable (a single loose end). It's hidden under the arm at rest;
   it can show as a small gap with the arm fully raised.
