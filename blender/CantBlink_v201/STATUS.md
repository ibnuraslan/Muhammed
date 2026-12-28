# CantBlink_v201 (C25 NEXT-LEVEL rebuild): build status log

## 12:50 UTC, Dec 23 (T+0:15)
- Read CLAUDE.md, LESSONS_LEARNED, CAST_AND_BRIEF (batch3_nl), HQ_V2 caption/sky, COMPETITOR_DEEP_ANALYSIS NL-*/F1–F13, negative README.
- Director plan written + audited (pass 2 = PASS): `blender/director/plans/CantBlink_PLAN.md` (25 shots, f1–2290, MAIN 13/25 shots).
- Pulled the C27 pipeline (scripts, render/caption/SFX/package) and the C32 hair/skin fix; MAIN rig extracted from the packed C27 file.
- Reusing CC-BY sets from CantBlink_v101 (OR bed, OR lamps, lockers, laptop) and its in-house eye-region model as the macro base
  (to be upgraded: skin detail, cross-section layers, pink slot / lime sling / cyan frontalis colour code).
- WOMAN rig: claude/cast-nl-rigs not pushed yet. Building sets/eye/MAIN shots first; WOMAN GLB (existing export, no credits) downloaded as fallback.
- Blender 5.2.2 installed in this container. No render timing yet.

## 14:10 UTC (T+1:35)
- Eye macro rebuilt (`scripts/eye_nl.py` on `eye_base.py`): photoreal skin, anatomical brow height, smooth socket, clean cutaway
  window (no x-ray), pink missing-muscle slot + cyan ghost levator (D1), lime growing sling with chevrons, cyan frontalis.
- Sets (`scripts/set_build.py`): eye stage, exam room (30+ props), OR (CC-BY table/lamps, tool cart + steel dish + sling coil,
  vitals monitor, IV, carts), school corridor (CC-BY lockers, notice board, doors, extinguisher, end window), bedroom (CC-BY).
- WOMAN rigged in this session from the Tripo export (no credits): `scripts/rig_woman/` (189k verts, 22 face keys, sheets checked).
- Film pipeline: `film.py` -> `shots.py` (all 25 shots, both characters) -> `eye_anim.py` (macro + devices + grade) -> `camera.py`.
- First test strip (MAIN-only build) watched: rings too large for the macro, cap read as teal hair, coil faint -> fixed.
- Next: WOMAN test strip, fixes, SFX, captions, then the 540x960 preview render. No preview timing measured yet.

## 14:35 UTC (T+2:00)
- WOMAN integrated (patient: exam, OR lying under a drape, corridor walk, bedroom laptop). Four test strips watched and fixed:
  portrait two-shots that dropped a character -> over-the-shoulder staging (S03/S12/S17); OR dolly over the drape -> side angle;
  scrub cap read as teal hair -> removed (his own hair stays); face rings placed from the real eye centres; office heart now
  flies toward camera; thumbs-up read as a fist -> open palm offered to her; segfault in the per-set visibility pass fixed.
- Grade measured on 12 test frames: luma 119.7, p2 16.1, p98 201.9, SD 48.6, colourfulness 62.4, S 0.41 (all inside NL-K).
- Captions (fixed style, 43 chunks) and SFX mix (67 CC0 cues from the studio sfx_library, all visible-source + room/walla beds) built.
- **Preview render started 14:27**: 540x960, every 2nd frame, 6 spp + OIDN, motion blur, 2 workers x 2 threads.
  Measured 27 s/frame per worker -> 13.5 s/frame overall; 1145 frames -> **ETA ~18:45 UTC**. Cast limb check (both rigs + props) running.

## 15:05 UTC (T+2:30)
- Watched the first preview frames (S01-S02, S13): eye macro was framed too tight (the brow, the point of the beat, was off
  frame), the frontalis glowed white, a dark crease line sat over the lid, the window opened as a black hole, rings popped
  from a dot in the pupil -> all fixed; every macro shot re-framed with brow + lid in frame. Render restarted twice (eye
  frames only were lost).
- Cast limb check (both rigs, step 6) on the fixed file: MAIN hand-in-thigh hits gone (hand rest raised on the stool); OR drape
  now ray-cast conformed over her body; remaining flags are WOMAN sleeve folds at the armpit (<=8 pts) -> to confirm by eye.
  `checks/limb_check_r2.json`.
