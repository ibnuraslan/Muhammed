# RealWinnie_v201 (C28, Batch 3 next-level rebuild): build status log

## 12:45 UTC, Dec 23 (T+0:15)
- Read CLAUDE.md, LESSONS_LEARNED, PRODUCTION_RULES, STYLE_ANIMATED, FINAL_PACKAGES, batch3_nl/CAST_AND_BRIEF, the C28 brief (IP NOTE: no Disney Pooh design).
- Director plan written and audited (pass 2 = PASS): `blender/director/plans/RealWinnie_v201_PLAN.md` (14 beats, f1–2760, MAIN 38 % screen share, ~68 % close-ups).
- Blender 5.2.2 installed. MAIN (Grafter) rig extracted from the packed C27 v201 file (animation and IK cleared, helper constraints kept).
- OLDER (hunter) GLB pulled from the existing Tripo export task (no credits spent); cast_nl rigs branch not yet available, so OLDER got the
  quick landmark rig from C28 v101 (`rig_char.py`, 0 unweighted vertices). Bear (WildMesh 3D, CC-BY, with its action library) and the v101 set assets
  are reused from the v101 packed file.
- Next: sets, then the film script. No render timing measured yet.

## 13:10 UTC (T+0:40)
- Assets: 19 Sketchfab CC-BY models via the Objaverse mirror (station, tents, crates, suitcases, iron fence, officer cap, bed, window,
  chair, desk lamp, inkwell, books, flag pole, lamp post, teddy pair...) + 32 Poly Haven CC0 items (5 HDRIs, 13 texture sets, 14 models).
- `scripts/set.py` builds the 7 sets side by side in 23 s (snowy pine forest, White River platform + locomotive + station, camp road with
  tents and flag, dock + troopship + gangway + bollards + logo crate, zoo gate + rail + enclosure, teal bedroom, sunlit study). One HDRI per
  set, switched by a keyed scene property (simple-expression drivers only, no auto-run needed).
- `scripts/film.py` builds the whole film in 20 s: MAIN as the 1914 soldier (khaki tunic recolour + sleeve, puttee and boot overlays shrunk
  onto his own weights, peaked cap Child Of head), OLDER as the hunter (rifle Child Of hand), 8 bear instances from one rig and its 80 clips,
  crows, the child, the plain beige teddy with the Edward→Winnie tag, ink reveals, ghost, logo stencil on the dock crate + ink stamp,
  compositor outlines, rings, $20 readout, route arc, one camera (C32 PCHIP solver), VO in the sequencer.
- Now: first test sheet (first/mid/last frame of every shot). No render timing yet.

## 13:45 UTC (T+1:15)
- Four test-sheet rounds (70 + 67 + 27 + 12 frames at 216×384) fixed: open-top sale crate (now a closed Poly Haven crate), readable stencil
  text on the dock crate (replaced), mirrored logo, A-pose arms whenever IK was off (now relaxed IK arms), identical soldier faces in the parade
  (rank now legs-only from f831), saplings blocking the lens at the log, mother hidden behind the log, cub-in-coat blob (re-staged: the cub trots
  after the hunter, then sits on the crate), camera inside the bear at the rail (black frame), camera on the wrong side at the gate, boy facing
  camera in the ride and bedroom (now back/three-quarter), page sitting off the desk, floating pen after the writing, sketch lines over the
  final "Winnie" (sketch now in the lower 70 % of the page), glb window lying on its side (now framed openings + curtains), half-sunk props.
- Captions (48 chunks, fixed style) and the SFX mix (59 CC0 cues on visible actions + forest/dock/park beds) are ready. CREDITS.md written.
- **Preview render started 13:33**: 540×960, odd frames (30 fps), 4 spp + OIDN, only the current set loaded (memory), 2 workers × 2 threads.
  Measured 11–15 s/frame per worker (forest heaviest) → ~6.5 s/frame overall; 1380 frames → **ETA ≈ 16:15 UTC**.

