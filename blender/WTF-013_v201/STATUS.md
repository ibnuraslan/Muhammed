# WTF-013_v201 "The Caterpillar That Wears Its Victims' Body Parts": build status log

## 09:25 UTC, Dec 24 (T+0:35)
- Read CLAUDE.md, LESSONS_LEARNED, PRODUCTION_RULES, the sheet_dec23 BRIEF + WTF2_SCRIPTS, batch3_nl CAST_AND_BRIEF (MAIN rule,
  seating, natural posture, split rendering).
- VO: faster-whisper transcript of `WTF013_VO.mp3` (26.59 s) matches the script word for word (87 words). Built to the VO from the
  start: frames = 1 + round(s × 60), film 1–1700.
- Director plan (visual-storytelling-director, fast mode) written and audited, pass 2 PASS: `blender/director/plans/WTF-013_PLAN.md`.
  Build deviations from the plan, all on the safe side: MAIN stands and leans in (no squat, no stand-up, no hand contact at all: arms
  relaxed, never in a grip); highlight devices are a short self-glow of the named part, not outlines (director rule: no outlines);
  the credit panel sits over the moving last 2 s instead of a held frame.
- MAIN = the field naturalist (lead human, ~22 % screen): hook (f1–90, his face behind the clamped magnifier with the caterpillar
  crawling in front), wary (f446–505), impressed (f800–914), aghast + head shake to the end (f1534–1700).
- Assets: Poly Haven CC0 (magnifier, shrubs, fern, planter box, grass + bark textures). Built procedurally: orb web with dew,
  twigs + leaves, the case-bearing caterpillars (A hero, B rival) with insect-part decorations, garden orb-weaver spider, flies,
  silk-wrapped victims, moth, gooseneck clamp. SFX: 13 CC0 Freesound clips, 41 cues, all on visible actions.
- Three test-sheet rounds + one motion check (every 6th frame, whole film) fixed: web strands too thick over MAIN's face, MAIN shots
  re-staged in 3/4 beside the web (no strands over the face), eyes hidden in the impressed shot (camera lowered), highlight pulses
  blowing the case white, the S7 framing (victims pile now in frame), the standoff composition (depth along the strand).
- Checks: rig limb check (MAIN arms vs torso/legs/each other and vs the gooseneck/clamp/magnifier, every 20th frame): 0 hits.
  Style gate on the motion check was 3/5 (contrast) → grade baked into the .blend (exposure 0.5 + display S-curve), measured
  equivalent to the ffmpeg S-curve that scores 4/5.
- Packed `WTF-013_v201_60fps.blend` (31.8 MB, factory-startup OK) + `render_range.sh` + RENDER_READY.md pushed.
  Could not reach the director session to request helpers (cross-session messaging refused), so this session renders all four
  ranges in a chain (1 → 4 → 3 → 2, skipping any segment a helper pushes). ~5 s/frame → ETA ≈ 10:45 UTC, then assemble, watch, 2K.

## 11:40 UTC: preview complete (T+2:50)
- All 850 preview frames rendered here (chain 1 → 4 → 3 → 2; no helpers could be requested). Watched every range as contact pages
  while rendering. Two review rounds from those pages, re-rendering only the changed span (f803–1619, 409 frames, from the final
  package; camera keys verified unchanged outside it and a frame from another range verified pixel-identical):
  - the standoff (S9/S10) was too small in frame → tighter camera along the strand, both heads read, A always in frame;
  - S7 "pile of victims" and the S8 wide had MAIN's dark face behind the web with the critters tiny → re-staged from the side
    (green shrub + aqua sky behind; case, spider taps and the wrapped victims readable; the moth's arrival visible).
- Segments rebuilt losslessly with the redo spliced in (`scripts/splice_assemble.sh`), then `WTF-013_v201_preview.mp4` (540×960,
  30 fps, 28.33 s, VO + 41 SFX cues + 34 caption chunks + end-card panel over the moving last 2 s) and `WTF-013_v201_2K.mp4`
  (1440×2560, 71.7 MB). Watched the assembled preview start to finish as contact pages (every 3rd frame, captions burned in).
- Style gate on the full preview: **PASS 5/5**. Audio peak −6.9 dBFS, mean −26.6 dB, no bed. Limb check 0 hits.
- Status: ON HOLD pending director review (FINAL_PACKAGES.md). Known limits in README.md.
