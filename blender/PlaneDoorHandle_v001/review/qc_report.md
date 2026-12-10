# C07 self-QC: final VO cut (preview #10)

`review/preview.mp4` is the moving preview of the delivered build, timed to the client VO, with the VO and the SFX bed mixed in:
- every 5th frame, 270×480, played at real speed
- 36.17 s
- all 9 contact pages watched start to finish

## Director notes on preview #7, all done
1. **Myth hang:** no longer a 6 s static crouch. The camera pushes in on his screaming face, with the hole behind him and acting keys.
2. **Overhead cutaway:** about 1.5 s. The camera then swoops down to a close-up of his strained face.
3. **Approach plane:** reads teal/white throughout (a fill light linked to the airliner only).
4. **Windscreen pass:** crisp, about 0.25 s; the motion-blur shutter drops to 0.08 through it.
5. **Glass glints:** the windscreen panes no longer reflect the sun or the cockpit lights.

Also fixed:
- The door's status lamps used to hang in mid-air after the blow-out; they now leave with the door.
- The door arrows no longer cross his body in the close-up.

## VO retime
- **Transcript and alignment:** the client VO was transcribed and aligned to the script (`review/C07_VO.words.json`, `vo_beats.json`).
- **Timing:** each event's offset inside a beat scales with that beat's VO length, so the rewind, the grab and the touchdown stay on their words.
- **Length:** frames 1–2169.
- **Logo:** reads for about 1.75 s, from the cart at about f1256 to the panel at about f1361.

## Scans on the packed file
| check | result |
|---|---|
| qa_check | CAMJUMP 0, CLAW 0, FAN 0, HOVER 0, FACEPRESS 0, BACKHEAD 0. Intended flags: EMPTY (exterior), FILL f181 and f469 (a debris pillow passing the lens), ROLL f580 and f583 (looking straight down while rising into the cutaway), PROPMOVE (debris, arrows, fog), ATTACH (dangling masks). |
| clip_scan | 0 character-into-character hits. `self` hits are seated passengers' hands resting on their own thighs. |
| IK contact | lever ≤ 6 mm; assist bar, jambs, FA forearm wrap and captain yoke 0 mm |
| full-res crops | jamb grip, the FA's fingers closed over his forearm, the lever fist |
| render check | PASS: 118.8 s, 97.3 s and 28.4 s per frame on 4 cores (see README) |
| audio | the VO peaks at -2.3 dBFS; the SFX bed peaks at -14.3 dBFS (12 dB under) and is ducked under speech. No music. |
