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

## 10:18 UTC (range 1 rendered and watched)
- A fast full-film proxy pass (135x240, every 6th frame) before committing to the render found 6 weak ranges, all fixed in one rebuild:
  3.0-3.6 s near-empty pan (now holder head + fish foreground, charger in the blue); 7.3-8.3 s empty whip (now an orbit round the
  charger into a behind-right chase view with the release ahead); 8.9-9.2 s camera skimming the charger's fin (re-routed, side offset);
  9.5-9.8 s near-empty side wide (re-framed); 11.0-11.2 s shockwave ring edge-on as a white bar (now faces the camera, thinner, dimmer);
  19.7-20.1 s flat teal under the hull (now follows the juvenile up to the light); 24.0-24.2 s empty swing (now in front of MAIN);
  end card had MAIN out of frame (now MAIN at the rail + the juvenile's fin cruising past).
- Camera proximity scan (every 3rd frame, camera vs every orca/sunfish/MAIN vertex): **0 frames under 0.6 m**.
- Range 1 (f1-463, 0-7.7 s) watched on contact pages of every frame: hook (jaws on the tail, yank, bubbles), slide along the dead fish,
  wide with the hull shadow, charger in the blue, head-on dolly, orbit start. Clean. Segment pushed. Measured 7.7 s/frame.
- Ranges 2-4 rendering here (no helper segments on the branch). ETA ~11:50 UTC.

## 11:55 UTC (preview assembled, watched, delivered to the branch; ON HOLD for director/client review)
- Ranges 2-4 rendered here (no helper segments arrived) and watched on contact pages of every frame as they landed. Range notes:
  r2 chase over the charger's back with the release ahead, side wide, SLAM (burst + ring), the fragment cloud; r3 juvenile in the cloud
  (one big chunk briefly near a lens corner ~17.5 s, 0.3 s, accepted), rising with it to the surface, surface break 20.25 s, MAIN reveal
  with the hull logo, MAIN medium at "scientists believe", over-shoulder at "their young" with the blow; r4 MAIN face at "another
  possibility", wide with the logo in full (25.4-27.9 s), the breach beside the ship, MAIN laughs at "fun" (28.3 s), moving end card.
- Assembled `review/WTF-019_v201_preview.mp4` (540x960 30 fps, 30.92 s) watched at 4 fps with captions/credit/audio: captions on the
  words throughout, credit line ONLY on the 2 s end card, mix peak -6.0 dBFS. Style gate on the final preview: **4/5 PASS**.
- `WTF-019_v201_2K.mp4` (1440x2560 lanczos upscale of the same frames, 40 MB).
- Render check PASS (README). Known weak spot, not a fault: the end card (28.9-30.9 s) is a slow moving wide with MAIN small at the right
  edge and the juvenile's fin not reading; a tighter end framing would need a 2 min re-render of f1735-1855 if the director wants it.
- Status in `blender/briefs/FINAL_PACKAGES.md`: ON HOLD (watched by this build session only; needs the director's own watch).
