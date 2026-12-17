# Rigged cast (body rig + face rig + mocap retarget)

`leo_rigged.blend` is Leo Hartley as a reusable, animatable asset. Everything here is free and runs headless in
Blender 5.2 (no Tripo, Mixamo or other paid services). The same scripts rig the other 6 cast members.

## What is in `leo_rigged.blend`
- `leo_mesh`: the Tripo model, decimated from 2.5 M to 368 k vertices (face and hands kept denser), real scale
  (1.95 m, 1 unit = 1 m from the 63 mm pupil distance), facing -Y, feet on z = 0. Base = the **true neutral face**
  from `cast/expressions` (the baked smirk is closed and levelled; neutral texture copy packed).
- **Shape keys** (Basis = neutral, L/R = the character's left/right):
  `BLINK_L, BLINK_R, BROWS_UP, BROWS_DOWN, BROWS_ANGRY, EYES_WIDE, SMILE, FROWN, JAW_OPEN, V_A, V_E, V_O, V_M`.
  Jaw keys darken the lip gap through a driver (`MouthOpen` in the material, simple expression, no auto-run needed).
- `leo_rig`: the armature (Mixamo-style hierarchy, Blender `.L/.R` names):

| This rig | Mixamo |
|---|---|
| Hips, Spine, Spine1, Spine2, Neck, Head | mixamorig:Hips, Spine, Spine1, Spine2, Neck, Head |
| Shoulder.L / Arm.L / ForeArm.L / Hand.L | LeftShoulder / LeftArm / LeftForeArm / LeftHand |
| Thumb1-3.L, Index1-3.L, Middle1-3.L, Ring1-3.L, Pinky1-3.L | LeftHandThumb1-3, LeftHandIndex1-3, ... |
| UpLeg.L / Leg.L / Foot.L / Toe.L | LeftUpLeg / LeftLeg / LeftFoot / LeftToeBase |
| (same with .R) | Right... |

  Extra: `root` (parent of everything), `ForeArmTwist.L/R` (follows half the hand twist, stops candy-wrapper wrists),
  controls `IK_Foot`, `Pole_Knee`, `IK_Hand`, `Pole_Elbow` (.L/.R). IK constraints on `Leg.*` and `ForeArm.*` ship with
  influence 0 (FK/mocap first; key the influence for foot locks and reaches).
- **Bone rolls**: local X is every bone's bend axis. Fingers curl with **negative X** (limits: -105..+15 deg on X,
  +-14 deg spread on the first joint, no twist). Spine/neck/head/legs bend forward about X; local Z points forward.
- **Weights**:
  - Body: bone heat on a watertight voxel proxy (7 mm; heat fails on raw Tripo meshes), transferred to the mesh.
  - Arms vs body: below the armpit a vertex is arm only if it is outside the body/arm gap of its height slice AND
    closer to the arm bones than to the trunk/leg bones (so hands never drag the thigh, and the shirt hem stays with
    the body). Empty vertices copy the nearest valid vertex of the same class.
  - Hands: distance to each finger bone axis, inverse-distance^6 over the 2-3 nearest bones, palm rays from the wrist
    to each knuckle carry the palm/web. Clean fist and grip without tearing (checked in close-ups).
  - Head and hair: 100 % Head above the neck pivot, soft blend into Neck.

## Pipeline for any cast member (about 3 minutes)
```
# 1) neutral face + expression base (branch claude/cast-expressions, cast/expressions/make_expressions.py)
blender -b --python make_expressions.py -- --glb ../models/adam_shah.glb --name adam --no-render
# 2) everything else
scripts/rig_cast_member.sh adam adam_expressions.blend adam_landmarks.json out/
```
`rig_cast_member.sh` runs:
1. `build_base.py`: joins head + body, welds the neck seam, decimates per region, builds the 13 shape keys from the
   MediaPipe landmarks (Builder from `make_expressions.py`), real scale, -Y forward.
2. `export_mesh.py` + `find_joints.py` (system python3 + numpy + scipy): joints from height slices and proportions;
   fingers from geodesic branches on the hand (tips = geodesic maxima from the wrist); wrist from the knuckles.
3. `build_rig.py`: armature, constraints, weights as above.

Then ALWAYS check before use (the scripts are not approval):
- joint overlay renders (front, side, both hands), see `find_joints.py` notes;
- a stress pose: elbow 80 deg, fist, knee bend, spine twist (no thigh/shirt dragged by a hand, no finger spikes);
- the face sheet of all 13 keys.

### Per-character notes
- **Adam**: a hair lock lies on his right brow (see expressions README): BROWS_* keys can bend it; check the sheet.
- **Mia**: her neutral mouth keeps a bulge at her left corner (expressions README: NEEDS REGEN). Rig works, face is not close-up ready.
- **Benny / Benny suit**: the closed mouth looks lumpy (NEEDS REGEN); the suit jacket is fused to the body, so keep
  arm raises under ~70 deg or the jacket shears.
- **Frank**: the grin is sculpted deep; NEUTRAL still smiles a bit. Round belly: check the hand-vs-belly gap in walks.
- **Harold**: hunched; `find_joints.py` places the neck from the landmarks, check the head pivot on the side overlay.
- **Cole**: wide shoulders; check the armpit cut (`armcut` in the joints json) on the front overlay.
- Any model whose hands touch the thighs at rest: the arm/body gap search fails at those heights; open the arms in the
  source image (Tripo prompt: "arms slightly away from body").

## Mocap retargeting (free CMU data)
`scripts/mocap_retarget.py` retargets CMU BVH (MakeHuman-skeleton conversion, free to use; not to be resold) onto this rig.
World-space delta from each clip's T-pose frame, bone lengths from the cast rig, hip path scaled by hip height.
The MocapNET CMU conversion (Hugging Face `AmmarkoV/MocapNET-CMUBVH-Dataset`) labels its files 25 fps, but they hold
every 120 fps capture frame: load with fps=120. See `blender/LeoAnimTest_v001/scripts/make_leo_test.py` for a full
example: clip assembly with heading/position alignment and 18-frame crossfades, per-clip ground offset, foot locking
with IK (contacts detected from ankle height + speed), head/neck look-at layers, a right-hand IK hold, finger poses,
face keys and breathing.

Clip notes (from the Leo test):
- Good: 16_33 (slow walk, stop), 111_28 0.3-3.0 s (standing still), 144_24 9.5-11.9 s (turn + forward-right reach),
  144_25 (standing; right-arm reaches), 69_72/69_73 (walk up, pick up from the floor).
- Avoid: 113_21 (the subject's neck is bent ~50 deg forward: the head droops), 140_06/07 (hunched).

Credits: motion from the CMU Graphics Lab Motion Capture Database (mocap.cs.cmu.edu), created with funding from NSF
EIA-0196217. Landmarks: MediaPipe Face Landmarker (Apache-2.0).
