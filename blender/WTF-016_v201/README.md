# WTF-016_v201 "Their Own Photo Was Hanging in the Vacation Rental"
Vertical 1080×1920, 60 fps, Cycles, timed to the client VO. Plan: `blender/director/plans/WTF-016_PLAN.md`. Status log: `STATUS.md`.
- MAIN = the father (lead, on screen in S1–S6 and S9 + young MAIN in the print/flashback). WOMAN = an adult daughter.
- Rebuild: `blender -b --factory-startup --python scripts/build.py -- ASSETS MAIN_RIG WOMAN_RIG KID_BLEND PHOTO_DIR photo` (renders the print),
  then `... PHOTO_DIR OUT.blend`, then `scripts/package.py` and `scripts/dedupe.py`.
- Preview: `render_range.sh` per range → `scripts/assemble.sh segments OUT.mp4 [540|1440]` (captions, end card, mix).
- Shots: S1 f1–186 doormat → MAIN in the doorway; S2 f187–431 double take, whip to the print; S3 f432–658 into the print, ring on the man,
  side-by-side with MAIN, ring on his face; S4 f659–868 two-shot, ring on the brother; S5 f869–1079 ring on the striped swimsuit, reveal the
  daughter's rugby shirt; S6 f1080–1296 the call to the owner (phone on the palm), push into the print; S7 f1297–1513 the live beach, the drone
  rises and banks; S8 f1514–1786 drone POV, viewfinder brackets, shutter flash, settles into the photo's composition; S9 f1787–2220 out of the
  print into the same room, callback ring, MAIN turns to camera.

## Render check (packed file, md5 d4b373ad716fa4d6931fc84b30a0b9f9)
- Opens with `--factory-startup`: no missing images, no libraries; camera `Cam`, 1080×1920 @ 100 %, 60 fps, f1–2220, VO strip present.
- Test frames rendered from the packed file at preview settings (540×960, 8 spp): f101, f901, f1401, f2051 → all correct (none black,
  empty or pink); 8–16 s/frame on 4 threads. The full 1110-frame preview was rendered from this file and watched.
- A 1080×1920 / 96 spp farm-settings test frame was **not** run in this session (time); do one before submitting a farm job.
