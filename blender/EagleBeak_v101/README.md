# EagleBeak_v101: C21 "They Rebuilt An Eagle's Broken Beak" (HQ v2, preview stage)

Timed to the client VO (`EagleBeak_v101_VO.mp3`, 28.19 s): **frames 1–1735, 60 fps (28.9 s)**. The VO is packed in the .blend.
Plan: `blender/director/plans/EagleBeak_PLAN.md` (audited). Beats: `TIMING.md`. Render sheet: `SETTINGS.md`. Credits: `CREDITS.md`.
Status: **ON HOLD: preview only** (client: preview tonight, no full renders).

## Shots
1. Bullet-time in the sky: a copper bullet clips the bald eagle's hooked beak tip; keratin shards and feathers fly (0.46 s = "shattered").
2. Clinic (teal walls): she dips to a steel bowl, the meat slips out of the broken beak twice, head shake.
3. Adam Shah (grey tee) and Mia Chen (mustard tee) lean in behind the exam table (rigged, natural lean / head turns / forearms).
4. Macro: Adam's gloved hand flat on her wing; Mia presses grey putty onto the stump and pulls the mould away.
5. CAD monitor: wireframe scan of the stump, the missing section drawn in orange and snapped on.
6. 3D printer: the same tip grows layer by layer under a glowing nozzle on gantry rails.
7. Pin pushed into the stump (gloved pinch).
8. The printed tip slides home on the pin; dental glue from a syringe; she shakes her head.
9. Outdoors in the enclosure: she tears into a trout on a feeding post and swallows, head up.

## How it is built (all reproducible)
- `scripts/build_set.py` → base scene (clinic/printer/props/MPFB gloved forearms reused from ToucanBeak_v009, teal repaint,
  sky-gradient world, AgX Punchy + S-curve + compositor saturation 1.3).
- `scripts/anim.py` → every shot, eagle rig (`rig_eagle.py`), cast rig (`rig_cast.py`), VO retime (`VO_ANCHORS`).
- `scripts/preview540.py` (540×960, every 2nd frame = 30 fps), `scripts/captions.py`, `scripts/mix_sfx.py` (VO + CC0 SFX).
- Eagle: CC0 golden-eagle scan recoloured as a bald eagle (white head, yellow beak, brown body), hand-built neck/head rig.

## Known issues / deviations
- The director plan's wing spread at the end is not built (the scan's wings are folded and cannot spread cleanly);
  the film ends on her eating and lifting her head. No release flight (accurate: Beauty stayed at the sanctuary).
- The sky is the closest AgX-Punchy match to the approved gradient (~#6FADD3 horizon → ~#247FC6 top);
  AgX cannot display #5CCFF5 itself.
- The pin and the glue bead are small (macro at ~30 cm); they read best in the 1080p render.
- Some beats were compressed to fit the VO (e.g. the two failed bites run ~1.4× faster than authored).