## 14:40 UTC (T+2:10)
- Preview pass 1 at ~60 %: worker A f1–559 (11–16 s/frame, forest heaviest), worker B f1150–2059 (6–10 s/frame). ETA for the full pass ≈ 15:45 UTC.
- Watched every rendered frame so far on contact pages. Faults found and already fixed in the scripts (to be re-rendered and spliced):
  - f13–17 camera sweeps past the hunter's left hand (fills frame) → camera rises over his shoulder; f21–27 snow clumps read as grey rocks → removed.
  - f177–187 camera pushes through the mother bear's body → push lifted over her.
  - f241–309 hunter's close-up has no change (quick rig, no face keys) → head/neck acting keys; f311–349 empty "carry" arms → hands on knees.
  - f401–414 first steam wipe not visible (hard cut to the platform) → to be checked; second wipe held blank too long (f1144–1161) → shortened.
  - f415–453 readable "42" on the locomotive tender → locomotive turned and moved so the tender is far away.
  - f533–559 his hand never reaches the $20 note (out of reach) → he moves to the crate and crouches to pay; faint stencil letters on the crate turned away.
  - f1195–1203 Winnie walks through him at the gate and the camera passes through a gate pillar → new path and an outside three-quarter framing.
  - f1483–1619 ride opening nearly static → stronger arc; f1847–1965 bedroom on an empty wall → bigger drawing, over-the-shoulder framing.

## 15:30 UTC (T+3:00)
- Pass 1 watched to the end of the rendered ranges; all changed ranges are being re-rendered from the fixed builds (v4/v5), keeping only
  ranges whose content did not change. More faults found and fixed this hour:
  - dock too dark (sun behind the warehouse) → higher sun + dock-only HDRI lift; logo crate now bright and sharp (f895–985).
  - parade crane-down brushed MAIN's arm and Winnie's fur at the lens (f833–843) → routed round his left side to the marching legs.
  - desk push ended on a giant fist and then inside the teddy (f2241–2365) → medium framing, teddy moved off the lens path.
  - the steam-wipe card never rendered (set changes read as hard cuts) → compositor steam white-out at f398–428 and f1134–1162.
  - bollard orbit passed through MAIN's back (f1081–1087) → orbit kept on the water side.
- Render: 2 workers × 2 threads, 9–19 s/frame per worker (forest heaviest). Remaining ≈ 900 preview frames → **ETA ≈ 17:15 UTC**.

## 16:25 UTC (T+3:55)
- More faults found by watching and fixed (build v6, md5 84e58f7b…):
  - his grey slides showed in every full-body shot (the visibility keys un-hid the hidden footwear) → footwear stays hidden; boots overlay only.
  - the cub's sale crate read as an open box / showed stencil letters → the cub now sits on a closed vintage suitcase (no text); he kneels
    beside it, clear of it, and his flat hand presses the $20 note; camera from the front (the knee and the cub no longer block the lens).
  - the handwritten "Christopher" was hidden under the loose pages → pages moved aside before they flutter.
  - hunter's head dropped so far the cap hid his face → softer head acting; gate close-up now from inside the open half of the gate.
- Final re-render from v6 of every changed range (f241–330, 415–1482, 2158–2760; 880 preview frames), 2 workers. **ETA ≈ 17:30 UTC.**
  Unchanged ranges (f1–240, 331–414, 1483–2157) were rendered from earlier builds whose content there is identical.

## 19:15 UTC (T+6:45): delivered to the branch (not to the client)
- Final pass watched: every one of the 1380 preview frames on contact pages, re-watching each re-rendered range.
- Last fixes: knees inside the bollard (f1051–1099) and a knee on the suitcase (f595) found by the cast-rig limb check → moved, re-rendered,
  re-check 0 hits; style gate FAIL 3/5 (contrast) → display S-curve in the view settings and the identical curve in the preview → PASS 4/5;
  packed file 311 MB → 94.7 MB (JPEG maps, unused library rigs and loose vertices removed, background meshes decimated, bear clips thinned);
  the render check then showed facets on the hunter's face from the decimation → custom normals dropped, smooth shading, re-checked at full res.
