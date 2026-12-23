# YOUNG (Tripo 01a2a2e1-f9c6, HD v3.5): rigged, `Young_rig.blend`

Curly black hair, cream varsity jacket, red sweater, red jeans, grey sneakers. Real scale 1.78 m, faces +X, A-pose rest.
Append collection `Young`.

## What is in the rig
Same build as WOMAN (see ../woman/README.md):
- Mixamo skeleton, bone-heat skinning gated by part (re-gated after the un-fuse), 0 unweighted vertices.
- Jacket sleeves un-fused from the torso below the armpit and from the jeans (the cuffs were fused to the hips), with tube
  skinning. Hands split from everything but their own sleeve.
- Real eyes (dark brown), lip slit, 22 face keys, jaw driver.
- IK targets/poles `Young_IK_L/R`, `Young_Pole_L/R` (influence 0), `GripL/GripR` sockets, finger presets plus helpers.
- Curly-hair strand fix and skin SSS.

## Checks (`checks/`)
`young_pose_sheet.jpg`, `young_face_sheet_front/q34.jpg`, `young_closeups.jpg`, `rig_checks.json` (unweighted 0, flung 0).

## Honest limits
0. See the face sheet for mouth shapes. Treat any open-mouth viseme above 0.6 as close-up WARN until checked in a shot.
1. **Arms overhead / T-pose:** the un-fused armpit shows a flat under-arm panel in close-up. Keep the hands below the head
   in close shots.
2. **Deep squat:** the jeans stretch at the seat and crotch, and the jacket hem stretches over the hips. Avoid low-angle
   deep squats.
3. **60° head turn:** the jacket collar stretches at the back of the neck in close-up.
4. **Fists:** a loose fist (template fingers).

## STATUS: NOT READY (work in progress), Dec 23 2026
The pose sheet (`checks/young_pose_sheet.jpg`) still shows faults that must not reach a film:
- small white jacket fragments floating beside the hips in head turn / fists / swap poses;
- torn jacket fragments in the deep squat;
- strings from the sleeves to the hips in the T-pose and arms up.
Cause: the varsity jacket's cuffs, hem and sleeves are fused to the jeans and to each other in several places. The un-fuse
splits leave fragments that still carry the wrong weights. The face rig works (see the face sheet), but open-mouth visemes
show partial teeth.
The work-in-progress file is `wip/Young_rig_WIP.blend`. **Do not use it in a film.** Next step: un-fuse the jacket hem from
the jeans, re-gate the fragments, and check the pose sheet again.
