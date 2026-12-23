# CantBlink_v201: C25 "She Was Born Without The Ability To Blink" (Batch 3, next-level rebuild)

**Status: built and self-reviewed, NOT client-approved.** The director reviews it before anything goes to the client and
updates `blender/briefs/FINAL_PACKAGES.md`. Nothing has been sent to the client and no paid render was used.

Plan: `blender/director/plans/CantBlink_PLAN.md` (Visual Storytelling Director, audit PASS; 25 shots, f1–2290).

## Files
| File | What |
|---|---|
| `CantBlink_v201_60fps.blend` | Render file, 1080×1920, 60 fps, f1–2290, Cycles, everything packed (85.3 MB). Opens with factory startup and no missing images (checked). |
| `CantBlink_v201_preview.mp4` | 540×960 30 fps preview (every 2nd frame, 6 spp + OIDN) with VO, 67 SFX cues + beds, captions, credit line. **Watched start to finish.** |
| `CantBlink_v201_2K.mp4` | 1440×2560 version of that same preview (upscaled from the 540 frames, 75.6 MB). It is not a final-quality render. |
| `CantBlink_v201_VO.mp3` | Client VO (38.17 s). |
| `SETTINGS.md`, `CREDITS.md`, `STATUS.md` | Render settings, attributions (4 CC-BY models must be credited), hourly log. |
| `checks/` | style_check, grade metrics, limb check results (see below). |
| `scripts/` | Everything that builds the film from nothing (order below). |

## Cast and roles
- **MAIN** = the surgeon who builds the sling, on screen in 13 of 25 shots: exam-room doctor (teal shirt) → OR surgeon →
  office/desk (mustard tee from f2098, his canon look). Rig from C27 (`claude/c27-fortyfruit-v201`) with the C32 hair/skin fix.
- **WOMAN** = the patient (gown in the OR, rugby shirt elsewhere). **Note:** the WOMAN rig used here was built in this session
  from the same Tripo model (`scripts/rig_woman/`) because the official cast rig was not ready when the shots were made. The
  official one (`claude/cast-nl-rigs`, `blender/characters/cast_nl/woman/Woman_rig.blend`) has since been marked READY and fixes
  two limits seen here: light specks on the sleeves (visible in the corridor walk, f1631–1705) and boxy closed lids.
  Swapping it in is a director call (same bone names; shots would need a re-check and a re-render).
- Kids in the corridor are flat dark silhouette cards with outlines (whispers), by design in the plan.

## Build order
`make_tex.py` (system python, PIL) → `set_build.py` → `eye_nl.py` → `film.py` (appends rigs, wardrobe, screens) →
`shots.py` (performances) → `eye_anim.py` (macro eye, rings, hearts, compositor) → `camera.py` (camera, lights, render
settings, saves) → `package.py` (pack + size budget). Preview: `queue_render.py` workers → `captions.py`, `mix_sfx.py`,
`credit_overlay.py` → `assemble_preview.sh`.

## Checks (on the final file / final preview)
| Check | Result |
|---|---|
| Watch every frame | Full preview watched on 23 contact pages, then every re-rendered range watched again after each fix round (3 rounds; faults and fixes listed in STATUS.md). |
| `blender/style/style_check.py` | **PASS 5/5** (saturation 0.41, vivid 0.33, contrast 0.217, highlights 0.004, brightness 0.52, teal present 58 %). |
| NL-K grade (`grade_metrics.py`, VI-128) | p2 11.5 ✓, SD 49.5 ✓, clip 0 % ✓, colourfulness 53.3 ✓, S 0.36 ✓, V 0.57 ✓; **median luma 133.7 is above the 90–120 band** and p98 194.1 is just under 195. The brightness comes from the skin-filled eye macros (150–160) and the white exam room/OR; the corridor sits at 72–89. A single global exposure cut would push the corridor too dark, so I left it and am reporting it. A fix if wanted: key `view_settings.exposure` per set (macro/OR about −0.3, corridor +0.2), then re-render. |
| Limb check (`scripts/limb_check_cast.py`, both rigs, every 6th frame on the packed file) | 68 flagged frames, all checked on the rendered frames, none visible as a fault: OR drape over her body (by design, she lies under the sheet), WOMAN sleeve-to-torso contact with arms down (4–8 points), MAIN's right hand resting on his trouser leg while he points (f205–211). `checks/limb_check_final.json`. |
| Packed-file render | f1201 rendered from the packed file at preview settings matches the preview frame (RMSE 4.3/255, noise only). |
| `clip_scan`, `body_prop_cross`, pipeline `limb_check` | These pipeline scripts are written for MPFB characters and don't run on the Mixamo-boned Tripo rigs (same as C27). `limb_check_cast.py` covers arm–body, arm–other-character and body–prop crossing for both rigs instead. |

## Final render cost
TIMING_PLACEHOLDER

## Known limits (honest list)
- Grade median luma above the VI-128 band (see above).
- WOMAN (session rig): fused-mitt fingers, so her hands are kept small/hidden or in simple poses; boxy closed lids; sleeve specks.
- S14b and S22 are near-static for about 1.3 s each (expressions and small moves only).
- The 2K MP4 is an upscale of the 540 preview. The real 1440/1080 deliverable comes from rendering the .blend.