- Package: `RealWinnie_v201_60fps.blend` 94.7 MB, md5 f2f2a79f6200b040f9bc21754b897464. Open check PASS, render check PASS (f1 379 s,
  f1301 175 s, f2701 161 s on 4 shared threads). Preview 540×960 30 fps (46.0 s) + 2K (64 MB) with VO, SFX and captions.
- Open items for the director: see README "Known limits" (hunter has no face keys, pen grip, child asset, ending is a push not a dissolve,
  render cost of the forest).

## 21:15 UTC: SEATING RULE (director message, brief commit 23e87173)
- The only seated set-up is the father at the desk (f2158–2391). Found: his chair faced the wrong way (glTF quaternion rotation mode had
  ignored the turn) and its seat was 0.5 m behind his pelvis (he sat on air; hidden by the hands-only framing, but a rule failure).
- Fixed in `film.py` (build v9): chair turned to face the desk, seat centred under his pelvis, him raised 5 cm onto the seat (seat 0.45 m,
  hips 0.55 m), back clear of the backrest. Body-vs-chair check 0 on every 6th seated frame; front/side/¾ stills checked
  (`checks/seating_front_side_34.jpg`). f2158–2760 re-rendered and re-watched; repackaged (md5 f2f2a79f6200b040f9bc21754b897464, 94.7 MB);
  open check PASS, limb check 0 (chair added), style PASS 4/5, render check f2701 174 s.

## 22:50 UTC: director review of the preview (NOT acceptable; not packaged as final)
Faults and fixes (build v10, md5 1132d438…):
1. Grey blank frames at 0:06.75 / 0:19.0 (the steam wipes) → partial steam veil, peak 38 %, the subject stays readable.
2. 0:00.25–0:03 empty forest/log → after the face close-up the camera stays behind the hunter along his rifle onto the mother bear,
   then a wider orbit so she reads as a whole bear lying in the snow.
3. MAIN's cap read as a dark clay blob → no cap (hair only).
4. Cartoon child → shown only from behind and soft (ride: aimed at the boy's back, focused on Winnie's head at f/2.2; bedroom: focused
   on the drawing at f/2.2 with the boy soft in the foreground).
5. Mangled writing hand, melted sleeve, overexposed → medium framing focused on the page, no cuff overlay (short sleeves), study light cut.
6. Sky-only frame at 0:30.25 → the ride ends on the boy and Winnie, no sky tilt; static washed-out ending → the camera arcs over the page
   (four moves), end card (Winnie + stamp) only the last 110 frames (1.8 s).
7. Warm/bright interiors → bedroom and study light −40 % and cooler, interior sky strength 1.6 → 1.15, cooler study walls.
- Re-rendering f1–240 and f400–2760 (≈1180 preview frames, 2 workers), then watch every frame, new preview, checks, package.

## 23:40 UTC: natural-posture rule, split rendering, hook re-staged
- NATURAL POSTURE (brief 2369d772): the hunter's kneel (B3a) replaced by a standing hip-bend over the cub; camera lowered so his face reads.
  MAIN's crate squat kept (a real squat, heels down).
- SPLIT RENDERING (brief d05f9ff1): packed preview-ready build v12 + `render_range.sh` + `RENDER_READY.md` pushed (23:28). No helper
  segments on the branch yet, so all ranges are queued here (2 workers, 2 threads each).
- Watched new frames 1–69 and 241–537. Fault found: the hook camera went behind his LEFT shoulder (his head hid the mother) and
  then passed through his raised arm (f51–55). Fixed in `film.py` (build v13): camera over his RIGHT shoulder, the mother clear past
  his head, the move goes outside his arm. f13–240 re-render from v13; everything else is unchanged from v12.

