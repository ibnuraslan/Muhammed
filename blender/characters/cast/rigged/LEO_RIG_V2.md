# Leo Hartley v2 rig: `leo_rigged_v2.blend` (Dec 17 2026)

This is the foundation rig for every film. The source `leo_hartley_rigged.glb` (Tripo rigged model
`01a283b6-35b0-7d16-99fe-3bdc376f636c`) is untouched. The build is fully scripted in `leo_v2_build/`
(s1 → s2a → s2b → s3 → s4, then `finalize`).

## Sheets (judged honestly below)
- `leo_v2_rig_check_sheet.jpg`: the same 6 FK test poses as v1 (A T-pose, B arms overhead, C deep squat,
  D 60° torso+head turn, E elbows 120° + fists + 60° wrist roll, F walk stride). Front and 3/4, 540×960 Cycles,
  #5CCFF5→#0E8FCF gradient, no stamp.
- `leo_v2_rig_check_closeups.jpg`: joint close-ups of the same poses.
- `leo_v2_face_sheet.jpg`: neutral, happy, sad, angry, surprised, blink, visemes A/E/O/M, smile_L (sly grin),
  and eye bones turned 25°. Front, plus 3/4 for the main set.

## What the v1 faults actually were, and what was done
1. **Shirt "tearing" cracks.** The Tripo GLB is **238 unwelded mesh chunks**, not one surface. The chunk borders split
   open under deformation. There is no hidden body under the shirt: after welding, the mesh is one closed manifold
   surface with no inner shell, so there was nothing to delete. **Fix:** weld (merge by distance, 1e-6).
2. **Mesh.** I deleted the stray Icosphere. I decimated the welded 2.50M verts / 5.0M faces to **~125k verts / 250k faces**,
   removed 346 decimation folds, filled the holes, and made new UVs with the head at 2.6× texel density and the hands at 1.4×.
   I baked new textures from the 2.5M source: colour 4096², normal 4096², roughness/metal 2048². All are packed in the .blend.
   - 536 bake-miss faces came out pure black; they now take the UVs of their nearest good face.
   - Normal-map texels that a ray hit from behind were clamped to flat.
3. **White serrated fringe.** This had two causes:
   - a beaded "zipper" ridge in Tripo's geometry along both forearms (worst on the right);
   - rim light from the reference image's blue background, baked into the arm texture.

   **Fix:** I smoothed the ridge out of the source and the low mesh. Arm skin is now a smoothed skin-tone field that
   keeps the texture's detail but clamps rim light and dark specks. The normal map is flattened along the ridge.
4. **Shoulders and armpits.** I smoothed the Clavicle/Upperarm/Spine weights around each shoulder. The stretched dark
   armpit crease and the skin blotch inside the sleeve were recoloured to shirt navy.
5. **Twist bones are now weighted and driven:**
   - Upper arm: the shoulder half is weighted to `*_UpperarmTwist01`, which carries **half** the upper-arm roll.
     It uses a Copy Rotation of the Y twist only, measured in the space of a new swing-only helper `*_UpperarmSwing`
     (Damped Track). The elbow half stays on `*_Upperarm` with full roll.
   - Forearm: the wrist half is weighted to `*_ForearmTwist01`, which takes **55% of the hand roll**
     (Copy Rotation, Y only, local).
   - Rest drift is 4e-7, so the constraints do nothing at rest.
6. **Fingers.** Both hands were re-weighted with Blender bone-heat, solved per hand at 10× scale because heat fails at
   Tripo's tiny scale, then lightly smoothed at the knuckles.
7. **Corrective Smooth** sits after the Armature modifier (length-weighted, 8 iterations, factor 0.5, `only_smooth=False`,
   rest = bind pose, bound at rest). It is masked off the head and face (`CS_mask`) so it can't soften expressions.
8. **Face.**
   - **Neutral basis:** the Tripo head was turned 9° and tilted 8°, and I straightened it. The smirk was removed by
     mirroring the face: the upper face (open eye, calmer brow) comes from his left side and the lower face (flatter
     mouth corner) from his right. Geometry and textures were both re-baked from the mirrored source.
     I also lowered the mouth corners and raised the inner brows.
   - **Real eyes:** I cut out the painted eye openings and tucked the lid rims in toward the eyeball. Two eyeballs
     (`Leo_Eye_L/R`, procedural hazel iris, glossy coat) sit at the eye centres. The existing `L_Eye`/`R_Eye` bones
     were re-aimed so each one's head is at its eyeball centre, and rotating them turns the eyes.
   - **Mouth:** I cut the lip slit along the detected lip line and added lip thickness. There is a mouth interior:
     `Leo_MouthBag`, `Leo_TeethUpper/Lower` and `Leo_Tongue`, all auto-fitted inside the head. The lower parts follow
     the jaw through **drivers** (simple expressions, so no Python auto-run is needed) from `jaw_open`/`vis_A`/`vis_E`/`vis_O`.
   - **Shape keys on `Leo_Body`:** `blink_L`, `blink_R`, `eyes_wide`, `brows_up`, `brows_down`, `brows_angry`,
     `brows_sad`, `smile`, `smile_L`, `smile_R`, `frown`, `jaw_open`, `vis_A`, `vis_E`, `vis_O`, `vis_M`.
     The slider maximum is 1.6 for overdrive.
   - Blinks rotate the lids around each eyeball centre, so a lid can never pass through the eye and no black bar
     can show.
