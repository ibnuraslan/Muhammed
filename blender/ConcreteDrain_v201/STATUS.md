# ConcreteDrain_v201 (C22, next-level rebuild): build status log

## 12:50 UTC, Dec 23 (T+0:15)
- Read CLAUDE.md, LESSONS_LEARNED, batch3_nl/CAST_AND_BRIEF, the C22 brief + VO (40.91 s, f1–2455).
- Director plan written and audited (pass 2 PASS, Q1 open): `blender/director/plans/ConcreteDrain_PLAN.md` (17 beats, ~55% close-ups, MAIN ~60%).
- **Q1 open (for the director):** the VO says "She/her" but the cast table makes MAIN the homeowner. Built on the table default
  (MAIN pours, WOMAN = neighbour); MAIN's face is kept off screen on both "She" words. Swap path kept in the plan.
- Blender 5.2.2 installed (was missing in this container). MAIN rig extracted from the packed C27 file (animation cleared,
  IK constraints stripped, recentred on the hips); C32 hair/skin fix reused.
- WOMAN rig: `claude/cast-nl-rigs` does not exist yet. Building sets and MAIN shots first.
- Assets downloading: Poly Haven CC0 (1k models/textures, 2k HDRIs), Sketchfab CC0/CC-BY survey via the Objaverse mirror.
- No render timing measured yet.

## 13:35 UTC (T+1:00)
- Sets built (`scripts/set.py`, ~15 s): Florida street (Poly Haven asphalt/concrete/lawn, crowned road, gutter pan, curb,
  open inlet box behind the curb throat, sidewalk slabs, dense real grass on the hero strip/lawn, sinkhole funnel patch),
  Sketchfab CC-BY ranch/2-storey houses, palms, Poly Haven shrubs/trees/lamps, cement bags, spade, bucket, gloves;
  the inlet box interior + 9 m pipe; the SECTION diorama at x=+300 (soil block with clay/sand bands, half-cut risers and
  trunk, 4 houses on top, the pond bowl cut into the block with its water profile visible in the cut face).
- Film (`film.py` → `perf.py` → `comp.py` → `cam.py`, ~65 s): MAIN (C27 rig + C32 hair fix) tips the CC-BY wheelbarrow
  (IK fists keyed to the grips every 2 f), metaball concrete stream, box fill, the pipe chase, erosion trickle + crumbs,
  sinkhole crumble, section flows/dashes/plug/back-up, rain + flood + ripples, hero mosquito + 650-instance swarm,
  county pickup with door decals, notice stake (generated sheet), $300→$1,200 counter with DAY tags. 10 compositor
  outline devices + rings/X. One camera, 17 beats.
- 3 test-sheet rounds fixed: concrete beads → merged stream; hands out of the hook frame; pipe camera inside the
  concrete; box fill rounded by subsurf (read as empty); swarm invisible (100 sub-objects, too small); truck floating
  58 m away (asset's stray vertices); mirrored counter reflections (counter off for glossy rays); grate in foreground.
- WOMAN: `claude/cast-nl-rigs` still absent → B14/B15 staged with MAIN (he wades his own flooded lawn, swats). Flagged.
- **Preview pass 1 started 13:28**: 540×960, every 2nd frame, 6 spp + OIDN, motion blur, 2 workers × 2 threads.
  Measured ≈ 4 s/frame overall (51 frames in 3.5 min) → 1228 frames → **ETA ≈ 15:00 UTC**. Captions (47 chunks,
  fixed style) and the SFX mix (67 CC0 Freesound cues, visible sources only) are ready.
