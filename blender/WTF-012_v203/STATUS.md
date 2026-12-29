# WTF-012_v203: build status log
Branch `claude/wtf-012-v201` (v201 and v202 kept untouched). Nothing has been sent to the client. No paid renders.

## 22:10 UTC Dec 28: director full audit of v202 + client rules (Dec 28) + MASTER_CHECKLIST -> v203
| Audit / rule | v203 change |
|---|---|
| 1. Flat HUD counter pill (1.25-2.75 s) | Removed. The count is now **3D numbers on the lab wall** behind MAIN (50,000 -> 120,000 -> 200,000 pop, "LIVING HUMAN BRAIN CELLS" under it), seen in the hook push-in |
| 2. Flat HUD eye/ear/hand icons (23-25.25 s) | Removed. **3D eye, ear and hand anatomy models** on display stands beside the chip; a red 3D X pops on each on its word (23.72 / 24.30 / 24.88) |
| 3. Game monitor fills the frame 3.75 s and 2.5 s | Every monitor close-up is now a **<=1 s zoom insert** (6.35-7.15, 8.70-9.50, 16.65-17.45, 18.30-19.05) from a moving room two-shot where MAIN reacts; MAIN 55 mm reaction at 9.8-10.4 |
| 4. MAIN frozen at 26-29 s | 26.1-27.6: the dish beside the brain model, the brain's **own outline glows red** (rim glow in its own materials, client highlight style) + red 3D X on "never"; 28.1-29.6: MAIN shakes his head with an open-palm "never" sweep |
| 5. Translucent blue credit band | Removed. **One small line**: 0.008xH, white 55 %, soft shadow, ~60 px from the bottom, over the last 2 s of the final action shot (34.6-36.6) |
| 6. CEO holds the same wave ~4 s | No wave. The CEO **holds up his DONOR 001 tube** (in his fist, Child Of the hand) on "CEO", then **offers it forward** (handing it over) while he laughs and nods; camera pushes in. Film ends on this action shot |
| 7. Chip close-up 2.75 s without a character (10.75-13.5) | Chip now 11.15-12.75 (1.6 s, electrode groups light in turn), then straight to MAIN + culture monitor at 13.5 |
| Client: no logo/end card, ever | None (the film ends on the CEO action shot) |
| Checklist: MAIN hair near-black | Hair albedo x0.16, silver sheen off, specular 0.28: reads near-black (checked at 540) |
| Checklist: close-ups 50-65 mm | Hook + MAIN reaction at 55 mm |
| Checklist audio | Peak -7.0 dB; 4 kHz high-pass mean **-44.3 dB** (< -40) |
- Checks on the packed v203 file: cast limb check **MAIN 0 / OLDER 0**; camera-to-body proximity scan: the only flags are shots that look away from the near body (chip/tube macros), confirmed in renders.
- Packed `WTF-012_v203_60fps.blend` 60.1 MB, f1-2197 @60 fps. Full preview render started 22:09 UTC (~2 h, all frames re-render: hair change).
- 22:40 UTC: first render pass stopped after 129 frames (hair still read grey from the sheen; the 3D count sat off the frame edge).
  Fixed (hair as above; 3D numbers at x -0.80, z 2.06, 0.105 m digits, visible beside MAIN's head through the push-in), decorative
  emitters no longer sampled as lights. Re-packed; full render restarted 22:40 UTC (~9-11 s/frame, ETA ~01:30 UTC).
- 23:15 UTC: story-order fix: the eye/ear/hand models were visible on the bench from 5.1 s (a big eyeball passed the lens at ~5.6 s),
  before the VO names them. They now grow up out of the bench at 23.30-23.62 s as the camera arrives (hidden before). Re-packed;
  frames from f301 re-render (f1-299 kept).
- 01:56 UTC Dec 29: main pass done; watched it at ~7 fps contact pages. Two more fixes (re-packed): the brain beat re-aimed (the brain was
  half cut at the left edge; now brain + chip dish both in frame), and MAIN's "never" sweep moved to the LEFT hand at chest height
  (the right-hand sweep went out of frame). Limb check on that range: 0. Frames 1533-1771 + the 30 gap frames (241-299) re-render.

## 02:40 UTC Dec 29: v203 preview assembled and watched
- Full preview watched at 4 fps against MASTER_CHECKLIST (plus contact pages of every rendered range while rendering). Last fix: the
  30.9-31.2 s pull-back kept the tube rack small in a mostly bare-wall frame -> the rack now stays large until the CEO enters (31.45 s).
- `WTF-012_v203_preview.mp4` (540x960, 36.6 s), `WTF-012_v203_2K.mp4`, `WTF-012_v203_mix.wav` (peak -7.2 dB in the preview,
  4 kHz high-pass mean -44.3 dB), `segments/seg_*.mkv` (lossless, 4 parts). Style gate **PASS 4/5**. Credit: one small line over the
  last 2 s (34.6-36.6), no end card. Limb checks 0 / 0.
- Known, accepted: the chip macro at 2.6-5.1 s is ~2.5 s without a character, but the chip IS the narrated beat ("living human brain
  cells on a computer chip") and the camera keeps pushing; it was not flagged in either director review.
- ON HOLD until the director approves. Nothing sent to the client.
