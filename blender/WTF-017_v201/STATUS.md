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

## 11:10 UTC (T+2:18)
- Split rendering: range 1 (1–535) and 537–803 rendered here (≈ 8.8 s/frame with 2×2-thread workers); helpers rendered 1609–2140
  and 805–1071 (≈ 4–6 s/frame) and 1073–1607 (≈ 10 s/frame). One helper start (537–1071) was refused by the session limit, so that
  range was split between this session and a helper.
- Watched every segment frame by frame as it arrived. Fixed (repacked; unchanged frames verified bit-identical against the first
  package, so the helper segments stay valid): S5 glass/bones beats hid MAIN behind the jar and the lid hid the bones (re-framed:
  glass from the right with MAIN beside the jar, bones from a high left angle with MAIN over the jar); S6 showed an empty black
  mouth (now a steep look in: skeleton + ash ring, MAIN's face over the far rim); rings showed a dark torus on their first/last
  frame (hidden at zero emission); the jar ring grew through MAIN's legs (smaller); the section drop-away showed sky below the
  trench (pit floor added); strata showed a black underside while dropping (now grow up from below).
- Re-rendering only the changed frames (287–329, 379, 405, 445, 565, 871–1213, 1321, 1345, 1681, 1691–1731, 1849–1945, 2075)
  from the final package; 871–1041 by a helper. Then: splice, VO + SFX + captions, watch the full preview, 2K.

## 11:35 UTC (T+2:43)
- All segments in (1–535, 537–803 here; 805–1071, 1073–1607, 1609–2140 + the 871–1041 fix span by helpers); 272 fix frames rendered
  from the final package and spliced (`scripts/assemble_final.sh`: 1070/1070 frames, every odd frame checked).
- Final preview (VO + SFX + captions + 2 s end card) watched frame by frame: hook, reveals, evidence, past, rebuild, section, strata
  and the loop all read; captions in sync; audio peak −6.6 dBFS. Style gate on the final preview PASS 5/5. 2K re-encoded to 78.7 MB.
- Package `WTF-017_v201_60fps.blend` (31.9 MB) is the file every delivered frame came from (unchanged frames verified bit-identical
  across the repacks). FINAL_PACKAGES: ON HOLD pending director review.
