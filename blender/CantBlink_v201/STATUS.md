# CantBlink_v201 (C25 NEXT-LEVEL rebuild): build status log

## 12:50 UTC, Dec 23 (T+0:15)
- Read CLAUDE.md, LESSONS_LEARNED, CAST_AND_BRIEF (batch3_nl), HQ_V2 caption/sky, COMPETITOR_DEEP_ANALYSIS NL-*/F1–F13, negative README.
- Director plan written + audited (pass 2 = PASS): `blender/director/plans/CantBlink_PLAN.md` (25 shots, f1–2290, MAIN 13/25 shots).
- Pulled the C27 pipeline (scripts, render/caption/SFX/package) and the C32 hair/skin fix; MAIN rig extracted from the packed C27 file.
- Reusing CC-BY sets from CantBlink_v101 (OR bed, OR lamps, lockers, laptop) and its in-house eye-region model as the macro base
  (to be upgraded: skin detail, cross-section layers, pink slot / lime sling / cyan frontalis colour code).
- WOMAN rig: claude/cast-nl-rigs not pushed yet. Building sets/eye/MAIN shots first; WOMAN GLB (existing export, no credits) downloaded as fallback.
- Blender 5.2.2 installed in this container. No render timing yet.

## 14:10 UTC (T+1:35)
- Eye macro rebuilt (`scripts/eye_nl.py` on `eye_base.py`): photoreal skin, anatomical brow height, smooth socket, clean cutaway
  window (no x-ray), pink missing-muscle slot + cyan ghost levator (D1), lime growing sling with chevrons, cyan frontalis.
- Sets (`scripts/set_build.py`): eye stage, exam room (30+ props), OR (CC-BY table/lamps, tool cart + steel dish + sling coil,
  vitals monitor, IV, carts), school corridor (CC-BY lockers, notice board, doors, extinguisher, end window), bedroom (CC-BY).
- WOMAN rigged in this session from the Tripo export (no credits): `scripts/rig_woman/` (189k verts, 22 face keys, sheets checked).
- Film pipeline: `film.py` -> `shots.py` (all 25 shots, both characters) -> `eye_anim.py` (macro + devices + grade) -> `camera.py`.
- First test strip (MAIN-only build) watched: rings too large for the macro, cap read as teal hair, coil faint -> fixed.
- Next: WOMAN test strip, fixes, SFX, captions, then the 540x960 preview render. No preview timing measured yet.
