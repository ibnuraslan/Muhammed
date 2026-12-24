# WTF-003_v202: status (fix round from the director's review of the v201 03:22 preview)
Source version `blender/WTF-003_v201/` is untouched. Branch `claude/wtf-003-v201`. Nothing sent to the client. No paid renders.

## 04:05 UTC, Dec 24: director review fixes (re-render of the affected frames only)
| Review note | Fix |
|---|---|
| MAIN's eyes glow white/yellow on the table (0:01.5–2.25, 0:30.0–30.5) | the skin-tone eye tape is gone; while he is anaesthetised the lids are fully closed and the eyeballs are hidden, so nothing shows through the lids (closed eyes read naturally; checked at 540×960 at f105, f140, f1815) |
| blur/near-empty frames at 0:12.0, 0:21.75 (and the other whip frames) | every whip-pan now lasts 2 preview frames (4 film frames), down from 8; the camera keys stay where they were, so only the whip windows changed |
| 0:16.75 blur | scanner shot depth of field f/8 → f/11 |
| 0:22.75 blank blue | the S10 dive from the high wide to the dish (an intermediate key that skimmed the drape) is removed: the camera glides straight from the wide to the dish |
| 0:28.75–29.25 empty floor/tray, 0:29.75 blur | the loop's detour to the tray is removed: SECOND's face → MAIN asleep → the closing stitch macro |
| 0:18.75 bare green wall | the frame at 0:18.75 is the X-ray on the monitor; the bare-wall frames around it were the 1055 whip, now 2 preview frames |
- Which frames changed: the camera of every frame was compared between the v201 and v202 builds; all changed frames plus every frame
  where MAIN's sleeping face is in view were deleted and re-rendered (285 preview frames). Ray check on the new S10 and loop paths:
  0 blockers.
- Audio, captions, end card and grade are unchanged from v201 (peak −6.6 dB, credits on the 2 s end card, post grade sat 1.6 /
  contrast 1.22). The .blend still does not contain the grade (see v201 STATUS): ON HOLD for farm until that is done and verified.
- 04:45 extra fix found while watching: a kitchen camera key (f718) sat after the f716 whip, so the camera flew 40 m from the
  kitchen to the cutaway through f719–723 (brown frames). The key was moved to f694; the changed camera frames (f625–769) were
  re-rendered. Every whip was checked for keys on the wrong side: none left.

## 04:52 UTC: v202 delivered for review
- `WTF-003_v202_preview.mp4` (540×960, 33.0 s incl. the 2 s end card) and `WTF-003_v202_2K.mp4` (40 MB). Style gate PASS 4/5, audio
  peak −6.6 dB. `WTF-003_v202_60fps.blend` (94.4 MB). Segments under `segments/` (LFS).
- Watched start to finish: the re-rendered frames as contact pages, then the assembled film at 15 fps with captions. The director's
  timestamps were checked one by one (0:01.5–2.25 and 0:30.0–30.5 eyes closed and natural, no glow; whips now 2 preview frames; no empty
  tray or floor in the loop; the S10 glide has no blank frame).
- Still open: the grade is in the MP4s only (not in the .blend) → ON HOLD for a farm render; the racing clock is out of frame in S10.
