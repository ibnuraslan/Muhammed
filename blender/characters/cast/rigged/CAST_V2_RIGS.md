# Cast v2 rigs: main character (house owner) + salesperson (developer)

Status: main_rigged_v1.blend pushed first (body, face and walk-stride verified). Sheets and the salesperson follow in later commits. The full verdicts are below once they're written.

Built in Blender 5.2 from the Tripo textured + parts exports (Tripo auto-rig failed on these meshes), using the Leo v2 pipeline, generalised.
Scripts and configs are in `cast_v2_build/` (s1_mesh → s2_bake → [s2c_split, salesperson only] → s_face → s3_rig → s5_final).

## Quick use
- **Skeleton:** Mixamo names (`mixamorig:Hips` … `mixamorig:RightHandPinky3`). The rest pose is the Tripo A-pose, at real scale (main 1.80 m, salesperson 1.75 m). All bones are in quaternion mode.
  - Retarget CMU/Mixamo clips by name (Rokoko / Auto-Rig Pro / Blender retarget). The rest pose is an A-pose, so use a retargeter that compensates rest pose; don't copy raw local rotations from a T-pose rig.
- **Extra bones** (unmapped by retargeters, all automatic):
  - `*ArmTwist`: half the upper-arm roll.
  - `*ForeArmTwist`: 55 % of the hand roll.
  - Non-deform helpers: `*ArmSwing`, `*ShoulderRaise` (clavicle follows arm lift past 60°), `JawViseme`.
  - `mixamorig:Jaw`: real jaw bone, free to key.
  - `mixamorig:LeftEye` / `mixamorig:RightEye`: rotate to aim the eyes.
- **Face keys on `<P>_Body`** (slider max 1.6):
  - Composites: `happy`, `sad`, `angry`, `surprised`, `stubborn`, `annoyed`, `regret`.
  - Eyes and brows: `blink_L`, `blink_R`, `eyes_wide`, `brows_up/down/angry/sad`.
  - Mouth: `smile`, `smile_L`, `smile_R`, `frown`, visemes `vis_A`, `vis_E`, `vis_O`, `vis_M`.
  - The jaw opens automatically from vis_A/E/O, happy, surprised and regret, through drivers built from simple expressions, so no Python auto-run is needed.
- **Objects:**
  - `<P>_Body` (skin: head, arms, hands, bare feet).
  - `<P>_Shirt`, `<P>_Trousers`, `<P>_Footwear`, `<P>_Hair`, plus `Sales_Glasses` on the salesperson.
  - `<P>_Eye_L/R`, `<P>_TeethUpper/Lower`, `<P>_Tongue`, `<P>_MouthBag`.
- **Shirt swap:**
  - In the Shirt material, ShirtSwap node: set `Use Original` = 0, then set `Shirt Colour`. Folds are kept from the baked texture (`Fold Detail`).
  - For a print, plug an image into the `ShirtPattern` node (CastUV) and set `Pattern Mix` = 1.
  - Skinning is untouched by any of this.
- **No poke-through:** there is no hidden torso under the shirt. The shirt *is* the torso surface, split from the Body along shared seam vertices with identical weights, so nothing can poke through and the seams can't open.
