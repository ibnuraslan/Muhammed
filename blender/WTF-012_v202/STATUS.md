# WTF-012_v202: build status log
Branch `claude/wtf-012-v201` (v201 kept untouched in `blender/WTF-012_v201/`). Nothing has been sent to the client. No paid renders.

## 03:40 UTC Dec 24: director review of v201 (FAIL on small items) -> v202
| Director note | v202 change |
|---|---|
| 1. 8.5-13 s: game monitor fills the frame, almost static, ~4.5 s | Monitor push-in only to 9.45 s (enemy appears 8.8 s), then MAIN reacts (eyes wide, 9.9-10.6 s), then a moving orbit around the chip while the electrode groups light (11.3-13.2 s) |
| 2. Near-empty blurred frames (16.75 / 21.25 / 30.25-30.5 / 34.5-35.0 s) | At those exact times the v201 frames have subjects; the real near-empty transits were next to them (~16.4, ~19.7, ~29.8, ~31.4 s). Each now has an aim key on a subject: the game monitor (16.35 s), MAIN (19.6 s), the tube rack (29.65 s), and a pull-back where the rack and the CEO share the frame (31.2-31.55 s) |
| 3. 32-36.6 s: CEO holds one wave, static ending | The film now renders live to 36.6 s (f1-2197); the 2 s end card is over live motion. The CEO waves, lowers his arm (34.6 s), laughs with two nods and tilts his head, and his expression changes proud -> grin -> laugh -> proud -> warm while the camera pushes in to head and shoulders |
| 4. Audio: 4 kHz band hot, peak -6.0 | Synth SFX (laser, spawn, boot, steps, zaps, blips) -6 dB plus a low-pass; peak -7.0 dBFS. 4 kHz band at 6 / 18 / 22 s: -35.1/-35.4/-34.1 -> -40.3/-38.5/-38.8 dB (the rest is the VO) |
| (client rule, hook) | First 2 s: push-in from a medium shot to a close-up of MAIN's reaction (camera moving, character on screen) |
- Camera-to-body proximity scan re-run on v202: no new close passes in view.
- Only the changed frames are re-rendered (camera/actor diff per preview frame vs v201: f1-159 hook, f503-823, f969-989, f1155-1197,
  f1755-2197); the other 679 preview frames are reused from the v201 renders (same scene, same settings).

## 04:36 UTC: v202 preview assembled and watched
- 420 changed preview frames re-rendered (f1-159 hook, f503-823, f969-989, f1155-1197, f1755-2197); the other 679 frames reused from v201.
  Splices checked frame-to-frame (RMSE at each seam equals the in-move baseline; f1153 identical in both versions, the new move starts at f1155).
- Watched: every re-rendered frame (contact pages) + the assembled preview with captions, overlays and end card.
- `WTF-012_v202_preview.mp4` (540x960 30 fps, 36.6 s), `WTF-012_v202_2K.mp4` (1440x2560), `WTF-012_v202_mix.wav` (peak -7.2 dB in the
  preview), `segments/seg_1_549 / 551_1099 / 1101_1649 / 1651_2197.mkv` (lossless, all 1099 preview frames, split under the 100 MB GitHub limit). Style gate: **PASS 4/5**.
- Remaining brief transit: ~0.13 s of wall + bench (tube rack small) at ~29.8 s, under the 0.25 s limit.
- Not sent to the client. ON HOLD until the director approves.
