# SpiderBiteShot_v002: C19 "How They Filmed The Spider Bite" (batch 3)

**Status: fixed version, for the director's review.** v001 (signed off, then pulled back by the client) is untouched.

- **Delivered file:** `SpiderBiteShot_v002_60fps.blend`, 81 MB, everything packed, md5 `276913ae52ade329427969473c37d89d`.
- **Timing:** synced to the client's C19 VO (`SpiderBiteShot_v002_VO.mp3`, packed). Frames 1–2083 at 60 fps (34.7 s), 1080×1920, Cycles, one continuous camera.
- **Render settings and test frames:** `SETTINGS.md`.

## What v002 fixes: hands sinking into surfaces
The client caught the actor's fingers inside the CG grid table in the wireframe view (about f1421–1611). The cause was wider than that beat:
- **The CG grid floor sat about 10 mm above the table surface the hands rest on.** The table's top is inset (0.751 m) inside a 0.760 m rim, and the grid had been placed at rim height + 1.2 mm. It now lies 1.2 mm over the real top under the hand, measured by ray cast, and the real table is hidden while the grid shows, so the rim can't poke through.
- **Every resting hand in v001 was sunk into its surface:**
  - the actor's fingers 33–66 mm through the tabletop all film (the "relaxed" curl dropped them about 45° from the knuckles);
  - his right hand about 77 mm into his thigh;
  - the crew's hands 25–54 mm into the armrest bars;
  - the wrangler's left hand about 40 mm into the bench;
  - and the crew's claps inside the monitor cart.
- **The fix, in `scripts/lib_contact.py`:** every resting hand is solved against the rendered (subdivided) skin. The solver lifts, pitches and rolls the IK hand, then bends each finger, so that the palm and fingers sit just above the surface and never inside it. Dense keys plus a frame-by-frame repair pass, run before and after the voiceover retime, catch the in-between frames where the wrist limit pitches the hand down.
- **Restaged where a hand couldn't rest naturally:**
  - The actor's right hand now lies flat on the table beside his left (it was in his thigh).
  - The wrangler leans on his left fist at the bench. Standing, his forearm is near vertical, and a flat palm would need more wrist bend than the rig allows.
  - On the ladder his left arm hangs free on the first steps, then his hand rests on the top cap. v001's rail grip was 5 cm off the tapering rail.
  - The crew's hands lie on the armrest tops, and their claps are 10 cm clear of the cart.
