# FIC-004 v201: build status

## 20:45 UTC, Dec 23 (T+0:40)
- Read CLAUDE.md, LESSONS_LEARNED, PRODUCTION_RULES, sheet_dec23/BRIEF + SCRIPTS, batch3_nl/CAST_AND_BRIEF.
- Director plan done and audited (pass 2 PASS): `blender/director/plans/FIC-004_PLAN.md`. 17 shots, 5 sets, 61.9 s (f1-3715).
  No VO yet: timed from the script (TIMING.md).
- Cast:
  - MAIN = the father, from the C27 rig with the C32 hair fix.
  - SECOND = Victor Crowe, from the cast_nl rig.
- Build deviations from the plan (fewer hand contacts, less rig risk):
  - OLDER (technician) is dropped. The LETHE console and headset arm run by themselves (motorised arm, screen UI), so the film has no hand-on-head and no finger-button contacts.
  - Victor wears SECOND's hoodie recoloured to dark navy (a tech-millionaire look) instead of a painted-on suit. LicensedIdentity's suit shader is calibrated to MAIN's mesh, and SECOND's hood would still show under it.
- Blender 5.2.2 installed. Rigs extracted. Look test rendered (father + Victor, faces OK).
- Assets: Poly Haven CC0 (about 60 models, 15 textures, 7 HDRIs) and Sketchfab CC-BY via Objaverse (car, hospital bed, IV stand, backpack, headset, laptop, chair, desk).
- Next: UI textures, then the 5 sets, then acting and camera, then test sheets, then the preview render. No render timing yet.

## 22:55 UTC (T+2:50)
- Scripts in `scripts/`: ui_gen (56 UI/paper textures), sets (5 sets from free assets), chars (MAIN + SECOND), film.py
  (f_setup, f_perf (17 shots, 123 camera keys, 53 framings), f_cam, f_dev (outlines, pre-rendered panel images, memory grade,
  bright bloom/flare transitions), f_final). A full build takes about 12 min.
- Test sheet round 1 (53 framings) found and fixed:
  - GUILT close-up aimed at the wrong side of the ad;
  - canister macro too close (frame filled pink);
  - the pull-back path passed through the ad screen;
  - tablet screen faced away from him;
  - phone screen mirrored;
  - POV dashboard too big;
  - memory panel image layers overlapped;
  - the father sank into the barber chair (seat height raised);
  - Victor's arms flew out in the penthouse (no armrest keys there);
  - idle arms flared at the elbows (new idle pose, elbows back);
  - the backpack and duck floated (moved onto the rail / removed);
  - Victor's smile too weak;
  - the final 2-shot was re-composed (display right, logo left on the glass, Victor's shoulder in the foreground).
- Captions (53 chunks, 2-4 words, client style) built from the script timing. SFX: 26 CC0 / in-house clips, about 90 cues on visible actions.
- Next: test sheet round 2 (first/middle/last frame of every framing), then fixes, then the preview render. No render timing measured yet.

## 00:05 UTC Dec 24 (T+4:00)
- Test sheet round 2 (159 frames: first, middle and last of each framing) and two verification rounds found and fixed:
  - **State planes:** copies shared one animation action, so the screen and panel states hid each other (tablet screen and memory panel went invisible).
  - **Outline shader:** it filled the glass canister pink (the canister outline is dropped; the glow carries it).
  - **Black frames, fixed:**
    - camera inside the console stand (f648);
    - camera inside the tower (f3035, run camera now on the street side);
    - camera inside the hospital bed (f2490);
    - camera inside his body at the ticket pinch.
  - **Dream panels:** they showed their backs; now they face him.
  - **Road backpack:** it stood upright out of frame; now it lies by the star.
  - **Arm fling:** his arm flung out during the hospital-to-street jump (idle keys added on both sides).
  - **Bloom:** the transition is shortened to 0.25 s.
  - **POV interior:** it was too dark; now it is lighter, with a fill light.
- Style gate: raw frames scored 1/5 (saturation 0.13 vs ≥0.30). The compositor saturation went to ×1.9, but that turned skin red, so it is now ×1.4 with a stronger contrast curve. It will be measured on the full preview.
- Next: build 5, then quick checks, then the full preview render (540×960, 30 fps, 6 spp).
