# ESC-004_v202: "Fill a Moon pit with every cigarette filter" (sheet title: "Line Up Every Cigarette Made in One Year")

**Status: v202 = v201 + the director review of Dec 24 (FAIL → fixes below). Preview assembled from the v201 renders plus
v202 patch renders, watched by this session. NOT client-approved. Nothing has been sent to the client.**

## v202 changes (director review of the v201 preview)
1. Audio: SFX a further 6 dB down (12 dB under the VO); sample peak -7.5 dBFS so the AAC encode stays <= -6 dBFS. The 4 kHz
   band flagged in the review is the client VO's own sibilance (same level in the raw VO); the VO is untouched.
2. MAIN in every flagged near-empty stretch: B02/B03 berm (behind MAIN in the trench; berm + pit walls get a linked fill
   light), B04 courses/wall (low behind MAIN), B11 Earth refill (MAIN shovels onto the new heap), B14 (MAIN on the east
   wall top, the Moon mountain behind him), B15 (MAIN at the wall's inner edge, the fill rising below him).
3. B08 orbit diagram cut into 1.5–2 s pieces with three MAIN reaction inserts at the launch pad (looks up, counts, shakes
   his head at the years); the counters keep running over the inserts.
4. No credit strip over the action: a clean 2 s end card (logo + CC-BY line, `ESC-004_v202_endcard.png`,
   `scripts/endcard.py`) is appended after the last frame in the preview/2K. Use the same PNG as a 2 s end card in the
   final edit (the .blend render ends on the action at f6037).


**Title/script mismatch (brief):** the sheet title says cigarettes made in one year; the script is about a Moon pit and
every discarded cigarette filter. The film follows the script text. The client should confirm the title.

## Files
- `ESC-004_v202_60fps.blend`: packed RenderStreet file (1080×1920, 60 fps, frames 1–6037, VO packed). See `SETTINGS.md`.
- `ESC-004_v202_preview.mp4`: 540×960 30 fps preview with VO, SFX and captions (split render, see below).
- `ESC-004_v202_2K.mp4`: 1440×2560 upscale of the preview.
- `ESC-004_v202_VO.mp3` (client VO), `vo.words.json` (transcript), `ESC-004.anchors.json` (script → VO time warp),
  `TIMING.md` (original script timing), `CREDITS.md`, `STATUS.md` (build log), `RENDER_READY.md`, `render_range.sh`.
- `scripts/`: everything (v202 adds `endcard.py`) that rebuilds the film: `set.py` → `film.py` → `pipeline/retime_to_vo.py` (anchors) →
  `package.py`; `render_range.py` (preview ranges), `assemble_all.py` (merge + encode), `captions.py`, `mix_sfx.py`,
  `solve_dig.py` (shovel-grip reach solve), `extract_rig.py` (MAIN from the C27 package), `anchors.py`, `timing.py`.

## Story (16 beats, director plan `blender/director/plans/ESC004_PLAN.md`)
MAIN (moustache, mustard tee, bubble helmet on the Moon) digs with six astronauts, the berm keeps slumping, the iron ring
drops in 10 courses (ruler to 360 m), Earth yard filter mountain + dial (300 trillion / 50,000,000 t), launch, one ship
looping Earth↔Moon for "almost 7,000 years", 1,000-ship fleet (stencil "1,700 t", logo), the swarm, the Moon mountain
(day 1→30), Earth already refilling (+375 billion), the pit fills to the 5 FT pole ("FULL"), the pile rises in the ring to
~300 m, and MAIN bites into Earth's next pile (loops to frame 1). MAIN on screen in 15 of 16 beats (v202).

## Checks
| Check | Result |
|---|---|
| Watched every rendered preview frame (contact pages, film-frame labelled) incl. the helper's R3 segment | done; faults fixed and re-rendered (STATUS.md) |
| Cast-rig limb check (arm vs torso/legs/other arm, every 6th frame) | 0, except one wave transition (fixed) |
| Hand vs shovel | fist centres measured exactly on the shaft axis; probe flags traced to the imported mesh's normals; grips checked in close-ups |
| Seating / posture rules | no seated or kneeling poses |
| Logo | DA KRAS FILMS on the yard sign (B05, B16) and the hero cargo ship (B09, ~2 s) |

## Known limits (honest list for the director)
1. **Preview frame rate:** the v202 patch ranges (7.4–19 s, 20.8–26.5 s, 42–52 s, 69–75 s, 81.5–95 s) and v201 R1/R3 are
   30 fps; the rest of R2 (25–50 s) and R4 (75–100 s) are still the v201 15 fps renders. The .blend is complete at 60 fps.
2. B02/B03 and B04 show MAIN from behind (the berm and the wall are beyond him).
3. Still without MAIN, by design: the 1 km² reveal (4–6 s), the aerial of the whole ring + whip to Earth (25–27.3 s), the
   Moon mountain day counter (63.7–66.3 s, the streams and pile are the subject), ~1 s Earth yard wide (95–96 s).
4. ~0.5 s at 82.3 s: MAIN enters from the frame edge as the camera swings behind him.
5. The pad reactions (B08 inserts) are head/face performances only; arms stay at his sides.
6. The six diggers are posed (arms on shovels, body bob), not fully animated diggers; they are only seen at distance.
7. Lunar SFX are stylised (no sound in vacuum); every cue has a visible source.
