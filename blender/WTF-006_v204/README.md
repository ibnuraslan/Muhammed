# WTF-006_v204 (director fixes on v201): "Doctors Found 30 Keys and 2 Magnets Inside One Man's Stomach"
Vertical 1080×1920, 60 fps, Cycles, one continuous camera (two monitor portals), timed to the client VO (0.00–25.96 s), frames 1–1640.
Status: **watched by the build session start to finish** (540×960 preview with VO, SFX, captions, end card). Not sent to the client; director review pending. Plan: `blender/director/plans/WTF-006_PLAN.md`; deviations in STATUS.md.

## Files
- `WTF-006_v204_60fps.blend`: the packed package (VO strip, all images and portal stills packed; factory-startup safe).
- `WTF-006_v204_VO.mp3`: the client VO. `TIMING.md`: beats ↔ VO words. `SETTINGS.md`, `CREDITS.md`, `CREDIT_LINE.txt`.
- `render_range.sh`, `RENDER_READY.md`: split preview render (540×960, every 2nd frame → 30 fps segments).
- `scripts/`: the full rebuild (`build.sh SUR-001_v201_60fps.blend WORKDIR`), captions, SFX mix, segment assembler.
- `checks/limb_*.json`: limb/prop checks (MAIN 0, OLDER 0, SECOND 0).

## Story on screen
OR: MAIN (patient) with a swollen belly lies in the scanner gantry; the X-ray monitor shows the glaring key mass (yellow ring); portal into the
monitor → cross-section of MAIN's own body: the scope enters the mouth, runs down the oesophagus to the key pile in the opened stomach,
3 small ulcers (red rings), a dashed incision line that never happens, forceps grab a key and pull it up and out of the mouth → portal out
→ the tray: 30 keys (3 rows of 10, rows ping on "30 metal keys") + 2 magnets, DA KRAS FILMS on the towel → MAIN, flat-bellied, smiling.

## Known notes
- SFX are CC0 (Freesound), one per visible action; the rings get no sound. Captions: client fixed style, 30 chunks.

## Preview + 2K
- `review/WTF-006_v204_preview_540.mp4` (540×960 30 fps, VO + SFX + captions + 2 s credit end card, 29.4 s) — every frame watched.
- `review/WTF-006_v204_2K_1440.mp4` (1440×2560 upscale, 40 MB). `review/sfx_mix.wav` = the VO + SFX mix (peak −6.4 dBFS).
- Style gate (`style/style_check.py` on the preview): **PASS 4/5** (contrast 0.147 is the low metric).

## Render check: PASS
- `blender --factory-startup -b WTF-006_v204_60fps.blend`: loads clean, 0 libraries, 0 unpacked images, VO strip present.
- 1080×1920 @ 100 %, 60 fps, frames 1–1640, PNG output `//render/WTF006_####`, scene camera FilmCam.
- Full-res test frames from the packed file (96 spp adaptive, OIDN, this 4-core CPU box): f1 568 s, f800 307 s, f1600 518 s; none black,
  empty or pink (`review/check/full_*.jpg`). On a farm GPU/CPU node expect well under the 60 s target.

## v202 render check: PASS
- Factory-startup load: 0 libraries, 0 unpacked images, frames 1–1640, 1080×1920, 60 fps. Packed file 91.4 MB.
- Full-res test frame of the changed cross-section (f425, scope entering MAIN's mouth): clean, 676 s on 2 threads here
  (`review/check/full_0425.jpg`). The v201 test frames cover the unchanged parts.
- Preview `review/WTF-006_v204_preview_540.mp4` and 2K `review/WTF-006_v204_2K_1440.mp4` (40 MB): changed ranges watched frame by frame.

## Final grade (v204)
Assemble the rendered frames with `scripts/assemble_segments.sh`: it applies eq saturation 1.15 / contrast 1.08 (style gate) before the captions.
