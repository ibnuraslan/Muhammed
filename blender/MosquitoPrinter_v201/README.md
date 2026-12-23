# MosquitoPrinter_v201: C26 "They Built A 3D Printer Using Part Of A Mosquito"

**Status: built; preview being rendered and watched by the build session. NOT client-approved. Director review first.**
Nothing has been sent to the client.

## Files
- `MosquitoPrinter_v201_60fps.blend`: packed RenderStreet file (1080×1920, 60 fps, frames 1–2190). See `SETTINGS.md`.
- `MosquitoPrinter_v201_preview.mp4`: 540×960 30 fps preview with VO, SFX and the fixed-style captions (every 2nd frame rendered).
- `MosquitoPrinter_v201_2K.mp4`: 1440×2560 upscale of the preview (≤95 MB).
- `MosquitoPrinter_v201_VO.mp3`: the client's VO padded with silence to 36.5 s. `CREDITS.md`: assets and SFX. `STATUS.md`: build log.
- `checks/`: limb checks (MAIN + WOMAN), style check, grade numbers, contact sample.
- `scripts/`: everything that rebuilds the film: `set.py` (sets) → `film.py` (+ `perf.py`, `woman.py`, `props_anim.py`, `devices.py`,
  `camera.py`), `captions.py`, `mix_sfx.py`, `queue_render.py` / `range_render.py` / `testframes.py`, `assemble_preview.sh`, `package.py`,
  `rig_limb_check.py`, `rig_extract.py` (MAIN rig from the C27 package). Plan: `blender/director/plans/MosquitoPrinter_v201_PLAN.md`.

## Cast
- **MAIN** (lead scientist): Tripo 01a29ec3 rig from FortyFruitTree_v201 with the HighwayHouse_v201 hair/skin fix; blue nitrile-glove
  recolour on the hands (vertex mask from the hand bone weights). On screen in 1b, 3a–c, 5c, 8b, 11b, 13b–c (~25%).
- **WOMAN** (colleague): `claude/cast-nl-rigs` Woman_rig.blend, in 3b–c, 5c, 8b, 11b, 13c.

## Rebuild
```
blender -b --factory-startup --python scripts/set.py -- ASSETS_DIR set.blend
WOMAN_RIG=Woman_rig.blend blender -b set.blend --python scripts/film.py -- main_rig.blend film.blend
blender -b film.blend --python scripts/package.py -- MosquitoPrinter_v201_60fps.blend MosquitoPrinter_v201_VO.mp3 TMPDIR
```
ASSETS_DIR holds the downloaded free assets (Sketchfab CC-BY via Objaverse, Poly Haven CC0; see CREDITS.md).