- Preview render (3rd start) 15:01: 2 workers x 2 threads, measured ~25 s/frame per worker (4.8 frames/min) -> **ETA ~19:00 UTC**.

## 16:10 UTC (T+3:35)
- Preview render: 351/1145 frames; measured 25-33 s/frame per worker (eye macro faster, rooms slower) -> **ETA ~18:30 UTC**.
- Watched every rendered frame so far (S01-S05, S13-S16 + insert): eye story reads (droop -> slot + ghost -> sling -> brow lifts
  lid -> relaxes -> closes -> brow blink). Faults queued for a range re-render after pass 1:
  - f150-232: MAIN's pointing arm swept huge across the left edge during the monitor pull-back -> point now starts at f180.
  - f1341-1396: her "opens her eyes and smiles" beat was in profile -> camera moved in front of her.
- Captions, credit overlay (end-10 s..end-5 s), SFX mix, package script ready.

## 18:00 UTC (T+5:25)
- Pass 1 watched up to f2000 (846 frames). Faults found and fixed (all in the final file `film_r5`):
  - S06 whip passed through MAIN's shoulder + his finger stopped 25 cm short of the tablet -> MAIN closer to the desk, hard cut
    to a high over-the-shoulder on the glass; S07 push into the tablet is now a lens zoom (an earlier path went through him).
  - S07 lime loop sat behind the tablet glass -> in front, larger.
  - S17 whip-out landed on an empty wall for 0.15 s -> starts later.
  - S19 kids too small in a static wide -> camera closer at kid height with a push.
  - Orange baked patch on MAIN's wrists/forearms glowed under the grade -> skin saturation clamp (0.52) on his skin.
  - Bedroom: her typing hands drooped like claws in view -> cameras behind the laptop, the lid hides the hands (logo sticker
    now large and readable); blank comment bubbles crossed her face -> removed (hearts only, routed beside her face);
    her big smiles squeezed the eyes into slits -> softer smile keys for her.
- Re-render on film_r5 from 17:56: 506 frames kept, 639 queued (every frame with MAIN on camera + the changed ranges),
  ~25-30 s/frame per worker -> **ETA ~20:10 UTC**.

## 20:15 UTC (T+7:40)
- Full preview assembled (1145 frames, 38.17 s, VO + SFX + captions + credit line) and **watched start to finish** on 23 contact
  pages (every frame, with captions). Faults found on that watch and fixed in `film_r7`:
  - OR: MAIN's resting hand at the pillow edge entered the S09 rise frame next to her head -> hands on his own thighs.
  - S12: his raised palm entered the over-the-shoulder frame huge just before the cut -> gesture starts after the cut;
    the whip from him to her drifted over an empty wall -> shorter.
  - S20: caption sat over the logo sticker -> sticker smaller/higher, camera lower (logo above the caption band).
  - S22: the like-heart flew across his face -> routed beside the monitor. S23: hearts hugged the bottom corners -> they now
    rise around her face. S24: two lime sling ticks showed through the skin -> sling hidden outside the cutaway shots.
- Re-render of only those ranges (300 frames) on film_r7 from 20:02 -> ETA ~21:05 UTC, then re-assemble, re-watch the changed
  ranges, checks (style_check, grade, limb check on the final file), package, push.

## 21:50 UTC (T+9:15)
- First delivery pushed at 21:30 (packed .blend, watched preview, 2K, checks, README).
- New SEATING RULE (brief commit 23e87173) applied. A seat check on every seated frame found real crossings the old checks
  missed: the `sit` pose put the soles 5–10 cm under the floor and the buttocks 7–15 cm into the seats (the thin stool discs
  sat wholly inside MAIN, so the nearest-surface test returned nothing). Fixed with measured values: stools and the office
  chair resized to the bodies, the armchair and bedroom chair moved back so her knees clear the front edge, characters
  raised to the seat tops, a WOMAN leg pose with level thighs and toes on the floor, desk/keyboard hand targets kept at
  their world heights. Now every seat is ≤0.4 cm contact, soles ≤0.4 cm above the floor, 0 body–seat crossings
  (`scripts/seat_check.py`). Front / 3/4 / side full-res stills per seated set-up are rendering.
- Next: a low-res pass over every changed shot (her face is now higher in frame), then re-render of all EXAM/OR/BED frames
  (~760 preview frames, 2 workers × ~28 s → ~3 h), watch, re-check, re-package, push.

