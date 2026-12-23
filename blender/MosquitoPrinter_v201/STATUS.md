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
