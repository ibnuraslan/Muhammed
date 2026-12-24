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

## 01:20 UTC (watched range 1 complete + range 2 to 14.3 s)
- Range 1 (f1-519) watched page by page: clean (hook ECU, chip macro, ribbon move, game monitor boot/idle). Segment pushed.
- Fault in range 2: 13.5-14.3 s, the chip->MAIN move whipped past his left arm (shoulder fills the frame, head cut, ~0.3 s, heavy blur).
  Fixed with a key at 13.85 s that pulls out front-right before approaching him (chip key moved to 13.2 s for a slower move).
- A camera-to-body proximity scan over the whole film (`checks`: every 3rd frame, bones within 0.62 m) found the camera passing THROUGH MAIN
  at 23.3-23.8 s (0.18 m). Fixed before rendering (detour key at 23.35 s). The remaining flags are frames where the camera is near a body but
  looks away from it (chip/tube macros), confirmed in the renders.
- Electrode-group glows rendered as white squares (AgX clipped the emission) -> emission 8 -> 2.2, now read cyan.
- Re-packed; range 2 re-renders from f655 (8.7-10.9 s kept), ranges 3-4 unaffected so far (not rendered yet).

## 01:50 UTC (watched range 2 re-render to 17.3 s)
- 13.85 s fix confirmed clean; electrode glows read cyan; S6 MAIN + culture monitor clean.
- Fault: 16.0-16.7 s the MAIN->game whip swept his blurred shoulder across the lens (~3 frames). Fixed with a key at 16.35 s (back off and pan
  to the game, MAIN exits whole). Re-packed; range 2 re-renders from f859, range 3 restarted (it had 10 frames).

## 03:00 UTC (watched range 3 complete + range 4 to 33 s)
- Range 3 (17.3-26 s) clean: hands-off two-shot, fist pump on the kill, the 23.35 s detour, tight cell macro. Segment pushed.
- Range 4: brain beat clean (MAIN head shake beside the brain model); DONOR 001 tubes clean; CEO wave clean.
- Fault: 31.6-32.2 s the tubes->CEO move swept past his arm (cardigan fills the frame, head cut, ~0.27 s). Fixed: tubes key pulled back,
  new key at 31.6 s backs the camera off with the aim at head height. Re-packed; range 4 re-renders from f1807.
- Director rules (Dec 24) applied: no outlines (none in this film), the CC-BY line ONLY on a 2 s end card (last frame held 2 s),
  mix peak -6.0 dBFS with SFX ~6 dB under the VO, no constant bed/hiss; no sky in this film.
- Style gate: ungraded frames 2/5 (saturation 0.263, vivid 0.057, contrast 0.139). With the post grade
  `eq=saturation=1.5:contrast=1.28:brightness=-0.03` (applied before captions; SETTINGS.md) -> **4/5 PASS** on segments 1-2.

## 03:18 UTC: preview assembled and watched
- All 4 segments rendered here (no helper sessions started; the protocol message to the director was refused by the platform).
- Watched every preview frame range by range as it rendered (contact pages of every frame), plus the assembled preview at 6 fps with
  captions/overlays/end card. Faults found and fixed during the watch: 4 camera passes by/through a body (1.6-2.1 s, 13.5-14.3 s, 16.0-16.7 s,
  31.6-32.2 s) and 1 found by the proximity scan before render (23.3-23.8 s), white electrode glows. The remaining brief transit frames
  (plain wall/bench <= 0.17 s during moves at 29.7 s and 31.4 s) are under the 0.25 s limit.
- `WTF-012_v201_preview.mp4` (540x960 30 fps, 36.6 s incl. the 2 s end card) and `WTF-012_v201_2K.mp4` (1440x2560) pushed with
  `WTF-012_v201_mix.wav` (peak -6.0 dBFS). Style gate on the preview: **PASS 4/5**. Limb checks MAIN 0 / OLDER 0 (pre-fix file; the fixes
  were camera-only, no character keys changed).
- Status: preview ready for the director's review. Not sent to the client. Not marked READY in FINAL_PACKAGES (the director approves).
