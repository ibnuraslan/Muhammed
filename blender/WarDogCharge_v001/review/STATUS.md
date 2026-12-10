# C08 WarDogCharge v001: status after fix round 4 (final, director-approved)

**Self-QC: FAIL. Not deliverable. No .blend package has been pushed. Work is stopped per the director's instruction.**

`review/preview.mp4` is preview 5: every 5th frame, 270×480, with the synthesised SFX bed and no VO.
It was checked by me on the bite, grab, walk-back, kneel and guard pages, and on all 10 pages by a fresh independent reviewer.
Frames below are film frames at the placeholder 2.4 words/s timing.

## Verified clean
- **Black or empty frames: 0.** Brightness scan of all 491 preview frames; the darkest has a mean of 91/255.
- **Camera clearance.** `scripts/check_camera.py` checks every frame for anything other than the ground within 25 cm of the camera. Only two kinds of near-miss remain:
  - f534–535: 23–25 cm from a sandbag inside the firing slot (the intended through-slot move).
  - f2133–2145: the dog's fur during the intended eye macro.
- **The dog's face renders correctly everywhere.** The earlier black head was caused by Persistent Data, which is now off in the file.

## Still failing
1. **Bite, f801–990.**
   - f801–881: the side-on camera ends up behind the gunner, so the dog's head is hidden behind his torso.
   - f886–981: the dog's muzzle points up at the gunner's face beside the padded sleeve; it is not closed on the sleeve.
   - The contact solve error is 14 mm mean, so the jaw is at the solved forearm point, but the bone reference points don't produce a readable bite.
2. **Grab, f1461–1497.** The muzzle is at the runner's waist, and the dog and the runner merge into one silhouette at f1486.
3. **Walk-back, f1536–1693.**
   - The reviewer reads it as the runner holding the dog's neck or collar, with the dog's mouth at his hip.
   - It is a near-static crouched pose for about 2.2 s.
4. **Slot pass, f521–556.** The plank and the sandbags fill much of the frame. It is clear of collisions (above), but it reads as the camera inside the wall.
5. **Chase, f1319–1460.** The dog stays in the background until it appears beside the runner at f1466.
6. **Kneel and guard, f1696–2100.**
   - The dog stands in front of the kneeling man, blocking his face.
   - There is no visible limp and the graze barely reads.
   - The guard profile holds for about 2.5 s, and the prisoner is cropped at the left edge.

## What works (independent review)
- The opening: the dog strains on the leash and breaks free (f1–193).
- The gallop under tracer fire (f194–418).
- The slow-motion leap over the nest wall (f650–735).
- The surrender (f994–1193).
- The eye close-up match move (f2086–2160).
- The ceremony ending with the three medals under the DA KRAS FILMS banner (f2400–2455).

## Assessment
The procedural FK dog rig, solved to a point, cannot sell a bite or a drag in close-up.

These beats need either:
- hand-keyed jaw and head poses per shot, against a closed-mouth reference, or
- a re-stage that keeps the contact off-camera. For example, the VO carries "attacking" over a cutaway to the soldiers reacting, and "dragged him back" plays as a wide shot from behind.

That is the director's decision.
