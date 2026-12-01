# v013 check 4: final (fix round 3): PASS on my own watch
`review/preview.mp4` is the preview of the exact package. Frames 1556–1995 were re-rendered from the final package and spliced in after the deathbed fix; only old B's pose and the blanket changed. I watched every page.

## The reviewer's majors, fixed and confirmed in motion
- The crane frames the twins and the king together, then rises. The guard's hat crosses the bottom edge for about 0.25 s at f201–216 (a passing move, not a hold).
- The time-lapse keeps both doctors inside the frame, and the candle push comes from the twins' side, so the doctors' faces sit behind the flame.
- The deathbed: old B lies fully on the bed, eyes closed, hands tucked as fists, knees slightly up and clear of the footboard. Full-detail renders at f1590 and f1650 show nothing poking through.
- A bigger muzzle flash with a light pulse. The logo reads about 2.1 s.

## Checks on this package (`review/*.json`)
- **clip_scan:** one bad range, f1489–1495. The king's hand to his chest starts the clutch with a few vertices under the coat; at full detail (f1492) the hand rests on the chest. Also, 1–3 vertices on old A (resting hands) and 20 on the guard at f625: not visible.
- **limb_check:**
  - Mostly 2–3 points at the shoulder (the documented false positive).
  - Old A's cup at his lips on the sip (f1721, intended contact; at full detail the cup is in front of his mouth).
  - The merchant's raised toast arm, 4 points near the shoulder.
- **body_prop_cross:** the remaining crossings are hidden body edges under the blanket and old A's pelvis under his trousers on the chair seat. Full-detail renders (f1590, f1650) show none of them.
- **qa_check:** EMPTY/FILL only on the intended transitions (the flame flash at f1295–1305, the chandelier tilts at f1429–1441 and f1549–1567) and on wide shots where the characters are small (the stall wide at f595–643, the bedroom wide). CLAW/FAN flags are the cup, quill, halberd and fist grips. PROPMOVE flags are the flying beans and the steam skull.

## Remaining minor notes (accepted)
- The swoop from the balcony looks down on the guard's hat for about 0.4 s (f521–545).
- The chandelier tilts last about 0.3 s each.
- A stall post crosses the right edge as the camera leaves the window (f1876–1891).
