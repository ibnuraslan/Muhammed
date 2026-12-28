# SmootBridge_v201 (C29): build status log

## 12:50 UTC, Dec 23 (T+0:20)
- Read CLAUDE.md, LESSONS_LEARNED, PRODUCTION_RULES, STYLE_ANIMATED, HQ_V2_BRIEF, batch3_nl/CAST_AND_BRIEF, the C29 brief + VO (46.1 s).
- Director plan written and audited (pass 2 = PASS): `blender/director/plans/SmootBridge_v201_PLAN.md`. It has 19 set-ups / ~70 framings,
  frames 1–2820, 51% close-ups, and MAIN (Oliver Smoot) on screen live for about 82% of the film.
- Blender 5.2.2 installed (the container had none). MAIN rig extracted from the packed C27 file (`scripts/extract_rig.py`: animation
  cleared, film IK constraints removed) + C32 hair/skin fix (`scripts/hairfix.py`). Test render checked: rig, face and clothes read.
- The C27 pipeline (lib, captions, SFX mix, queue/range render, package, grade metrics) is copied into `scripts/`.
- Assets downloaded (not committed): Objaverse CC-BY car pack, Art-Deco tower, phone, paint bucket, brush, tape measure, chalk,
  low-poly skyscrapers, brick buildings pack, sailboat, bench; Poly Haven CC0 street lamp, asphalt, concrete, rocks, plaster, metal.
- **YOUNG rig not available yet**: `claude/cast-nl-rigs` doesn't exist on the remote. Per the brief, I build the set and MAIN's shots first
  and pull YOUNG when `blender/characters/cast_nl/READY.md` lands.
- Next: bridge set, then the MAIN acting and camera. No render timing measured yet.

## 13:50 UTC (T+1:20)
- YOUNG: the Tripo export (01a2a2e3, already exported, no credits spent) downloaded. Fallback rig built (`scripts/rig_young.py`):
  MAIN's Mixamo skeleton fitted by landmarks + skin weights transferred by nearest surface. The pose sheet (kneel, all fours, prone,
  push-up, walk) deforms cleanly. YOUNG B = navy jacket / bottle-green recolour. It will be replaced if the cast session's rig lands.
- Set (`scripts/set.py`): bridge deck, granite curb, teal railings + balusters, lamp posts, expansion joints, drains, bollards, river,
  stone piers, brick riverside rows, glass skyline, the generic Art-Deco tower (442.7 m = 260.4 smoots), sailboats, traffic (4 lanes).
- Animation system: `scripts/body.py` is a full-body FK solver with analytic 2-bone arm IK and contact locks (feet, palms), baked
  every frame. Pose library `scripts/poses.py` (stand, kneel, all fours, prone on forearms, push-up, walk).
- Film (`scripts/film.py` → `film_props.py` → `film_devices.py` → `film_camera.py`, rebuilds in ~55 s): all 19 set-ups of the plan,
  with highlight devices (outlines, rings, measure/dimension lines, glowing curb numbers), HUD counters, the logo paint can
  (S10 + S19), the map world with flopping Smoots, the stack of 260 + 1 leg, and the frame-1 / final palm-slap loop.
- 4 test-sheet rounds (48 + 44 + 33 + 9 frames) fixed: palm slap unreachable and on the wrong side, A sliding in the wide, camera
  inside hair / an arm / the bridge deck (black frames), stack base inside the deck (moved to the far-bank promenade), lamp
  posts in the S09 track, MAIN out of frame in the speed ramp, counter text order, map camera not on the route, phone tap hidden.
- **Preview render started 13:48**: 540×960, every 2nd frame (30 fps), 5 spp + OIDN, motion blur, 2 workers × 2 threads.
  Measured **15 s/frame per worker = 7.5 s/frame overall**; 1410 frames → **ETA ≈ 16:55 UTC**. Next: captions, SFX, checks.

