# C22 "She Poured Concrete Into A Storm Drain": ConcreteDrain_v101 (Batch 3 HQ v2)

Vertical 1080×1920, 60 fps, Cycles, one camera (hard cuts at 197, 373 and 1500, swarm wipe at 2048), timed to the client VO
`ConcreteDrain_v101_VO.mp3` (40.9 s). Film frames **1–2515**. Plan: `blender/director/plans/ConcreteDrain_PLAN.md`.
Status: **PREVIEW ONLY** (client order: tonight's deliverable is the watched 540×960/30 fps preview, no final render).
Preview: `preview/ConcreteDrain_v101_preview.mp4` (VO + on-screen SFX + captions), contact pages `preview/pages_p01–p26.jpg` (every preview frame, watched).

## Story (shots → TIMING.md)
S1 Mia tips a wheelbarrow; wet concrete glugs into the curb drain → S2 inside the shaft the concrete chases the lens and sets →
S3 the sealed mouth, the little "sinkhole" dip, Mia nods → S4 the front of the street sinks away: a clean soil cross-section with her
plugged pipe → S5 the network: inlets → main pipe → pond, her plug glows red → S6 sun-shower, water stands on the plug and climbs to
the gutter → S7 the street becomes a lake, Adam wades, mosquitoes rise and rush the lens → S8 Leo (code officer) holds out the order,
whip to the $/DAY counter ticking $300 → $2,100.

## Cast
Mia Chen (homeowner), Leo Hartley (code officer), Adam Shah (neighbour): studio Tripo GLBs, auto-rigged here
(`scripts/rig_tripo.py`: landmarks from the mesh, voxel-proxy bone-heat weights transferred to the 180–220k mesh). No face shape keys
(expression kit pending): Mia's fixed smile is only shown face-on in S1/S3 (pouring, satisfied); in S8 she is seen from behind.

## Rebuild
```
blender -b --python scripts/rig_tripo.py -- <cast glb> chars/<name>_rig.blend <name> <height_m>     # mia 1.65, leo 1.86, adam 1.78
blender -b --python scripts/build.py -- <asset_dir> built_51s.blend      # asset_dir: assets/*.glb (Sketchfab) + ph/* (Poly Haven)
blender -b built_51s.blend --python ../pipeline/retime_to_vo.py -- anchors.json ConcreteDrain_v101_VO.mp3 ConcreteDrain_v101_60fps.blend
blender -b ConcreteDrain_v101_60fps.blend --python scripts/preview_hq.py -- OUT 2          # 540x960, 30 fps
python3 scripts/mix_audio.py mix.wav ; python3 scripts/captions.py . <C22_VO.words.json>
```
Checks run on a copy with MPFB-style bone names (`scripts/mpfb_names_for_checks.py`).

## Logo
DA KRAS FILMS decal on the wheelbarrow tray (S1/S3) and the plate above the $/DAY counter (frames 2229–2515).
