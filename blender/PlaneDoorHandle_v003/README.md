# PlaneDoorHandle_v003 (batch 3, C07): "What happens if you try to open a plane door mid-flight?"

v003 is the director's finger pass on v002 (v002 and v001 stay untouched). It keeps v002's ending and makes the finger scan clean: **0 hits in 723 scanned frames**. Changes from v002:
- **Grips fitted every frame:** every hand on a bar, lever or yoke is held and finger-fitted on every frame, including the rewind (resampled every frame).
- **Final finger pass:** after the whole animation is built, a pass re-checks every grip frame and refits any that later keys disturbed.
- **Open hand on release:** the brace hand is torn straight off the bar, open, at the blow-out. When he lets go of the lever, the fist slides off the free end of the grip before it opens. The open hand reaching for the jamb no longer makes a fist in the air.
- **Debris:** the pillows lift off the passengers' laps before they fly.

From v002:
- **The ending:** it no longer stays outside the plane. Empty dusk landscape f1536–1558 (0.4 s), then the ~1 s hero flyby (f1561–1621) and the captain landing it (f1626–1900, face and hands). Then the plane over the runway (f1900–1960, 1.0 s) and touchdown to the cabin window (f1960–1998, 0.63 s). From f2000 to the last frame the camera is on the man in red in his seat.
- **The hands:** grips are now contact-fitted, so fingers stop at the surface instead of closing through bars, the lever and the yokes (see Finger scan).
- **The packager:** it no longer de-duplicates images by base name. Images merge only when their pixels hash identical; this file merged 0.

`PlaneDoorHandle_v003_60fps.blend`:
- 1080×1920, 60 fps, Cycles, ONE continuous camera
- frames **1–2169** (36.15 s)
- timed to the client VO `PlaneDoorHandle_v003_VO.mp3` (35.4 s of speech, starting at frame 1)

The VO strip is packed into the file at frame 1. `review/preview.mp4` is the moving preview of this build (every 5th frame, 270×480) with the VO and the SFX bed.

## Retiming
The beats are in `scripts/beats.py`. The client VO was transcribed (`review/C07_VO.words.json`) and aligned to the script (`vo_beats.json`). Every beat is keyed in its own block from that table, and each event's offset inside a beat scales with that beat's VO length. Character motion is never time-stretched.

To redo the retime:
```
/opt/venv/whisper/bin/python -I blender/pipeline/transcribe.py C07_VO.mp3      # -> C07_VO.words.json
python3 scripts/vo_beats.py C07_VO.words.json vo_beats.json
blender -b set.blend --python scripts/02_animate.py -- anim.blend C07_VO.mp3 vo_beats.json
python3 scripts/sfx.py beats_used.json review/sfx_mix.wav C07_VO.mp3
blender -b anim.blend --python scripts/03_package.py -- <dir> PlaneDoorHandle_v003_VO.mp3
```

## The film
| Beat | Frames | Picture |
|---|---|---|
| B1 | 1–198 | **The myth, frame 1 already moving.** A 3/4 close-up of his straining face as he yanks the red lever, his other hand gripping the door's assist bar. Hot "imagination" grade. The seal bursts, the plug door blasts out and tumbles away into the sunset, and debris rips toward the hole. He catches the assist bar, and the camera pushes in on his screaming face with the hole behind him. |
| B2 | 199–479 | The passengers' faces with the gaping hole behind them. On "sucked outside", a medium shot: he is spread across the doorway, one hand on the forward jamb and the other still locked on the assist bar, legs pulled into the slipstream (non-graphic). Then a cyan **rewind** back to reality (444–487). |
| B3 | 480–973 | **Reality.** He heaves and the lever only creaks. The camera rises through the hidden ceiling into a ~1.5 s top-down cutaway: orange arrows of cabin pressure push the walls out and hammer the door into its frame. The camera swoops back down to a close-up of his strained face. |
| B4 | 974–1130 | One more yank. The lamps flash red and the passengers turn to stare. |
| B5 | 1131–1342 | The flight attendant (firm, calm) walks up and wraps his forearm (from 1210). The camera rises over her to the DA KRAS FILMS panel. |
| B6 | 1343–1667 | Through the cockpit doorway: the captain radios on his headset with both hands on the yoke, and the FO turns. The camera flies **out through the windscreen** (a crisp ~0.25 s pass) into a ~1 s hero flyby of the teal/white jet banking at dusk, then dives **back in through the windscreen** (from f1622) onto the captain's face. |
| B7 | 1668–1955 | **The captain lands it:** his concentrated face and a firm nod, his hands on the yoke, the runway rising through the windscreen. The camera bursts **out through the windscreen** (f1900) and whips round onto the runway. |
| B8 | 1956–2169 | The plane over the runway (f1900–1960, 1.0 s), the wheels hitting in a burst of tyre smoke (f1960), then the camera flies **in through a cabin window** (f1998, 0.63 s after touchdown) and ends on **the man in red in his seat** (on screen from f2000 to the last frame): he sinks back, closes his eyes for a long relieved exhale, and opens them calm. |

