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
