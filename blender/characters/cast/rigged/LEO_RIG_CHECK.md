# Leo Hartley: Tripo rig check (Dec 17 2026)

Source: Tripo rigged model `01a283b6-35b0-7d16-99fe-3bdc376f636c`, GLB export `01a283b9-4c29-7e66-8e1a-f613f82ac213`,
saved as `leo_hartley_rigged.glb`. This is a pure FK check on the Tripo skeleton, with no mocap and no retarget.
Renders were made in Blender 5.2.2 Cycles at 540×960.

- Sheet: `leo_rig_check_sheet.jpg` (poses A–F, front and 3/4).
- Joint close-ups: `leo_rig_check_closeups.jpg`.
- To reproduce: `blender -b --factory-startup --python rig_check_render.py -- leo_hartley_rigged.glb <outdir> "" 48`,
  then `python3 rig_check_sheet.py <outdir> sheet.jpg`. Add `close` as the 5th argument to render the close-ups.

## Model and skeleton
- The mesh has 2.54 M vertices and 5.0 M faces, with one 2048² PBR material. That is very heavy for production.
- The armature is the Tripo convention and has 78 bones. The character faces +X, is about 0.98 m tall (not real scale),
  and the rest pose is arms down (an A-pose).
- The GLB also contains a stray unweighted `Icosphere` (42 verts), which needs deleting.
- The vertex weights cover every vertex: Pelvis, Waist/Spine01/Spine02, Head, Clavicle/Upperarm/Forearm/Hand,
  Thigh/Calf/Foot/ToeBase, and all 3 joints of all 5 fingers on both hands.
- **Finger bones: yes.** Thumb, Index, Mid, Ring and Pinky have 3 bones each, on both hands, and all are weighted.
- **Face and jaw: no jaw bone.** `FacialBone`, `L_Eye` and `R_Eye` exist but carry **zero weights**. There are no shape keys.
- **The twist and helper bones carry zero weight.** These are Upperarm/Forearm/Thigh/Calf Twist01–02,
  NeckTwist01–02, Elbow/KneeShareBone, BoneRoot and Hip. All forearm roll therefore lands at a single joint.

## Verdict per joint (see the close-ups)
| Joint | Verdict | Notes |
|---|---|---|
| Neck (D) | PASS | A 30° head turn on a 30° torso turn reads cleanly, with mild neck stretch and no twist. |
| Torso twist (D) | PASS (with caveat) | The body itself is clean, but the shirt-chest cracks below still appear. |
| Shoulders, T-pose (A) | WARN | The sleeves bunch at the armpit, and the shirt chest shows the cracks. |
| Shoulders, overhead (B) | FAIL for close-ups | A dark smeared tear runs along the armpit/sleeve seam, the shirt side stretches, and the inner-arm silhouette is serrated. |
| Elbows 120° (E) | PASS | Mild inner-elbow pinch with no collapse. |
| Wrists/forearms (E, 60° roll) | WARN | There are no weighted twist bones, so the roll concentrates at the wrist: dark crack lines and some thinning, but no full candy-wrapper. Large rolls will fail. |
| Fingers/fists (E) | FAIL | The fingers bend, but the fist melts: fingers fuse into a blob, the knuckle skin tears, and the right thumb sticks out as a dark sausage. Light curls only. |
| Hips (C, F) | PASS | Crotch crease only. |
| Knees (C) | PASS (minor) | The deep bend loses a little volume, and the pants hold. |
| Ankles/feet (C, F) | PASS | |
| Clothing | FAIL | Dark jagged crack lines appear across the shirt chest and belly in every posed state. They are absent at rest, so the body is pushing through the shirt shell. |
| Rest-pose mesh defect | NOTE | A white serrated fringe runs along the arm silhouettes even at rest. This is a model or texture defect, not a rig problem. |
