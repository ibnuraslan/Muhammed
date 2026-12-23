# LoadedGloves_v201: C33 "They Removed The Padding From His Boxing Gloves"

**Status: built, preview being watched by the build session. NOT client-approved. Director review first.**
Nothing has been sent to the client.

## Files
- `LoadedGloves_v201_60fps.blend`: packed RenderStreet file (1080×1920, 60 fps, frames 1–2825). See `SETTINGS.md`.
- `LoadedGloves_v201_preview.mp4`: 540×960 30 fps preview with VO, SFX and the fixed-style captions (every 2nd frame rendered).
- `LoadedGloves_v201_2K.mp4`: 1440×2560 upscale of that preview (≤95 MB).
- `LoadedGloves_v201_VO.mp3`: the client's VO. `CREDITS.md`: assets. `STATUS.md`: build log. `checks/`: check outputs.
- `scripts/`: everything that rebuilds the film: `autorig.py` (supporting cast) → `set.py` → `crowd.py` → `film.py` (+ `chars.py`,
  `devices.py`, `camera.py`); renderers (`queue_render.py`, `range_render.py`), `captions.py`, `credit_line.py`, `mix_sfx.py`,
  `assemble_preview.sh`, `package.py`, checks (`rig_limb_check.py`, `glove_check.py`). Plan: `blender/director/plans/LoadedGloves_PLAN.md`.

## Cast (MAIN character rule)
| Key | Role | Screen time |
|---|---|---|
| MAIN | the injured boxer's father: watches at the apron, grows suspicious, points, rushes over, grabs the winner's glove, confronts it at the officials' table, crouches by his son | lead, on screen S03–S07, S09–S11 (~39 %) |
| YOUNG | the son (red gloves, bruise blooms on his left cheek/eye) | S01–S04, S10–S11 |
| SECOND | the winner who cheated (maroon hoodie, maroon "loaded" gloves = the hero prop) | S01–S07, S12–S13 |
| OLDER | SECOND's trainer (cheers in S05, in the cell in S12) | S05, S12 |
Costumes are the cast's own clothes + overlay boxing gloves (Child Of the hand bones), no cloth sim.
