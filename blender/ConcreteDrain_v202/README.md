# ConcreteDrain_v202: C22 "She Poured Concrete Into A Storm Drain" (director rework of v201)

**Status: built; preview watched start to finish by the build session. NOT client-approved. Director review first.**
Nothing has been sent to the client. No paid render was submitted. v201 is kept unchanged next to it.

## What changed from v201 (director review, Dec 23)
- **Recast.** WOMAN plays the homeowner the VO calls "she": she pours the concrete, believes the drain is the problem,
  reads the notice and gets the fine. MAIN plays **her neighbour** in a real role:
  - he watches her pour and shakes his head (MCU insert f128–169), and is in the background of her early shots;
  - his own yard floods next door (B13–B15, at his grey 2-storey house): the water climbs his curb, he steps back,
    stands in the flood, the mosquito lands in his yard, he swats the swarm;
  - he reacts to the fine (MCU f2229–2261), and is in the final two-shot.
  - His share is about 27 % of the film's frames.
- **Fault 1 (0:04.75–0:06 grey blob):** the seal is now a clean cross-section of her inlet riser and the trunk pipe filling
  with concrete under a lime outline (f265–372). The camera cuts to it before the dark pipe mouth.
- **Fault 2 (too bright):** the grade is rendered in the file itself, no LUT: exposure −0.5 and an S-curve with real blacks.
  On all 1228 preview frames: luma median **114.9** (target 90–120), blacks p2 **10.8** (8–25), SD **48.9** (≥48),
  saturation 0.42, colourfulness 68.9. style_check **PASS 4/5** (contrast 0.183 vs 0.185).
- **Fault 3 (MAIN's eyes like dark glasses):** each actor has a face key light and a rim light. A small catchlight rides on
  the camera, seen by glossy rays only and off in the drain/section shots. His eyes read in every close-up (f128–169, f1963–2047, f2229–2261).
- **Fault 4 (0:19–0:21 empty pipe travel):** the long trunk ride is cut. That beat now lands on the outfall headwall
  pouring into the pond.
- Also fixed while watching: MAIN's house next door was never in the street (every neighbouring house had been rotated
  about its import root and stood across the road), and the street-water rings blew up into white discs at the close inlet shot.

## Files
- `ConcreteDrain_v202_60fps.blend`: packed RenderStreet file, **89.2 MB**, 1080×1920, 60 fps, frames 1–2455, Cycles CPU
  96 spp. Opens with factory startup. See `SETTINGS.md`.
- `ConcreteDrain_v202_preview.mp4`: 540×960 30 fps, VO + SFX + fixed-style captions + the 5 s CC-BY credit line.
- `ConcreteDrain_v202_2K.mp4`: 1440×2560 upscale (≤ 95 MB). `ConcreteDrain_v202_VO.mp3`, `CREDITS.md`, `STATUS.md`.
- `scripts/`: `set.py` → `film.py` (appends both rigs) → `perf.py` (run once per actor; `perf_nb.py` = MAIN's neighbour
  beats) → `comp.py` (devices + grade) → `cam.py`; plus `package.py`, `range_render.py`, captions, SFX, assembly.
  Build: `blender -b set.blend --python film.py -- MAIN_RIG.blend ASSETS OUT.blend Woman_rig.blend`.

## Checks (on the packed file / the delivered preview)
| Check | Result |
|---|---|
| Watched every frame of the final preview: 13 contact pages × 96 frames, plus per-range pages during the render | done; faults fixed and logged in `STATUS.md` |
| Cast-rig limb check, MAIN and WOMAN separately (every 6th frame) | **0 / 0 hits** |
| body_prop_cross (wheelbarrow, stake, grate, box fill; both rigs, every 4th frame) | WOMAN's wrists/forearms meet the barrow handles at the grips in 25 sampled frames (f17–37 hook, f173–245 wide). In the hook her hands are at the frame edge; in the wide she is small. Larger palm offsets did not clear it (the template fist wraps the bar); listed as known limit 6 |
| style_check / NL-K grade on the preview | PASS 4/5; numbers above |
| Package vs preview (frames rendered from the packed file) | mean abs difference 1.1–3.6/255 |

## Known limits
1. WOMAN's fists on the barrow handles are loose (template fingers, see the cast README); the hook frames them from the side.
2. In the counter shots ($600/$900, f2351–2410) a sliver of MAIN's yellow shirt sits at the right frame edge (he stands beside her).
3. Two frames (f259–261) of the dive into the drain box are dark before the cut to the cross-section.
4. The swarm reads as a cloud of small dark specks over his flooded yard rather than a dense cloud.
5. Thumbs-up in B7 reads as a fist.
6. WOMAN's wrists touch/enter the barrow handles at the grips (see body_prop_cross); not readable at preview size, needs a full-res look before the final render.
7. NATURAL POSTURE RULE: no kneeling or low poses in this film (standing, hip bends and the barrow brace only).
