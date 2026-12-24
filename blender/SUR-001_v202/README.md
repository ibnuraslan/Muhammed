# SUR-001_v202: "Knife through the eye" (1080×1920, 60 fps, Cycles, one continuous camera)

**Status: ON HOLD for director review (v202).** The preview was watched start to finish as a moving picture with VO, SFX and captions. Nothing has been sent to the client.

| File | What it is |
|---|---|
| `SUR-001_v202_60fps.blend` | Packed farm file for Blender 5.2.2: 94.7 MB, 0 libraries, all images and the VO packed. Render **frames 1–3745** from `FilmCam`. |
| `preview/SUR-001_v202_preview_540.mp4` | The watched preview: 540×960 at 30 fps (every 2nd film frame), Cycles 6 spp + OIDN, with the VO + SFX mix, the client's caption style and the 2 s end card. Post grade emulated (see below). |
| `preview/SUR-001_v202_2K.mp4` | The same cut at 1440×2560 (lanczos upscale of the 540 render), 87 MB. |
| `SETTINGS.md` | Render settings, read back from the .blend. |
| `CREDITS.md` | Asset sources and licences. The CC-BY credit line appears only on the end card. |
| `TIMING.md`, `timing/` | VO transcript, retime anchors, caption chunks. |
| `RENDER_READY.md`, `render_range*.sh`, `segments/` | Split preview render (ffv1 segments) and the scripts that make it. |
| `STATUS.md` | Build log, about every 30 min. |
| `checks/` | Arm/hand self-intersection check: 0 hits for all three characters. |
| `scripts/` | Rebuild scripts. See "Rebuild" below. |

## v202 change (director review of v201: FAIL, Dec 24)
The review: "0:23.25–0:32.25 is ~9 s of full-screen skull/brain cross-section with no character on screen."
The cross-section span (f1411–1941) is now cut into beats of 2 s or less. Hard cuts go to two OR reaction shots:

| Film frames | Time | Shot | VO |
|---|---|---|---|
| 1411–1530 | 23.5–25.5 s | Cross-section: knife beside the artery, the artery glows | "...the slightest movement could slice the artery open" |
| 1531–1650 | 25.5–27.5 s | **OR: MAIN profile close-up with the knife, slow push** | "inside his skull" |
| 1651–1770 | 27.5–29.5 s | Cross-section: cut marks, the bone flap starts to lift | "so surgeons removed part of his skull" |
| 1771–1840 | 29.5–30.7 s | **OR: the surgeon, the nurse and MAIN, with the cross-section on the boom monitor behind them** | "around the blade, giving them access" |
| 1841–1941 | 30.7–32.3 s | Cross-section: flap open, access ring | "to the blood vessels beside it" |

Only the baked camera keys changed (`scripts/patch_cutaways_v202.py`, applied to the v201 file). Every cut has a CONSTANT key, so motion blur doesn't smear across it.
Re-rendered: preview frames 1531–1649 and 1771–1839 only. Every other preview frame is v201's and unchanged.

## Story / cast
- **MAIN** (our lead, mustard tee) is the patient, on screen in almost every shot. **OLDER** is the surgeon; **SECOND** is the scrub nurse.
- Sets: A, a hybrid OR with CT gantry (origin). B, a ward built from a scanned hospital room (x+20). C, a cross-section stage of the skull, brain and artery (y+40).
  C is shown on the portrait boom monitor through two "portals": pre-rendered stills, so the frames before and after each switch match exactly.
- Director plan: `blender/director/plans/SUR-001_PLAN.md` (audit PASS).

## VO note
The recording ends at "...and he could still move his arms and legs". The last two script lines are not in the VO.
The film follows the recording: S17 (the glide back to the opening framing) is a 2.8 s tail, then the 2 s end card.

## Post grade (style gate)
The client's style gate (`blender/style/style_check.py`) failed the ungraded render (2/5).
The .blend now carries the STYLE_BIBLE post grade as a compositor node group `SUR_Grade`: Hue/Sat (saturation 1.25, value 1.07), then Bright/Contrast (+6).
The compositor device is saved as **CPU**. A headless GPU-less Blender exits silently at render time if the compositor tries the GPU.
The preview segments were rendered before the grade, so the preview applies an ffmpeg emulation of it,
`eq=saturation=1.60:contrast=1.10:brightness=-0.04:gamma=1.03`. That emulation was fitted on 5 frames rendered both ways (MSE 0.0079, against 0.0224 ungraded).
The graded preview scores **5/5**. Farm frames come out slightly warmer on skin than the emulation.

## Render check
Full resolution, final settings (96 spp adaptive 0.03, OIDN, motion blur), from the packed file in factory-startup Blender:
| Frame | Shot | Time (4 CPU threads, shared) | Result |
|---|---|---|---|
| 203 | S2 face + knife, OR | 804 s (while the 2K encoded) | Clean: no fireflies or noise, grade applied |
| 1753 | Section stage, flap lift | 259 s | Clean (the dark slit is the cavity, see below) |
| 3619 | Ward swing over OLDER (the v13 fix) | 661 s | Clean: the cap passes in the foreground |

v202 file, the new shots: 1591 (MAIN close-up) 472 s, clean; 1801 (surgeon + monitor) 461 s, clean.

On a GPU farm, expect a few seconds to about a minute per frame.

## Rebuild (in order)
`set.py` → `film.py` → `section.py` → `perf.py` → `devices.py` → `camera.py` → `portal.py` (stills at 1411/1941) →
`blender/pipeline/retime_to_vo.py` with `timing/SUR-001.anchors.json` → `post_retime.py` → `package.py` →
`patch_camera_ward_swing.py` (lifts the S16→S17 swing over OLDER) → `grade.py -- 1.25 6 OUT.blend 1.07`.
Audio: `mix_sfx.py` (Freesound CC0, peak −6.5 dBFS). Captions: `captions.py`. Assembly: `scripts/assemble_segments.sh SEG CAPS MIX OUT W`.

## Known, accepted
- The scanned bed's foot end looks slightly faceted in close ward shots (decimated scan).
- When the bone flap lifts (f1749–1761) a thin dark slit shows: the unlit skull cavity seen through the cut.
- The parasagittal section faces render in Cycles' default grey: the empty material slot 1 on `Sec_Skull` and `Sec_Flap` was left as it is, because the preview and portal stills were rendered with it.
