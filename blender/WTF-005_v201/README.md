# WTF-005_v201 "Scientists Found a Creature That Gives Birth by Exploding"
Vertical explainer film (1080×1920, 60 fps, Cycles), timed to the client VO. Creature: Volvox (mother colony → daughters → granddaughters,
the mother's gel wall ruptures to release them). MAIN = the lead scientist at the microscope (4 lab shots + the monitor feed).

- Render file: `WTF-005_v201_60fps.blend` (packed, factory-startup safe, frames 1–1740). Settings: `SETTINGS.md`.
- Plan: `blender/director/plans/WTF-005_PLAN.md` (audited PASS). Timing: `TIMING.md`. Credits: `CREDITS.md`. Log: `STATUS.md`.
- Rebuild: `blender -b --factory-startup --python scripts/build.py -- ASSETS RIG_BLEND monitor OUT.blend`, then `scripts/package.py`.
- Preview: `render_range.sh` per range → `segments/`, `scripts/splice.sh` for re-rendered ranges, `scripts/assemble.sh segments OUT.mp4 [540|1440]`
  (per-shot grade, captions, CC-BY line 19–24 s, logo 26.6–28.5 s, VO + SFX mix `timing/mix.wav`).
