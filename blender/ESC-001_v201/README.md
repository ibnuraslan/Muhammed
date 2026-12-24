# ESC-001 v201 "Print Every Email Sent in One Day"

Vertical explainer (1080×1920, 60 fps, Cycles) built from the client's script, retimed to the client VO (55.33 s, transcript matches the script word for word).
MAIN (mustard tee) is the on-screen doer throughout: he loses Wi-Fi, prints, weighs, loads the truck, walks the floor map, reads alone,
hands the job to a million readers and faces 9 trillion more. Plan: `blender/director/plans/ESC-001_PLAN.md` (audited, PASSED).

## Files
| File | What |
|---|---|
| `ESC-001_v201_60fps.blend` | RenderStreet package, everything packed (VO strip included), opens with `--factory-startup`; frames **1–3374** |
| `ESC-001_v201_preview.mp4` | 540×960 30 fps preview with VO, SFX, captions, 2 s credit end card (58.2 s) — watched start to finish |
| `ESC-001_v201_2K.mp4` | 1440×2560 version of the same preview (lanczos upscale of the 540 render + sharpen; not a native 2K render) |
| `ESC-001_v201_VO.mp3` | the client VO |
| SETTINGS.md / CREDITS.md / TIMING.md / STATUS.md | render settings + logo times / asset credits / beat timing / build log |
| `scripts/` | the full build (`film.py` → set, props, perf, devices, camera), captions, SFX mix, packaging, render + assembly tools |
| `checks/` | rig limb check, style check, audio levels, contact-sheet samples |

## Checks (on the exact packed file / delivered preview)
- Watched the delivered preview start to finish as contact pages (699 frames at 12 fps, captions burned in), plus every rendered
  preview frame during the build. All faults found were fixed and re-rendered (see STATUS.md).
- style_check: PASS 5/5. Audio: peak −6.0 dBFS, mean −26 dB, no constant bed.
- Rig limb check (arms/hands vs torso/head/legs, L vs R arm, hands vs the reams/door/buttons/desk/chair/pedestal/podium), every 6th frame,
  563 frames: 3 frames with hits, all intended contacts — fingertip on the pedestal top during the button press (f1183) and fingers
  gripping the chair armrests while he stands up (f2365–2371). Seat check: 0 clothing vertices below the seat top on every seated set-up.
- Director/client rules applied: SEATING + NATURAL POSTURE (no kneeling; heels-down squat), dynamic push-in hook from frame 1, no glowing
  outlines, aqua cloudless sky, credit only on the 2 s end card, audio ≤ −6 dB.

## Notes for the client (script facts, text unchanged)
- 392 billion/day is Radicati's 2026 forecast and counts emails sent *and received*.
- DC → "almost" Miami holds for ~17 m trucks (US 21–23 m semis would pass Miami); no km figure is shown.
- "More than 9 trillion" ≈ 9.0 trillion (borderline); the on-screen counter shows 9,000,000,000,000.

## Render check: PASS
- Opened with `blender --factory-startup -b ESC-001_v201_60fps.blend`: no missing files or errors. The only warning is the CUDA
  library being absent, which is expected on a CPU-only machine.
- 1080×1920, final settings (96 spp adaptive, OIDN, motion blur, compositor), rendered from the packed file:
  f2, f1700 and f3300. None is black, empty or pink, and the faces, logo box and TALLY board render correctly
  (`checks/render_check_fullres.jpg`). Measured 488 / 500 / 543 s per frame on the 4-core cloud CPU.
