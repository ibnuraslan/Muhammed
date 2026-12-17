# Cast v2 rigs: main character (house owner) + salesperson (developer)

Status: both rigs are delivered (v1). The sheets per character are `<name>_v1_pose_sheet.jpg`, `_closeups.jpg`, `_face_sheet.jpg` and `_shirt_swap.jpg`, rendered with Cycles, front + 3/4, on the radial #5CCFF5 → #0E8FCF sky with no clouds.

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

## Build facts
- **Source:** Tripo HD textured export plus the parts export.
  - The parts are mapped by nearest point to the welded 2.5 M-vertex source.
  - The source was decimated region by region: hair about 42 k vertices, so the strand geometry survives; face 20 k; each hand 8–14 k; the rest 95–110 k. Total is about 173 k (main) and 202 k (salesperson).
  - Colour, normal and roughness/metal were re-baked, at 4096 / 4096 / 2048.
- **Skeleton:**
  - Placed automatically from the geometry: the crotch scan, the shoulder from the shirt's outer edge minus the arm radius, and the elbow from an arm cross-section.
  - Fingers are found as geodesic branches from the wrist ring. The salesperson's fused fingers use main's hand as a template, snapped to his hand.
  - Skinned with bone heat, solved on the clean pre-face mesh and transferred, then gated by part (an arm never takes leg bones, for example).
- **Leo pipeline carried over:**
  - Sleeve-tube ownership, twist split with swing-free twist constraints, clavicle follow and shoulder correctives.
  - Corrective Smooth, length-weighted with 10 iterations, masked off the head.
  - Forearm Tripo seam-ridge smoothing, plus a reduced normal map on the arm skin.
- **Neutral face:**
  - Main's left mouth corner sat 1.5 mm high (a smirk). It's levelled now, and the neutral reads straight.
  - The salesperson's corners were levelled by 0.7 mm.
- **Eyes and mouth:**
  - Real eyes: the openings are cut, the rims tucked, and eyeballs added with a procedural iris (brown for main, blue-grey for the salesperson). The lids rotate about the eyeball, so blinking can't push through the eye.
  - The lip slit is cut along the detected lip line, with teeth, tongue and a mouth bag inside.
  - Jaw weights follow the actual cut path, so the upper lip never stretches when the jaw opens.

## Honest verdicts: main character (`main_rigged_v1.blend`)
| Joint / feature | Verdict | Notes |
|---|---|---|
| T-pose shoulders | PASS | The shoulder line is continuous. There is a soft fabric fold under the armpit. |
| Arms overhead | WARN, FAIL in macro | Fine at full-body distance. In close-up the sleeve hem goes ragged and the shirt sides show stretched dark fold specks. The cause is the Tripo arms-down fused sleeve, the same limit as Leo. Keep hands below the head in close shots. |
| Deep squat: knees | PASS | |
| Deep squat: hips | WARN | The hips bend cleanly, but the shirt front shows a few dark baked-fold specks where the cloth compresses. |
| 60° torso + head turn, neck | PASS | |
| Elbows 120° | PASS | |
| Wrist roll 60° | PASS | Twist is spread over the forearm and there is no candy-wrapping. The forearm seam ridge is fixed. |
| Fists | WARN | The fingers curl and nothing tears, but it reads as a loose claw, not a tight fist (gaps between curled fingers and palm). Push the finger curl past 100° for punches. |
| Hands at rest | PASS | |
| Walk stride, hips and knees | PASS | |
| Neutral face | PASS | No smirk. |
| happy, sad, angry, surprised, stubborn, annoyed, regret | PASS | All read big at 1.0 and are distinct. Angry leaves a tiny crease mark between the brows in macro. |
| Blink | PASS / WARN | Both eyes close fully. On his right eye, the lid texture (painted crease) smears slightly when closed. |
| Visemes A/E/O/M | PASS | The jaw opens cleanly from the visemes, the lower teeth show, and there is no lip tearing. |
| Shirt swap | PASS | Original, teal, white, and red/white stripes, all in the same pose. Folds are kept and skinning is unaffected. |
| Hair | PASS | The strand clumps hold; the hair is rigid on the Head bone. |

