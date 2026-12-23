# WOMAN (Tripo 01a2a2e3-fbbd, HD v3.5): rigged, `Woman_rig.blend`

Long wavy dark hair, red/cream rugby shirt, cream flared jeans, red sneakers. Real scale 1.68 m, faces +X, A-pose rest.
Append collection `Woman` (rig `Woman_Rig` + all meshes + IK empties).

## What is in the rig
- **Skeleton:** Mixamo names (`mixamorig:*`, 52 base bones), plus ArmTwist/ForeArmTwist, Jaw, LeftEye/RightEye, helpers, and
  palm sockets `GripL` / `GripR`. Quaternion mode.
- **Skinning:** bone heat on the clean mesh, gated by part, 0 unweighted vertices. Sleeves use tube skinning along the arm.
  The sleeves were un-fused from the torso below the armpit (Tripo had fused them), the long hair was split from the shirt,
  and below the neck the hair follows Spine2.
- **Eyes:** real eyeballs (brown iris), cut openings, lids rotating about the ball. Lip slit plus teeth, tongue and mouth bag.
- **22 face keys on `Woman_Body`:** blink_L/R, eyes_wide, brows_up/down/angry/sad, smile, smile_L/R, frown, vis_A/E/O/M,
  happy, sad, angry, surprised, stubborn, annoyed, regret. The jaw opens from vis_A/E/O/surprised by driver.
- **IK:** `Woman_IK_L/R` targets and `Woman_Pole_L/R` empties. IK on ForeArm and HandRot on Hand, influence 0 (key it on).
  Elbow IK limits are freed, because the A-pose rest is bent.
- **Fingers:** template (cast-v2 main hand) snapped to this hand, since the Tripo fingers are fused.
  Presets are in `Woman_Rig["finger_presets"]` (relaxed, fist, pinch, cup, flat, thumbpress, point, wrap_grip).
  Helpers `grip()` / `ik()` are in the text block `cast_nl_rig_tools.py`. Props: Child Of `GripL`/`GripR`, no offset gap.
- **Materials:** hair strand fix (C32 recipe: strand bump, roughness 0.40–0.66 and colour variation, low sheen), skin SSS
  plus pore/roughness variation and brow strand detail. Shirt colour can be swapped via the ShirtSwap node.
- **Fixes asked for:**
  - Distressed mark on the thigh: the colour was blurred out, the normal map flattened and the rip relief smoothed.
    A faint ghost remains, visible only in close-up.
  - Specks on the sleeve: small red blotches on the cream sleeve band were removed (385 blobs).

## Checks (`checks/`)
- `woman_pose_sheet.jpg`: rest, T-pose, arms up, squat, 60° torso and head turn, elbows plus fists plus wrist roll, walk,
  and the swap pose (front and 3/4).
- `woman_face_sheet_front/q34.jpg`: neutral, 7 composites, blink and visemes.
- `woman_closeups.jpg`: armpit, shoulders, hips, knees, neck, waist, elbows, fists and legs.
- `woman_texture_fix_closeups.jpg`: thigh and sleeve after the texture fixes. These are the final texture state; the pose
  and face sheets were rendered just before the last texture pass.
- `rig_checks.json`: per pose, stretched edges (more than 3× rest) and flung vertices. Unweighted 0, flung 0.
  Walk has 1 stretched edge, fists/wrist 16, head turn 155 (neck). T-pose 231 and arms up 715 are all in the armpit zone.

## Honest limits
1. **Arms above shoulder height:** the un-fused armpit shows a stretched, faceted under-arm panel in close-up.
   It is fine at full-body distance. In close shots, keep the hands below the head and the elbows near the body.
2. **Brows in angry/surprised/stubborn:** the brow edges get dark, slightly jagged tips in close-up. Fine at medium distance.
3. **Fists:** a loose fist (template fingers), not a tight one. Push the curl past 100° for punches.
4. **Long hair:** rigid on the head above the neck and on Spine2 below it. A 60° head turn bends the hair at the neck a little.
5. Thigh rips: a faint relief ghost in macro shots only.
