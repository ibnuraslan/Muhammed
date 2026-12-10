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

---
# Round 3 (last round): self-QC = FAIL. Stopping, as the director instructed

Preview: `review/preview.mp4` (VO + SFX, 39.27 s). I watched every page. Then a fresh independent reviewer read all ten contact pages and the MP4.

## Fixed this round (both confirmed)
- Hi-vis jackets are now saturated orange with a grey reflective band and no emission.
- The black dog lies beside her in the kennel. The inverted Sit pose is gone.
- In the ring the black dog stands beside her. Its jaw opens on each bark (a jaw-open layer added on top of the clip) and its paws stay out of the bowls.
- The van is hidden in the flashback. The DA KRAS FILMS logo is clearly readable for about 1.67 s (f1556–1656).
- The meat arc is lower and believable. Skin has more subsurface, and the close-ups get a warmer key.
- Geometry checks: no dog intersects the girl's mesh and no dog enters a bowl (proximity check, every 3rd frame).
- The camera has no jumps outside the two flashes. One exception: a 25° turn at f1506, the start of the motivated whip pan.

## Still failing (frame ranges from the independent review)
1. **Kneel / hand beat (f1921–2031):** the rescuer's entrance is not seen. His head blurs across the bottom of the frame at f1921–1931 as the camera passes over him. His right hand holds the torch up at chest height, so it reads as a raised object, not a relaxed arm. The offered palm is not clearly open and low. His head touches the top edge at f1996–2031. Hard white light rectangles on the snow at f1951–2031 come from light through the kennel gaps.
2. **Eating (f1216–1271):** the face is hidden for most of the beat (only the top of her head shows), and the ponytail sticks up at f1256–1266. Her face reads only from f1276.
3. **Camera brushes:** f1661–1676 (whip off the logo, the fence mesh fills the frame and the van wheel smears past); f1921–1931 (over the kneeling rescuer).
4. **Faces cut at the edge in moving holds:** f1531–1546, f1786–1801, f1856–1876 (rescuer 1).
5. **Dog crowding:** f1896–1911, where the white dog's snout meets the black dog and the black dog blocks her head after the dogs run to the meat. The tan dog's head is close to hers at f1081–1101 (borderline). The black dog is slightly against her hip at f566–606.
6. **Prop:** f1826–1846, the meat in rescuer 2's hand passes into rescuer 1's thigh.
7. **Readability:** the white and cream dogs nearly vanish against the snow (f1511, f1771–1786).
8. **Should-fix:** no rescuer appears in the opening (f1–360); a blur at the lower left at f236–261; her head is cropped in the f1401–1496 close-up; a shadow with no caster at f851–866; an unidentified teal box behind the fence at f381–421.

The pipeline checks ran on the build before the late camera and arm fixes (`review/qc6`, scratch). clip_scan flagged the rescuer 2 arm self-intersection at f1807–1873, since fixed. It also flagged rescuer 1 touching the girl at f2011–2017; I kept her face back from his hand, but the reviewer reports the contact as weak, not as a penetration. limb_check's ARMBODY flags on the all-fours frames are the same false positive as in round 2. body_prop_cross flagged the room table and chair as contacts; the table scene is clean in the preview.

No .blend is pushed, and the package is not marked READY.

---
# Round 4 (final focused round, must-fix 1–7): independent review FAIL. Stopping

Preview: `review/preview.mp4` (VO + SFX). Every page was watched, then reviewed by a fresh independent reviewer.

**PASS**
- 1 Kneel: already down, torch at his side with the tip on the snow, hand low, headroom, no light rectangles.
- 4 Faces in frame in held shots.
- 7 Pale dogs: now slate grey and tan; readable, but marginal at f1511 and f1901–1921.

**FAIL**
- 2 Eating, f1216–1266: her face shows side-on, but the ponytail rises up and back off her crown while her head is lowered (worst f1226–1256).
- 3 Camera: f1651–1656, the van's side fills the frame as the pan leaves the logo. f1506 is a borderline blur at the start of the whip.
- 5 Dogs vs girl, f1856–1886: the black dog's head, plus rescuer 1's legs and hand, cover her head from the throw camera. Should-fix: the tan dog's head sits against hers at f1036–1096.
- 6 Meat: after the throw its arc passes through rescuer 1's head (f1891–1901).
- **New must-fix, f1961–2026:** her face is blown out to flat white in the sniffing beat. The torch beam now lies on the snow aimed at her face, about 0.8 m away, at 150 W.

**Should-fix:** about 0.5 s of empty snow and sky at f1661–1686; the black dog lies far across the kennel at f561–706; the f1716–1731 top-down move is chaotic; at f1926–1936 he is caught mid-drop, half out of the left edge.

No `.blend` is pushed, and the package is not marked READY.

---
# Cleanup round: PASS

- **Review 5:** A, C, D, E and F passed. B was unverified: the meat came within 0.56 m of rescuer 1, so it was raised to clearly clear his head.
- **Review 6:** B, T, H and S passed. It failed on a reframe at f1951–1956 that read as a cut. That was re-timed, along with the hut push-in at f631.
- **Review 7 (fresh reviewer): PASS, no must-fix.** The two re-timed moves are smooth; three should-fix items are listed in the README.
- **Render check:** PASS on the delivered file, at 74 / 53 / 71 s per full-res frame.
