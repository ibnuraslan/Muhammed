# LoadedGloves_v201 (C33): build status log

## 12:45 UTC, Dec 23 (T+0:15)
- Read CLAUDE.md, LESSONS_LEARNED, CAST_AND_BRIEF (batch3_nl), HQ_V2_BRIEF, the C33 brief + VO (47.07 s, 142 words).
- Director plan written and audited (pass 2 = PASS): `blender/director/plans/LoadedGloves_PLAN.md` (13 shots, f1–2825, ~58% close-ups,
  MAIN = the father, ~39% screen share).
- C27 pipeline fetched (gh api raw) + C32 v201 hair/skin fix; MAIN rig extracted from the packed C27 file.
- Blender 5.2.2 was missing in this container: installed to /opt/blender.
- claude/cast-nl-rigs does not exist yet. YOUNG + SECOND GLBs downloaded from their existing exports (no Tripo credits spent).
  Sets + MAIN shots first; boxers rigged when the cast rigs land, or here with a simplified rig (hands are inside gloves).
- No render timing measured yet.

## 13:28 UTC (T+0:58)  (first pushed with a wrong 13:50 label; corrected)
- Supporting cast rigged here (claude/cast-nl-rigs still absent): `scripts/autorig.py` fits MAIN's Mixamo skeleton to each Tripo GLB
  (slab-centroid joints, MAIN's bone rolls, bone-heat weights, 0 unweighted verts) for YOUNG (son), SECOND (cheater, hoodie recoloured
  maroon), OLDER (trainer). Pose tests: guard / jab / arms-up deform cleanly. No Tripo credits spent (existing exports only).