## 14:00 UTC (T+1:30)
- Grade measured on the first preview frames: luma 173 (target 90–120), p2 34, S 0.25, so too bright and washed out. Preview stopped,
  grade re-tuned on test frames (exposure −0.6, black curve 0.18, saturation 1.0: luma ~120, p2 ~13, S ~0.37, skin not orange).
- Limb check (C32 Mixamo check, generalised to 3 characters + a cross-character test, every 6th frame) found and fixed:
  MAIN's point-at-himself forearm inside his chest (f343–397); A's chalk hand reaching across his body and his left palm next to
  MAIN's head (S06/S08, A re-staged on MAIN's right with the hand on his own right side); A pointing across his torso (now the left
  hand); the A toss swing through the torso; B's fist pump inside his chest (target was written for +X facing); S13 repaint arms crossing.
  Re-check on the fixed ranges: MAIN 0 hits; YOUNG only at its rest-pose baseline (the transferred weights give ~119/92 arm-vs-leg
  hits in the rest pose itself), no cross-character hits.
- S09 bug fixed: the speed-ramp cycles ran past f1002 (MAIN would have jumped near ↔ far at f1003–1030).
- Captions (45 chunks, fixed style) and the SFX mix (109 CC0 cues on visible actions + traffic bed, ducked in the map/stack) are ready.
- **Preview pass 3 started 13:58** on the fixed file: 540×960, 30 fps, 5 spp + OIDN, motion blur, 2 workers × 2 threads,
  **15 s/frame per worker = 7.5 s/frame overall → ETA ≈ 17:20 UTC**. Watching pages as they render.

## 14:46 UTC (T+2:25)
- Pass 3 → both workers moved at 14:21 to the S12/S13 fix (frames ≥ f1374 cleared and re-rendered): 303/1410 preview frames
  valid. Rate 15–17 s/frame per worker ≈ 8 s/frame overall → **ETA ≈ 17:10 UTC**, then re-render f165–195, f205–275, f1455–1525
  (~85 preview frames, ~12 min) from the final file and splice.
- Watched every frame rendered so far (S01–S04, S12, S13 start). Fixed:
  - S12 f1443–1451: the camera swept through A (giant cream blur) → a hard whip, and the mark beat (f1453–1522) is a frontal close-up
    of MAIN looking at the paint, grinning (he showed his back before; the empty static mark close-up is gone).
  - S13: the ghost blurred past the lens and A painted with his back to the camera → A faces the camera on all fours, the brush on the
    350 mark, the cyan ghost lies beyond him; the year chip (HUD) is now drawn in front of everything (0.6 × focus distance).
  - S03 f273–275: the tape blade's bend deform swept a translucent band over the frame → hinge droop, snaps back before the toss.
  - S02: the "?" flag faced away from the camera (would read mirrored) → faces the camera.
- Checks so far: limb/arm check clean on the fixed ranges (above). style_check / grade on the finished preview.

## 15:48 UTC (T+3:25)
- MAIN's face read stern in close-ups (heavy brows + moustache hide the smile keys) → stronger grin/laugh/smirk/proud composites
  (more smile + brows up + a slightly open jaw; no bared teeth). Checked on test frames: the laugh and the smiles at the mark read.
  The preview was restarted at 15:01 on that file (only 26 already-valid frames kept).
- Package trial: 117 MB → 93.4 MB after removing duplicate image loads, converting the 16-bit displacement PNG, the 1k lighting HDRI,
  decimating the baked static copies (stack/map/ghost) and keeping the rig keys on odd frames (the preview renders exactly those).
- Watched every new frame (S01–S04, S12, S13, S14 start). Fixed: S13 A slid into frame from 25 m away (now in place from f1523),
  S13 pull-up swung the lens through A (now a hard reframe at f1650). Final film = film_r9 (r8 + that camera split).
- 392/1410 preview frames valid. Rate ≈ 8 frames/min → **ETA ≈ 17:55 UTC**, then re-render f1645–1660 from r9, assemble with
  VO + SFX + captions, watch the whole preview, checks, package + 3 full-res test frames, 2K mp4, push.

