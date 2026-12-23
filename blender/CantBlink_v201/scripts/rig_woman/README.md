# WOMAN rig (Tripo "WOMAN", cast v2 pipeline)

File: `/tmp/claude-0/s/725408163427/scratchpad/woman/woman_rig.blend` (textures packed, compressed, about 43 MB).
Rest pose = the source A-pose. Real scale: 1.68 m tall, feet on z = 0.
**Facing: +X** (her left = +Y, her right = -Y). Same convention as `main_rig.blend` (MAIN).

## Collection `Woman`
| Object | What | Verts |
|---|---|---|
| `Woman_Rig` | Armature, 64 bones, Mixamo names `mixamorig:*` | – |
| `Woman_Body` | Head, neck, V-neck skin, hands. All face shape keys live here | 39,878 |
| `Woman_Hair` | Long wavy hair (scalp to mid-back) | 38,683 |
| `Woman_Shirt` | Rugby shirt, body plus both long sleeves (cuffs included). ShirtSwap node in its material | 60,510 |
| `Woman_Trousers` | Cream flared jeans | 35,603 |
| `Woman_Footwear` | Red sneakers | 10,719 |
| `Woman_Eye_L`, `Woman_Eye_R` | Eyeballs (procedural iris/pupil/sclera, clear coat for catchlights), bound to the `mixamorig:LeftEye`/`RightEye` bones | 1,490 each |
| `Woman_TeethUpper`, `Woman_TeethLower`, `Woman_Tongue`, `Woman_MouthBag` | Mouth interior (upper teeth on Head, lower teeth and tongue on Jaw) | small |

Total: **189,257 verts**. Materials are baked from the Tripo colour, normal and roughness/metal maps at 4K, 4K and 2K (`Woman_Skin`, `Woman_Shirt`, `Woman_Trousers`, `Woman_Footwear`, `Woman_Hair`, `Woman_MouthDark`). They are not darkened.

## Bones
Standard Mixamo set: `mixamorig:Hips, Spine, Spine1, Spine2, Neck, Head`, and for each side `Left/Right` + `Shoulder, Arm, ForeArm, Hand`,
`Hand{Thumb,Index,Middle,Ring,Pinky}{1,2,3}`, `UpLeg, Leg, Foot, ToeBase`. Mixamo or retargeted actions that use these names drive it directly.
Extra bones:
- `mixamorig:Left/RightArmTwist` and `Left/RightForeArmTwist` deform. They take half of the upper-arm roll and 55% of the hand roll, set by constraints.
- `mixamorig:Left/RightArmSwing`, `Left/RightShoulderRaise` and `JawViseme` are helpers and do not deform. ShoulderRaise lifts the clavicle automatically when the arm goes up.
- `mixamorig:Jaw` deforms. It opens automatically from `vis_A`, `vis_E`, `vis_O`, `surprised` (driver through JawViseme). You can also rotate it by hand.
- `mixamorig:LeftEye` / `RightEye` are eye-look bones (rotate them).

Rotation mode on all pose bones is quaternion. Shoulder correctives `shoulder_corr_L/R` (on Body and Shirt) are driven by arm lift.
Body, Shirt, Trousers and Footwear have a Corrective Smooth modifier (bound in rest, masked off the head).

## Shape keys (on `Woman_Body`, range 0–1, most allow up to 1.6)
`blink_L, blink_R, eyes_wide, brows_up, brows_down, brows_angry, brows_sad, smile, smile_L, smile_R, frown,
vis_A, vis_E, vis_O, vis_M, happy, sad, angry, surprised, stubborn, annoyed, regret` (+ driven `shoulder_corr_L/R`).
These are the same names as MAIN, so MAIN's face actions and drivers carry over.
Heavy or half-closed lids: `blink_L/R` at 0.4–0.6. `angry` makes a strong, sharp brow pinch, so use it at 0.5–0.7.

## Weighting notes
- The hair blends down the back: Head is rigid above the skull base, then it fades to Neck, Spine2 and Spine1. It has no arm weights, so it does not tear when the arms move.
- Sleeves are fully owned by the arm chain (upper-arm tube, twist split). The torso keeps only Spine and clavicle weights.
- Flared jeans: Hips/UpLeg/Leg; feet: Foot/ToeBase.

## Append
```python
import bpy
path = '/path/to/woman_rig.blend'
with bpy.data.libraries.load(path, link=False) as (src, dst):
    dst.collections = ['Woman']
for c in dst.collections:
    bpy.context.scene.collection.children.link(c)
rig = bpy.data.objects['Woman_Rig']       # move/rotate this object to place her
body = bpy.data.objects['Woman_Body']      # body.data.shape_keys.key_blocks['blink_L'].value = 1
```
Move or rotate only `Woman_Rig`. All meshes are parented to it.

## Known limits
- Fingers: the Tripo hand is a fused mitt, so the finger joints come from MAIN's hand template mapped onto her hand. Fingers bend as groups and read as fingers, but there is no gap between them. Avoid close-ups of spread fingers.
- Hair is not simulated. It follows the head and upper back, so in extreme head turns or with an arm raised to the side the hair passes through the shoulder or arm (it intersects but never tears). When she is lying down, it passes through the pillow or floor.
- Blink: the lids close fully with no dark gaps, but at 1.0 the closed upper lid looks like a flat, slightly boxy, vertically streaked patch (stretched lid texture). It reads fine at mid-shot distance and for a brief blink, but less well in a held close-up. `happy` and `sad` narrow the lids and leave small white corner slivers.
- The eyes are procedural spheres (brown iris, pupil, coat catchlight) placed in cut sockets. They look slightly glassy in extreme close-ups.
- **Under the arm (main fault):** in the source mesh the inner sleeve is welded to the torso side, from the armpit down to the bottom red band. When an arm is raised to shoulder height (pointing pose), a narrow red membrane of shirt stretches from the underside of the upper arm down to the waist band. It is visible from the front and from 3/4 on the raised side. Arms down, forward (typing), on the lap, walking and lying are all clean. For shots with a raised arm, keep the lift below about 60°, or keep that side away from camera.
- The UV atlas has many small islands (Tripo topology), so the stripe edges are slightly ragged at very close range. Small mis-baked specks on the shirt, jeans and shoes were re-mapped to neighbouring texels (`scripts/fix_tex.py`).
- Rugby-shirt colour swap: Shirt material > `ShirtSwap` node (`Use Original` = 0 to recolour). The stripes come from the texture, so a recolour flattens them unless you feed a pattern.

## Build (reproducible, all in this folder)
`s0_labels.py` → `scripts/lab_w.py` (WOMAN labels: colour + slab-component arm split) → `s1_lab.py` (budget
`8:28000,9+10:14000,3:38000,0:36000,4+5:22000,1+2:36000,6+7:10000`) → `s2_bake.py` (UVs unwrapped on a smoothed copy, island
label cleanup) → `flat.py` + `feat.py` (skin threshold 44) → `s_face.py` (eyes kept behind skin, lid curves from the real rim) →
`s3_rig.py` (cleaned bone-heat proxy, MAIN hand template `main_hand_tpl.json`) → `s5_final.py` (hair spine blend, sleeves in
Shirt) → `fix_tex.py`. Config: `char_w.json`. Sheets: `scripts/pose_sheet.py`, `scripts/face_sheet_w.py`.
