# C07 self-QC: v003 (preview #23)

## v003: finger pass (director)
- **Finger scan on the packed file:** 0 hits in 723 frames, down from 19 in v002.
- **Grips:** fitted every frame, then a final re-check pass over the finished animation.
- **Open hand on release:** at the blow-out and when he lets go of the lever.
- **Full-res crops checked:** f34, f46, f300, f871, f1204 and f1700.
- **Render check:** PASS, 67.3 / 58.3 / 60.1 s per frame.
- **Texture check:** CLEAN.
- **qa_check:** only ROLL f580/583 (the intended overhead look).
- **clip_scan:** 0 hits between characters.

# v002 notes (still valid)

`review/preview.mp4` is the moving preview of the delivered build, with the client VO and the SFX bed mixed in:
- every 5th frame, 270×480, played at real speed
- 35.7 s
- all 9 contact pages watched start to finish

## Director notes on v001, done in v002
- **Ending order:**
  - empty landscape f1536–1558 (0.4 s)
  - the hero flyby of the plane f1561–1621 (~1 s)
  - **the captain landing it** f1626–1900: his concentrated face, a firm nod, his hands on the yoke and the runway through the windscreen
  - out through the windscreen, then the plane over the runway f1900–1960 (1.0 s)
  - touchdown in tyre smoke f1960, then in through a cabin window at f1998 (0.63 s after touchdown)
  - **END on the man in red in his seat**, from f2000 to the last frame: he sinks back, closes his eyes for a long relieved exhale and opens them calm
- **Trim, not warp:** the captain holds 20 frames longer, and the runway and touchdown stretches are shorter. No motion was time-stretched.
- **Wall crossing:** a per-frame probe of f1964–2006 shows no black frames, only a short grey wipe as the camera passes the cabin wall.
- **Relief:** shown with the eyes and breath. The rig's bone "smile" read as a grimace in test renders, so it is not used.

## Finger rule (director's mandatory check)
- **Flat-surface sinking:** fixed. The brace hand used to sink into the curved door panel; it now grips the door's assist bar.
- **Wrapped grips:** every grip is now contact-fitted. Each finger curls only until it touches the bar, lever or yoke. If even a straight thumb crosses, the thumb is tucked over the fist. The lever fist is backed off the grip axis.
- **Spread pose:** the left hand stays on the assist bar during the myth spread. The aft-jamb grip had been turned into the jamb by the wrist limit.
- **The jamb reach:** the right hand reaching for the jamb is open; it no longer makes a fist in mid-air.
- **Scan on the packed file:** 723 frames checked, 19 with hits (670 before the fix). All are 1–3 frame grab, release or rewind transitions. The frames are listed in the README.
- **Full-res crops checked:** the lever fist (f871, f1100), the brace bar, the jamb, and the captain's yoke hands (f1700, f1820).

## Scans on the packed file
| check | result |
|---|---|
| qa_check | CAMJUMP 0, CLAW 0, FAN 0, HOVER 0, FACEPRESS 0, BACKHEAD 0. Intended flags as in v001: FILL f181 and f469 (a debris pillow passing the lens), ROLL f580 and f583 (looking straight down into the cutaway), EMPTY (exterior shots), PROPMOVE, ATTACH. |
| clip_scan | 0 character-into-character hits. All 319 `self` hits are seated hands resting on their own thighs. |
| render check | PASS: 102.7 s, 83.8 s and 85.0 s per frame on 4 cores |
| texture check | CLEAN: 3 full-res frames from the packed file, no wrong or pink textures |
| packager | image de-dup keyed on a pixel hash, not on base name; 0 merged |
| audio | the VO peaks at -2.3 dBFS; the SFX peaks at -14.3 dBFS, ducked under speech. No music. |
