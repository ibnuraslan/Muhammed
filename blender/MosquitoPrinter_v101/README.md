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
10. f1873–2239 Rise up the nozzle and cartridge, pull back to the printer front: DA KRAS FILMS logo readable ≈f2000–2239 (4 s).

## Checks (Dec 16 2026, on the delivered preview / packed file)
- **Watched** `review/preview_C26_v101.mp4` start to finish (every frame on contact pages) after the final splice. No black, empty
  or blurred stretches; whip/flash/match-move swaps hold ≤ 0.2 s of white.
- **style_check.py: PASS 4/5** (saturation 0.50, vivid 42 %, highlights 1.1 %, brightness 0.54, cool-blue frames 95 %; contrast 0.176 is just under 0.185).
- **cast_check.py** (this rig; the pipeline's limb_check/clip_scan/body_prop_cross look for MPFB bone names and find no characters here):
  ARMBODY 0, ARMARM 0, ARMBACK 0 over the whole film (every 8 frames) and every 2–3 frames on all re-staged ranges.
  HANDPROP "Adam.L in Printer" is a false positive (nearest printer face 26–30 cm from the hand; open display plate). CAMIN: only intended
  macro proximity (camera 1–4 mm above the print glass/nozzle); camera never inside a body or a prop. Hands 2–3 mm above the bench (rig session numeric check).
- **Packed file**: opens with --factory-startup, 0 missing images, VO sound packed, renders. 56 MB.

## Known faults / notes
- After the UV flash (≈f945–1000) the tube end sits small in frame for ~1 s while the needle approaches (slow, not static).
- Mia's resting fingers curl slightly (Tripo rest shape); her hands are only seen at medium distance.
- Faces are seen from behind/profile only (fixed Tripo smile; no expression kit yet).
- Director review fixes (Dec 17 00:40 UTC): flash wipes softened (subject stays readable), ending is a clean pull-back from the cartridge into the front-on logo push (no forearm pass). Both scientists are seen earlier (lab beats), not in the final shot.
