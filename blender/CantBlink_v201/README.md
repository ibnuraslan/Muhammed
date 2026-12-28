# CantBlink_v201: C25 "She Was Born Without The Ability To Blink" (Batch 3, next-level rebuild)

**Status (v3): all director-audit and client fixes in one version: no logo/end card (ends on one continuous moving push into her smile, small credit line over the last ~1.8 s), every circle replaced by a 0.3 s fade-in/out neon outline on the subject, diagrams cut into ≤1 s beats intercut with her face or MAIN reacting, story order (MAIN first appears at "so doctors"), laptop logo removed, dish shot = MAIN's hand pinching the sling out of the dish. Self-reviewed (whole film watched as contact pages from the final MP4), NOT client-approved.**
updates `blender/briefs/FINAL_PACKAGES.md`. Nothing has been sent to the client and no paid render was used.

Plan: `blender/director/plans/CantBlink_PLAN.md` (Visual Storytelling Director, audit PASS; 25 shots, f1–2290).

## Files
| File | What |
|---|---|
| `CantBlink_v201_60fps.blend` | Render file, 1080×1920, 60 fps, f1–2290, Cycles, everything packed (98.4 MB, from film_r18 = v3). Opens with factory startup; frames rendered from it match the preview (v3 check: f725 OR 1.11, f1241 exam 1.14, f2261 ending 2.03 RMSE / 255). |
| `CantBlink_v201_preview_v3.mp4` | 540×960 30 fps preview (every 2nd frame, 6 spp + OIDN) with VO, 67 SFX cues + beds, captions, credit line. **Watched start to finish**; for v3, all 729 re-rendered frames plus the 302 re-done after the stance fix were watched; audio peak −6.9 dB, 4 kHz HP mean −42.0 dB. |
| `CantBlink_v201_2K_v3.mp4` | 1440×2560 version of that same preview (upscaled from the 540 frames, 71.5 MB). It is not a final-quality render. |
| `CantBlink_v201_VO.mp3` | Client VO (38.17 s). |
| `SETTINGS.md`, `CREDITS.md`, `STATUS.md` | Render settings, attributions (4 CC-BY models must be credited), hourly log. |
| `checks/` | style_check, grade metrics, limb check and seat check results (see below). |
| `render_range.sh`, `RENDER_READY.md` | Split-rendering helper (director protocol); not needed for the final render. |
| `scripts/` | Everything that builds the film from nothing (order below). |

## Cast and roles
- **MAIN** = the surgeon who builds the sling, on screen in 13 of 25 shots: exam-room doctor (teal shirt) → OR surgeon →
  office/desk (mustard tee from f2098, his canon look). Rig from C27 (`claude/c27-fortyfruit-v201`) with the C32 hair/skin fix.
- **WOMAN** = the patient (gown in the OR, rugby shirt elsewhere). **Note:** the WOMAN rig used here was built in this session
  from the same Tripo model (`scripts/rig_woman/`) because the official cast rig was not ready when the shots were made. The
  official one (`claude/cast-nl-rigs`, `blender/characters/cast_nl/woman/Woman_rig.blend`) has since been marked READY and fixes
  two limits seen here: light specks on the sleeves (visible in the corridor walk, f1631–1705) and boxy closed lids.
  Swapping it in is a director call (same bone names; shots would need a re-check and a re-render).
- **Children (S19, f1775–1857):** four real 3D children from the director's Tripo models (`child_tee.glb`, `child_overalls.glb`,
  kids_nl on claude/beautiful-ptolemy-c5vrcq): TEE at 1.40 m and 1.33 m (mirrored), OVERALLS at 1.15 m and 1.21 m (mirrored),
  decimated to ~30 k verts, Mixamo-named skeletons with nearest-bone weights (heat weighting failed on the multi-island meshes),
  `scripts/kids_nl.py`. Their arms stay in the natural standing pose (the Tripo arms are fused to shirt and legs and tear when
  raised); acting is head turns, leaning in to whisper, small body sway, plus the whisper bubbles. The silhouette cards are deleted.

