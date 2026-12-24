# WTF-019_v202 "Orcas Smashing a Sunfish": status (v201 kept untouched)
Branch `claude/wtf-019-v201`. Nothing sent to the client. No paid renders.

## 13:10 UTC, Dec 24: director review fixes (review of v201: FAIL small)
1. 13.5-15.25 s ("scattered through the water"): v201 showed near-empty water/fragments with the orca tiny or gone. **Fixed**: the camera
   stays on the charger gliding out through the fragments, large and whole in frame, 12.2-15.3 s (window 12.2-16.9 s; it then picks up
   the juvenile at 15.9 s). Remaining: ~0.5 s (15.4-15.9 s) of dense fragment cloud during the whip to the juvenile.
2. Ending 27.25-30.9 s: v201 was a slow wide with MAIN tiny. **Fixed**: after the breach the camera pushes in on MAIN without stopping,
   medium at "for fun" (28.3 s) to a face close-up on the last frame; credit line only on the 2 s end card (28.9-30.9 s).
- Method: camera overrides blended in ONLY inside the two windows (`scripts/build.py`, `OVR`, smoothstep weight 0 outside), so every other
  frame is identical to v201. Verified on both packed files: camera, target, lens and animal transforms differ only on f735-1015 and
  f1641-1855. Only those 250 preview frames were re-rendered (`segments/seg_733_1015.mkv`, `seg_1639_1855.mkv`); the rest is spliced from the
  watched v201 frames (`scripts/splice_v202.sh`).
- Watched: contact pages of every re-rendered frame, then the assembled `review/WTF-019_v202_preview.mp4` (30.92 s) with captions/audio.
  Style gate 4/5 PASS, mix peak -6.0 dBFS. Camera proximity unchanged outside the windows; inside, the charger stays >= 8 m from the lens
  and MAIN >= 1.3 m. `WTF-019_v202_2K.mp4` 35 MB.