## Honest verdicts: salesperson (`salesperson_rigged_v1.blend`)
| Joint / feature | Verdict | Notes |
|---|---|---|
| T-pose shoulders | PASS | |
| Arms overhead | WARN, FAIL in macro | Same arms-down Tripo sleeve limit as main: the hem goes ragged and the shirt sides stretch into folds. Fine at full-body distance. |
| Deep squat: knees | PASS | |
| Deep squat: hips/crotch | WARN | From the front, the trouser crotch stretches into a dark flat panel under the belly. Avoid low front angles in a deep squat. Dark fold specks show on the shirt. |
| 60° torso + head turn, neck | PASS | The double chin follows cleanly. |
| Elbows 120° | PASS | |
| Wrist roll 60° | PASS | |
| Fists | WARN | His index and middle fingers are partly fused in the Tripo source, so the finger bones come from main's hand template. The fingers curl into a loose claw, not a tight fist. |
| Walk stride | PASS | |
| Glasses | PASS (with a note) | `Sales_Glasses` is its own rigid object (Head bone), and the frame can be recoloured. The source had the frame fused to the face, so hiding it leaves holes: recolour only, don't remove. Face keys never move the frame. |
| Neutral face | PASS | |
| happy, sad, surprised, regret | PASS | They read big at 1.0. |
| angry, stubborn, annoyed | WARN | They read, but more softly than on main, because his fleshy face and the glasses hide the brows. Use 1.3–1.6 for a big read. |
| Blink | PASS | Both lids close behind the glasses. |
| Visemes A/E/O/M | PASS / WARN | The jaw opens cleanly. A few small tooth slivers show at the mouth corners in A, and when the brows lift hard (surprised) a thin dark seam appears above the right lens frame. |
| Shirt swap | PASS | Original, teal, white, and red/white stripes, all in the same pose. |
| Hair | PASS | The curls keep their strand detail. |

## Not done / known limits
- No walk *cycle* or mocap clip was run through the rigs; only FK test poses were checked. The skeleton names are Mixamo, so retarget with a rest-pose-aware tool.
- Overhead arm poses in close-up, tight fists, and the trouser crotch in a deep squat are limited by the arms-down, fused Tripo geometry. The real fix is regenerating the model in a T/A-pose with fitted sleeves.

## Face v2 (Dec 17, 19:30 UTC, after review): same files, object, bone and key names
- **happy, sad, regret, smile, frown, stubborn, surprised:** the mouth is now sculpted as one smooth arc (a |u|^p profile across the mouth width) that moves both lips identically. The lines are smooth, symmetric and sealed, with no "~" waves.
- **happy:** a closed-mouth friendly smile with cheeks up and a lower-lid squint. The jaw no longer opens on happy.
- **angry:** much stronger. Brows hard down and pinched (crease between them), nostrils flared, lips pressed. Reads at 1.0. Checked at 1.0 and 1.4.
- **Teeth:** the arc is narrower (±52°) so it stays inside the corners. The salesperson still shows a few small tooth fragments in A at close range (WARN).
- **Salesperson brows:** brow motion fades out next to the glasses frame. In surprised, a small mark remains at the top-right frame corner (WARN, close-up only).
- **Main shirt in the squat:** the corrective smooth on the shirt went from 10 to 30 iterations. Fewer specks, but a few dark fold marks remain on the chest in macro (WARN).

## Face v3 (19:50 UTC, second review)
- **Main regret and sad:** the source lip line is first flattened to a straight corner-to-corner line, then bent into one smooth downturned arc. No lower-lip bulge.
- **Salesperson happy:** less sideways pull, plus the flattened lip line. Much more symmetric. His left corner still sits a touch higher because of his asymmetric source face (minor).
- **Salesperson sad and regret:** smooth arcs.
- **Salesperson mouth interior:**
  - Teeth and tongue are hidden (`Sales_Teeth*` and `Sales_Tongue` have hide_render = True), so the open mouth reads as a clean dark interior.
  - Faces that stretched across the lip cut get a dark `Sales_MouthDark` material.
  - In close-up, one faint thin strip can still show on his right side in A/O/surprised (WARN).
