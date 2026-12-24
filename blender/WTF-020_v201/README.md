# WTF-020_v201 "One Worm, 500 Branches"
Vertical explainer film (1080×1920, 60 fps, Cycles), timed to the client VO. Animal: *Ramisyllis multicaudata* (one head, a body that
branches through the canals of a sponge, branching gut, stolons with eyes that detach and swim). MAIN = the marine biologist on a boat deck.

- Render file: `WTF-020_v201_60fps.blend` (packed, factory-startup safe, frames 1–1980). Settings: `SETTINGS.md`. Timing: `TIMING.md`.
- Plan: `blender/director/plans/WTF-020_PLAN.md` (audited PASS; build deviations listed in STATUS.md). Credits: `CREDITS.md`. Log: `STATUS.md`.
- Rebuild: `blender -b --factory-startup --python scripts/build.py -- ASSETS RIG_BLEND OUT.blend` (ASSETS = Poly Haven downloads via
  `blender/pipeline/fetch_polyhaven.py`; RIG_BLEND = MAIN extracted from the WTF-005_v201 package), then `scripts/package.py`.
- Preview: `render_range.sh` per range → `segments/`, `scripts/splice.sh` for re-rendered ranges, `scripts/assemble.sh segments OUT.mp4 [540|1440]`.
