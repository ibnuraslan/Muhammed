# C05 self-QC after fix round 2: FAIL (budget used; awaiting the director's call)

Preview: `review/preview.mp4` (39.3 s, client VO + synthesised SFX, every 5th frame). The fix round 2 build is on this branch (d54a8a4).
Checks: I watched all pages. A fresh subagent did an independent harsh review of all 472 tiles. There are full-res crops in `review/fullres_checks_round2.jpg`
and `review/checks_round2_handshot.jpg`. limb_check / clip_scan / qa_check / body_prop_cross / cam_check were run on the build.

## Fixed in rounds 1–2 (verified)
- The kennel door blocked the lens; it is now an open door hole. The wrist lick is the no-hand fallback.
- The ghost logo is gone. The van logo reads clean for about 1.6 s.
- In the room, her hands no longer sink into the table (≤2 mm contact). She is seated on the chair clear of the table (side render) with her elbows bent. The ending is on her face.
- The meat throw reads (wind-up, release, arc). She no longer crawls through the bowls. The kennel floor is straw. The seasons are natural colours.
- The camera is re-keyed in order (no 4 m jumps). Tool `scripts/cam_check.py`.

## Must-fix faults still open (independent review + my confirmation)
| # | Frames | Fault | Planned fix (round 3, if approved) |
|---|---|---|---|
| 1 | 671–696 | The black dog's "Sit" hold renders inverted or deformed behind the girl in the kennel | hold the lying pose until she leaves; the dog stands with its walk clip, not the Sit end-frame |
| 2 | 286–331 | The fawn dog's path crosses the girl in B1 (its head appears out of her head) | re-path it 0.8 m clear of her path |
| 3 | 1986–2026 | The rescuer's "kneel" looks like sitting on air; his offered arm is held rigid | a real one-knee kneel (knee on the snow) with a slow arm drift |
| 4 | 1981 | His hand enters from the frame edge before his body | reframe the start of the hand shot |
| 5 | 1651–1656, 1836, 1876, 1511 | The camera brushes past the van, a rescuer, and once a tree | re-path those whips through open space |
| 6 | 1216–1271 | The eating beat shows the top of her head and the ponytail sticks up while her head is down | side-on framing on her face; ponytail hidden on head-down beats |
| 7 | 1716–1796 | The black dog stands over her and hides her; the barks don't read; a hind leg is in the bowl | push the ring out to 1.1 m; keep the Bark clip mouths toward the camera; clear the bowl |
| 8 | 381–446 | The van is visible in the flashback (continuity) | hide the van until B5 |
| 9 | 1661–2026 | The hi-vis jackets render brown, not orange | fix the tint (the texture multiply gives brown); a bright orange base |
Should-fix highlights:
- the arm held level in the throw/wait (1801–1831)
- the meat hanging high in the sky (1881–1911)
- an uncast shadow (the van/flash card?) at 1901–1981
- faces cut at the frame edge at 1951–1986
- the girl not leaning in to the hand
- grey flat skin in the big close-ups (1381–1496)
- the stiff flashback walk
## Script-check notes
- limb_check ARMBODY on the girl in every all-fours frame: a false positive (the upper-arm axis runs through the deltoid in that pose). Crops show the sleeves outside the torso.
- body_prop_cross: the room contacts are seat/tabletop contacts (side render clean). The bowls are now clear.
- qa_check CAMJUMP: f369 / f2038–2039 are the two hidden jumps inside the white flashes.
