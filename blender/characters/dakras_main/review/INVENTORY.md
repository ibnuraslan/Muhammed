# Da Kras main character: Body_Rig FBX inventory (step 1, as-is), Dec 19 2026
Source: `blender/characters/dakras_main/Body_Rig.zip` (branch claude/beautiful-ptolemy-c5vrcq, commit 42c50dab), which contains
`tripo_convert_f3d44132-….fbx` (3.67 MB) and `….fbm/NORMAL.jpg` (69 KB, 1024²). Imported into Blender 5.2.2 with the default FBX importer.

## Views (540×960, Cycles 64 spp, aqua glow, model unchanged)
`dakras_main_asis_front_540x960.png`, `…_three_quarter_…`, `…_side_…`, plus the sheet `dakras_main_asis_3views.jpg`.
The only scene change is the ParentNode rotated 90° about Z, so the model faces the camera axis. The mesh, materials and rig are untouched. Script: `render_asis_views.py`.

## Hierarchy and scale
- `ParentNode` (empty) → `Armature` → 27 skinned meshes (`tripo_part_0` … `tripo_part_26`), each with an Armature modifier.
- **Height 1.15 m** (armature bounding box 0.724 × 0.146 × 1.15 m in A-pose). This is not real scale: it needs to be scaled ×≈1.57 to 1.80 m before use.
- The model faces −Y in the file. Rest pose is an A-pose.

## Meshes: 27 parts, 31,977 verts, 31,960 faces, 63,670 tris
| part | verts | faces | tris | UV | guess (by position/size) |
|---|---|---|---|---|---|
| 0 | 9,480 | 9,211 | 18,352 | none | head + hair |
| 2 | 3,459 | 3,457 | 6,914 | none | torso / tee |
| 3 | 3,258 | 3,302 | 6,449 | yes | cargo shorts |
| 4 | 2,842 | 2,843 | 5,680 | yes | face |
| 1, 8 | 1,656 / 1,687 | 1,654 / 1,685 | 3,308 / 3,370 | none | arms (R / L) |
| 9, 10 | 742 / 742 | 740 / 744 | 1,480 / 1,480 | yes | lower legs |
| 5, 21, 22 | 281 / 182 / 126 | 280 / 180 / 124 | 558 / 360 / 248 | none | flip-flop soles / straps |
| 6, 14 | 390 / 279 | 400 / 290 | 776 / 554 | none | feet |
| 12, 13 | 290 / 382 | 289 / 386 | 576 / 760 | none | shorts cargo pockets |
| 16, 17 | 57 / 183 | 58 / 194 | 104 / 362 | 16 yes, 17 none | hands/pocket details |
| 26 | 79 | 81 | 154 | none | fly / button |
| 7, 18 | 104 / 121 | 107 / 119 | 204 / 238 | yes | eyes |
| 11, 15, 19, 20, 23, 24, 25 | 437, 149, 171, 156, 128, 62, 29 | 450, 149, 169, 169, 138, 69, 30 | 868, 294, 338, 308, 252, 116, 54 | 11/15/25 yes, others none | nose, ears, mouth, brows, small facial parts |
Low poly overall (63.7k tris) and **18 of the 27 parts have no UV map** (only parts 3, 4, 7, 9, 10, 11, 15, 16, 18, 25 have one).

## Materials and textures: NO COLOUR
- 27 materials (`tripo_part_N_material`), all a Principled BSDF with **Base Color at the default (0.8, 0.8, 0.8)**, unlinked.
- **No colour texture** is embedded or referenced in the FBX: no PNG/JPG data inside (0 JPEG/PNG signatures), and the only referenced file is `NORMAL.jpg`.
- **No vertex colours** (0 colour attributes; no `LayerElementColor` in the FBX).
- `NORMAL.jpg` (1024²) is wired through a Normal Map node on 10 parts (3, 4, 7, 9, 10, 11, 15, 16, 18, 25); the others have an empty Normal Map node.
- `Segmented_Quad.zip` is the same: its FBX also references only `NORMAL.jpg`, with no colour.
→ The red tee, charcoal shorts, grey flip-flops, black hair and skin have to be **assigned by us** per part (or re-exported from Tripo with a base-colour/PBR texture).

## Skeleton: 65 bones, Mixamo names (`mixamorig:`)
Hips; Spine, Spine1, Spine2; Neck, Head, HeadTop_End; Left/Right Shoulder, Arm, ForeArm, Hand;
fingers Thumb/Index/Middle/Ring/Pinky 1–4 on each hand (40); Left/Right UpLeg, Leg, Foot, ToeBase, Toe_End.
No face bones (no jaw or eye bones) and no shape keys.
