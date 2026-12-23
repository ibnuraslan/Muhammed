# ConcreteDrain_v201: C22 "She Poured Concrete Into A Storm Drain" (next-level rebuild)

**Status: built; preview watched by the build session start to finish. NOT client-approved. Director review first.**
Nothing has been sent to the client. No paid render was submitted.

## Files
- `ConcreteDrain_v201_60fps.blend`: packed RenderStreet file (1080×1920, 60 fps, frames 1–2455, Cycles CPU, 96 spp). See `SETTINGS.md`.
- `ConcreteDrain_v201_preview.mp4`: 540×960 30 fps preview with VO, SFX, fixed-style captions and the 5 s CC-BY credit line.
- `ConcreteDrain_v201_2K.mp4`: 1440×2560 upscale of the preview (≤ 95 MB).
- `ConcreteDrain_v201_VO.mp3`: the client's VO (40.91 s). `CREDITS.md`: every asset, creator, licence, URL. `STATUS.md`: build log.
- `checks/`: limb check, prop-crossing check, style check, grade numbers, contact pages.
- `scripts/`: everything that rebuilds the film: `set.py` (sets) → `film.py` → `perf.py` → `comp.py` → `cam.py`,
  plus `package.py`, `range_render.py`, `captions.py`, `credit_line.py`, `mix_sfx.py`, `assemble_preview.sh`,
  `grade_lut.py`, `make_notice.py`, `rig_limb_check.py`. Plan: `blender/director/plans/ConcreteDrain_PLAN.md`.

## Film (17 beats on the VO words, one camera)
Frame-1 hook on MAIN's fists tipping a wheelbarrow of wet concrete (DA KRAS FILMS stencil on the tray, f1–200) → the grey
stream glugs into the open inlet box behind the curb throat → reveal of him, his yard and ranch house → the camera dives
into the box and the pipe as concrete chases the lens and hardens → his belief: a cyan trickle carrying soil crumbs into the
drain, he points → a sinkhole crumbles (red ring) → the smooth plug, his smug nod → a clean soil cross-section under his feet:
his riser, the neighbourhood trunk line with glowing dashes, the outfall and the pond (its profile in the cut face) → the plug
in the trunk, the water backs up and rises up a neighbour's riser → rain, water climbs over the plugged inlet, the street
and lawns flood → a mosquito lands on the still water, the swarm, he swats → the county pickup pulls up, the NOTICE OF
VIOLATION ("REOPEN STORM DRAIN · $300 PER DAY") on a stake by the drain → the $300 counter rises from the water and ticks to
$1,200 TOTAL FINE (DAY 1–4) as he shrugs and sinks.

## Cast and the two open questions for the director
1. **Pronoun (plan Q1):** the VO says "She/her"; the batch table makes MAIN the homeowner. Built on the table default:
   MAIN pours; his face is kept off screen on both "She" words (f1–11 hands/tray, f373–392 feet by the plug). The plan keeps
   a one-line swap path (WOMAN pours, MAIN = the neighbour).
2. **WOMAN (neighbour):** her rig was not available (`claude/cast-nl-rigs` did not exist during the build), so the flood and
   mosquito beats (B14/B15) are played by MAIN on his own flooded lawn. If the director wants WOMAN in, those two beats can
   be re-staged once her rig lands.

## Checks
See `checks/` and `STATUS.md` for numbers and the full fault/fix log.
