# WTF-019_v201 "Orcas Smashing a Sunfish": build status log
Branch `claude/wtf-019-v201`. Nothing has been sent to the client. No paid renders.

## 09:25 UTC, Dec 24 (split render started)
- Director plan: `blender/director/plans/WTF-019_PLAN.md` (audit PASS on pass 2). The plan's beats were moved to the real word times
  (faster-whisper transcript, `timing/WTF-019_VO.words.json`, 90 words, word-for-word match), so the film is built to the VO (no retime).
- Cast: MAIN = the on-screen scientist on the research ship (forearms/hands on the bulwark top, watches, reacts: "Scientists believe",
  over-shoulder at "their young", raised-brow "another possibility", laughs at "fun"), visible 20.3-30.9 s (~34 % of the film).
  Animals: 2 adult orcas + 1 juvenile (one CC-BY orca model, rigged here) + the dead sunfish (CC-BY). No side gags, no extras.
- Hook: frame 1 is a moving shot of the orca's jaws clamped on the sunfish tail, mid-yank, with a bubble burst.
- Story beats on the words: grab/yank 0-3.7 s, the charger out of the blue 3.9-7.6, release 8.78, SLAM 10.95 (shockwave + shake), 4,400 clean
  pale-pink/white fragments 10.95-26 (no blood), juvenile in the cloud snapping 15.5-19.5, camera rises through the surface 20.25, MAIN reveal 20.45,
  juvenile surfaces and blows 23.0, breach beside the ship 26.7-28.0, MAIN laughs 28.3, moving overhead end card 28.9-30.9.
- Plan deviations: no tail lobe added to the sunfish (time); no foam rings (they read as a white torus); the breach is staged in front of
  the logo with MAIN at the rail behind it (depth stacking for the vertical frame).
- Checks so far: MAIN limb check (arm/hand vs torso/head/legs, L vs R, hands vs the bulwark, every 6th frame in frustum) **0 hits**
  (`checks/limb_Main.json`). Nobody sits, kneels or holds a prop (hands rest flat on the bulwark top). Style gate 4/5 PASS ungraded.
  Audio: 17 SFX cues, all with a visible source, CC0 Freesound; mix peak -6.0 dBFS; no bed/hiss.
- Packed `WTF-019_v201_60fps.blend` 38 MB (factory-startup OK, all images + VO packed, f1-1855, 1080x1920 60 fps).
- Split render: `render_range.sh` + `RENDER_READY.md` pushed. Messaging the director session was refused by the platform from this session,
  so `scripts/range_queue.sh` renders all 4 ranges here in order (skipping any range whose segment a helper pushes). ~8.3 s/frame -> ETA ~11:35 UTC.
