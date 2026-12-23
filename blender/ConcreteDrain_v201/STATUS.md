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

## 14:35 UTC (T+2:00)
- Preview pass 1 restarted 13:40 after a fix round (deeper section block so no empty void under the cut face, pond
  re-framed, tray concrete raised into view, hook framing on the fists). Measured **≈ 8 frames/min overall**
  (2 workers × 2 threads, ≈ 15 s/frame per worker); ~370 of 1228 frames done → full pass + re-renders **ETA ≈ 16:40 UTC**.
- Watched every rendered page so far; faults found and fixed in the scripts (`film2.blend`), to be re-rendered and spliced:
  - f1–340: right fist's fingers crossed the handle (body_prop_cross: 6 parts) → palm offset 4 cm → **0 crossings**.
  - f271–279: camera descended right beside the concrete stream (stream filled the lens, one blown frame) → camera
    path moved 0.4 m to the side of the stream.
  - f283–372: pipe concrete front read as a round ball with a light glint → flatter lumpy front, fill light hidden from glossy.
  - f1813–1835: mosquito ECU opened on empty blurred water for 0.4 s → mosquito in frame from the first frame.
- Checks so far: cast-rig limb check (every 6th frame, film-wide): 1 hit at f775 (to inspect). body_prop_cross
  (wheelbarrow, stake, grate, box fill, every 4th frame): only the right-fist hits above (fixed) + f357 legs vs the
  lowered barrow while the camera is inside the pipe (not visible).

## 15:35 UTC (T+3:00)
- Pass 1: ~740/1228 frames; measured ≈ 4 frames/min per worker (≈ 15 s/frame per worker at 2 threads; B1–B4 metaball
  frames ≈ 20 s). Re-render queue (film2/film3, fixed scripts): 171–371, 393–533, 781–1519 (section), 1813–1961,
  2031–2069, 2169–2227. **ETA for the complete preview ≈ 17:10 UTC.**
- New faults found by watching and fixed (in the queue): B5 and B16 face shots had the head pitched down so far the eyes
  were hidden (pitch reduced, camera lowered: eyes read); the last swat dropped the arm in 7 frames (blurred arm sweep
  at the frame edge) → arm lowers over 30 frames; swarm device moved onto the swarm shot (it fired after the cut).
- Grade: style_check on the pass-1 frames = 2/5 (contrast 0.180, highlights 0) and luma SD 45.6. New final grade
  (stronger S-curve + saturation 1.12) measured on 12 test frames: **style_check 4/5 PASS, luma SD 49.0**. It is applied
  in `package.py`; the preview frames are matched to it with a fitted 3D LUT (`grade_lut.py`, mean error ≈ 2.5/255).

## 16:40 UTC (T+4:05)
- Pass 1 complete for every non-queued range; re-renders done: 171–371, 393–533, 1813–1961, 2031–2069. In progress: the
  section 781–1519 (2 workers, ≈ 9 frames/min combined), then 2169–2227 and 2303–2455. **ETA for the full preview ≈ 17:25 UTC.**
- B17 fix: the shrug flung the arms out sideways (mannequin arms at the frame edges) → elbows bent, palms up close to the
  body, moved onto "every" with the face; the counter now shows the $600 tick on camera and the label changes from
  "PER DAY" ($300) to "TOTAL FINE" ($600 → $1,200) so the number never claims $600 per day.
- Package built and checked: `ConcreteDrain_v201_60fps.blend` **91.5 MB**, opens with factory startup, renders. Under 95 MB by
  swapping the background trees' realised LOD0 mesh for the same Poly Haven asset's geometry-nodes tree, 1k light-only HDRIs,
  JPEG q84 textures, mosquito loose verts removed. Two packaging bugs found by rendering the package and fixed (glTF
  images all named Image_N were deduplicated / written to the same JPEG → wrong textures on houses, palms, barrow).
  5 frames rendered from the package vs the graded preview: mean abs difference 2.5–3.0/255 (5.9 on a noisy rain frame).

## 18:30 UTC (T+6:00): DONE, pushed for director review (NOT client-approved, nothing sent to the client)
- Full preview watched start to finish (13 contact pages × 96 frames of the final MP4, all 1228 frames).
- Last fault rounds: B8 held one framing 3.7 s → split into reveal / riser CU / along-the-trunk; f770–779 the right arm
  dropped behind the body when its IK switched off → hand kept at his side; motion-blur streaks on the frame before four
  cuts (f779, f1519, f1811, f2047: hands/body streaking toward the next set-up) → keys before a 1-frame switch are held.
- Grade bug found by rendering the package: a curve point at 0.9→1.0 overshot and **inverted the emissive device hues**
  (lime counter → magenta, red rings → cyan). Removed; LUT refitted on 16 frame pairs including every device colour.
- Final numbers: rig limb check **0**, body_prop_cross 0 hand crossings, style_check **PASS 4/5**, luma SD 48.0, package
  **91.5 MB**. Total measured render: preview ≈ 15 s/frame per worker at 540×960/6 spp (2 workers × 2 threads).
- Open for the director: pronoun (MAIN pours while the VO says "she"); WOMAN not in the film (her rig never landed);
  brightness above the NL-K luma target. See README "Known limits".