9. **Scale.** The armature object is scaled by **1.8855**, which makes Leo **1.85 m**. The scale is not applied, so
   bone-space animation authored on the Tripo skeleton (including root motion) plays unchanged.

## Honest verdict (v2 sheets)
| Area | v1 | v2 | Notes |
|---|---|---|---|
| Shirt cracks (all poses) | FAIL | **PASS** | The chunk seams are welded and no cracks appear in any pose. |
| White serrated fringe (arms) | NOTE | **PASS** | It's gone at normal and close distances. A faint skin seam line is visible only in extreme macro. |
| Shoulders, T-pose | WARN | **PASS** | |
| Shoulders and armpit, arms overhead | FAIL | **WARN** | No tear and no blotch now; it reads as a fabric fold. In close-up the sleeve hem against the armpit skin looks slightly ragged, because shirt and arm are one fused Tripo surface. Fine for normal shots; avoid macro shots of a raised armpit. |
| Elbows 120° | PASS | **PASS** | |
| Wrists/forearms (60° roll) | WARN | **PASS** | The roll is now spread across the forearm, with no crack lines or thinning. |
| Fingers/fists | FAIL | **PASS (left) / WARN (right)** | Both read as clean fists, with no blob and no tear. The right hand's fingers are partly fused at their bases in the Tripo source, so in extreme close-up the right fist shows a small darker smear at the knuckles. |
| Neck (head turn) | PASS | **PASS** | |
| Hips, knees, ankles, stride | PASS | **PASS** | |
| Face neutral | (smirk) | **PASS** | A pleasant neutral face. The painted nasolabial folds stay, which fits mid-40s Leo. |
| Expressions | n/a | **PASS / subtle** | Surprised, angry, blink, A, E and O read clearly. Happy, sad, M and the sly grin are subtle at 1.0, so push them to 1.2–1.6 for a stronger read. |
| Eyes rotate | n/a | **PASS** | The eye bones turn the eyeballs, which have a white, an iris and a pupil, so there are no black-hole eyes. |

## Not done / known limits
- There is no jaw bone. Jaw opening is done with shape keys, and the teeth and tongue follow through drivers.
- There is no tongue animation and there are no separate upper-lip or lower-lip keys beyond the visemes.
- The 3/4 views of the hair show a small dark notch above the forehead: a fly-away Tripo curl, recoloured to hair.
- Clothes are fused to the body, as on every Tripo model. Extreme overhead or crouched poses stretch the fabric texture.

## v3 (`leo_rigged_v3.blend`): shoulder pass, after client feedback on `close_A_shoulders`
- **X lines across the chest:** these were the v1 chunk seams, and they were already gone in v2 after the weld.
  The chest shows no seam lines in any v2/v3 pose.
- **Added in v3:**
  - **Clavicle follow:** a driven helper `*_ClavicleRaise`, added to the Clavicle with Copy Rotation (ADD, local), so
    Clavicle animation is kept. It raises the clavicle 0 → 20° as the upper arm lifts past 60°: about 9° at T-pose,
    20° overhead. Lift is measured as `2(x²+z²)` of the Upperarm quaternion, a simple expression, so no Python auto-run
    is needed.
  - **Shoulder weights:** smoothed across Clavicle, Upperarm, UpperarmTwist01, Spine02 and Spine01.
  - **Sleeve ownership:** the sleeve underside and inner arm are split from the torso side by surface normal, and the
    sleeve tube is given fully to the arm chain. The shirt side just below the armpit rides up with the arm (≤45%).
  - **Driven correctives:** `shoulder_corr_L/R` are driven by arm lift. They tighten the loose sleeve toward the arm and
    push the deltoid cap outward.
  - **Corrective Smooth:** 14 iterations.
  - Volume-preserving (dual-quaternion) skinning was tested and rejected: it inflates the shoulders into balloons with
    the arms forward.
- **Shoulder sheet:** `leo_v3_shoulder_check.jpg` (T-pose, arms 45° down, overhead and forward; front, 3/4 and side).

