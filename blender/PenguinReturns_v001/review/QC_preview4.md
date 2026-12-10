# QC of preview 4 (`review/preview.mp4`, every 5th frame, from the exact packed build): FAIL

These are frame numbers in the blocking timeline (2.4 words/s). The review combines my own page-by-page watch with an independent subagent review.

## Fixed since previous previews
- A packaging texture swap (the penguin, basin and cooler had the table's wood texture).
- Water riding up over the sand where he stands.
- A feeding pose that pressed the penguin's head into his face.
- A floating sardine after the snap.
- The camera passing through the penguin and the man.
- The underwater path below the seabed.
- A swimming penguin with its beak pointing down.
- Light-shaft quads underwater.
- A cropped hull logo.

## Still failing (must fix before client review)
1. **Empty or blurred swing frames** (one camera, so I can't hard-cut): 241–261, 731–746, 1071–1076, 1181–1216, 1411–1441, 1706–1731, 1786–1821. The fix is moves that keep the penguin or the man in frame through every relocation, and shorter, steeper swings.
2. **Penguin on or over water** after the burst, the dive and the breach: 1151–1171, 1461–1486, 1756–1766, 2261–2296. The fix is to porpoise it into the shallows and stand it only on wet sand, and to sink the dive body below the surface before the splash peaks.
3. **The ending loses the penguin** (2476–2521). The fix is to re-stage the final orbit: both in frame, his hand on its back, faces turned to each other, then a push-in.
4. **Mannequin arms** (A- and T-pose): 881–906, 1051–1066, 1251–1321, 1586–1681, 2361–2411.
5. **Faces hidden or cut:**
   - the lift (216–236)
   - the wash (301–411, his head behind the penguin)
   - the laugh, which doesn't read (1051–1066)
   - the sad beat (1361–1406)
   - the reunions (1601–1646, 2351–2446)
   - no head (1691–1711)
6. **Lens blockers:** 1016–1031, underwater rocks and fish (1931–1936, 2066–2176, 2191–2216), and the surface bar at 2241–2246.
7. **Look:** the oiled penguin reads as glossy plastic (it needs streaky, matte-glossy oil and drips); the penguin's eyes have no visible white or catchlight in wides; the underwater is hazy with the penguin too small at 2026–2101; the seasons read only as a colour cast.
8. **Minor:**
   - the floating sun disc at 736–746 and 1441–1456
   - frame-edge cuts at 101–106, 191–211, 1121–1146 and 1501–1556

The logo reads in full on the cooler at 451–501 and is cut at 511–546.

## Full-resolution frames (1080×1920, from the packed file with its own settings)
- **Render times on a 4-core CPU:**

  | Frame | Render time |
  |---|---|
  | 170 | 101 s |
  | 330 | 108 s |
  | 560 | 114 s |
  | 800 | 100 s |
  | 2480 | 82 s |

  All are within the 120 s budget.
- **Packing:** 0 libraries, 0 unpacked images, 0 drivers, 1 camera.
- **Hands** (`review/hands_fullres_f170_330_560_800_2480.jpg`):
  - clean at 330 (scrub in the foam), 560 (sardine pinch), 800 (release) and 2480 (hand on its head);
  - **at 170 the penguin hovers above the perch rock** (its feet are off the surface). To fix.
