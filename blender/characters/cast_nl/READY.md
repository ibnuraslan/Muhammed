# cast_nl rigs: READY list (branch claude/cast-nl-rigs)

Rigs built in Blender from the Tripo HD exports (no Tripo auto-rig, no regenerations). Pipeline: `scripts/`
(label_nl → s1_lab → s2_bake → s_face → s2b_hairclean → s3_rig → s4_unfuse → s5_final → s6_tools). Each character folder has
the rig .blend, `checks/` (pose, face and close-up sheets, rig_checks.json) and a README with the honest limits.

| # | Character | Path | Status | Notes |
|---|---|---|---|---|
| 1 | WOMAN | blender/characters/cast_nl/woman/Woman_rig.blend | READY | 1.68 m. Thigh mark removed (a faint ghost in macro). Sleeve specks removed. Keep arms below head height in close-ups (armpit panel). See woman/README.md |
| 2 | OLDER | blender/characters/cast_nl/older/Older_rig.blend | READY (limits) | 1.72 m. Glasses rebuilt: the broken left half was replaced by a mirror of the clean right half (separate rigid `Older_Glasses`). Close-up limits on his left side of the face (forehead sliver under the cap, temple fill patches, left-blink lid smear); fine at medium distance. Avoid deep squats and arms overhead in close shots. See older/README.md |
| 3 | SECOND | blender/characters/cast_nl/second/Second_rig.blend | READY (limits) | 1.80 m. Hoodie recoloured to maroon (albedo #5E171B, reads ≈#7A1F24 lit; adjustable node). **Keep the arms below shoulder height** (thin strings at the hoodie sides in T-pose/arms up). Keep open-mouth visemes ≤0.5 in close-ups. Rest, squat, turns, fists and walk are clean. See second/README.md |
| 4 | YOUNG | blender/characters/cast_nl/young/ (wip/Young_rig_WIP.blend) | **NOT READY** | Jacket fused to the jeans: floating jacket fragments in several poses, tears in the squat and arm raises. Do not use yet; the next pass is needed (see young/README.md). C29/C33: build sets and shots first. |
