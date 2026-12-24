# WTF-012_v201 "Scientists Made Human Brain Cells Play a Video Game": build status log
Branch `claude/wtf-012-v201`. Nothing has been sent to the client. No paid renders.

## 00:05 UTC, Dec 24 (split render started)
- Director plan: `blender/director/plans/WTF-012_PLAN.md` (audit PASS on pass 2). Built a leaner 12-shot version of it, with one set and the
  same beats (deviations below), timed directly to the client VO that arrived mid-build (33.9 s, word-for-word match).
- Cast: MAIN = lead scientist / on-screen presenter (S1, S6, S8, S10, plus his lab throughout), OLDER = the CEO (badge "CEO · ID 001",
  beside his DONOR 001 blood bag). MAIN extracted from the packed C27 file (hair fix re-applied), OLDER from claude/cast-nl-rigs.
- Game: an ORIGINAL retro shooter (`scripts/game.py`, numpy raycaster), fully generic, with no Doom imagery, names or logos. It plays on the
  monitor from a 32x33 texture atlas, keyed per frame, and its events fall on the VO words (enemy 8.8 s, turn 16.9, forward 17.6, shoot 18.4, kills 21.98/22.56).
- Monitor stock decals (wallpaper + brand logo) hidden; our screens cover the display.
- Plan deviations: no lab door/walk-in (the CEO stands at his IV stand, established in the S12 move); the thumbs-up was replaced by an open-hand
  wave (the thumb did not read after one retry, simplify rule); the incubator/time-lapse beat was cut (34 s VO, not 38.7 s); icons/✕ overlays go in
  the post overlay pass (with the captions), not in the scene.
- Checks: cast limb check (arm/hand vs torso/head/legs, L vs R, every 6th frame in frustum) **MAIN 0, OLDER 0** (`checks/limb_*.json`).
  Nobody sits or kneels and no props are held (zero hand contacts), so the seating and body_prop_cross checks are not applicable.
- Packed `WTF-012_v201_60fps.blend` 58.8 MB (factory-startup OK, 0 libraries, all images + VO packed, f1-2077, 1080x1920 60 fps).
- Split render: `render_range.sh` + `RENDER_READY.md` pushed. Range 1 (f1-519) rendering here, ~10 s/frame.
- The protocol message to the director session was refused by the platform (cross-session messaging not allowed from this session).
  RENDER_READY.md is on the branch. Fallback: `scripts/range_queue.sh` renders ranges 2-4 here after range 1, skipping any range whose
  segment a helper has pushed to `segments/`.
- Post ready: captions (`scripts/captions.py`, 39 one-line chunks from the VO transcript, CC-BY line 24.6-29.6 s, 200,000 counter and
  eye/ear/hand ✕ icons), SFX mix (`scripts/sfx.py`, 36 cues, all with a visible source: game sounds and electrode zaps synthesised here,
  whoosh/cloth/pop = CC0 Freesound clips from ESC-003). The Freesound API answered 403 from this session, so no new clips were fetched.

## 00:25 UTC (watched the first 114 range-1 frames)
- Fault: at 1.6-2.1 s the camera slid past MAIN's left shoulder on its way to the chip, so the tee filled the frame with his head cut off
  (a lens blocker plus a no-head fault). Fixed with an extra camera key at 2.15 s that swings right, clear of him, before descending to the chip.
  The package was re-pushed (camera only; the PCHIP neighbours 0-4.4 s change slightly, so range 1 restarted from scratch; ranges 2-4 are unaffected).
- Hook frames (0-1.6 s): bright ECU, readable eyes, expressions change. Chip macro 2.6-5.4 s: clean, readable.
