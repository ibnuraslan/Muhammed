# WTF-018_v201 "The Dolphin That Makes Fish Throw Up"
Vertical 1080×1920, 60 fps Cycles film, built to the client VO (`WTF-018_v201_VO.mp3`, 29.39 s) from the director plan
`blender/director/plans/WTF-018_PLAN.md` (audited PASS). Status and checks: `STATUS.md`. Timing: `TIMING.md`. Farm sheet: `SETTINGS.md`.

| File | What |
|---|---|
| `WTF-018_v201_60fps.blend` | farm file, everything packed (VO included), f1–1765 |
| `render_range.sh`, `RENDER_READY.md` | split 540×960 preview render (director protocol) |
| `scripts/build.py` (+ `camera.py`, `slib.py`, `char.py`, `mperf.py`) | the build: `blender -b --factory-startup --python scripts/build.py -- ASSETS RIG_BLEND REPO/blender OUT.blend`, then `scripts/package.py` |
| `scripts/captions.py`, `mix_sfx.py`, `assemble_segments.sh`, `splice.sh` | post: captions + end card, SFX mix (peak −6.4 dBFS), lossless assembly |

MAIN = the marine scientist in the research boat (S1 hook f1–84 pointing at the dolphin; S3 f998–1303 tally of 11 on a gunwale-mounted tablet, fist pump).
No hand contacts (point, hang, fist pump only), no seats, no kneeling.
