# SUR-001_v205: "Knife through the eye" (1080×1920, 60 fps, Cycles, one continuous camera)

**Status: ON HOLD for director review (v205).** The preview was watched start to finish as a moving picture with VO, SFX and captions. Nothing has been sent to the client.

| File | What it is |
|---|---|
| `SUR-001_v205_60fps.blend` | Packed farm file for Blender 5.2.2: 94.0 MB, 0 libraries, all images and the VO packed. Render **frames 1–3745** from `FilmCam`. |
| `preview/SUR-001_v205_preview_540.mp4` | The watched preview: 540×960 at 30 fps (every 2nd film frame), Cycles 6 spp + OIDN, with the VO + SFX mix, the client's caption style, and the one-line CC-BY credit over the last 2 s. No end card. Post grade emulated (see below). |
| `preview/SUR-001_v205_2K.mp4` | The same cut at 1440×2560 (lanczos upscale of the 540 render), 86.9 MB. |
| `SETTINGS.md` | Render settings, read back from the .blend. |
| `CREDITS.md` | Asset sources and licences. |
| `credit_overlay_1080x1920.png` | The CC-BY credit line as a transparent full-frame overlay. Lay it over the **last 2 s (film frames 3626–3745)** of the farm render. |
| `TIMING.md`, `timing/` | VO transcript, retime anchors, caption chunks. |
| `render_preview.sh` | Renders the preview frames (outline compositor on, grade muted) to `segments/` (not in git). |
| `STATUS.md` | Build log, about every 30 min. |
| `checks/` | Arm/hand self-intersection check: 0 hits for all three characters. |
| `scripts/` | Rebuild scripts. See "Rebuild" below. |

## v205 change (director final review of v204: FAIL, close, Dec 29)
`scripts/patch_v205.py`, applied to the v204 file; only the changed frames were re-rendered.
1. 5.75–8.75 s "the man kept talking": the camera no longer pulls out to a wide. It holds a steady medium shot
   (42 mm, ~1 m, face to waist) that blends in and out of the original move. His mouth moves (visemes), his eyes
   flick (eye bones), he blinks, his head turns a little and his right hand comes up and gestures.
2. 22.5–25.0 s and 29.5–31.25 s: OLDER acts. He leans in over the patient's head, his left hand hovers over the knife
   handle with his eyes on the knife, then back to the monitor; in the second wide he points at the boom monitor,
   then leans in and hovers over the knife again before he takes it (f1938).
3. 37.75–39.75 s macro: was 120 mm at 0.55 m (a 16 cm frame filled by the nose); now 60 mm at 0.50 m, the whole face,
   same orientation and roll.

### v204 change (director full audit of v202 + client rules Dec 28: outline highlights, story order)
See STATUS.md "v204" for the item list. In short:
- MAIN's hair is near-black.
- Highlights are a neon outline on the subject's own silhouette, keyed to the VO word with 0.3 s fades. It is done in the compositor (node group `SUR_Grade`, nodes `GLOW_*`; object index pass), so the farm render gets it too. No rings, circles or monitor frames anywhere.
- Knife: one sideways screen angle (camera roll in the overhead move and the macro).
- The cross-section is shown on the OR boom monitor, with the surgeon studying it and the camera moving. Full-screen inserts are 1 s or less.
- Acting: OLDER checks the ward monitor and leans in. MAIN talks (4.6–10 s, 53.8–55 s), opens his eye and looks around (55–57 s).
- Plain gown.
- Ending: MAIN moving his arms and legs to the last frame, camera moving, one small credit line over the last 2 s. No end card.
- Story order: the doctors appear when the VO first says "Doctors" (15.1 s).
- Scripts: `patch_highlights_v204.py`, `patch_audit_v204.py`, `patch_audit_v204_b.py`, `patch_audit_v204_c.py`, `patch_audit_v204_d.py` (applied in that order to the v203 file).

## History (superseded where v204 says otherwise)

### v203 change (client rule, Dec 28: no logo card / end card, ever)
- The 2 s DA KRAS FILMS end card is gone. The film ends on the final ward shot (MAIN on the bed, camera moving) at film frame 3745 = 62.43 s.
  The audio is trimmed to the film with a 0.4 s fade; the mix is already silent from 61.9 s.
- CC-BY credit: ONE line, Inter Medium at 0.008×H (15.4 px at 1920), white at 55 % opacity, soft shadow, bottom about 60 px (at 1920) above the frame edge,
  over the last 2 s only (60.43–62.43 s). Script: `scripts/make_credit.py`; overlay in `scripts/assemble_segments.sh`.
- The credit is not baked into the .blend: the compositor runs before the AgX view transform, so it couldn't produce "white at 55 %". Use `credit_overlay_1080x1920.png` in the edit.
- The in-scene DA KRAS FILMS print on MAIN's gown (the gown logo decal) stays, as PRODUCTION_RULES requires. It is part of the set, not a card or an overlay.
- The .blend is byte-identical to v202. Only the assembly changed; the preview segments are v202's.

### v202 change (director review of v201: FAIL, Dec 24)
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
The film follows the recording. After "...move his arms and legs" a 2.8 s tail keeps him moving his arms and legs as the camera pulls back (v204); there is no end card.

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

v204 file, final settings but 32 spp (outline/grade check): 1531 (artery insert, outline on) 80 s, 1631 (OTS onto the OR monitor) 133 s, 3700 (ending wide, arms and legs moving) 141 s. All clean: the outline is a thin neon rim at 1080, the grade is applied.

On a GPU farm, expect a few seconds to about a minute per frame.

## Rebuild (in order)
`set.py` → `film.py` → `section.py` → `perf.py` → `devices.py` → `camera.py` → `portal.py` (stills at 1411/1941) →
`blender/pipeline/retime_to_vo.py` with `timing/SUR-001.anchors.json` → `post_retime.py` → `package.py` →
`patch_camera_ward_swing.py` (lifts the S16→S17 swing over OLDER) → `grade.py -- 1.25 6 OUT.blend 1.07` →
(v202) `patch_cutaways_v202.py` → (v204) `patch_highlights_v204.py` → `patch_audit_v204.py 1` → `patch_audit_v204_b.py` → `patch_audit_v204_c.py` → `patch_audit_v204_d.py` → (v205) `patch_v205.py`.
Audio: `mix_sfx.py` (Freesound CC0, peak −6.5 dBFS). Captions: `captions.py`. Credit: `make_credit.py CAPS`. Assembly: `scripts/assemble_segments.sh SEG CAPS MIX OUT W` (segments from `render_preview.sh`, not in git).

## Known, accepted
- The one-line CC-BY credit (spec: 0.008×H, white 55 %, soft shadow) is faint over the pale ward floor in the last 2 s; it is exactly the client spec.
- In the ending MAIN keeps his legs raised above the mattress while he moves them (the original feet close-up animation, extended).
- In the OR wides where OLDER holds the knife (34–38 s, 40–45 s) the knife stands about 20° off vertical in his hand; only the flagged overhead and macro shots were rolled.
- The scanned bed's foot end looks slightly faceted in close ward shots (decimated scan).
- When the bone flap lifts (f1749–1761) a thin dark slit shows: the unlit skull cavity seen through the cut.
- The parasagittal section faces render in Cycles' default grey: the empty material slot 1 on `Sec_Skull` and `Sec_Flap` was left as it is, because the preview and portal stills were rendered with it.
