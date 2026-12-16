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

## Checks on the packaged file (Dec 16, 23:15 UTC)
- Preview `preview/EagleBeak_v101_preview.mp4` (540×960, 30 fps, 28.9 s, VO + CC0 SFX + captions), rendered from this exact .blend and watched on all 18 contact pages.
- `style_check.py`: **PASS 5/5** (sat 0.386, vivid 0.325, contrast 0.229, highlights 0.051, cool-blue 100 %).
- `limb_check.py` (step 4): 0 hits. `body_prop_cross.py` (step 4; putty, pin, prosthetic, syringe, exam top, eagle): **0 visible crossings**.
- `clip_scan.py` (step 4): flags f533–761 (S4), all "other" hits of Adam's gloved forearm (VetB) against the *masked-out* torso of the
  second MPFB rig (VetA). clip_scan turns MASK modifiers off, so it tests geometry that is never rendered; nothing is visible in those frames.
- Further S9 notes from the watch: the trout lies on a feeding-post top that is partly hidden behind the fish (can read as floating);
  the torn chunk reads as a thin sliver for ~0.5 s; the enclosure fence carries barbed wire.

## Director fixes (Dec 16, 23:50 UTC)
- Preview has no frame stamp (render stamp off; unchanged frames 1–963 cleaned by cropping the stamp band, 965–1735 re-rendered at 2 spp).
- S9 rebuilt: no fence, no ground plane, no post. She stands on her perch against the sky gradient with a trout held in her beak,
  shakes and tears at it, tilts back and swallows it, then a push-in on her head lifting proudly on "normally again"
  (the scan's wings cannot spread, so this replaces the wing spread).
- Pin enlarged to 16 mm × Ø4.8 mm and glue bead to ~1 cm. The pin is still hard to see in the side macro: it sits where the
  missing tip was, partly behind the gloved fingers while it goes in.
- style_check on the new preview: PASS 5/5.
