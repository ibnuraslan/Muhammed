# C08 WarDogCharge v001: status after fix round 3

**Self-QC: FAIL. Not deliverable. No .blend package has been pushed.**

`review/preview.mp4` is preview 4 (commit 6d00238): every 5th frame, 270×480, with the synthesised SFX bed and no VO.
It was checked by me (all 10 pages) and by a fresh independent reviewer. Frames below are film frames at the placeholder 2.4 words/s timing.

All three fix rounds are used, so the next step is the director's call.

## Blocking faults
1. **Black frames, f1931–1936** (mean brightness about 1/255): the camera passes through an arriving ally during the guard beat (B11). Nearby occlusions at f1921–1926 and f1956–1966.
2. **Camera through the firing slot, f526–551**: the slot's lintel plank fills half the frame, and the camera then grazes the kneeling gunner and the gun.
3. **Bite on the gunner, f801–881**: the dog's head is hidden behind or inside the gunner's hip, and the second soldier's hands sink into the gunner's back.
   - f886–986 does show the jaws at the forearm (contact-solve error is 14 mm mean).
   - Readings differ for f951–986: the reviewer sees the snout pointing up with the hand resting on the nose.
4. **Grab, f1461–1496**: the dog enters frame suddenly at f1466, and its body overlaps the runner's legs at f1481–1486.
5. **The kneel beat, f1694–1843**: the runner's leg swings oddly, he overlaps the dog at f1701, and he leaves frame by f1766. The limp and the graze barely read.
6. **Lens blocked by the dog's body**: f1011–1046 (rump in the surrender shot) and f1526–1536 (flank on the walk-back).

## Weaker points (not blocking alone)
- The dog is a speck in the long-lens look-back, f556–646. There is no dog in frame during the rush, f426–496.
- The dog is cropped at the right edge during the gallop, f131–418.
- The walk-back, f1551–1691, reads as a slow orbit around two near-static figures. The mouth on the cuff is plausible.
- The match move shows a lit eye close-up at f2116–2141, but the reviewer reads the cut to the ceremony as abrupt.
- The medals read as pink blobs at preview size.
- The enemy uniforms read as plain grey-blue against the competitor reference.

## What works
- The gallop under tracer fire (f96–418) and the slow-motion leap over the nest wall (f691–731).
- The surrender faces, the unit arriving, the eye close-up and the ceremony ending under the DA KRAS FILMS banner (f2396–2455).
- The dog's face renders correctly in every shot. The cause of the earlier black head was Persistent Data, which is now off in the file.

## Fixes the remaining faults need (if a further round is approved)
- B11, f1900–1970: re-path the camera clear of the arriving allies, or route the allies behind the camera.
- f520–555: pass under the lintel lower (z ≈ 0.6) or drop the slot pass and rise over the front wall.
- f801–881: start the side-on bite camera at f800, not f900.
- f1440–1500: add a wider grab angle from the runner's right.
- f1694–1843: kneel the runner before the dog walks off, and keep both in frame.
