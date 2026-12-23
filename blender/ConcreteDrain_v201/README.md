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

## Checks (on the packed file / the delivered preview)
| Check | Result |
|---|---|
| Watched every frame: 13 contact pages × 96 frames of the final preview MP4 (all 1228), plus per-range pages during the build | done; every fault found is fixed and logged in `STATUS.md` |
| Cast-rig limb check (`scripts/rig_limb_check.py`, arm/hand vs torso/head/legs, L vs R arm, every 6th frame, packed file) | **0 hits** |
| body_prop_cross (wheelbarrow, stake, grate, box fill; every 4th frame; packed file) | 0 hand crossings; 5 frames (f341–357) left leg vs the lowered barrow while the camera is inside the pipe (in the frustum but hidden by the pipe walls) |
| style_check.py on the preview | **PASS 4/5** (contrast 0.184 vs 0.185) |
| NL-K grade (all 1228 frames) | SD 48.0 (≥48), p2 24.6, p98 210.5, colourfulness 69.7, S 0.38; luma median 147.5 is **above** the 90–120 target (bright flood/sky film) |
| Package | 91.5 MB, opens with factory startup, all images packed, VO packed; 6 frames rendered from it match the preview at mean abs difference 1.8–3.0/255 |
| clip_scan.py (MPFB-era) | not run: looks for MPFB bone groups and finds no character on this Mixamo rig (same as C27/C32); replaced by the cast-rig limb check |

## Known limits (honest list for the director)
1. **Pronoun / WOMAN** (see above).
2. **Preview grade:** the preview frames were rendered with an earlier, weaker grade and matched to the final grade with a
   fitted 3D LUT (`scripts/grade_lut.py`); the packed file renders the final grade natively (checked: 1.8–3.0/255 difference).
3. Overall brightness is above the NL-K luma target (median 147 vs 90–120); lowering it is an exposure change in `comp.py`.
4. The pipe chase (f283–372, 1.5 s) is a dim shot of the grey concrete front approaching; it reads, but it is the flattest shot.
5. The swarm reads as a cloud of small dark specks over the street lake, not a dense black cloud; the pink outline barely shows.
6. The thumbs-up in B7 reads as a fist (thumb small); his smug nod carries the beat.
7. Expression range is the cast-v2 face keys; the head is pitched up in face shots so the eyes always read.
8. Preview frames 1–169 were rendered before the right-fist grip fix (fingers through the handle on the far side of the
   barrow); in those frames that hand is hidden behind the barrow/body. The packed file has the fix (0 crossings).