## 22:54 UTC
- NATURAL POSTURE RULE (brief commit 2369d772): compliant. There is no kneeling or squatting in this film. The leg poses are stand,
  walk, sit on seats (SEATING RULE, checked at full res front/3-4/side) and the patient lying on the OR table (surgery, as
  the script says).
- Seat check on the final build (film_r11, every 6th seated frame): 0 body–seat and 0 body–floor crossings. Remaining
  flags: her calves 2.4 cm into the OR table pad, under the sheet (by design, never visible).
- Re-render of the 760 changed preview frames on film_r10 (= r11 on screen): 616/1145 frames present, measured 26 s/frame per
  2-thread worker, 2 workers -> **ETA ~01:00 UTC**. Then: watch the changed ranges, limb check, re-package, push preview + 2K + .blend.
- The .blend/preview/2K pushed at 21:30 predate the seat fixes: do not use them.

## 00:12 UTC: delivery (seating-fixed build)
- All 1145 preview frames rendered on the seating-fixed build (no helpers available; the 760 changed frames were re-rendered
  here at 26 s/frame per 2-thread worker). Preview assembled with VO + SFX + captions + credit line and **watched**: every
  re-rendered frame (all exam/OR/bedroom/office shots) on 16 contact pages, plus the opening and the end loop. No faults.
- Checks on the final build: seat check 0 crossings (≤0.4 cm seat contact, soles ≤0.4 cm above the floor), 7 seated set-ups
  checked at full res front/3-4/side; limb check 71 flagged frames, none visible as a fault (see README); style_check PASS 5/5;
  grade p2/p98/SD/colourfulness/S in band, median luma 135.8 above the 90–120 band (eye macros + white rooms).
- Packaging bug found and fixed (embedded bedroom/OR textures were merged into wrong images in the 21:30 package). The new
  packed .blend (90.2 MB) matches the preview in every set.
- Pushed: packed .blend, preview, 2K (1440×2560, 75.5 MB, upscaled from the preview frames), README/SETTINGS/CREDITS, checks.
- Final-quality s/frame: being measured on the packed file; follow-up commit.
- Final-quality timing (packed file, factory startup, 1080×1920, 96 spp, 3 CPU threads): **1055 s/frame** (f1201). That is about 670
  CPU-hours for 2290 frames on this machine (CPU reference only; a GPU farm is much faster). Delivery complete; awaiting director review.

## 00:54 UTC: CLIENT REJECTED (silhouette children). ON HOLD, no re-render.
- Inventory and plan in `HOLD_C25_KIDS.md`: the only silhouette/faceless figures are the 4 kid cards + 5 whisper bubbles in S19,
  f1777–1855 (29.6–30.9 s). The credit window (28.17–33.17 s) overlapped them; the film has no end card (decision needed, see file).
- `assemble_preview.sh` credit window is now configurable (CREDIT_T0/CREDIT_T1 or CREDIT=none).

## 02:58 UTC: GO order done (real children + end card)
- S19: the 4 silhouette cards are replaced by 4 real 3D children (director's TEE / OVERALLS Tripo models, two each, mirrored and
  rescaled, ~30 k verts, rigged, acting with head turns / whisper lean). Arms stay at rest: raised arms tore the fused Tripo
  meshes (tried and rejected on stills). Crossing check: 0. Re-rendered f1775–1857 only (42 preview frames) and watched.
- Credit line: removed from 28–33 s; now only on a new 2 s end card (logo + credit, bright) after the final eye loop.
  Preview is 40.17 s (38.17 s film + 2 s card; audio padded).
- Packed .blend re-made (98.4 MB, film_r12); an S19 frame from it matches the preview (RMSE 3.4). style_check PASS 5/5.
- Late vs the 01:55 deadline: the GO message reached this session at 02:10 UTC.

## v2: HOOK replaced (director fix)
- 0–2.2 s (f1–132) was an isolated eyelid macro and a diagram. It is now a fast push-in on her real face in the exam chair:
  the camera arcs in from head-and-shoulders (40 mm) to a tight shot of her eyes (88 mm), eyes held wide open (no blinks,
  `stare` expression), with a small pink ring locking onto her eye from f85. The wall-monitor diagram follows at f133 for ~0.55 s,
  then the existing whip to MAIN.
