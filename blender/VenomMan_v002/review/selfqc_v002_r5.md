Verdict: PASS

# C13 VenomMan v002 - independent QC, round 5

Source: `/tmp/claude-0/s/540357314621/scratchpad/b2_reviewed.blend`, preview `prev2` (every 5th frame, 270x480, frames 1-2300).
Method: read all 10 contact pages (p01-p10), checked single frames at full preview size (opening, blood cuts, yard, lab, map, ending),
read the flash-card keyframes (`M_Flash` mix factor) and measured camera rotation/translation per frame for all 2300 frames.

## Flashes (from M_Flash keys, checked against the preview)
13 flashes, all with the same shape: 3-frame ramp up, 3 frames full, 4-frame ramp down = 9 visible frames (0.15 s), full white 3 frames (0.05 s).
Starts: 324, 356, 466, 498, 556, 588, 741, 1350, 1691, 1723, 1791, 1823, 1867, 1989. All are <= 0.25 s. **Pass.**
Camera cuts sit at the flash peak: 328, 360, 470, 502, 560, 592, 1354, 1695, 1727, 1795, 1827, 1871, 1993. The 741 flash has no cut.

## Person-free stretches (no head, torso or legs of the man or the researcher visible)
Counted from the first ramp-up frame to the last ramp-down frame of the flashes around it (the worst case; the man's ghost is in fact still visible at the first and last ramp frames).

| # | Frames | Length | Content | Verdict |
|---|---|---|---|---|
| 1 | 325-364 | 40 f / 0.67 s (strict 327-361 = 35 f) | flash, blood vessel 328-359, flash | pass |
| 2 | 467-506 | 40 f / 0.67 s | flash, blood 470-501, flash | pass |
| 3 | 557-596 | 40 f / 0.67 s | flash, blood 560-591, flash | pass |
| 4 | 742-749 | 8 f / 0.13 s | flash only (no cut) | pass |
| 5 | 1351-1358 | 8 f / 0.13 s | flash, lab to yard cut at 1354 | pass |
| 6 | 1692-1731 | 40 f / 0.67 s | flash, blood 1695-1726, flash | pass |
| 7 | 1792-1831 | 40 f / 0.67 s | flash, blood 1795-1826, flash | pass |
| 8 | 1868-1875 | 8 f / 0.13 s | flash, yard to lab cut at 1871 | pass |
| 9 | 1990-1997 | 8 f / 0.13 s | flash, lab to map cut at 1993 | pass |

The longest is 40 frames (0.67 s), under the 42-frame limit. Every other frame has a person: the opening keeps his shirt and arm at the
left edge through the strike (1-110); the yard snake close-ups (1401-1456, 1561-1606) always show his legs and feet; the lab
(1876-1986) always shows the researcher (torso only at 1876-1881).
Minor: for about 98-104 only his arm is in frame (red shirt sliver at 96 and 106). That is at most about 7 frames, so it is not a rule issue.

## Regression checks
- Opening: the man is in frame from frame 1 behind the cobra. The cobra's mouth is open with fangs from frame 1 and held through about 31 (0.5 s), and it strikes about 36-41. **Pass.**
- Blood cuts: each is 32 frames between cuts, and between them his face shots (366-466, 506-556, 596-741, 1736-1791, 1831-1866) look natural: eyes on the injection, no deformations. **Pass.**
- Yard snakes: the slithering snakes show only tapered ends, with no heads. The only head is the rattlesnake strike (head enters about 1631, bites about 1636-1640). **Pass.**
- Counter reads 700 from about 1271 to 1351, with him in frame. **Pass.**
- Ending two-shot (about 2236-2300): both faces are up and turned to camera, both bodies sit inside the frame edges, and the table masks the lower bodies naturally. **Pass.**
- No leotard look: he wears the red tee with trousers or jeans, and the researcher wears a teal tee with dark sleeves. **Pass.**
- No whip pans: every large camera jump is a cut hidden at a flash peak. The fastest continuous move is the eased tilt at 1545-1575 (about 56 degrees, peak 2.9 deg/frame, about 175 deg/s at 1559). Others are 1390-1412 (41 degrees, peak 2.4 deg/frame) and 1455-1475 / 1600-1617. All are smooth eases with no blur streaking. **Pass.**

## Findings
Blocking: none.

Polish (not blocking):
1. Frames 1-31: the cobra's hood and head are cut by the right frame edge, and the man's face is half off the left edge. The open mouth still reads, but a slightly wider or centred framing would show the hold more clearly.
2. Frames 1876-1881: the researcher enters with her head cropped above frame (torso only) for about 0.1 s. This is allowed by the rule but reads like a stray framing.
3. Yard tilts down to the feet (1545-1575, 1390-1412) are quick (up to about 175 deg/s). They are acceptable, but easing them a little longer would feel calmer.
4. Flash at 741-750 has no camera cut behind it. Check that it is intended (time-skip beat); otherwise it is a spare flash.
5. Frames 1676-1691: his smile is slightly lopsided and squinty at preview size. Worth a glance at full resolution.