## Build order
`make_tex.py` (system python, PIL) → `set_build.py` → `eye_nl.py` → `film.py` (appends rigs, wardrobe, screens) →
`shots.py` (performances) → `eye_anim.py` (macro eye, rings, hearts, compositor) → `camera.py` (camera, lights, render
settings, saves) → `kids_nl.py` (real children, on the saved film file) → `package.py` (pack + size budget). Preview: `queue_render.py` workers → `captions.py`, `mix_sfx.py`,
`credit_overlay.py` → `assemble_preview.sh`.

## Checks (on the final file / final preview)
| Check | Result |
|---|---|
| SEATING RULE (`scripts/seat_check.py`, `seat_pen.py`, `seat_stills.py`) | Every seated frame (step 6) of both characters against every mesh near the pelvis: 0 body–seat and 0 body–floor crossings. Buttocks/thighs ≤0.4 cm into the seat tops, soles ≤0.4 cm above the floor, backs clear of the backrests. Full-res front, 3/4 and side stills checked for all 7 seated set-ups (exam armchair ×2, exam stool, OR stool, office chair, bedroom chair ×2). `checks/seat_check_final.json`. Only remaining flag: her calves 2.4 cm into the OR table pad, always under the sheet. |
| NATURAL POSTURE RULE | No kneeling or squatting anywhere: stand, walk, sit on seats, and the patient lying on the OR table (surgery, per the script). |
| Watch every frame | Full preview watched on 23 contact pages, then every re-rendered range watched again after each fix round (3 rounds; faults and fixes listed in STATUS.md). |
| `blender/style/style_check.py` | **PASS 5/5** (`checks/style_check.txt`). |
| NL-K grade (`grade_metrics.py`, VI-128) | p2 11.6 ✓, p98 195.8 ✓, SD 49.4 ✓, clip 0 % ✓, colourfulness 52.9 ✓, S 0.34 ✓, V 0.59 (limit 0.58, just over); **median luma 135.8 is above the 90–120 band**. The brightness comes from the skin-filled eye macros (150–160) and the white exam room/OR; the corridor sits at 72–89. A single global exposure cut would push the corridor too dark, so I left it and am reporting it. A fix if wanted: key `view_settings.exposure` per set (macro/OR about −0.3, corridor +0.2), then re-render. |
| Limb check (`scripts/limb_check_cast.py`, both rigs, every 6th frame, final build) | 71 flagged frames, all checked on the rendered frames, none visible as a fault: OR drape over her body (by design), WOMAN sleeve-to-torso contact with arms down (4–8 points), her resting palm pressing her thigh (5–6 points, hands out of frame in those shots), MAIN's hand resting on his trouser leg while he points (f205–211). `checks/limb_check_final.json`. |
| Packed-file render | One frame per set (exam, OR, eye, corridor, bedroom) rendered from the packed file matches the preview (RMSE 0.9–3.0 / 255). This check caught a packaging bug in the 21:30 build (embedded bedroom/OR textures merged into wrong images), fixed in `scripts/package.py`. |
| `clip_scan`, `body_prop_cross`, pipeline `limb_check` | These pipeline scripts are written for MPFB characters and don't run on the Mixamo-boned Tripo rigs (same as C27). `limb_check_cast.py` covers arm–body, arm–other-character and body–prop crossing for both rigs instead. |

## Final render cost
Measured on the packed file, factory startup, final settings (1080×1920, 96 spp adaptive, OIDN, motion blur, compositor): frame 1201
(eye macro) took **1055 s on 3 threads of this 4-core cloud CPU** (no GPU; partly while other jobs ran). 2290 frames would be about
670 CPU-hours here. On a GPU render farm it is far faster; this number is only a CPU reference. The frame matches the preview grade
(mean 147.6 vs 146.7).

## Known limits (honest list)
- Grade median luma above the VI-128 band (see above).
- Her calves rest 2.4 cm into the OR table pad, always hidden under the sheet.
- WOMAN (session rig): fused-mitt fingers, so her hands are kept small/hidden or in simple poses; boxy closed lids; sleeve specks.
- S14b and S22 are near-static for about 1.3 s each (expressions and small moves only).
- The 2K MP4 is an upscale of the 540 preview. The real 1440/1080 deliverable comes from rendering the .blend.