**Honest verdict:**

| Pose | Verdict | Notes |
|---|---|---|
| Arms 45° down | **PASS** | Rounded shoulder, clean sleeve. |
| T-pose | **WARN** | The shoulder line is continuous and the clavicles lift, but the sleeve reads as a stiff cuff with a dark inner rim, and there is a fold and a dark crease under the armpit. |
| Arms forward | **WARN** | The back of the sleeve and deltoid look puffy. |
| Overhead | **FAIL in close-up** | The loose sleeve and shirt side stretch into a flat sheet. |

The v3 changes give only a small visible gain over v2.

**Root cause:** the Tripo mesh was generated with the arms hanging at the sides, with a loose sleeve fused to the torso.
Every lift above about 60° has to stretch fixed fabric geometry. Weights and procedural correctives cannot create the
missing cloth.

**Real fixes:**

1. Regenerate Leo in Tripo from a T-pose or 45° A-pose image (arms out, fitted sleeves), then re-run this pipeline.
   The pipeline is scripted, so this is about 1–2 h. Best option.
2. Re-bind the current mesh in a 45° arm pose: re-pose the mesh and change the arm bones' rest pose. This halves the
   stretch both ways, but raw Tripo clips then need retargeting rather than direct playback.
3. Have an artist hand-sculpt corrective shapes for T-pose, overhead and forward.

Until then, stage Leo with his arms below shoulder height in close shots.

## v4 (`leo_rigged_v4.blend`): review fixes (armpit hem, right fist, face)
Builds on v3 (clavicle follow and shoulder correctives are kept). v2 and v3 stay in the folder untouched.
Sheets: `leo_v4_rig_check_sheet.jpg`, `leo_v4_rig_check_closeups.jpg`, `leo_v4_face_sheet.jpg`, `leo_v4_shoulder_check.jpg`.

1. **Sleeve hem.**
   - The shirt is now cut from the arm along a straight ring at the hem, perpendicular to the upper arm.
   - A navy fabric lip (1.3 mm) folds inside the sleeve, and a skin skirt continues the arm 12 mm up under the sleeve,
     so no gap can show.
   - Stray skin/navy faces on the wrong side of the hem were recoloured.
   - Sleeve vertices are weighted to Upperarm, UpperarmTwist01 and Clavicle only, fading back to the smooth seam
     weights near the shoulder (`s3_surgery.sleeve_hem_cut`).
   - **Overhead, the hem is now a clean edge** with no tears or slits.
2. **Right fist.**
   - The fused right hand was replaced by the clean left hand, mirrored and aligned to the right wrist frame.
   - It is stitched to the forearm with a triangle zipper; there are no open edges.
   - Its weights were remapped L→R and re-solved with bone-heat (`s3_surgery.mirror_left_hand_to_right`).
   - **Both fists are now clean.** A faint skin-tone line remains at the right wrist, where the mirrored hand's texture
     meets the right forearm. It is visible only in close-up.
3. **Face.**
   - **Neutral:** the mouth corners are lowered to level and the baked smile creases are smoothed. The lip line is now
     level. The painted cheek-crease shading in the texture still gives a slightly friendly read; a texture repaint
     would remove it.
   - **New composite keys that read at 1.0:**
     - `happy`: broad smile, cheeks up, eyes squinted, upper lip lifted.
     - `sad`: brows inner-up, mouth corners down, upper lids lowered, lower lip out.
     - `angry`: brows hard down-in, lips pressed, nostrils flared, lids narrowed.
   - All component keys are kept.
   - **Real jaw bone `Jaw`:**
     - It is a child of Head, pivots at the jaw hinge, and the lower face, lower teeth, tongue and lower mouth bag are
       weighted to it.
     - It can be animated directly.
     - `vis_A`, `vis_E`, `vis_O` and `happy` add their opening through a driven helper, `Jaw_viseme`, via Copy Rotation
       (ADD), so animators can still key the jaw freely.
     - The old `jaw_open` key is removed (use the bone).

**Honest verdict (v4):**
| Area | Verdict |
|---|---|
| Overhead armpit / sleeve hem | **PASS**. The hem is clean. The shirt side under the arm still shows soft fabric folds overhead. |
| Right fist | **PASS**. A faint wrist tone line shows in close-up only. |
| Left fist | PASS |
| Face: happy, sad, angry, surprised, blink, A/E/O/M | **PASS**, all distinct |
| Jaw bone | PASS |
| Neutral | **PASS with note**: the mouth line is level; the painted crease shading leaves a slight friendly look |
| Shoulders (see `leo_v4_shoulder_check.jpg`) | Unchanged from v3: 45° down PASS, T-pose and forward WARN, overhead fabric stretch. The root cause is the Tripo arms-down mesh. |
