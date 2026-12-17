# HighwayHouse_v101: "They Built A Highway Around His House" (C32, HQ v2)

Rebuilt from scratch for the Batch 3 HQ v2 brief, with the new cast and the new look.
Timed to the client's voiceover `blender/briefs/batch3/vo/C32_VO.mp3` (42.4 s of VO; film frames 1–2574 at 60 fps = 42.9 s with the tail).
Plan: `blender/director/plans/HighwayHouse_v101_PLAN.md` (Visual Storytelling Director, audited). Beat table: `TIMING.md`.

## What is on screen
| Shot | Frames | Story |
|---|---|---|
| S1 | 1–174 | Bright drone dive onto the little house marooned in a six-lane ring highway, traffic streaming round it |
| S2 | 175–434 | Porch: Benny Walsh (navy suit) offers Leo Hartley a **$200,000** cheque; push-in to the cheque in Benny's fingers, Leo behind |
| S3 | 435–521 | "He refused": Leo shakes his head twice, turns and walks back into his house |
| S4 | 522–916 | Time-lapse: the excavator stops at his fence, the embankment rises round the house, asphalt wipes round the ring, lanes paint on; crane to top-down |
| S5 | 917–1214 | Leo crouch-walks through the concrete pipe under the road and comes out into his yard; the camera swings to the house |
| S6 | 1215–1370 | "He had managed to keep the house": Leo looks up at it, nods, one open hand toward it |
| S7 | 1371–1646 | Traffic starts: cars, then a stream (and the DA KRAS FILMS truck) pass behind the wall beside him; a dusk time-lapse that never goes dark |
| S8 | 1647–1889 | Kitchen (teal walls): the truck passes the window, the dishes rattle, the picture frame falls at "shake" |
| S9 | 1890–2162 | He comes out of the far end of the pipe and walks slowly to his packed car; looks back |
| S10 | 2163–2574 | The car drives away with Leo in it; the camera rises back to the opening top-down (loop) |

No side gags, no animals, no extra people. One hand contact: Benny's grip on the cheque.

## Cast and assets
- Leo Hartley (homeowner) and Benny Walsh in the suit: the studio's Tripo cast models, decimated to about 210k vertices,
  with a hand-built armature and computed weights (`scripts/01_rig.py`). Skin is untinted.
- Real free assets (Sketchfab CC-BY and Poly Haven CC0, see `CREDITS.md`): house, cars, semi truck, excavator, bulldozer,
  trees, picket fence, kitchen table, chair, dishes, picture frame, cardboard boxes, plus asphalt, concrete, grass, plaster and floor textures.
  The ring road, embankment, culvert pipe and kitchen walls are procedural with real textures.
- Sky: the approved sky-blue gradient (#5CCFF5 at the horizon to #0E8FCF overhead), no clouds.

## Sound
`HighwayHouse_v101_MIX.mp3` = voiceover + synced SFX, packed in the .blend from frame 1. Every SFX has its source on screen
(footsteps on each foot plant, cheque, machines, cars, truck, dishes, frame). The clips come from the studio's CC0 SFX library
(branch `claude/sfx-library`, `sfx_library/INDEX.csv`): `sfx/sfx_map.json` names each clip, `sfx/build_kit_lib.py` trims it around its hit,
`sfx/cues_lib.json` places it on its frame and `sfx/mix.py` mixes it under the VO (ducked 4 dB). The older synthesised kit (`sfx/synth_kit.py`, `sfx/cues.json`) is kept only as a fallback.

## Rebuild
`scripts/build.sh WORKDIR ASSETS_DIR` runs 00_prep_cast → 01_rig → 02_set → 02b_assets → 02c_kitchen → 03_anim → mix → 05_package.
Body checks for these rigs: `scripts/04_checks.py` (the pipeline's clip_scan/limb_check/body_prop_cross need MPFB names).
