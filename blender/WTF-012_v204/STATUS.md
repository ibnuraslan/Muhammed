# WTF-012_v204: build status log
Branch `claude/wtf-012-v201` (v201-v203 kept untouched). Nothing has been sent to the client. No paid renders.

## Dec 29: director final review of v203 (FAIL) -> v204
| Director note | v204 change |
|---|---|
| 1. Ending 28.5-36.6: CEO nearly static ~8 s; end on MAIN beside him | The CEO now stands ~1 m to MAIN's left and enters off-camera at 29.62 s. His shot is 31.75-34.0 (~2.3 s) of acting: raises the tube to eye level, studies it, brings it down to camera, nods and winks. Then the camera pulls back to a moving MAIN + CEO two-shot (34.6-36.6): MAIN laughs and gestures (palm up) to the CEO, who laughs with the tube; the film ends on it |
| 2. MAIN's "glasses" pop on and off | Not glasses: the brows-up / surprise / eyes-wide shape keys lift the brow geometry and leave a dark painted line at the old brow position (a double brow that reads as glasses frames). Those keys are disabled for MAIN; his expressions use smile, frown, brows-down, happy and the mouth shapes |
| 3. Floating counter text (and a faint label from 16 s) | Removed (all wall numbers deleted) |
| 4. Flat-looking red X marks on eye/ear/hand | No X marks at all. On its word each model's OWN outline glows red (~0.3 s fade, client highlight style), then the model "switches off" (greys out) as the glow fades. The brain keeps its own-outline glow, no X |
- Checks: limb check MAIN 0 / OLDER 0; proximity scan: the only CEO flags are frames before he exists (hidden until 29.62 s) or tube shots looking away from him.
- Audio: peak -7.0 dB, 4 kHz high-pass mean below -40 dB. Credit: one small line over the last 2 s, no end card.
- Full preview render started (MAIN's face keys change every MAIN shot).

## 12:35 UTC Dec 29: v204 preview assembled and watched
- Watched every range at contact-page density while rendering and the assembled preview at 4 fps against MASTER_CHECKLIST.
  Fixes during the watch: the camera now backs off before turning to the CEO (his torso no longer fills the lens), the swing to him
  starts earlier (slower, no motion-blurred torso), and the closing two-shot is wider so MAIN and the CEO both stand fully in frame.
- `WTF-012_v204_preview.mp4` (540x960, 36.6 s), `WTF-012_v204_2K.mp4`, `WTF-012_v204_mix.wav` (peak -7.2 dB, 4 kHz -44.3 dB),
  `segments/seg_*.mkv` (lossless, 4 parts), packed `WTF-012_v204_60fps.blend` (59.8 MB). Style gate PASS 4/5. Limb checks 0 / 0.
- ON HOLD until the director approves. Nothing sent to the client.
