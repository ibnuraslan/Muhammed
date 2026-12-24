# WTF-017_v202: director review fixes on v201 (v201 kept untouched)

## 12:40 UTC, Dec 24
Director review of v201: FAIL (small). Fixed, re-rendering only the affected frames from `WTF-017_v202_60fps.blend`:
- **Near-empty frames ≈ 26.75–28.25 s ("survivors rebuilt / over the ruins"):** the soil filled over the jar and the high wide showed a
  bare floor slab. Now the section opens at f1600 (front half drops away) and the rebuild plays in the section with the cut jar and
  the skeleton always in frame: four soil layers (each cut around the jar) settle, tile rows slide in on top, wall courses settle.
  Camera f1562–1728 re-framed onto the section (smooth 12-frame blends inside the window).
- **Blurry white lens-orb frames ≈ 19.75–20.5 s ("his skeleton"):** the ash-puff cards are removed, and the camera pulls back to a
  sharp wide of the jar (no close pass) before the jump to the past. Camera f1172–1248.
- The camera keeps the exact v201 path outside those two windows (verified per frame: only f1172–1248 and f1562–1728 differ).
- **Found during this check (own fault in v201):** the pit-floor plane added under the section in v201 bounced light onto the section
  face, so v201's re-rendered spans (f1691–1731, f1849–1945, f2075) had slightly different section lighting from the helper-rendered
  section frames (small brightness steps at those span edges). v202 makes that plane camera-only; renders of untouched section frames now
  match the v201 helper frames (mean difference ≈ 0.004/255), and f1849–1945 + f2075 are re-rendered too.
- Audio: the ash-puff whoosh is gone; the section-drop whoosh moved to f1598 and four soil cues sit on the settling layers. Peak −6.6 dBFS.
- Strata (f1849–1945): watching the v202 splice showed the black band again under each rising layer. Ray-cast at f1853 traced it to
  the rising layer's front face overlapping the tile/fill faces in the same plane (y = 0). Fixed: each layer sits 4 mm behind the cut while it rises
  and snaps flush when settled (frames after f1945 unchanged); f1849–1945 re-rendered.
- Verification: camera path per frame identical to v201 outside f1172–1248 and f1562–1728; untouched frames rendered from the v202
  package match the v201 master (f1301, f1801, f2051, f2121: mean difference ≤ 0.009/255); earlier v202 fix frames unaffected by the
  strata change (f1651 bit-identical).