- **Packager (director's rule):** images are merged only when their pixels are identical (a hash of the pixel data), never by name.

## Checks on the exact delivered file (md5 276913ae…)
- **Per-frame contact scan** (`scripts/contact_scan.py`, report and data in `review/contact_scan_report.md` and `review/contact_scan.csv`): every hand of every character, all 2083 frames, at render subdivision, against every surface near it. **Zero frames with any part of any hand below any surface.**
  - Actor, f1421–1611 on the CG grid: lowest finger 1.6 mm (left hand) and 0.4 mm (right hand) above the grid, median 2.1 and 1.4 mm.
  - Whole film: the actor's lowest finger has a median of 3.9 mm (left) and 2.3 mm (right).
  - The lowest gap for any hand is 0.31 mm (the wrangler on the ladder cap).
- **Full-resolution crops** at the contact frames: f1150 and f1220 (hands on the table, spider on the hand), f1500 (finger on the CG grid). See `review/texture_check_fullres_f230_f1220_f1500_f1800.jpg`.
- **Texture check: CLEAN.** Four full-resolution frames rendered from the packed file (f230, f1220, f1500, f1800): spider paint, skin, clothes, the logo and the monitor picture are all correct, with no pink or swapped textures.
- **Render check: PASS** (`--factory-startup`):
  - no libraries, no unpacked images, VO packed with its strip at frame 1;
  - no drivers or Python texts;
  - one camera (`CAM_Film`), no markers;
  - 1080×1920 at 100 %, 60 fps, frames 1–2083;
  - PNG to `//render/SpiderBiteShot_v002_####.png`, Cycles 12 samples;
  - f250 took 61 s, f1440 45 s and f1950 53 s.
- **Preview:** `review/preview.mp4` was rendered from the exact package, every 5th frame, with the VO and SFX. I watched all 9 pages (`review/pages/p01–p09`), frames 1–2083. The spider stays on the actor's hand through the crawl, the flinch and the CG beat.

## Review files
- `review/preview.mp4` and `review/pages/p01–p09.jpg`: the moving preview and its contact pages.
- `review/contact_scan_report.md` and `review/contact_scan.csv`: the per-frame hand-versus-surface scan.
- `review/texture_check_fullres_f230_f1220_f1500_f1800.jpg`: the full-resolution frames.
- `review/v001_fault_actor_hand_in_table.jpg` and `review/v001_fault_closeups.jpg`: the v001 faults (fingers through the table, the crew's hands through the armrests).
- `review/sfx_mix.wav`: the SFX only. It is unchanged from v001.

## Rebuild
`scripts/run_all.sh <work_dir> none` (01 build, 02 animate, 04 monitor), then `scripts/finish_v002.sh`:
- 04 monitor;
- `pipeline/retime_to_vo.py` with the anchors;
- `06_retime.py`;
- `07_repair.py` (the contact repair on the retimed curves);
- `03_package.py`.

The asset paths in the scripts point to this session's scratch folders.

# Notes carried over from v001 (the film itself is unchanged apart from the hands)
## The film
1. **B1, 0–3.6 s.** A big wolf spider lowers itself head-first on its silk from the handler's brush tip, straight at the lens, then flips onto its feet on a white enamel tray.
2. **B2, 3.6–10.7 s.** The handler paints red and blue markings on its abdomen with the brush. The pattern grows stroke by stroke, shown in a macro and on his concentrating face.
3. **B3, 10.7–15.3 s.** He lays the brush tip in front of it. It walks up the bristles onto the ferrule and he lifts it to his face. The camera rises into the work lamp (light flash).
4. **B4, 15.3–20.7 s.**
   - The camera comes out of the overhead softbox into a high wide: he climbs the orange step ladder, feet on the steps.
   - The DA KRAS FILMS flight case reads at about f990–1100.
   - He reaches the brush, held in his fist, out over the seated actor's hand.
5. **B5, 20.7–26.1 s.** Three taps, then the spider drops. The camera rides down the silk past the actor's upturned face onto his hand, and the spider crawls.
6. **B6, 26.1–28.6 s.** The spider rears and the actor fakes a wince, face in frame.
7. **B7, 28.6–34.9 s.**
   - The camera goes round to the front of the video-village monitor (live shot on screen) and through the screen (flash).
   - Inside is a CG view: a cyan wireframe hand and spider on a navy grid. The fangs strike and a small clean red mark appears.
   - The real hand and spider appear and the wireframe wipes away. The camera comes out of the screen (flash).
8. **B8, 34.9–45.8 s.**
   - Out of the monitor, the logo reads on the director's chair back at about f2180–2300.
   - Round to the assistant and the director clapping and smiling, with the actor and the handler on the set behind.
   - It ends over their heads on the monitor showing the finished shot.

**IP:** there is no costume, logo, web motif or named character. The set is generic, the actor wears a green jacket, and only the spider is painted red and blue.

## Built to the client's rules
- **One model per character.** All four use real CC0 MakeHuman garments with the prints painted out (`scripts/00_textures.py`). The eye fix and a camera catchlight are applied.
- **The brush stays in his hand for the whole film.** It is Child Of his wrist: a calibrated pinch at the bench, and a fist grip on the ladder, switched inside the light flash.
- **The spider is always on the brush, the silk, the tray or the hand.**
- **Resting hands get per-shoulder elbow poles.** Without them the elbows aimed toward the world origin, putting the director's forearm into her chest and the handler's brush hand into his torso; both were fixed in this round.
- **Look:** AgX Punchy, motion blur on, and coloured rim lights in all three areas. Depth of field is shallow: f/8 inside 0.2 m, f/5.6 on close shots, f/8 on medium shots. The backgrounds blur strongly at macro distance while the subject stays sharp.
- **Scene changes** use three light flashes (the lamp at 916, the monitor at 1808 and 2090), each about 0.1–0.2 s of white.

## SFX (`review/sfx_mix.wav`)
- All the sounds are synthesised by `scripts/05_sfx.py` (numpy). They are our own work, released as CC0, with no third-party recordings.
- The sounds: a silk glide, leg patter, brush swishes, aluminium ladder clanks with creaks, three taps on the handle, the drop whoosh, a landing thump, a jacket rustle, flash whooshes, digital blips and a scan sweep in the CG beat, a bite tick, and claps timed to the palm contacts.
- There is no music and no constant noise. Peaks are at −18 dBFS, about 12 dB under a VO peaking near −6 dBFS.

## Checks run on this build
- **Self-QC.** Two fresh reviewer passes found faults, all fixed in this round:
  - the spider rig stood on its tail (a 90° root offset lost on import)
  - a clamp-stand rod that read as a rod through the handler's arm (removed)
  - camera sweeps past hands
  - a rolled camera at f921
  - the monitor approached from behind
  - an x-ray-looking CG layer
  - the brush hold with no hand
  - static holds
- **`clip_scan` / `limb_check` (step 12):** the remaining hits are limb points at the shoulders of the seated and ladder poses ("2–4 pts inside own torso"). In the views below the arms rest outside the body, so I list them as the known upper-arm false positives. They are not yet confirmed against the LESSONS rule (upper-arm points 0–2 within 4 cm of the shoulder), and that check is still to do. The full-resolution views of f700, f1081 and f400 show arms resting outside the bodies.
- **The CG beat** hides the shaded hand and spider while the wireframe is shown (f1806–2004). The shaded ones come back at f2005, before the wipe.

## Director fixes applied (round after the 1 fps sheet), plus the third harsh pass
1. **The monitor approach** goes round its left side at standing height to the front, with the crew in frame.
2. **The CG beat** drops the wireframe. It is now the solid skin-shaded hand and the spider on the glowing blue grid, then the strike and the small red mark.
3. **B4** comes out of the softbox straight into a 3/4 high angle, then cranes as he climbs. There is no top-down hold.
4. **The known issues:**
   - The face stays in frame on the way to the lamp, and the lamp flash starts as the camera leaves his face, so there is no dark frame.
   - At f776–806 the camera is lower, so his fingers are out of frame.
   - The ride down the silk is moved away from the actor's forearm.
   - The macro paint shots are wider, so his fingers on the brush are in frame.
5. **The ending:** the director and the assistant clap and smile, both faces and their hands in frame, to the last frame.
6. **The third harsh pass:**
   - The spider now drops from directly under its ferrule spot, so it no longer twists through the brush.
   - The camera rises over the crew's heads before going behind the chairs, so no head passes at the lens.
   - The screen glare is removed.
   - The ladder wide is a real crane move.

## Known issues (preview frames)
- **f1716–1731:** a quick move off the actor's hand blurs past his sleeve and the floor (about 0.25 s).
- **f1741–1756:** the monitor is seen from its side and back for about 0.3 s as the camera rounds it. The crew are in frame beside it.
- **f2146–2176:** looking down past the director's head as the camera rises over the chairs.
- **The handler's hair** reads like a dark cap from some angles.
- **The CG strike and the red mark** are small at preview size.

## The VO pass
- **Voiceover:** the client's `C19_VO.mp3` (34.43 s) is copied in as `SpiderBiteShot_v002_VO.mp3` and packed.
- **Anchors:** the beat anchors (`SpiderBiteShot_v002.anchors.json`) come from the voiceover's own pauses (ffmpeg `silencedetect` at -35 dB, 0.12 s).
  - The beat starts are at 0.10, 2.73, 7.57, 10.93, 14.90, 19.41, 21.63 and 26.96 s.
  - The inner anchors are "held" at 12.79 s, "dropped" at about 17.0 s and "animated" at about 24.9 s.
  - The speech-to-text model could not be downloaded here (the network policy blocks the host).
- **Retime:** `pipeline/retime_to_vo.py` warps every key. `scripts/06_retime.py` then remaps the spider's NLA action strips through the same anchors. The SFX bed is retimed the same way (`05_sfx.py ... anchors.json`).
- **Film length:** frames 1–2083. `beats.json` now holds the VO frames; the old blocking frames are kept under `frame_blocking`.
- **Pace:** the voiceover is 25 % shorter than the 2.4 words/s blocking, so the action now plays about 1.3× faster. LESSONS asks not to time-stretch character animation; there was no time to rebuild every beat at 1×.
- **Not run:** `pipeline/fix_scene_time.py`. The film uses no Scene Time nodes, particles, or Build or Wave modifiers.
- **Preview:** `review/preview.mp4` was rendered from the exact packed file (`--factory-startup`), every 5th frame, with the VO and SFX mixed. I watched every page (`review/pages/p01–p09`). The SFX peaks at -18 dBFS against the VO's -1.6 dBFS, about 16 dB under.

## Director fix after the VO pass
- **Face cut-ins in the CG view:** the CG view now cuts in the actor's face twice, about 0.8 s each, as he looks down at the spider. The widened CG dome holds his head and shoulders. No hand-only stretch runs over about 1.4 s (preview frames f1381–1611).
- **White flashes measured frame by frame:** lamp f648–657 (0.17 s), monitor in f1375–1379 (0.08 s), monitor out f1614–1618 (0.07 s). All are within 0.25 s.

