# FILM 003 – final characters

Built by `tools/final/build_character.py <name>` (run from the repo root). Checks: `tools/final/check_character.py <name>`
(pose + face sheets in `review/final_checks/`), line-up: `tools/final/lineup.py` → `review/characters_final_lineup.png`.

## Files
| file | character | height | source |
|---|---|---|---|
| elias.blend | Elias (child) | 1.10 m | Tripo elias v2, 4K texture upscale |
| mara.blend | Mara | 1.65 m | Tripo mara v1, 4K texture upscale |
| officer.blend | Officer | 1.80 m | Tripo officer v1, 4K texture upscale, green hair-mask leak removed |
| merchant.blend | Merchant | 2.00 m | `raw/merchant_v2_fixed.glb` geometry (grafted legs, shortened arms) + 4K upscale image transferred by UV, skin de-speckled |
| baker / butcher / pedestrian / waiter / crowd_a .blend | minor cast | 1.62 / 1.86 / 1.76 / 1.72 / 1.60 m | Tripo text_to_model (hd v3.1), 2K |
| crowd_b / crowd_c / crowd_d .blend | crowd variants | 1.68 / 1.70 / 1.55 m | re-coloured (clothing hue shift) copies of crowd_a / pedestrian / baker |

Textures live in `textures/` (relative paths). Task ids for everything are in `../tripo_tasks.txt`.

## Conventions
* Collection `<NAME>` holds `<name>_rig` (armature) and `<name>` (mesh, child of the rig). Feet on z = 0, **facing +X**, left = +Y
  (same as 06_Animatic / paint_look_test). Rest pose is the Tripo T/A pose.
* Heroes ~240k tris, minors ~120k tris (decimated from the 1M-tri Tripo meshes).
* Mesh custom props: `height_m`, `facing`, `eye_world`.

## Rig
Bones: `root, hips, spine, chest, neck, head`, `shoulder/upper_arm/forearm/hand.L|R`, `thigh/shin/foot/toe.L|R`, `face` (control, non-deforming).
Joint positions are measured from each mesh (arm slice centroids, leg split, foot extent). Weights: nearest-bone on a watertight
voxel proxy, diffused over the proxy surface, transferred to the render mesh (Blender's heat weighting returns empty groups in
the headless bpy module). No IK / no finger bones – hands are single bones (mitten-style). Poses checked: walk, reach, sit, kneel, hug.

Tripo auto-rigs (mixamo spec) were also generated for elias/mara/officer (ids in tripo_tasks.txt) but are not used: they are on the
un-decimated meshes, cannot cover the fixed Merchant, and one consistent in-house skeleton is easier for the shot scripts.

## Face controls (lip-sync)
Shape keys `jaw_open, mouth_wide, mouth_O, smile, sad, brows_up, brows_down, blink_L, blink_R`, each driven by the same-named
custom property on pose bone `face` (0–1). Key the bone props, or drive them from a viseme map, e.g.
A/I → jaw_open .7 + mouth_wide .4 · O/U → jaw_open .4 + mouth_O 1 · E → mouth_wide .8 + jaw_open .3 · M/B/P → all 0 · F/V → jaw_open .15.
The Tripo heads have fused lips (no mouth cavity): the painted material darkens a `mouth_mask` band as `jaw_open`/`mouth_O` rise,
so an open mouth reads as a dark mouth shape. Blinks slide lid skin down over the painted eye.

## Shader
`paint_look_test.py` v1 look (3-band painted light, violet shadows, warm light, curvature edge pick-out, brush field, cool rim, ink + Kuwahara
in comp) with the **streak fix**: stroke breakup and stroke modulation are fully off inside the face mask, the face is lifted toward
the albedo, and the brush field / face mask use the stored rest-pose coords (`rest_co`) so they do not swim when the rig moves.
Use `paint_look_test.setup_world / setup_lights / setup_render` for the matching world, lights and compositor.