- Re-rendered only f1–132 (66 preview frames) and watched. Untouched frames match the previous build (RMSE 0.1–1.9).
  Packed .blend re-made (98.4 MB, film_r14); a hook frame from it matches the preview (RMSE 2.1). style_check PASS 5/5.
- Pushed as `CantBlink_v201_preview_v2.mp4` and `CantBlink_v201_2K_v2.mp4` (40.17 s, with the end card).

## Dec 28, 19:30 UTC: v3 in progress (client ending notes + director full audit + MASTER_CHECKLIST)
- Ending: no logo/end card (end_card.py deleted). S23+S24 are one continuous final shot: the camera pushes from the hearts
  framing over the laptop into her smiling face to the last frame (50→62 mm), no eye macro, no ring. Credit = one small line
  (0.008×H, white 55 %, soft shadow, ~60 px from the bottom) over the last ~1.8 s of that shot only.
- Circles → neon outlines on the subject: her eyes (pink: hook, "a way to blink", S17, S18), the macro eyelid (pink, S05),
  the laptop screen at "shared" (lime). MonLidRing, face rings, ShareRing, RingLid/RingAlarm removed.
- Diagrams ≤1 s beats: S03 opens over her shoulder onto MAIN by the monitor; S05 macro 0.6 s then MAIN; S10 macro split
  around a cut to MAIN in the OR; S13 split around her face; S14 = MAIN reacting; S15 and the S16 insert = her real lids closing.
- Laptop DA KRAS FILMS sticker removed.
- S09 dish shot reframed: the tool cart (with everything on it) moved beside MAIN, his left hand pinches the sling coil out
  of the dish and carries it toward her brow (coil attached to the hand; crossing check: 0 body–cart hits).
- Her ending expression is a clean half-smile (the old smile keys twisted the mouth); hook lids held wide open to the cut.
- Audio check (MASTER_CHECKLIST): peak −6.9 dB, 4 kHz high-pass mean −41.9 dB: pass.
- Re-render of all changed ranges (700 preview frames) started 19:28 on 2 workers, ~26 s/frame each → ETA ~21:55 UTC.
- 19:45 UTC: two more client rules (MASTER_CHECKLIST, Dec 28) folded in before rendering:
  - Highlights: outline glow fades in/out over 0.3 s (all devices, coil and plaster included).
  - Story order: MAIN (the doctor) is off screen until the VO says "so doctors created" (7.1 s). S03 is now her face
    from three angles (no doctor, no flat monitor diagram); the 6.3–7.1 s beat is her reaction; MAIN enters at 7.1 s.
  - Re-render restarted at 19:44: 729 preview frames → ETA ~22:30 UTC.

## 22:30 UTC: v3 review caught a fault, fixing before push
- Watched the assembled v3 (contact pages at 10 fps, whole film). Fault: the OR scene (10.1–15.8 s) and some exam shots showed an
  empty tiled wall. Cause: in `shots.py` the story-order comment swallowed MAIN's OR / stool / office stances, so MAIN stayed at
  the exam desk from f339 on. Fixed (one line), rebuilt (film_r17 → kids → film_r18), checked MAIN at the OR stool, test frames OK
  (OR wide, dish pinch, coil carry, exam). Packaged pkg_r18.blend (98.4 MB).
- Re-rendering the 302 affected preview frames (606–947, 1136–1165, 1213–1340, 1446–1549) on 2 workers, ~30 s/frame each,
  ETA ≈ 23:45 UTC. Everything else on v3 checked fine (hook, outlines, kids, bedroom, office, moving smile ending + credit line).
  v3 is NOT pushed until the re-rendered frames are watched.

## 23:40 UTC: v3 DONE and pushed
- 302 frames re-rendered from film_r18 (MAIN back in the OR/exam), every one watched; final MP4 re-checked at 10 fps.
- `CantBlink_v201_preview_v3.mp4` (540×960, 38.17 s, 13.1 MB), `CantBlink_v201_2K_v3.mp4` (1440×2560, 71.5 MB),
  `CantBlink_v201_60fps.blend` = pkg_r18 (98.4 MB, packed). v2 MP4s removed from the tree.
- Checks: style_check PASS 5/5; audio peak −6.9 dB, 4 kHz HP mean −42.0 dB; packed file vs preview RMSE 1.11 / 1.14 / 2.03.
- Not sent to the client. Director review needed.
