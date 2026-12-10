# C26 MosquitoPrinter v001: They Built A 3D Printer Using Part Of A Mosquito

Vertical 1080×1920, 60 fps, Cycles, ONE continuous camera, frames 1–2878 (48.0 s). The film is blocked at 2.4 words/s until the client VO arrives.
There are no humans in the film: tools are held by machines (a micromanipulator and the printer head).

## Status
- Scene plan: `review/scene_plan.md` and `review/blocking_board.jpg`. Approved by the director.
- `review/preview.mp4`: the latest moving preview (every 5th frame, 270×480, with the SFX bed). Self-QC history:
  - Preview 1: FAIL.
  - Fix round 1: FAIL.
  - Fix round 2: one hard fault (empty frames during the B10→B11 move), fixed.
  - Final preview (this file): self-QC PASS, with minor notes (B12 take-off arcs low; short transition blurs ≤ 2 preview frames).
- **The .blend is not pushed yet.** Per the batch-3 brief, it is pushed only after a PASS and the retime to the client VO (`blender/briefs/batch3/vo/C26_VO.mp3`, not delivered yet).
- `review/sfx_mix.wav`: the SFX bed only (48.0 s, starts at frame 1, peaks −14 dBFS, mean about −33 dB, no music). It will be re-generated against the VO timing after the retime.

## Beats (frames, 2.4 w/s placeholder)
| Beat | Frames | Picture |
|---|---|---|
| B01 | 1–218 | Macro bite on SSS skin, take-off, whip to the specimen, tweezers slide the tube out |
| B02 | 219–343 | The tube lifted and turned in the light |
| B03 | 344–568 | Flight inside the hollow ribbed tube, exit, the tube beside a human hair |
| B04 | 569–918 | The tip touches the glass and buckles (twice): fragile |
| B05 | 919–1143 | Dipped in a resin drop, coated, violet UV cure |
| B06 | 1144–1343 | The base goes into the needle bore, a glue bead forms, the tweezers release |
| B07 | 1344–1543 | Pull-back while the printer assembles around the syringe. **Logo** on the cross-bar (~1440–1590) |
| B08 | 1544–1743 | Dive back to the nozzle; green ink fills the tube |
| B09 | 1744–2018 | Printing lines thinner than the sand grain beside them |
| B10 | 2019–2368 | Lattice towers grow, then a normal printer's orange layer wall for scale |
| B11 | 2369–2593 | A live mosquito flies in and lands beside the nozzle |
| B12 | 2594–2878 | Take-off and pull-back to the printer wide. **Logo** (~2700–2878) |

## Build
```
blender -b --factory-startup --python scripts/build.py -- <assets_dir> <out.blend>
python3 scripts/sfx.py review/sfx_mix.wav 2878
```
- `scripts/mosquito.py`: procedural stylized Aedes mosquito (keyed head, wings, antennae, abdomen, six jointed legs).
- Assets: see CREDITS.md. The `<assets_dir>` holds the Sketchfab GLBs and the Poly Haven textures/HDRI listed there.

## SFX sources
Every sound is synthesised by `scripts/sfx.py` (numpy): the whine, whooshes, clicks, thunks, plops, creaks, the stepper whirr and the UV zap. No samples are used, so the bed is CC0 by construction.

## Known limits (from self-QC)
Short (≤ 2 preview frames) transition blurs remain at the B01 whip (~131–136), the B03 tube exit (~482–493) and B05→B06 (~1146–1151). All are under the 0.25 s limit.