## 16:55 UTC (T+4:25)
- 860/1410 preview frames valid; ≈ 7–8 frames/min → main pass **ETA ≈ 18:15 UTC**.
- Watched every new frame (S05–S08, S12–S16). Fixed in the final file (film_r16), to be re-rendered and spliced after the main pass
  (f440–560, 590–686, 741–752, 1860–1974, 2015–2199 ≈ 264 preview frames, ~35 min):
  - S05 head left the frame top while he lowered himself; the "1 SMOOT = 1.70 m" chip sat over his face (now f488–548).
  - S06 the chalk close-up looked through A's torso (blurred body for 1.5 s) → camera beyond the chalk line, looking back.
  - S07 the camera dropped past his body (blur) → hard reframe at f746.
  - S14 the "wow" close-up showed the top of his head in shadow → he looks up at the camera; a 4 W camera-side fill only in the
    three river-side face shots (45 W and 12 W bleached the skin/tee; checked).
  - S15 near-static 2 s → steady push onto the phone screen. S16 the push into the screen went dark (vertical camera roll) and the
    map flight framed the route sideways (off the portrait frame) → the camera rides behind the route head: a chain of tiny lying
    Smoots runs into the distance with the counter.

## 17:53 UTC (T+4:50)
- 1031/1410 preview frames valid (both workers moved at 17:07 to film_r17, with the earlier fix ranges folded into the queue).
  ≈ 7–8 frames/min → main pass **ETA ≈ 18:45 UTC**, then re-render f452–558, f782–812, f1003–1063 from the final file (film_r20).
- Full limb/arm/prop check on the final animation (every 6th frame, 470 frames, 3 characters + 9 props): MAIN 0 self hits, 0 prop
  hits; no cross-character overlap except a 6-vertex graze on the f901 whip frame; YOUNG only below its rest-pose baseline.
  Results: checks/limb_check_final.json.
- Watched S05–S17 frames since the last entry. Fixed: the ear-ring close-up (f1043–1059) showed a "ghost face": the emissive ring's
  shadow on his cheek → devices and HUD never cast shadows; the S09 crane passed a lamp post (moved off the lamp line); S16
  pull-back through his torso → hard reframe to his face.

## 19:43 UTC (T+6:30)
- Main preview pass complete 19:05 (1410/1410). Assembled with VO + 109 SFX cues + 45 captions (47.0 s; the mix now runs to f2820).
- **Watched the assembled preview start to finish** (24 contact pages, every frame, captions included). Fixed after the watch:
  S09 face whips smeared (near-closed shutter f937–962), a black whip-out frame at f1803 (whip-in only there), S18 stack streak
  (shutter 0.04 during the 443 m ride), stack ride camera 4.5 m (copies read as people).
