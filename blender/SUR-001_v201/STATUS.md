# SUR-001_v201 "A Knife Went Through His Eye and Brain — And He Was Still Talking": build status log
Branch `claude/sur-001-v201`. Nothing has been sent to the client. No paid renders. No VO yet (script-timed, see TIMING.md).

## 21:35 UTC, Dec 23 (T+1:30)
- Read CLAUDE.md, LESSONS_LEARNED, PRODUCTION_RULES, STYLE_ANIMATED, the sheet brief + batch3_nl CAST_AND_BRIEF.
- Director plan written and audited (pass 2 = PASS): `blender/director/plans/SUR-001_PLAN.md` (17 shots, f1–5301, ~60% close-ups).
  MAIN = the patient (lead, ~74% on screen), OLDER = neurosurgeon, SECOND = assisting doctor. WOMAN not used.
- Cast: MAIN extracted from the packed C27 file (C32 hair/moustache fix re-applied), OLDER + SECOND from claude/cast-nl-rigs (READY).
- Assets: Sketchfab CC-BY via Objaverse (hospital room scan used as the ward, IV stand, cabinet, kitchen knife, skull, brain),
  Poly Haven CC0 (tiles, terrazzo, tool cart, stool, medical box, ceiling lights, plant, hospital HDRI), Freesound CC0 SFX. CREDITS.md.
- Built (`scripts/set.py` → `film.py` + `perf.py` + `devices.py` + `camera.py`, `section.py`, `portal.py`; rebuild ~1 min):
  Set A hybrid OR (teal tiles, hinged OR table, mobile CT gantry on rails, portrait boom monitor, vitals monitor, surgical lights),
  Set B ward (scanned room recoloured mint, window + blinds, ward monitor, pillow, heightfield blanket),
  Set C cross-section stage (skull + brain cut through the right eye, knife on the section, artery, bone flap, dotted cut line).
  Knife on MAIN's head bone (gauze ring + convex pad), the free knife drawn back along its axis by OLDER's gloved hand
  (hand solved onto the handle every 3 frames), nitrile gloves, scrub caps (OLDER cap recoloured, SECOND bouffant), masks,
  monitors with a slice-by-slice CT reveal, two pixel-matched monitor portals (pre-rendered Set C stills, EXR linear), brain-function
  graphics on the ward monitor, highlight devices (yellow knife outline, white eye ring, red artery rings/flash, red ghost blades,
  green blade path, mm ruler, cyan skull-window dots, flap lift, green access ring), logos on the gantry and the bedside table.
- Plan deviations (plan's own fallbacks): S3 ghost slump → MAIN sags and recovers (real acting, no double exposure);
  the anaesthesia drape screen dropped (it blocked the lens); the knife is laid on no tray: OLDER lifts it clear and shows the full length.
- Test sheets (5 rounds) fixed: knife material wiped by the outline device, olive portal frames (screen transform), crown-shaped caps,
  spiky blanket, boxy drape, OLDER's straight-arm reach (moved closer + lean), blurred fist in the S12 macro (70 mm f/16),
  ward portal exit inside the wall (monitor turned to face the room), boom arm crossing the screen, lights visible to camera,
  a persistent-data render glitch (persistent data is OFF in the preview and the package).
- **Preview render started 21:24 UTC**: 540×960, every 2nd frame (2651 frames, 30 fps), 6 spp + OIDN, motion blur, 4 workers × 1 thread.
  Measured ~63 s/frame per worker → ~15.8 s/frame overall → **ETA ≈ 09:00 UTC Dec 24**. Watching frames as they land.

## 22:35 UTC (T+2:30)
- Watched the first 172 preview frames (S1 hook, S6 monitor, S11 withdrawal, S15 ward). Fixed and restarted the render on the fixed file
  (affected frames deleted, the rest kept):
  - the yellow knife outline painted over the whole handle (the Solidify shell kept a copy of the surface) → displaced shell, back faces
    only: a clean rim; the knife's clear coat removed (it mirrored the ceiling light as a cream handle);
  - S6–S7 held ~5 s on a finished CT image → the slice-by-slice CT reveal (scan bar + cyan frame + rotor hum) now runs on camera, f1290–1400;
  - S11–S13 the tee showed above the drape and fingertips poked through it → drape extended to below the chin, 3 cm clearance.
- Cast-rig limb check (arm/hand vs torso/head/legs, left vs right arm, every 6th frame, in-frustum): **MAIN 0, OLDER 0, SECOND 0 hits**
  (`checks/limb_*.json`).
- Package trial: 94.6 MB packed (scan meshes welded + decimated, never-used shape keys removed, textures capped/JPEG), under 95 MB.
- Render restarted 22:31 UTC: 52/2651 frames valid, 4 workers × 1 thread, ~63 s/frame per worker (≈15.8 s/frame overall) → **ETA ≈ 10:00 UTC Dec 24**.