## 23:55 UTC: posture stills, two more faults fixed
- Posture stills (front/side/¾, `checks/posture_v13_hunter_main.jpg`, `checks/posture_v14_main_squat.jpg`): the hunter's B3a pose is a natural standing bend. MAIN's crate squat (B4)
  had his free LEFT arm folded up over his shoulder (a standing rest target while crouched; off camera, but a posture fault) →
  left hand now rests on his knee as in B5/B8 (build v14). Re-rendering f527–641.
- End card (f2735–2760): the push cut the stamp at the right edge and "Winnie" at the left → gentle dolly along the 2650 framing;
  projected check keeps both whole to the last frame (build v15). Re-rendering f2651–2760.
- Checks on the v14 package: open PASS, seat check 0, cast-rig limb check 0 (460 frames). v15 package building.
- Preview display curve: frames 353–399 were the only ones rendered without the curve; it is now baked in, and the assembly no longer
  applies it a second time (every frame gets it exactly once).

## 00:25 UTC: hook re-staged again (measured, not guessed)
- Watched the v13/v14 hook render: over the right shoulder the hunter fell out of frame (f15–59) and the mother read as a dark lump
  on the log; my earlier check had used rest-pose bounds. Now measured on the posed meshes and solved: the camera sits high behind
  him just right of the head→bear line (lens 40–43), so his cap + shoulder + rifle hold the lower left and the bear is mid-frame
  (projected x 0.30–0.70, 100 % in frame, f19–61), then lifts out past his right shoulder (≥0.6 m clear) into the move to the log
  (build v16). f13–240 re-rendering. Everything else unchanged.
- 00:37: the v16 hook render showed (1) his left hand floating above the rifle after the shot, reading as a wave, and (2) the mother
  still a lump: she lay BEHIND the log, which hid her body from the camera. Build v17: he lowers the rifle after the recoil (f22→34),
  and the mother lies in the open snow in front of the log (moved 1.4 m; every camera key and aim that referenced her moved with her,
  so the B2 orbit framings are kept; measured: clear of the log, camera ≥0.77 m from her, in frame f19–160). f13–240 re-rendering.
- 00:47: in front of the log the mother would have blocked the cub's walk to the hunter (B3, in shot). A body-overlap check (cub vs
  mother vs log, every 6th frame f176–414) also showed that the ORIGINAL staging had the cub walk through the mother (f350–356) and
  through the end of the log (f356). Build v19: the mother lies just past the END of the log (0.9 m sideways; clear line from the
  hunter, measured ray hits her unoccluded), the cub walks through the 0.45 m gap between the log end and her: overlap check 0 on every
  frame; camera ≥0.62 m from her in B2. f13–240 and f337–414 re-rendering from v19.
- 01:15: watched the v19 hook f1–189: hunter + rifle + bear read; the move ends on the mother large in frame. Fault: with her moved,
  the cub (f177–183) visibly rose out of the flat snow (her body had hidden that before). Build v20: the cub moved with her (hidden
  behind her until it pops up), its walk goes round her end and through the log/mother gap; overlap check 0 on every checked frame
  (f176–414 step 6 + every frame f341–359), camera ≥0.49 m from her. f175–240 and f337–414 re-rendering from v20.
- 01:35: watched v20 f175–231: from the B2 angle the mother is not between camera and cub, so the cub still rose out of flat snow.
  Build v21: the cub simply sits beside its mother from the first frame (no rise, no pop-in; it now also shows in the hook, a mother
  and her cub). Overlap check 0; cub/mother not visible in f241–335 in either build (those v12 frames stay valid). f13–191 and
  f395–414 re-rendering from v21 (2 workers; a third process had been OOM-killed, so checks wait for the forest renders).