- style_check **PASS 5/5**; grade: luma median 135 (slightly above 90–120), p2 18, p98 207, SD 49, colourfulness 62, S 0.34.
- Package bugs found by re-rendering frames from the packed file and comparing with the preview (RMSE): the duplicate-image remap
  merged every packed GLB texture (empty path) onto one image (YOUNG black patches, pink car wheels) → fixed (path-less images are
  never merged by name; only the twice-appended YOUNG textures are merged; YOUNG B shares A's mesh). Package 90.2 MB, factory-startup
  load clean, all packed; RMSE vs preview 0.5–3.4 %.
- Full-res test frame f41 (344 s on 4 cores) showed **green blotches on YOUNG B's face/hand** (the HSV recolour caught skin) →
  texture-space mask (assets/young_b_recolour_mask.png, large cloth islands only), checked at 1080 crop: navy jacket, green
  sweater/jeans, clean skin. Re-rendering B's ranges (f1–121, 317–437, 559–686, 1374–1522) now, then reassemble, repackage,
  3 full-res test frames, push.

## 20:39 UTC (T+7:20): delivered to the branch (director review pending)
- YOUNG B ranges re-rendered with the texture-space recolour and watched (every frame); spliced; preview + 2K reassembled.
- Final package from film_r25: 90.4 MB, factory-startup clean, all packed; package vs preview RMSE 0.5–3.4 %.
- Full-res test frames from the package: f41 270 s, f1421 275 s, f2797 416 s (4 cores); clean (checks/fullres_test_frames.jpg).
- Files: SmootBridge_v201_60fps.blend, SmootBridge_v201_preview.mp4 (540×960 30 fps, VO + SFX + captions, 47.0 s),
  SmootBridge_v201_2K.mp4 (1440×2560, 79 MB), VO, README (checks + known limits), SETTINGS, CREDITS, scripts, checks.
- Status: **ON HOLD until the director reviews**. Nothing has been sent to the client. No paid renders, no Tripo credits spent.

## 20:41 UTC: director's SEATING RULE (CAST_AND_BRIEF.md, commit 23e87173)
- Not applicable to C29: no character sits in any frame. They stand, kneel, crawl on all fours, lie prone or lean on the railing,
  and the film has no chairs, sofas, stools or benches. One bench prototype was imported but never placed, and the package step
  removes it. No re-render needed. (A direct reply to the director session was refused by the platform, so it is logged here.)

## 23:38 UTC: director's NATURAL POSTURE RULE (CAST_AND_BRIEF.md, commit 2369d772)
- Every kneel is gone. MAIN's tape slaps (S01/S19), his waiting poses and A's chalk/tape/paint work now use a heels-down squat
  (`poses.squat`, bending at the hips). MAIN stands for S04. The S08/S09 drop to the floor stays as the routine's
  lie-down move (all fours → sphinx), which the script asks for.
- Squat arms go outward past the thighs (abduction grows with the lean). A sits 0.10 m wider of the chalk line, MAIN's arms are
  narrowed on the f826 drop (his hand clipped A's head), and the "no" palm gesture is moved off his chest.
- Limb check on film_r33 (step 4 over all changed ranges, step 2 on the fixed spots): **MAIN 0 hits**. YOUNG is within the
  fallback-rig baseline, except A R_arm>legs 78–84 at f1529–1537 (baseline 74, not visible at preview size). f1451 is a pre-existing
  one-frame YOUNG self-overlap, also present in the delivered r25. Squats viewed from front, side and 3/4: checks/posture/.
- Re-rendering the preview for f1–950, 1051–1373, 1500–1720 and 2760–2820 (779 frames, 2 workers, 14.5 s/frame each, so 7.3 s/frame
  overall). ETA ~01:15 UTC. Then: watch, splice, reassemble the preview and 2K, repackage, run checks, push.

## 03:15 UTC: _v2 pushed (blender/SmootBridge_v202) after the director's review (FAIL on v201)
- v201 is kept untouched (restored to its delivered commit). All later work is in v202.
- Fixed: kneeling (NATURAL POSTURE RULE), the student outline flash, the cyan ghost (cut; MAIN walks live in the TODAY shot),
  the near-empty S10 word shot (it rises onto A), the empty whips (hard cuts at f437/1704/1804/1974/2255; whoosh SFX removed there),
  the flat green ground (procedural park), the floating trousers (lime leg bracket), and the audio (SFX −6 dB, 4 kHz −4 dB,
  limiter: peak −6.9 dBFS).
- Also found and fixed: Euler camera flips (now quaternion keys), A inside the S07 feet camera, A's fist in MAIN's face close-up,
  the year HUD over A's head, and the f2255 teleport smear (CONSTANT holds; package thinning keeps them).
- HOOK rule (director): the first 2 s are a clear moving push-in onto the slap.
- Re-rendered about 1,150 preview frames in total (2–3 workers; ~14 s/frame per 2-thread worker, ~7 s/frame overall). The whole
  v2 preview was watched start to finish. 2K is 78 MB. The package is 90.4 MB, factory-startup clean, RMSE 0.3–1.6 %, and the
  full-res f2601 renders in 128 s.
- Nothing has been sent to the client. No paid renders, no Tripo credits.

## 04:20 UTC: _v3 pushed (blender/SmootBridge_v203) after the director's v202 review ("much better", two small fixes)
- Stack ground (0:39–0:45): city grid (asphalt streets, pavements, concrete/lawn blocks) plus 3,425 low buildings, keyed on from f2256.
- River clouds: glossy rays see the aqua sky. Re-rendered every river shot plus the stack: 122–193, 999–1021, 1260–1373, 1651–1704,
  2256–2729 (~370 frames, 2 workers, ~40 min). I watched the whole v3 preview. 2K is 78 MB. The package is 90.9 MB,
  factory-startup clean, RMSE 0.6–1.1 %, and the full-res f2551 renders in 101 s.
- Nothing has been sent to the client. No paid renders, no Tripo credits.

## 18:30 UTC Dec 28: _v4 pushed (blender/SmootBridge_v204) for the client credit rule (director message)
- The film has no logo card, end card, white box or title; it ends on MAIN at the stack base with the camera moving.
- Added the CC-BY credit as ONE small line (0.008×H, white 55 %, soft shadow, ~60 px up) over the final shot only, f2730–2820
  (1.5 s). Re-composited preview and 2K from the v3 frames; no re-render was needed. The .blend only gets the v204 output path
  (factory-startup clean).
- Checked against blender/briefs/MASTER_CHECKLIST.md: watched the full preview at 4 fps. Audio peak −6.9 dB, 4 kHz high-pass
  mean −42.4 dB. Open item: the DA KRAS FILMS label on the paint-can prop (an in-scene prop, not a card).
- Nothing has been sent to the client. No paid renders, no Tripo credits.

## Dec 28 (evening): _v5 (blender/SmootBridge_v205) for the client highlight + story-order rules (director message)
- No rings: the heel ring is now MAIN's own outline glowing during "moved to that mark"; the ear ring is removed (the VO never names
  the ear). The chalk fill is now an outline. All outlines fade over 0.3 s.
- Story order: 0:28.4–31.0 is a push-in on MAIN at the railing (the phone shot waits for "google"); the tower-alone shot at 0:37.6
  is replaced by MAIN at the stack base ("and according to the same scale").
- Film rebuilt from the v205 scripts (~55 s). Package 90.9 MB, factory-startup clean, no ring objects; the camera only jumps at
  shot cuts.
- Kept from v4: no end card; one-line CC-BY credit over the final shot.
- Superseded by v206 before its preview was assembled (the director's full audit arrived); v205 keeps the scripts and package only.

## Dec 28 (late): _v6 (blender/SmootBridge_v206), the director's full audit of v203 in one version
- Real Empire State Building (procedural), all flat HUD text removed, bracket removed, plain can label, the journey shot rebuilt
  as MAIN on a 3D city map with the phone and a chain of lying Smoots, MAIN at the stack base at 0:37.5, a proud standing ending
  with the one-line credit over the last 2 s. Plus the v5 rules (no rings, own-outline highlights, story order) and the v4 credit.
- Film rebuilt (~55 s); 1,014 preview frames re-rendered (every frame where the tower, a can, removed text or a changed shot is
  in view), 67 reused from the v5 workers (identical there), the rest from v3.
- Package 90.8 MB, factory-startup clean; the camera only jumps at shot cuts.
- Preview (26.0 MB) and 2K (79.7 MB) assembled from the spliced 1,410 frames (v3 base + 67 v5 + 1,014 v6) with the final mix.
  Watched the whole preview at 4 fps (checks/v6/watch_4fps_page1-5.jpg): every audit item confirmed; credit legible at 2K
  (checks/v6/credit_2K_crop.png).
- Judgement: the 3D lime leg bracket / level line (0:42.75–44.75) and the cyan curb dimension line (0:21–23) are kept (3D, in the
  world; seen by the director in v203 and not flagged).
- Package checks: frames re-rendered from the packed file vs the preview, RMSE 0.85 % (f2101) and 0.84 % (f2751); full-res
  1080×1920 test frame f2101 (journey shot) clean, 485 s (checks/v6). Audio PASS (peak −6.9 dB). DONE; NOT client-approved.
- Report to the director: send_message is refused from this session (elevated_session_untrusted_device); this file is the report.
