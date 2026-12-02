# v013 client fix 2 (relayed by the director): the Pope's hand at the rail, and the cassock blobs
Client: the rail hand still reads as a deformed lump (no fingers, broken wrist), and the white garment bunches into blobs at the shoulder and arm.

## What changed (nothing else)
1. **The hand no longer touches the rail (option A, simplified).**
   - Both hands are posed from the hand-pose library presets (every finger bone keyed, wrist straight):
     - waving: open palm, fingers spread
     - free hand: relaxed, hanging at his side behind the rail
     - after the hit: flat palm on his stomach
   - There is no mesh tweaking, and no gripping of a thin bar.
2. **Chest-up framing (option B)** on the close vehicle shots (f210-232 and f441-556): the rail sits at the bottom edge or below it, and the faces and waving hand fill the frame.
3. **Smooth cassock.**
   - The shirt collar under the bodice is removed, and the crumpled sleeve folds are smoothed.
   - The bodice is weighted to the torso only and smoothed, so it no longer balloons at the shoulder.

## Checks
- **Full-resolution crops** (1080×1920 renders), in `review/fix2/hands_*.jpg`:
  - f60: both hands, wide
  - f200: the hand at his side
  - f226: the waving hand
  - f480: the hand on his stomach

  Every finger is separate and every wrist is straight.
- **Close renders of both arms every 10 frames** across the whole vehicle scene (f1-232 and f441-556): `review/fix2/right_arm_every10.jpg` and `left_arm_every10.jpg`.
- **One full preview** (`preview.mp4`), watched start to finish. There are no regressions.
- **clip_scan:** 0 bad ranges.
- **Render check on the new package:** PASS. f20 93 s, f740 98 s, f1440 84 s.
