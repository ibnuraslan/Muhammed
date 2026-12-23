# SmootBridge_v201 (C29): build status log

## 12:50 UTC, Dec 23 (T+0:20)
- Read CLAUDE.md, LESSONS_LEARNED, PRODUCTION_RULES, STYLE_ANIMATED, HQ_V2_BRIEF, batch3_nl/CAST_AND_BRIEF, the C29 brief + VO (46.1 s).
- Director plan written and audited (pass 2 = PASS): `blender/director/plans/SmootBridge_v201_PLAN.md`. It has 19 set-ups / ~70 framings,
  frames 1–2820, 51% close-ups, and MAIN (Oliver Smoot) on screen live for about 82% of the film.
- Blender 5.2.2 installed (the container had none). MAIN rig extracted from the packed C27 file (`scripts/extract_rig.py`: animation
  cleared, film IK constraints removed) + C32 hair/skin fix (`scripts/hairfix.py`). Test render checked: rig, face and clothes read.
- The C27 pipeline (lib, captions, SFX mix, queue/range render, package, grade metrics) is copied into `scripts/`.
- Assets downloaded (not committed): Objaverse CC-BY car pack, Art-Deco tower, phone, paint bucket, brush, tape measure, chalk,
  low-poly skyscrapers, brick buildings pack, sailboat, bench; Poly Haven CC0 street lamp, asphalt, concrete, rocks, plaster, metal.
- **YOUNG rig not available yet**: `claude/cast-nl-rigs` doesn't exist on the remote. Per the brief, I build the set and MAIN's shots first
  and pull YOUNG when `blender/characters/cast_nl/READY.md` lands.
- Next: bridge set, then the MAIN acting and camera. No render timing measured yet.
