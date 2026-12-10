# C08 WarDogCharge v001: status after the round 5 re-stage with the client VO (final pass)

**Self-QC: FAIL. Not deliverable. No .blend has been pushed. I stopped here as the director instructed ("report with the VO preview, or list the frames and stop").**

`review/preview.mp4` is preview 7: every 5th frame, 270×480, 29.3 s, with the client VO (`WarDogCharge_v001_VO.mp3`) and the ducked SFX bed (`review/sfx_mix.wav`).
I watched every page, and a fresh independent reviewer checked all 8 pages plus about 25 single frames.
`review/fail_frames_r5.jpg` shows the confirmed faults (f1046, f1056, f1131, f566, f1381).

## What changed in this pass
- **Built to the VO natively, with no keyframe stretch.** The beats sit on the VO word frames (`beats.json`, frames 1–1760).
  - Runs take their cadence from their stride length:
    - the dog's charge: 8.9 m/s, 2.5 m stride
    - the runner: 5.7 m/s
    - the walk back: 1.7 m/s
  - The approved leap (58 frames) and the ceremony play at 1x; the ceremony is only shifted in time.
- **Contact moved off camera, as the director decided:**
  - the bite is filmed through the slot from outside;
  - the runner dives behind a new crate stack;
  - the walk back has the dog at his heel;
  - the padded sleeve, mouth solves and collar hold are removed.
  - A keep-away pass holds the dog's mouth, head and paws at least 0.41 m from every person's head, hands, arms, chest and legs. The measured closest distance is 0.406 m.
- **The slot pass stays outside the wall.** The camera rises over the lintel and never goes through the slot.
- **The graze moved to the left foreleg**, the side the camera sees, and the limp was dropped.
- **SFX:**
  - synthesised CC0 events on the new frames: gun, dog, growls, synthetic shouts, gun clatter and footsteps;
  - the bed peaks at −18 dBFS against a VO peak of −1.5 dBFS (16.5 dB under), and it is sidechain-ducked under speech;
  - no music.

## Verified clean
- **Black frames: 0.** The darkest preview frame has a mean brightness of 81/255.
- **Camera clearance:** nothing within 25 cm except the intended eye macro (dog fur, f1499–1519) and the runner's sleeve at 23 cm at f1501.
- **Packaging dry run:** a package built from this build was 89 MB with everything packed and the farm checks clean, but it was not delivered and not committed. The full-resolution render check was not run, because the film fails.

## Still failing (frames are film frames)
1. **f1036–1061, blocker.** At the surrender behind the stack, the runner's kneel pose breaks: his right shin sticks out sideways, and from this camera the dog's head sits on it. It reads as a bite on the leg.
   - He is only fully hidden at f1001–1011.
   - His left hand on the crate top looks like it goes into the crate.
2. **f1111–1146.** On the walk back, the dog turns side-on to his direction of travel (a heading bug in the heel follow), so it reads as sliding, not trotting at heel.
3. **f516–686.** The attack through the slot is nearly static for about 2.8 s.
   - The dog never visibly lunges.
   - From this angle, the dog's muzzle lines up with the middle soldier's hands (f566), so it reads as touching even though the gap is more than 0.4 m.
   - The gunner's hand covers his face at f556–576.
4. **f1251–1316.** The B10 graze close-up leaves the prisoner out of frame for about 1.1 s, and the dog overlaps his legs at f1241–1251 as the camera dives in.
5. **f1336–1446.** The kneel/guard push is too slow, and his face is small. From f1461–1481 the push crops him, and his arm crosses the lens.
6. **f351–361.** The pull-back from the slot is a whip pan that smears into blur and plays like a cut.
7. **f861–946.** The runner's flight reads as lunges and squats rather than a run cycle.
8. **Minor:**
   - f256–296: empty blurred field
   - f491–506: sandbags fill the lens as the camera rises out of the nest
   - f1521–1531: the dog's muzzle overlaps the kneeling handler's hand
   - f706–746: the dropped gun's tripod sits on a sandbag
   - f1736–1760: the logo is cropped at the very end. It is readable in full from f1571 to f1731.

## What works (independent review)
- The breakaway with the leash snap; the gallop under tracer fire.
- The slot approach starting outside, with the crew readable through the slot.
- The leap into the nest; the B6 surrender.
- The wide chase from behind; the soldiers receiving him.
- The eye match move; the medal pinning and salutes under the DA KRAS FILMS banner.
