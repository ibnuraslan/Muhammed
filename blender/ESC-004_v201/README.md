# ESC-004_v201: "Fill a Moon pit with every cigarette filter" (sheet title: "Line Up Every Cigarette Made in One Year")

**Status: built and timed to the client VO; preview assembled from split renders and watched by this session. NOT
client-approved: director review first. Nothing has been sent to the client.**

**Title/script mismatch (brief):** the sheet title says cigarettes made in one year; the script is about a Moon pit and
every discarded cigarette filter. The film follows the script text. The client should confirm the title.

## Files
- `ESC-004_v201_60fps.blend`: packed RenderStreet file (1080×1920, 60 fps, frames 1–6037, VO packed). See `SETTINGS.md`.
- `ESC-004_v201_preview.mp4`: 540×960 30 fps preview with VO, SFX and captions (split render, see below).
- `ESC-004_v201_2K.mp4`: 1440×2560 upscale of the preview.
- `ESC-004_v201_VO.mp3` (client VO), `vo.words.json` (transcript), `ESC-004.anchors.json` (script → VO time warp),
  `TIMING.md` (original script timing), `CREDITS.md`, `STATUS.md` (build log), `RENDER_READY.md`, `render_range.sh`.
- `scripts/`: everything that rebuilds the film: `set.py` → `film.py` → `pipeline/retime_to_vo.py` (anchors) →
  `package.py`; `render_range.py` (preview ranges), `assemble_all.py` (merge + encode), `captions.py`, `mix_sfx.py`,
  `solve_dig.py` (shovel-grip reach solve), `extract_rig.py` (MAIN from the C27 package), `anchors.py`, `timing.py`.

## Story (16 beats, director plan `blender/director/plans/ESC004_PLAN.md`)
MAIN (moustache, mustard tee, bubble helmet on the Moon) digs with six astronauts, the berm keeps slumping, the iron ring
drops in 10 courses (ruler to 360 m), Earth yard filter mountain + dial (300 trillion / 50,000,000 t), launch, one ship
looping Earth↔Moon for "almost 7,000 years", 1,000-ship fleet (stencil "1,700 t", logo), the swarm, the Moon mountain
(day 1→30), Earth already refilling (+375 billion), the pit fills to the 5 FT pole ("FULL"), the pile rises in the ring to
~300 m, and MAIN bites into Earth's next pile (loops to frame 1). MAIN on screen in 12 of 16 beats.

## Checks
| Check | Result |
|---|---|
| Watched every rendered preview frame (contact pages, film-frame labelled) incl. the helper's R3 segment | done; faults fixed and re-rendered (STATUS.md) |
| Cast-rig limb check (arm vs torso/legs/other arm, every 6th frame) | 0, except one wave transition (fixed) |
| Hand vs shovel | fist centres measured exactly on the shaft axis; probe flags traced to the imported mesh's normals; grips checked in close-ups |
| Seating / posture rules | no seated or kneeling poses |
| Logo | DA KRAS FILMS on the yard sign (B05, B16) and the hero cargo ship (B09, ~2 s) |

## Known limits (honest list for the director)
1. **Preview frame rate:** R1 and R3 are 30 fps; R2 (f1511–3020) and R4 (f4531–6037) were rendered every 4th frame
   (15 fps, frames repeated) to meet the deadline. The .blend itself is complete at 60 fps.
2. B02/B03 berm: a plain brown soil wall for ~4 s (lit, growing, slumping, low detail).
3. B11 Earth yard: ~6 s wide of a fairly empty yard while the new heap grows (no belts in frame).
4. The "1 km²" reveal is ~1 s of slow drift over a dark marked square; ~0.4 s of near-empty sky at f1297–1309.
5. The six diggers are posed (arms on shovels, body bob), not fully animated diggers; they are only seen at distance.
6. Lunar SFX are stylised (no sound in vacuum); every cue has a visible source.
