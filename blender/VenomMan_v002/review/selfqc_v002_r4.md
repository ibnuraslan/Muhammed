Verdict: FAIL

# C13 "He Injected Himself With Snake Venom For 20 Years", VenomMan_v002, independent QC round 4

## What I reviewed

- The moving preview in `scratchpad/prev2`: every 5th frame at 270x480, rendered at 07:34 from `scratchpad/b2.blend`. I read all 10 contact pages.
- A brightness/flatness pass over all 461 samples to find the flash frames.
- 34 extra single frames I rendered from `b2.blend` at preview settings to pin the stretch boundaries: 36-46, 323-327, 365-369, 467-468, 509-510, 1860-1880 and 1988-2002.
- The flash-card keyframes and camera cuts read from `b2.blend` and from the package `.blend`.

The director's rule: no person-free stretch may last more than 42 frames (0.7 s), and no white flash more than 15 frames (0.25 s).

## Person-free stretches (whole film)

| # | Frames | Length | Content | Result |
|---|---|---|---|---|
| 1 | 1 to 43 (to about 50, see note) | 43 f (up to about 50 f) | Opening cobra and jar, no person | **OVER** |
| 2 | 326 to 367 | 42 f | Flash, vessel (cut 328 to 364), flash | At the limit |
| 3 | 468 to 509 | 42 f | Flash, vessel (cut 470 to 506), flash | At the limit |
| 4 | about 558 to 599 | about 42 f | Flash, vessel (cut 560 to 596), flash | At the limit (same flash structure as #3) |
| 5 | about 742 to 748 | about 7 f | Flash (lab cut at 745) | OK |
| 6 | about 1351 to 1358 | about 8 f | Flash into the yard | OK |
| 7 | about 1692 to 1733 | about 42 f | Flash, vessel (cut 1695 to 1731), flash | At the limit |
| 8 | about 1792 to 1833 | about 42 f | Flash, vessel (cut 1795 to 1831), flash | At the limit |
| 9 | about 1868 to 1875 | about 8 f | Flash into the lab | OK |
| 10 | about 1991 to 1996 | about 6 f | Flash into the map two-shot (the researcher is still faintly visible at 1990) | OK |

Note on #1: at frames 44-50 only a bare forearm pokes in at the left edge. His shirt and torso are first readable at 51. If that arm does not count as "clearly in frame", stretch #1 is 1-50 (50 f, 0.83 s).

Shots that are not person-free:
- **Yard ground shots:** his shoes and shins stay in frame through 1406-1456 and 1566-1606.
- **Lab vial close-up, 1876-1886:** the researcher's torso and arms are in frame.
- **Lab wide, 1901-1986:** the researcher is in frame the whole time.
- **No Africa or map card:** the lab flashes at 1993 straight into the two of them at the map.

## Flash frames

- Every flash card in `b2.blend` has a fade-in from T-4, holds full white from T-1 to T+1, and fades out by T+5.
- That makes each one about 8 frames, about 0.13 s, at 14 cuts: 328, 364, 470, 506, 560, 596, 745, 1354, 1695, 1731, 1795, 1831, 1871 and 1993.
- I found no blank frames longer than 0.25 s. The single white tile at 746 is the lab flash (cut 745).

## BLOCKING

1. **The opening stretch has no person for 43-50 frames (0.72-0.83 s), which is over the 42 f limit.**
   - The cobra and jar fill frames 1-43. His forearm first enters the left edge at 44, and his torso only reads at about 51.
   - Fix: bring his hand or arm and shirt into frame by about frame 36. Or shorten the opening cobra hold, keeping the mouth-open hold of at least about 30 f that was required before.
2. **The package `.blend` is not the film I reviewed.**
   - `VenomMan_v002/VenomMan_v002_60fps.blend` was saved at 07:24 and still has the old timeline. It has only 5 flashes (326, 745, 1354, 1693, 1871) and no face shots between the blood cuts.
   - The preview comes from `scratchpad/b2.blend`, saved at 07:32, which has 14 cuts.
   - Rebuild or pack the package from the approved blend. Then re-verify its flash keys and camera cuts against this preview before any link goes to the client.

## At the limit (must not slip)

- All five vessel stretches (#2, #3, #4, #7, #8) come to about 42 f once the flash whiteout on each side is counted. Cut to cut, the vessel shots themselves are 36 f (0.60 s), which meets the 0.6 s target.
- If any change makes a flash longer or moves a cut by 1-2 frames, these stretches break the rule. Shortening each vessel shot to 32-34 f would give a safety margin.

## Regression re-check (previous PASS items)

- **Yard snake heads: OK.** No snake head appears in the yard except the rattlesnake strike. Its head shows at 1631-1636 and is gone by 1641. The mamba, cobra and rattlesnake ground passes are bodies only, with his feet in frame.
- **Counter: OK.** It reads 67x and 690 at 1261-1266, hits 700 at 1271 and holds to the flash at 1351. He is in frame beside it the whole time.
- **Ending two-shot: OK.** Both faces are up from about 2221, both look at camera at 2246-2296, and both people are fully in frame at 2296.
- **No leotard look:** the shirt hem stops at the waist and the jeans read in the yard.
- **Camera: OK.** There are no whip pans. The yard tilts are unchanged from r3 and still the fastest moves, but acceptable.
- **New face shots between the blood cuts (371-466, 511-556, 601-741, 1736-1791, 1836-1866): OK.**
  - They look natural, with no pops or frozen odd poses, and the shirt stays continuous.
  - The syringe sits in his left hand at the inside of his right forearm, which is plausible for self-injection.
  - The pose changes happen inside the flashes.
  - At 1856-1866 the camera drifts so that only half his head and shoulder are at the left edge before the lab flash. That is acceptable as an exit.

## Polish

- **1876-1886:** the researcher is shown without her face (torso only behind the vials). It is fine under the rule, but her face first appears at about 1891.
- **Carried over from r3, still present:**
  - Empty purple headroom in the map two-shot, and the dome cutting both people at the chest.
  - The grey wedge-shaped snake mouths.
  - The pale, smooth mamba.
  - The blurred shirt-hem gradient.
