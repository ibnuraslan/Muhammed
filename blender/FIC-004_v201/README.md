# FIC-004 v201: "The Town Where People Pay Someone Else to Feel Guilty"

Vertical 1080×1920 60 fps Cycles film, one continuous camera, timed to the client VO (52.35 s, retimed with sentence anchors).
Director plan: `blender/director/plans/FIC-004_PLAN.md` (audited). Build log: `STATUS.md`.

**Cast:**
- MAIN is the father (Sam Kovac, the lead, on screen in 13 of 17 shots).
- SECOND is Victor Crowe (navy cashmere hoodie).
- The daughter is told only through props (yellow backpack, gold star keychain, a "DAD" drawing, a wristband). No child body appears.

## Files
- `FIC-004_v201_60fps.blend`: the packed render file (see SETTINGS.md, frames 1–3216).
- `FIC-004_v201_preview.mp4`: 540×960 30 fps watched preview with VO, SFX and captions.
- `FIC-004_v201_2K.mp4`: 1440×2560 upscale of that preview.
- `FIC-004_v201_VO.mp3`: client VO. `CREDITS.md`: all assets (CC0 / CC-BY), SFX (CC0) and fonts.
- `segments/`: lossless FFV1 preview segments (30 fps, odd film frames), used to assemble the preview. They are no longer committed because the repository is near its size quota; rebuild them with `./render_range.sh START END` (ranges in RENDER_READY.md).
- `render_range.sh` + `RENDER_READY.md`: split preview rendering.
- `scripts/`: the full build (`film.py` stages), UI/texture generator, sets, cast, captions, SFX mix, packaging, and the post-build patches (`cam_patch.py` with `review/cam_patch*.json`, `carfix.py`, `reghost.py`, `shrink*.py`).
- `review/`: VO word timings, retime anchors, camera patches, credit line.
