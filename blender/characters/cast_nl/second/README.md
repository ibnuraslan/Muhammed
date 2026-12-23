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
In `Second_Shirt`, a node mixes saturated red texels to a maroon albedo (#5E171B), scaled by each texel's brightness relative
to the hoodie's median, so folds and shading are kept. Under the sheet lighting it renders at about #9D373B; under normal film
light it reads close to #7A1F24. To fine-tune, change the colour in the multiply node right after the recolour mask. Low-saturation pixels (the white tee hem, grey drawcords) are untouched.
Node label: "Recolour (hoodie maroon ...)". Set its Factor input to 0 to see the original red.

## Checks (`checks/`)
`second_pose_sheet.jpg`, `second_face_sheet_front/q34.jpg`, `second_closeups.jpg`, `rig_checks.json` (unweighted 0, flung 0).

## Honest limits
0. **Mouth wide open (vis_A, surprised, vis_O above about 0.5):** the lip slit only partly follows his lip line, so stretched
   inner-lip strips show inside the open mouth. Neutral, smile, sad, angry and vis_M/vis_E at 0.5 or below read clean. Keep
   lip-sync small and avoid big open-mouth shapes in face close-ups. (Teeth are hidden: the open mouth reads as a dark
   interior.) His chin was fused to the hood; it is split from the hood now, and the face above the neck is Head/Jaw only.
1. **Arms above shoulder height (T-pose, arms overhead):** a few thin dark strings stretch from the cuffs to the hoodie hem at
   the sides (sleeve and torso still joined at a few vertices around 1.09 m), plus a flat under-arm panel. They are visible at
   full-body distance in those poses. **Keep the arms below shoulder height**; all other test poses (rest, squat, turns,
   fists, walk) are clean.
2. **Deep squat:** the joggers stretch at the seat and crotch. Avoid low-angle deep squats.
3. **Fists:** a loose fist (template fingers).
4. The right-side armpit has one small opening that was not closable (a single loose end). It's hidden under the arm at rest;
   it can show as a small gap with the arm fully raised.