## 02:05 UTC: preview + 2K assembled, watched, pushed
- All 1380 preview frames present (hook/B2 f13–191 and f395–414 from v21; every other range from builds identical there).
- Style check on the honest single-curve preview: FAIL 3/5 (contrast 0.169, brightness 0.276, cool-blue 24 %). The earlier 4/5 had
  been inflated by the old assembly applying the view curve a second time. Tried folding a grade into the .blend: Blender's view curve
  acts before the view transform, so a display-space curve cannot be baked in exactly (test frame proved it). Solution: a post grade
  in the final assembly (the same step that adds VO/SFX/captions): ffmpeg curves 0/0 0.12/0.10 0.45/0.54 0.8/0.89 1/1, the mildest
  of four tested that passes → style PASS 5/5. Documented in SETTINGS (Post grade row). The .blend is unchanged (v21).
- Watched the assembled preview start to finish (contact pages of every 2nd frame of the MP4: grade, captions, credit line, end card).
- Delivered: `RealWinnie_v201_60fps.blend` v21 (94.1 MB, md5 c8d93b29e83ece480c5ba6d9c4de3cbf; open PASS, seat 0, limb 0),
  `RealWinnie_v201_preview.mp4` (540×960 30 fps, 46.0 s, VO+SFX+captions), `RealWinnie_v201_2K.mp4` (1440×2560, 65 MB).
- Full-res render check of the v21 package: hook f31 326 s, end f2701 166 s (4 threads); both match the preview, none black/pink.
- Deadline note: finals land ~10 min after the 3-hour target; the extra hook iterations (bear readable, cub not clipping) took it.

## 02:45 UTC: director rule for all films (outlines, credit, audio, sky)
- (3) Audio: mix peak now −6.5 dBFS (was −4.7); SFX cues sit ≥6 dB under the VO peak (loudest, the rifle, 7 dB under); ambience
  beds 6 dB lower, quietest 0.5 s windows below −50 dB (no constant hiss). `scripts/mix_sfx.py`, `review/sfx_mix.wav`.
- (2) Credit line moved from 36–41 s (mid-film) to the end card only: 44.2–46.0 s (1.8 s). SETTINGS/CREDITS updated.
- Preview + 2K re-assembled with both (style still PASS 5/5) and pushed.
- (1) Outlines and (4) aqua no-cloud sky: in progress (build v22, re-render of the affected frames; the rings D8 stay, all D2
  coloured outlines go).
