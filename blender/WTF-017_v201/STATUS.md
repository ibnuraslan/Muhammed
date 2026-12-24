# WTF-017_v201 "The Man Hidden Inside a Roman Jar for 1,600 Years": build status log

## 09:58 UTC, Dec 24 (T+1:05)
- Read CLAUDE.md, LESSONS_LEARNED, the sheet_dec23 BRIEF + WTF2_SCRIPTS, batch3_nl CAST_AND_BRIEF (MAIN rule, seating, natural posture,
  split rendering). VO transcribed (faster-whisper): matches the script word for word (102 words, 35.1 s of speech).
- Director plan written and audited (pass 2 PASS): `blender/director/plans/WTF-017_PLAN.md` (11 shots, f1–2140, MAIN ≈ 57 %).
- Built by `scripts/film.py` (set → skel → story → cast → devices → camera, ~1 min). One set: an excavation trench in Roman ruins
  with a procedural dolium (two halves, capped cut faces), a re-posed CC-BY skeleton curled on an ash layer, a broken sister jar
  with wine/oil stain bands, melted glass, charred bones, soot-blackened walls; past re-dress (tall walls, flame cards, fire lights,
  embers, ash footprints, closed lid), rebuild (soil fill, tile rows, new courses), cut-away section (front half drops away),
  three strata, loop back to MAIN brushing.
- MAIN = the lead archaeologist (brushes, reacts, points at the stains, pushes the lid off with a FLAT palm, peers in, points at the
  evidence and the ash). No walking, no kneeling, no squats; one prop (brush, pencil grip, Child Of the hand; bristle tip solved
  onto the jar surface every 4 frames, max error < 2 mm).
- Checks so far: limb check (arms vs torso/legs/each other, hands vs jar/lid/sister jar/mound) 0 hits after the lid-push fix
  (elbow pole raised, MAIN 13 cm closer, lean reduced); style gate PASS 4/5 (sat 0.56, vivid 0.48, contrast 0.192, teal 40 %).
- Review rounds on contact sheets (every 15 frames): fixed lens blockers (lid in the hook, lid sliding at the camera), cropped heads
  (S3, S4, S6), smoke cards reading as clouds (removed), flame cards, glass, bones, sandbag leaking into the past, an axis line in
  the section cavity, floating drop-in blocks.
- Packed `WTF-017_v201_60fps.blend` (31.9 MB) + `render_range.sh` + RENDER_READY.md pushed. Range 1 renders here now.