## Logo
DA KRAS FILMS is on the purple bulkhead panel and the galley cart, reading in full from about frame 1265 to 1380 (≥ 1.5 s). It is also on both sides of the airliner's tail, the only marking on the fictional teal/white livery.

## SFX (client rule)
`review/sfx_mix.wav`: SFX only, full length (36.6 s), aligned to frame 1, 48 kHz. It is **synthesised in `scripts/sfx.py` (numpy), with no samples**, so there is nothing to license (our own, CC0-equivalent). The bed:
- cabin hum
- the seal hiss and the decompression bang, with wind and debris rattles
- the rewind whoosh
- lever strain clunks
- the pressure tone in the cutaway
- the door alarm chime and footsteps
- radio crackle
- the windscreen wind rush and the jet roar
- tyre chirps and the gear thump

It is ducked under speech and peaks at -14.3 dBFS against a VO peak of -2.3 dBFS (12 dB under the voice). No music.

## Render settings (set by `scripts/03_package.py`)
- Cycles, 10 samples, adaptive threshold 0.12, OpenImageDenoise
- bounces: 3 total, 1 diffuse, 1 glossy, 3 transmission, 8 transparent
- motion blur on, DOF on, CPU compositor
- PNG output to `//render/PlaneDoorHandle_v003_####.png`

## Render check: PASS
Run on the exact delivered file with `blender --factory-startup -b PlaneDoorHandle_v003_60fps.blend --python scripts/04_render_check.py`:
- **Opens:** with factory startup, with no errors. No linked libraries, missing images or unpacked files.
- **Audio:** one VO strip, `PlaneDoorHandle_v003_VO.mp3`, packed, at frame 1.
- **Scene:** camera `CAM_Film`; 1080×1920 at 100 %; 60 fps; frames 1–2169; PNG output to `//render/PlaneDoorHandle_v003_####.png`; CPU compositor.
- **Test frames:** rendered at full resolution on a 4-core CPU with the file's own settings. None is black, empty or pink.

| frame | time | content |
|---|---|---|
| 1 | 67.3 s (cold start, includes scene sync) | the hero yanking the lever |
| 1085 | 58.3 s | the heave, with the passengers |
| 2169 | 60.1 s | the end: the man in red in his seat |

All three are ≤ 120 s/frame.

**Delivered file:** `PlaneDoorHandle_v003_60fps.blend`, 86.7 MB, md5 `709473e9cbb15eaa8f93d01b3b63bcca`.

**Texture check: CLEAN.** The three frames above were rendered at full resolution from this exact packed file. Every texture is correct (skin, eyes, hair, denim, seats, cabin, logo), with no pink or missing images (0 magenta pixels).

**Finger scan** (`scripts/05_finger_scan.py`, every 3rd frame, 723 frames, 3 mm tolerance; `review/finger_scan.json`):
- **The rule:** a phalanx (its bone axis, which runs inside the finger, plus a 6 mm tip pad) must never cross or sit inside a surface.
- **Before the fix:** 670 frames had hits. Every wrapped grip closed through the bar, lever or yoke by up to 40 mm.
- **The fix:**
  - Each grip is fitted on every frame: every finger curls toward a fist only until it touches the surface. If even a straight finger or thumb crosses, it swings or tucks clear. If the palm itself sits too deep, the hand steps 4 mm off the surface and is fitted again.
  - The lever fist is backed off the grip axis.
  - The left hand stays on the assist bar during the myth spread.
  - A final pass re-checks every grip frame of the finished animation.
- **Result: CLEAN.** 0 frames with hits (723 checked: every 3rd frame, f1–2169).
- **Full-res crops checked:** f34 and f871 (lever fist), f46 (the brace hand torn off, open), f300 (fist on the assist bar), f1204 (the fist sliding off the lever) and f1700 (the captain's hands on the yoke).

**Mandatory checks** (on the packed file):
- `qa_check`: CAMJUMP 0, CLAW 0, FAN 0, HOVER 0, FACEPRESS 0, BACKHEAD 0. The remaining flags are intended:
  - EMPTY: the exterior and runway shots, which have no characters.
  - ROLL ×2 (f580, f583): the camera looks straight down while rising into the cutaway, with no horizon in view.
  - PROPMOVE: decompression debris, arrows and fog.
  - ATTACH: the dangling oxygen masks.
- `clip_scan`: 0 character-into-character hits. The remaining `self` hits are seated passengers' hands resting on their own thighs.

## Build
`scripts/`:
- `01_set.py`: the set, built from our NoPilotPlane v012 package. It adds the door, cutaway, debris, arrows, sky, runway, exterior airliner and grade.
- `02_animate.py`: all the acting and the one camera.
- `03_package.py`: settings, the VO strip and packing.
- `04_render_check.py`: the render check.
- `beats.py`, `vo_beats.py`, `sfx.py`

Attribution is in `CREDITS.md`. The self-QC is in `review/qc_report.md`.
