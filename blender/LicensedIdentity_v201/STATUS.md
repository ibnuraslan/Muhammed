# LicensedIdentity_v201: build status log (from-scratch redo)

## 12:25 UTC, Dec 23 (T+0:45)
- Read CLAUDE.md, LESSONS_LEARNED, HQ_V2_BRIEF, COMPETITOR_DEEP_ANALYSIS (NL-*, F1–F13), the negative README and the v2 plan.
- Watched the old v101 full_cut_v2 (1 fps sheets). It failed on flat teal sets, doll faces and empty walls; none of its assets are reused.
- VO word timings fetched (v101 review/words.json, 285 words). The last word ends at 101.50 s, so the film runs f1–6113 with no logo tail.
- Director re-plan done and audited (pass 2 PASS): `blender/director/plans/LicensedIdentity_v201_PLAN.md`
  (21 shots, 127 framings, ~80% CU, devices every ≤2.7 s, POV proof cascade, logo on the booth flight case).
- Main character extracted from the packed C27 file (Grafter, Tripo 01a29ec3, Mixamo rig, 22 face keys), with the C32 hair/skin fix applied.
  DOUBLE wardrobe built (`scripts/wardrobe.py`): charcoal suit jacket with lapels, white shirt and tie, sleeves + cuffs, charcoal trousers,
  black shoes, glossy slicked hair. LEAD: mustard tee, off-white chinos, grey slides.
- Assets downloading: Poly Haven CC0 (≈70 models, 22 textures, 7 HDRIs), Sketchfab CC-BY/CC0 via the Objaverse mirror (40 models).
- Next: booth + office sets → 4 test stills to `review/sets/` → remaining sets → film. No render timing measured yet.
