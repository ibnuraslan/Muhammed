# FILM_004 – rigged characters

Built by `../tools/build_f004.py` (run from the repo root):

    blender -b -P FILM_004_THE_MONSTER_BEYOND_THE_WALL/02_Characters/tools/build_f004.py -- rowan elara ...

Checks (pose + face sheets → `review/final_checks/<name>_poses.png`, `<name>_face.png`):

    blender -b -P FILM_004_THE_MONSTER_BEYOND_THE_WALL/02_Characters/tools/check_f004.py -- rowan ...

Look: **true stylised 3D** (director, 2026-12-20). The Tripo PBR material is kept (roughness 0.7, low spec);
there is no painted shader. Light and grade it in the shot.

## Files
| file | character | height | source (ids in `../tripo_tasks.txt`, `../secondary_tasks.txt`) |
|---|---|---|---|
| rowan.blend | Rowan (LOCKED v2c) | 1.50 m | rowan_v2c, 4K |
| elara.blend | Elara | 1.65 m | elara_v2, 4K (v3 refine rejected – read as a teenager) |
| varen.blend | Captain Varen | 1.85 m | varen v1, 4K (brief match: mantle, charcoal, big crest) |
| varen_alt.blend | Captain Varen (alt) | 1.85 m | varen_v2 refine, 4K (older/realer face, coat drifted green, no mantle) |
| guard_gate.blend | gate guard (bitten guard) | 1.80 m body | guard_gate_v2, 2K – spear cut out of the fused mesh into `guard_gate_spear`, bone-parented to `hand.R` (rigid prop; unparent/hide to drop it) |
| guard_cavalry.blend | cavalry guard | 1.78 m | v1, 2K |
| guard_veteran.blend | veteran convoy guard | 1.82 m | v1, 2K |
| sec_*.blend | secondary cast (18) | see `../prompts_secondary.json` | Tripo hd v3.1 standard geometry, 2K, ~120k tris |
| horse_black.blend, horse_mare.blend | merchant horse, old draught mare | 1.70 / 1.65 m withers | Tripo auto-rig (quadruped, Tripo skeleton), `../tools/build_horse.py` |

Textures in `textures/` (relative paths).

## Conventions (same as FILM_003)
* Collection `<NAME>` = `<name>_rig` (armature) + `<name>` (mesh, child of rig). Feet z = 0, **facing +X**, left = +Y.
  Rest pose = Tripo A/T pose. Mesh custom props: `height_m`, `facing`, `eye_world`, `head_r`.
* Heroes ~240k tris, secondary ~120k tris.

## Rig
FILM_003 skeleton (`FILM_003_THE_SHADOW_MARKET/tools/final/build_character.py`, reused, not copied):
`root, hips, spine, chest, neck, head`, `shoulder/upper_arm/forearm/hand.L|R`, `thigh/shin/foot/toe.L|R`,
`face` (control, non-deforming). Joints measured from the mesh; weights = nearest bone on a voxel proxy,
diffused, transferred. No IK, no finger bones (mitten hands).

## Face (lip-sync / expressions)
Shape keys `jaw_open, mouth_wide, mouth_O, smile, sad, brows_up, brows_down, blink_L, blink_R`, each driven by the
same-named custom property on pose bone `face` (0–1). The material darkens a `mouth_mask` band as jaw_open / mouth_O
rise (Tripo lips are fused, no mouth cavity).

FILM_004 addition: the face frame (eye level, eye spacing, eye radius, mouth line, mouth centre) is **measured from
the albedo** (`auto_face` in build_f004.py): skin box → sclera inside the eye band → nose tip → darkest lip band
below it. Mouth shapes are centred on the measured lips, eye/brow shapes on the measured eyes.
Fallbacks: one eye found -> mirrored; no plausible sclera (small/dark eyes) -> skin-box proportions. Manual overrides
(eye height / spacing / centre line / eye-to-mouth distance, in metres) live in the `C` table of build_f004.py:
gate guard, cavalry, veteran, woman_friend, elder_healer, musician, child_refugee.

Known limits: blinks close ~80% (a sliver of eye remains on big-eyed faces); hair locks in front of the eyes
(Elara) get pulled by the blink; bearded mouths (Varen, veteran, elderly prisoner) are hidden – the darkening is
mostly invisible under the moustache, which is fine for lip-sync at distance but not for close-ups.
