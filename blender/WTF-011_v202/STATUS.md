# WTF-011_v202: director review fixes (v201 kept untouched)

## 04:05 UTC: build
Director review of the v201 preview (03:36) failed it; v202 re-renders only the changed frames and splices them into v201's watched frames.
- **Sky:** camera rays now see a clean aqua gradient (no clouds); the Poly Haven HDRI still lights the scene, so unchanged frames match.
- **Outlines:** all 12 compositor highlight outlines removed (director rule: no stray glowing outlines).
- **Near-empty frames reframed:**
  - f125-179: the empty-wall crane-up is now over OLDER's shoulder toward the house (the kid's drawing in the window still reads).
  - f301-376: stays on OLDER at the phone until f323, then a whip to the hatch where the beams hit and it shudders.
  - The cable beat (f1069-1170): MAIN turns to watch the cable and stays in frame, with the pulses running along the floor; the camera backs out
    through the cut with him in shot. He now stays at the TV spot until f1260 (no teleport near the camera).
  - The review's timestamps for the outline and wire notes didn't match this cut (they read ~2.4 s early); every outline is removed and the
    cable shot is the bare-wire stretch.
- **Ending:** the static logo-box shot is replaced by a final character beat (f2058-2172): MAIN looks up in dread under the beams,
  the camera pulls out through the cut to both floors, and WOMAN turns and looks down at the floor in horror. Then a 1.5 s end card (aqua +
  logo, slow push). The logo box stays in the den (seen in the den and section shots).
- Audio: -6.0 dBFS peak, extended with silence under the end card.
- Re-rendered (odd film frames): 1-431, 757-1293, 1399-1459, 1557-1605, 1799-1847, 1999-2171 (653 preview frames); the rest is v201.
- Not changed: the style gate (v201 scored 3/5; the aqua sky should help the cool-blue metric; re-measured on the v202 preview).

## 05:30 UTC: v202 preview + 2K done (watched)
- All 653 re-rendered preview frames watched on contact pages; every v201/v202 segment join checked (no jumps); the end card checked.
- `WTF-011_v202_preview_540.mp4` (37.7 s = 36.2 s film + 1.5 s end card, VO + SFX + captions, peak -6.1 dB), `WTF-011_v202_2K_1440x2560.mp4` (66 MB).
- Verified: aqua sky with no clouds in the exteriors; no outlines anywhere; OLDER on screen through the stretches that were flagged (f125-179
  over his shoulder, f180-340 on the phone); MAIN in frame through the cable beat; the ending is a character beat (MAIN in dread under the
  beams, pull-out to both floors with WOMAN above), then the end card.
- **Style gate still 3/5:** cool-blue frames up from 3% to 16% (25% needed), contrast up from 0.176 to 0.181 (0.185 needed). Only the
  re-rendered frames carry the new sky, and the interiors are warm. Passing needs a cooler interior palette (sky-blue upstairs walls,
  cooler den fill) and a steeper curve, applied to the whole film, which means a full re-render (~2.2 h).
- Remaining brief glimpses (as v201): MAIN's legs under the floor slab at f1181-1193 while the camera rises; MAIN's head out of frame for
  ~2 preview frames at f1075 during a camera move; the f341-376 hatch hold (shudder + police wash) has no character.
- Status: ON HOLD (style gate). Nothing sent to the client; no paid renders.