- 02:50: (1) all seven D2 coloured outlines removed (compositor device list emptied); only the two D8 rings from the plan remain
  (circles on "cub" and "Christopher", not outlines on bodies). (4) Aqua, cloud-free sky: camera rays above the horizon see a clean
  aqua gradient (#C8F6F2 → #14C3DE); lighting/reflections still come from the set HDRIs, so the light is unchanged; tested on one
  frame per set (forest, platform, camp, dock, zoo, ride, bedroom window, study window). Build v23. Re-rendering every frame where sky
  or an outline is visible (f1–1867, 2058–2084, 2250–2274, 2365–2649; ≈1100 preview frames, 2 workers, ≈1 h 50 min).
- 03:35: CLIENT HOOK RULE checked: f1–120 (first 2 s) = 3D shot, camera always moving: push-in on the hunter's face at the rifle
  shot (f1–12), swing over his shoulder (f13–21), push toward the bear and her cub with him in frame (f21–47), move on to the mother
  (f47–120). Characters on screen throughout, no flat screen/graphic/static object. Complies; no change needed.

## 04:05 UTC: director review of the 02:43 preview (FAIL) → build v24
- Cyan ghost over the drawing removed (straight to the drawing). Outlines: already gone in v23 (rings only).
- Near-empty frames: both fog veils removed (straight cuts at f415/f1150); dock B7 reframed (logo crate in the foreground, MAIN +
  Winnie + the boarding soldiers beyond it); the crane ends on the soldiers on the gangway instead of sky/rail.
- Ending: f2500–2649 is now Christopher (from behind, soft) hugging his teddy in the bedroom with a slow push onto the teddy, then
  the 1.8 s end card (credit line on it only). Pen-tap SFX cue dropped (no visible source any more).
- Re-rendering the changed ranges from v24 (v23 = v24 elsewhere). Result will be pushed as _v2 files.

## 05:50 UTC: _v2 pushed (director review fixes + rules)
- Re-rendered and watched: sky/outline ranges (v23), the dock (v25: logo crate + MAIN + Winnie + boarding soldiers; logo stencil
  now flat on the crate face, it had been a camera-facing card that floated past the crate edge), the fog-free cuts, the ending.
- Found while watching: the teddy and page outline fades ran 12 frames past the re-render ranges (f2085–2097, f2275–2287) → re-rendered;
  a hue scan of all 1380 frames now finds no lime outline pixel outside the two plan rings.
- Full-res render check from the packed file found the teddy speckled (the package decimated its fur mesh) → package no longer
  decimates the teddy (two far tree meshes decimated a little more to stay at 95.0 MB). Same check showed the boy facing camera in
  the new ending → focus moved to his bear drawing (f/2), the boy and teddy soft in the foreground (build v26).
- Final: `RealWinnie_v201_60fps_v2.blend` (95.0 MB, md5 39bfd1373b7430f381d979b53ac54159; open PASS, seat 0, limb 0),
  `RealWinnie_v201_preview_v2.mp4` (540×960, 46.0 s, VO+SFX+captions, peak −6.5 dB), `RealWinnie_v201_2K_v2.mp4`; style PASS 5/5.

## 09:30 UTC: director review of _v2 (FAIL on the child) → build v29
- The doll-like CC-BY child is gone (deleted from the file). Christopher is the studio kid CHILD_OVERALLS (Tripo HD GLB from
  commit 9fa6f4a8), decimated to 58k vertices, scaled to 1.12 m, rigged with the landmark rigger (`scripts/rig_char.py`, 0 unweighted
  vertices). One shared mesh for the ride and the bedroom.
- Ride: seated astride Winnie, facing where her head points (legs down her flanks; first attempt read as kneeling → re-posed on
  stills); his face shown front three-quarter on "named Christopher" (ring on him); 0 kid vertices >2 cm inside the bear.
- Bedroom: turned three-quarter to his bear drawing; re-shot: wide (him, teddy, drawing) → push in to his face looking at it →
  the tag reveal → the hug → move to the drawing (no static drawing-only stretch). Teddy held at his chest, facing out (it had been
  pinned by quaternion rotation mode and a stale library action; fixed and placed by its bounding box).
- Ending (f2500–2649): push in to his face as he hugs his teddy, then the end card.
- Platform: the two slow pans (empty ground f455–463, blurred railing f487–491) are now quick whips (one transitional frame each).
- Package v29: 94.8 MB (two far tree meshes decimated a little more), open PASS, seat 0. Re-rendering f445–499, 1483–2157, 2500–2649.
- 10:40 UTC _v3 pushed: watched the assembled preview f1440–2760 (ride, bedroom, study, ending) plus the platform whips; ride orbit
  fixed (the camera had passed through his face, f1745–1751; now ≥1.78 m). Package v30 94.8 MB: open PASS, seat 0, limb 0,
  full-res check PASS (f1791, f1951, f2621). Style PASS 5/5, audio peak −6.5 dB. _v2 files replaced by _v3 (repository size quota).

## 12:35 UTC: director review of v3 (FAIL on the desk + one empty frame) → build v32
- The father is now SEEN: an OLDER cast-rig copy seated on the chair (pelvis on the seat, seat check 0), arms reaching the page by
  IK (elbows down; tested on side/front stills), the pen fixed to his right hand. Camera from his front-right (the lamp had hidden
  his face from the left): his face → a 0.6 s pen-and-page insert on "stories" → his face as he looks up → the teddy.
- The desk was 1.0 m high (never noticed while the father was hands-only); lowered to 0.78 m with the lamp, books and inkwell.
- Bedroom end: the move to the drawing now pulls back with Christopher in frame (no empty room corner).
- Package v32: 93.3 MB. Re-rendering f2091–2499 and f2650–2760 (the desk moved, so the page and end-card frames too).
- 14:30 UTC: the full-res render check of the v33 package showed the father upright with the pen floating. Cause: package.py
  decimated the OLDER mesh (Mesh_0) through a temporary object, which DROPPED ITS 23 VERTEX GROUPS, so the body no longer followed
  its rig. This also hit the hunter in every earlier package where Mesh_0 was decimated (_v2 and _v3 included): in the client's
  render he would have stood in rest pose. Fixed: rigged meshes are decimated by applying DECIMATE as the first modifier on a real
  user object (groups kept: 23/23). Package v34 93.2 MB. Bedroom end re-aimed on Christopher (build v33).
- 15:20 UTC v4 pushed: package v34 (93.2 MB, md5 0a2ddf430da2b44cf422d8bcc6b7fbb2): open PASS, seat 0, limb 0, full-res check PASS
  (f31, f275, f2221, f2281 match the preview). Preview + 2K watched; style PASS 5/5; audio peak −6.5 dB. v3 files replaced.

## Dec 28: client rule (no logo/end card) + client changes + director full audit → build v38 (v5)
- No end card / logo anywhere: the end card is gone (the film ends on Christopher hugging his teddy, camera pushing in), the dock
  crate stencil and the page stamp are removed. Credit: ONE line, 0.008×H, white 55 %, soft shadow, ~60 px (at 1920) from the
  bottom, last 2 s only.
- Highlights: no rings; the cub and the boy get a neon outline on their own silhouette during their line (0.3 s fades).
- Scene order: MAIN is hidden until f598; f415–590 show the hunter and the cub (two-shot, the cub, his face, the crate and the note);
  the camera reaches the soldier on "to a soldier".
- Ride: boy seated higher, thighs resting on the fur (deepest point 5 mm into the fur shell, measured over the walk), face lit by a
  key light that rides with him, orbit + push on his face, he pats Winnie and laughs.
- Teddy: smaller (whole), clutched to his chest with his arm wrapped round it, fixed to his chest bone; he squeezes it (cheek on
  its head) and looks up, in the bedroom and in the final shot.
- Dock: the lamp posts behind MAIN (two white globes read as floating dots) are removed.
- Hook: the shot is seen: muzzle flash + light at the barrel tip (f9–11), smoke, recoil; the push-in on his face opens out to
  face + barrel + flash at f9.
- Audio: 4 kHz high-pass mean −42.1 dB, peak −6.5 dB.

## Dec 28: v5 delivered (film build v40, package v41)
- Watched every re-rendered frame of build v38. Faults found and fixed: (1) the "$20" readout lay flat and read as white junk on the
  platform floor (f577–599) → upright, facing the camera; (2) the teddy "hug" was not a hug (teddy stuck on his chest like a badge,
  hands cupped in front) → arm/hand poses tested in the shot cameras (`checks/hug_variants_v5.jpg`), w5 chosen: both arms round
  the teddy, one hand under its belly, one at its side; teddy lowered into his arms. Re-rendered f575–599, f1846–2157, f2500–2760 from v40.
- Watched the assembled preview start to finish (4 fps sampled pages + muzzle-flash frames from the MP4). Style PASS 5/5.
  Audio peak −6.5 dB, 4 kHz high-pass mean −42.2 dB.
- **Packaging fault found by the package render check** (station f579 rendered grey/blue patches, crate grey metal): package.py
  merged the glTF textures `Image_0`, `Image_0.001`, … as duplicates and wrote them to the same temp files, so props wore other props'
  textures. This affected every earlier package (_v2–_v4). Fixed (dedup by content, unique temp names); package v41 renders match
  the preview at f101, 579, 1001, 1301, 1461, 1641, 2221, 2751.
- pkg v41: 92.0 MB, md5 e42a80ff223fdd7170431bc2d6d3b2cd; open check PASS, seat check {} (39 frames), limb check 0 hits, skin
  weights kept (Mesh_0 23 groups). Delivered `RealWinnie_v201_60fps_v5.blend`, `_preview_v5.mp4`, `_2K_v5.mp4`; v4 files removed.