- Sets (`scripts/set.py`): arena (teal plaster walls, navy ceiling + beams, 96 tribune units, light truss with 8 spot panels), the ring
  (Sketchfab CC-BY, restyled: blue canvas, red/white/blue ropes, red/blue corner pads, DA KRAS FILMS logo on the skirt), officials'
  table (lamp, magnifier on a stand, COMMISSION EXHIBIT A tag), aqua nowhere stage (#B8D8E0 -> #2CD3D9 screen-space glow, turntable),
  jail cell (teal plaster, bars, cot with mattress/blanket/pillow, glove hook).
- Film (`film.py` -> `devices.py` -> `camera.py`, rebuilds in ~40 s): all 13 shots staged to the VO; gloves Child Of the hand bones;
  MAIN face beats (22 keys) + blinks; bruise bloom; sweat spray; dent shape key for the squeeze; ghost "normal" glove; half-shell
  cutaway with the plaster wrap hardening; BANNED stamp; vision-blur POV; compositor outlines + NL-K grade.
- Two test sheets (40 frames each) found and fixed: overexposure, glTF quaternion rotation ignoring my prop rotations (table glove
  upright through the magnifier arm, turntable not spinning), the ghost inheriting the turntable animation, cameras inside the son's
  gloves / head (one black frame f680), mirrored BANNED, stool visible outside its shots, cell shots blocked by bars, floating cuffs.
- Still to do: crowd in the stands, 3rd test sheet, then the preview render. No preview s/frame measured yet.

## 13:55 UTC (T+1:25)
- Test sheets 3-6 fixed: SECOND's face hidden by his own guard / tucked chin (f67-116), son's close-ups blocked by his gloves and
  bowed head, the grab (hand now wraps the lower glove body from the father's side), magnifier lens through the glove, the hole
  macro too close, father's hands on the son's knee, refractive sweat drops rendering black, the cuff macro (cuffs never closed
  round the wrists: shot cut, simplify rule), the ending glove flying into the lens.
- Crowd added (`scripts/crowd.py`): 71 fans in a ringside row on all sides (our earlier cast Adam / Benny / Frank, auto-rigged,
  baked into cheer / fist-pump / watch / point poses, clothing hue varied per instance, gentle bob). Mia's rig failed (no weights): skipped.
- Freesound is refused by the network policy; SFX come from the project CC0 library (branch claude/sfx-library): 44 cues on
  visible actions (impacts, whooshes on whips, leather grab/squeeze, rope, crowd cheer + bed only where the crowd is in frame,
  lamp click, stool creak, BANNED stamp, plaster crackle). Captions (49 chunks, fixed style) + CC-BY credit line 37.07-42.07 s ready.
- **Preview render started 13:49**: 540x960, every 2nd frame (1413 frames), 6 spp + OIDN, motion blur, 2 workers x 2 threads.
  Measured 26-35 s/frame per worker (a glove-vs-body check runs alongside at low priority) -> ~15 s/frame overall ->
  **ETA ~19:50 UTC**. Watching frames as they land; fixes are re-rendered by range and spliced.

## 14:40 UTC (T+2:10)
- Watching rendered frames found and fixed (film rebuilt twice, workers restarted, affected frames cleared and re-rendering):
  sweat drops reading as white beads on the son's face in the hook (spray removed, simplify rule); S09 f1490-1594 the father's
  head cut by the frame edge, then the S10 crouch interpolating back into S09 (he sank behind the table) and the magnifier lens
  across his face (reframed, hold keys before every teleport, magnifier put away after the hole macro); S04 end left-arm drift
  before the S05 teleport (hold key).
- Checks so far (on the film file, every 3rd/6th frame):
  - glove_check (gloves vs other bodies/gloves, frames 1-1145): punch-on-guard depth at f610/649 fixed (gap 0.06); the grab
    had 13-21 fingertip verts 1.5-2 cm into the glove -> hand moved out 1.2 cm. Re-check after the render.
  - rig_limb_check per character: MAIN 0 hits on screen. YOUNG/SECOND/OLDER report 26-40 arm-vs-torso/legs probe hits on
    many frames, but the unposed rest mesh already scores 37-95 (`checks/rest_young.json`, `rest_second.json`): the Tripo
    jacket/hoodie sleeves are sculpted into the torso. A baseline of the clothing, not animation; the hands/arms are checked by eye.
- Render rate ~13 s/frame overall when nothing else runs; 30/1413 frames valid after the restarts -> ETA ~20:00 UTC.

## 15:20 UTC (T+2:50)
- More faults caught while frames rendered, fixed, render file hot-swapped (only unrendered or cleared frames affected):
  SECOND's maroon-hoodie recolour was also tinting his skin red (texture sampled: hoodie hue 0.98-1.00 / sat 0.8-0.9, skin
  hue 0.04-0.06 / sat 0.5-0.6 -> mask tightened; S01-S02 cleared and re-rendering); the grab macro clipped SECOND's chin at
  the top edge (re-aimed); the father's run swung his near arm behind his body (now forward/hip swing, fists); the first cell
  shot cut the trainer at the frame edge (wider, both men framed); medium two-shots tilted down (less ceiling).
- Full-res (1080x1920) hand crops checked: the grab (fingers wrap under the glove, arm to the frame edge), the squeeze, the
  father's hands on his knees in S10: clean.
- 86/1413 preview frames valid on the current file; ~12-15 s/frame overall -> ETA ~20:30 UTC.

## 16:22 UTC (T+3:52)
- Watching found and fixed two more lens faults: S10 orbit swept the white corner post across the frame (~f1676-1692; arc
  limited), and S02's slow-mo hook (f181-237) passed SECOND's glove right by the lens as a giant blur (camera moved wide of the
  punch path; the son's head snap now tilts more and turns less so his face stays readable). Frames cleared and re-rendering.
- Everything else watched so far is clean: S01 hook, S01 medium + SECOND close-up, S03 father through the ropes, S09 table,
  S10 corner. 220/1413 frames valid; ~15 s/frame overall -> ETA ~21:15 UTC.

## 17:40 UTC (T+5:10)
- S02 restaged once more (son's front-left, above his own gloves; SECOND's hook enters from screen left; follow-through
  retracts sooner) after the first fix still left big blurred gloves in the foreground. Watched: clean.
- A single bad frame f1715 (a full-frame blur) traced to the camera's Euler rotation flipping representation inside the S10
  push-in, so motion blur swept a full turn. Camera keying now converts each key closest to the previous one; f1715 re-rendering.
- S10/S11 son close-up/eye macro holds ~3 s on a slow push-in with head moves (no face keys on the supporting cast): noted.
- 454/1413 preview frames valid; ~13 s/frame overall -> ETA ~21:00 UTC.

## 18:33 UTC (hourly)
- S11 fixes: the crouched father looked at the floor in the son's blurred POV (look-at assumed standing head height; now he looks up
  into his son's eyes); the S11 pull-back clipped the son's forehead (re-aimed); the laid-down gloves macro moved back.
- Watched since the last entry: S02 (clean after the restage), S03 apron 3/4, S04 push-in (suspicion builds), S11 eye macro and POV: clean.
- 603/1413 preview frames valid; measured 13-16 s/frame overall (2 workers x 2 threads, 6 spp) -> ETA ~21:45 UTC.

## 19:24 UTC (hourly)
- Fixed: 5 black frames at the start of the S11 pull-back (f2005-2013; the camera start was inside the son's legs/stool).
  An automatic blank/black-frame scan now runs on every review (0 flagged on the current frames).
- Watched since the last entry: S04 bruise macro + pointing, S05 celebration start, S11 pull-back, S12 cell wide: clean.
- 778/1413 preview frames valid; ~13-15 s/frame overall -> ETA ~21:45 UTC.

## 20:15 UTC (hourly)
- Fixed before/while rendering: the trainer's S12 close-up was nearly frozen and turned away from SECOND (now he turns to
  SECOND, shakes his head slowly, rubs his knees; camera arcs); the S13 cutaway (4.7 s single framing) now orbits 90 deg with
  a push-in.
- Watched since the last entry: S05 celebration + the father's run, S06 grab start, S12 cell: clean. Blank-frame scan: 0.
- 927/1413 preview frames valid -> ETA ~22:00 UTC.

## 21:11 UTC (hourly)
- The grab (S06) reframed a last time: wider, SECOND's whole face looks down at the father's hand gripping his glove (earlier
  framings cropped either the glove or his chin). f947-1056 re-rendered.
- Watched since the last entry: grab, squeeze, "it felt wrong" face, BANNED pull-back, SECOND's admission, S13 cutaway start: clean.
- 1168/1413 preview frames valid -> ETA ~22:15 UTC. Then: assembly, final checks, packaging.

## 23:00 UTC: final watch + fixes; NATURAL POSTURE rule (director message, commit 2369d772)
- Assembled preview watched end to end: 15 contact pages, every one of the 1413 frames, with captions + credit line.
  Fixed from that watch and re-rendered: the son's head turned away at f262-342 (now towards the camera, bruise readable); crowd
  skin tinted green/yellow by the per-fan clothing hue variation (mask now clothes-only; f343-430); SECOND's face too orange in
  the cell close-up (neutral face fill, f2375-2446).
- Packaging bug found by the package-vs-preview check: texture de-duplication keyed on file names merged every Tripo
  `model_basecolor` / glove `Image_0` onto one image (garbled characters). Fixed (only identical real file paths merge);
  package 91.7 MB, re-render vs preview RMSE 1.2-3.2 % on 8 frames.
- NATURAL POSTURE: the only low pose is the father's crouch beside his son (S10-S11), a heels-up squat on his feet (no kneel).
  Front/side/3-4 check found his right toes 12 cm into the canvas -> knee/hip fixed, both feet on the canvas (verified f1600-2050).
  f1595-1693 + f1889-2114 re-rendering (ETA 23:35 UTC), then final assembly, 2K, packed .blend, push (~00:15 UTC).
  (A direct reply to the director session was refused by the platform, so it is logged here.)

## 23:58 UTC (T+11:28): preview complete, package pushed (director review pending)
- All 1413 preview frames rendered on the final film file; the last fixes (posture: the father's squat feet; f1595-1693,
  f1889-2114) re-rendered and watched. Blank-frame scan 0. style_check PASS 5/5. Grade: luma 96 median, p2 13.5, p98 215,
  SD 55.5, colourfulness 59, S 0.50 (target 0.30-0.48).
- `LoadedGloves_v201_preview.mp4` (540x960 30 fps, VO + 44 SFX cues + crowd bed + fixed-style captions + CC-BY credit line
  37.07-42.07 s), `LoadedGloves_v201_2K.mp4` (1440x2560, 77 MB), `LoadedGloves_v201_60fps.blend` (91.7 MB packed, factory
  startup OK, frames 1-2825, VO packed); package re-render vs preview RMSE 1.2-3.2 % on 10 frames.
- Status: ON HOLD until the director reviews. Nothing sent to the client.

## 00:12 UTC: SEATING RULE (director message, commit 23e87173) applied; seated ranges re-rendering
- Measured every seated set-up against its seat mesh (BVH, 1 cm, then 5 mm depth): the son sank 5.8 cm into the corner stool,
  SECOND 3.3 cm and the trainer 5.8 cm into the cot mattress/blanket. Fixed: seat lift +6.5 cm on the stool (hands follow),
  cot rebuilt (top 0.32, blanket folded at the foot end), per-sitter lift/thigh/knee/foot searched by harness, trainer's right
  thigh +5 deg to clear the mattress front edge.
- Result on every seated frame (stool f1595-2114, cot f2115-2446): 0 body/seat crossings at 5 mm (stool, canvas, mattress, cot,
  blanket). Butt gaps 0.2-0.8 cm (on the seat, no hover); feet on the floor (-0.4 to +2.5 cm). Front/side/3-4 stills of the son
  (f1700, f1980), SECOND and the trainer (f2250) checked by eye: pelvis on the seat, seats face the same way as the sitters.
- Re-rendering f1595-2446 (426 preview frames) on the fixed film: measured 25 s/frame per worker x 2 = 12.5 s/frame,
  ETA ~01:50 UTC. Then watch those frames, re-assemble the preview + 2K, repackage, verify, push.
- The pushed package (972174d) predates this fix; do not release it.

## 01:40 UTC: seating fix rendered, watched, repackaged, pushed (director review pending)
- f1595-2446 (426 preview frames) re-rendered on the seat-fixed film: 5060 s on 2 workers = 11.9 s/frame overall. Every one
  watched on contact pages (stool S10-S11, POV, cell S12-S13): sitters on their seats, no crossings, framing as approved.
  Blank-frame scan 0 / 1413.
- Preview + 2K re-assembled (2K 77.9 MB, crf 20). Package rebuilt from the final film: 91.7 MB, md5
  c966ac0ec98683c006949de21484f610; factory-startup re-render vs preview RMSE 0.6-2.1 % on 5 seated frames.
- Status: ON HOLD until the director reviews. Nothing sent to the client.
