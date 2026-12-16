# C26 "They Built A 3D Printer Using Part Of A Mosquito" (MosquitoPrinter_v101)

Batch 3 HQ v2 build. One continuous camera, 1080×1920, 60 fps, Cycles, timed to the client VO (`../briefs/batch3/vo/C26_VO.mp3`).
Plan: `blender/director/plans/MosquitoPrinter_PLAN.md` (audited PASS). Timing: `TIMING.md`. Settings: `SETTINGS.md`. Credits: `CREDITS.md`.

## Contents
- `MosquitoPrinter_v101_60fps.blend`: the film (frames 1–2239, 37.3 s), VO strip in the sequencer, final render settings.
- `review/preview_C26_v101.mp4`: the watched preview (540×960, 30 fps, VO + SFX + script captions).
- `review/sfx_mix.wav`: SFX only, full length, aligned to frame 1 (visible sources only; CC0 studio library).
- `scripts/`: everything is rebuilt from scripts (`build.py` = master). `cast_check.py` = limb/prop/camera check for the
  hand-built rigs (the pipeline's `limb_check`/`clip_scan` expect MPFB bone names). `sfx_mix.py`, `caption_preview.py`, `preview_hq.py`.

## Story / shots (VO frames)
1. f1–134 Bite macro: striped mosquito on a forearm (sky-blue gradient), its tube presses into the skin (soft dimple, no blood), it takes off at the lens.
2. f135–227 Whip into the teal lab: Mia Chen at the microscope; camera glides to the stage; slide-lamp light-wipe.
3. f229–371 Microscope field: stand tweezers pinch the tube, draw it out of the dead specimen, lift it; push into the cut end.
4. f372–592 Match-move into the bore: fly through the hollow, straight tube; exit; slide out to see how thin it is.
5. f593–822 Fragile: a steel probe presses, the tube bows and glows, springs back.
6. f823–1041 Resin wave + UV-cure flash; the dispenser needle docks on the tube; joint UV flash into the lab.
7. f1042–1231 Pull up the needle and cartridge to the printer (DA KRAS FILMS plate); over Adam Shah's shoulder.
8. f1232–1570 Plunger pushes ink; the orange line is drawn past a sand grain (line ≈ 1/10 of the grain).
9. f1571–1872 A honeycomb rises layer by layer under the zig-zagging nozzle.
10. f1873–2239 Rise up the nozzle, out to both scientists at the bench, push to the printer front: logo readable f2150–2239.

## Checks
See the report at the end of this file (filled after the watched preview).
