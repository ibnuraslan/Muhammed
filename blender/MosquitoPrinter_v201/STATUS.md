# MosquitoPrinter_v201 (C26, next-level rebuild): build status log

## 13:15 UTC, Dec 23 (T+0:45)
- Read CLAUDE.md, LESSONS_LEARNED, CAST_AND_BRIEF (batch3_nl), HQ_V2_BRIEF, the C26 brief + VO (35.88 s), COMPETITOR_DEEP_ANALYSIS, negative README, STYLE_BIBLE.
- Director plan written and audited (pass 2 PASS): `blender/director/plans/MosquitoPrinter_v201_PLAN.md` (13 shots, 31 set-ups, f1–2190, ~81% close-ups, MAIN 25%).
- C27/C32 pipeline fetched via gh api. MAIN rig extracted from the packed C27 file (`scripts/rig_extract.py`); C32 hair/skin fix (`hairfix.py`) reused.
- Blender 5.2.2 installed in the container (was missing).
- Assets: Sketchfab CC-BY via Objaverse (Aedes aegypti, microscope ×2, 3D printer, lab bench, tweezers, syringe, petri dishes, glassware,
  tube rack, pipette, monitor, lab stool, goggles) + Poly Haven CC0 (hospital_room HDRI, terrazzo/plaster/tile/metal/rubber/wood textures,
  desk lamp, plant, binder, magnifier, medical box, bottles, stool, drawer cabinet, cables, box, clocks, spray bottles).
  The first "mosquito" model was a mechanical sculpture (rejected); the Aedes model has real anatomy but no textures, so it is restyled.
- WOMAN rig: branch `claude/cast-nl-rigs` does not exist yet. Building sets and MAIN's shots first, will pull her when READY.md lands.
- No render timing measured yet.

## 13:55 UTC (T+1:25)
- Sets built (`scripts/set.py`, ~10 s): teal lab (two Sketchfab lab benches, microscope, monitor with live macro images, 25+ Poly Haven /
  Sketchfab props, window with #2CD3D9→#B8D8E0 sky), procedural micro-printer (aluminium frame, rods, steppers, belt, syringe carriage,
  blue luer tip, glass slide, DA KRAS FILMS plate), Aedes mosquito restyle (black/white bands, iridescent wings) on three macro stages:
  SKIN (hook bite on a pore/crease skin patch with arm hairs), SCOPE (backlit slide, specimen, slim procedural tweezers), CY (cyan studio:
  hollow chitin tube, resin shell with a keyed coat front, cut section, human hair, sand grain, woodpile lattice, brass FDM nozzle,
  half cross-section with the ink front), BORE (camera inside the lumen), LEAF (live mosquito on a sunlit leaf).
- Film (`scripts/film.py` → perf / props_anim / devices / camera, ~6 s): MAIN (lead scientist, blue nitrile-glove recolour on the hands)
  in 1b, 3a–c, 5c, 8b, 11b, 13b–c with face keys (22-key kit), blinks, idle noise, IK gestures (point, palms-up shrug, present);
  11 compositor rims/fills, 3 rings, 4 labels, bore dashes; 31 camera set-ups with hard cuts; NL-K grade.
- 4 test-sheet rounds (93 frames each: first/mid/last of every set-up) fixed: ghost frames at cuts (shutter now starts on the frame),
  GLB props losing their grounding offset (sunk monitor etc.), back-of-head framings (cameras moved over the bench), arm flung behind
  in the present gesture (re-staged), dark slab tweezers, mirrored label reflection in the slide, nozzle parts visible outside S11c,
  ink front growing the wrong way, popcorn sand grain, lamp arm crossing his face, off-arm hook mosquito (now ray-cast onto the forearm).
- Rig limb check (arm vs torso, arm vs arm, hands vs printer/bed/slide/monitor), every 2nd frame: 0 hits after fixing the present
  gesture (hand dipped into the printer base at 1147–1183 / 2105).
- WOMAN rig still not available (no `claude/cast-nl-rigs` branch). Her plan beats (point at screen, thumbs-up) are given to MAIN or dropped.
- **Preview render running since 13:35**: 540×960, every 2nd frame (1095 frames), 6 spp + OIDN, motion blur, 4 workers × 1 thread.
  Measured 45–68 s/frame per worker → ~16 s/frame overall → **ETA ≈ 18:30 UTC**. Captions (41 chunks + CC-BY credit line 26.5–31.5 s)
  and the SFX mix (63 cues, 26 CC0 Freesound clips, visible sources only) are ready.
