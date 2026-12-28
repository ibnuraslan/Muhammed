# FIC-004 v205 (director reviews of v201-v203 + client rule Dec 28: no logo, small credit): "The Town Where People Pay Someone Else to Feel Guilty"

Vertical 1080×1920 60 fps Cycles film, one continuous camera, timed to the client VO (52.35 s, retimed with sentence anchors).
Director plan: `blender/director/plans/FIC-004_PLAN.md` (audited). Build log: `STATUS.md`.

**Cast:**
- MAIN is the father (Sam Kovac, the lead, on screen in 13 of 17 shots).
- SECOND is Victor Crowe (navy cashmere hoodie).
- The daughter (Mia) appears once, alive, on the zebra crossing in the memory (v202, director review): she walks onto the crossing in the driver's POV and freezes in the headlights. No impact is shown: a short flare cuts to the CROWE 1 plate. Elsewhere she is told through props (yellow backpack, gold star keychain, a "DAD" drawing, a wristband).

## Files
- `FIC-004_v205_60fps.blend`: the packed render file (see SETTINGS.md, frames 1–3216).
- `FIC-004_v205_preview.mp4`: 540×960 30 fps watched preview with VO, SFX and captions.
- `FIC-004_v205_2K.mp4`: 1440×2560 upscale of that preview.
- `FIC-004_v205_VO.mp3`: client VO. `CREDITS.md`: all assets (CC0 / CC-BY), SFX (CC0) and fonts.
- `segments/`: lossless FFV1 preview segments (30 fps, odd film frames), used to assemble the preview. They are no longer committed because the repository is near its size quota; rebuild them with `./render_range.sh START END` (ranges in RENDER_READY.md).
- `render_range.sh` + `RENDER_READY.md`: split preview rendering.
- `scripts/`: the full build (`film.py` stages), UI/texture generator, sets, cast, captions, SFX mix, packaging, and the post-build patches (`cam_patch.py` with `review/cam_patch*.json`, `carfix.py`, `reghost.py`, `shrink*.py`).
- v205 patches: `scripts/fix_v205.py` removes the etched DA KRAS FILMS logo from the LETHE room glass (no title anywhere, client rule Dec 28); `scripts/captions.py` draws the CC-BY credit as ONE small line (0.008×H, white 55%, soft shadow, ~60 px above the bottom at 1920) over the last 2 s of the final push-in.
- v204 patches: `scripts/fix_v204.py` (= v203 + the 0:16 close-up as the same 65 mm medium close-up, with the surprised/brows_up/eyes_wide shape keys softened on that shot).
- v203 patches: `scripts/fix_v203.py` (= v202 fixes + MAIN's two close-ups as constant medium close-ups at 65 mm, soft fill on the girl, her low shot framed wider at 38-44 mm).
- v202 patches: `scripts/fix_v202.py` (girl, SECOND in place of the ghosts, flash pulses, close-up dolly-zoom, POV aim), `scripts/girl.py`, `assets_girl/girl_src.blend`, `review/cam_patch13.json`.
- `review/`: VO word timings, retime anchors, camera patches, credit line.
