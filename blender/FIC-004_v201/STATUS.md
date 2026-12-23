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
