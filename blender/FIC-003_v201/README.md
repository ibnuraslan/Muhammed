# FIC-003_v201: "The Astronaut Who Found a Suburb Floating in Space" (content sheet, Dec 23 2026)

**Status: built; preview watched by the build session (see STATUS.md). NOT client-approved. Director review first.
VO pending (timed from the script).** Nothing has been sent to the client. No paid render was submitted.

## Files
- `FIC-003_v201_60fps.blend`: packed RenderStreet file (1080x1920, 60 fps, frames 1-3331, Cycles CPU, 96 spp). See `SETTINGS.md`.
- `FIC-003_v201_preview.mp4`: 540x960 30 fps preview rendered **from the packed file**, with captions, SFX, the 5 s CC-BY
  credit line and the DA KRAS FILMS logo. **No VO yet** (the client records it from the script).
- `CREDITS.md`: every asset, creator, licence, URL. `STATUS.md`: build log. `checks/`: check outputs. `review/`: test sheets.
- `scripts/`: everything that rebuilds the film: `set.py` (sets) -> `film.py` (+ `suit.py`, `char.py`, `cam.py`) ->
  `package_fic.py`; `portraits.py` + `photo_post.py` (photo/TV textures), `words_from_beats.py` + `captions.py`,
  `credit_line.py`, `mix_fic.py`, `assemble_preview.sh`, `range_render.py`, `testframes.py`, `sheet.py`,
  `furniture_check.py`, `rig_limb_check.py`. Plan: `blender/director/plans/AstronautSuburb_PLAN.md`.

## Cast
- **MAIN = the astronaut (lead, on screen in ~75% of the film)**, in an EVA suit overlay built on his own rig (inflated copies of
  his clothes and arm skin bound to his armature, clear bubble helmet so his face reads on every beat).
- **WOMAN = his mother** (rose cardigan recolour, grey-streaked hair), at the childhood-home door (~13%).
- YOUNG / OLDER / SECOND appear only as framed photos (missing people; YOUNG is also MAIN's son in the family photo).
