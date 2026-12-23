# FortyFruitTree_v201 (C27): build status log

## 17:56 UTC, Dec 22 (T+0:30)
- Director plan done and audited (pass 2): `blender/director/plans/FortyFruitTree_PLAN.md` (18 set-ups, frames 1–2345, VO 39.0 s).
- Grafter (Tripo 01a29ec3, HD v3.5) downloaded: 2.5 M verts, 4K PBR.
- **Tripo auto-rig (mixamo spec) FAILED** (task 01a29ed0, status fail at 17:49). Fallback used: the cast_v2 Blender pipeline from
  `claude/cast-v2-rigs`, with a new colour+geometry part labeller (`scripts/rig/s0_labels.py`, `lab.py`) replacing the Tripo
  parts export. Result: 191 k-vert body, Mixamo skeleton (52 + helper bones), bone-heat skinning (0 unweighted verts),
  real eyes, lip slit cut under the moustache, 22 face keys (blink L/R, brows, smile, visemes A/E/O/M, composites).
- Checks: `checks/grafter_face_sheet.jpg` (all expressions read), `checks/grafter_pose_sheet.jpg` (T-pose, arms up, squat,
  turns, fists: no tears, no melted joints). Hands: Tripo fingers are partly fused, so finger bones come from the main-hand
  template; close-up hand check is pending with the actual grips.
- Next: orchard set + shots, then the preview render. No render timing yet (no s/frame measured).

## 18:05 UTC (T+0:38)  (entry first pushed with a wrong 19:00 label; corrected)
- Set built (`scripts/b1_set.py`): Poly Haven CC0 orchard (island_tree_02 GN instances in 8 rows, 3 depth layers), dense GN ground
  scatter (grass, celandine, dandelion, fern, shrub, bark debris), textured ground, pure-sky HDRIs (noon → late-afternoon mix),
  props (ladder, crates, basket, watering can, trowel), 40 procedural stone-fruit varieties, procedural bark branches.
- Hero tree rotated so the work side is open to the sun; the graft branch sits at chest height in the open.
- Grafter in the scene: IK arms with keyable targets, knife-in-fist grip checked from 4 sides, right-hand pinch solved
  (thumb tip meets index tip within 2.4 mm), mustard tee via the ShirtSwap node.
- Test stills: s/frame at 360×640, 24 spp ≈ 8–10 s (whole orchard + character). Preview estimate not measured yet.
- Now writing the film script (props, cross-section, root cutaway, growth, devices, camera).

## 18:55 UTC (T+1:28)
- Film script complete (`scripts/film*.py`, rebuilds the whole film in ~8 s from `set.blend` + the rig):
  knife T-cut with sap beads, bud-shield pinch insert (thumb + index solved to 2 mm), tape wrap under the thumb, transverse
  cross-section with glowing vein fusion, time-lapse peach/cherry/almond shoots + 3 canopy shoots, 280 fruits in 40 varieties
  under the hero canopy, root cutaway set with a glowing root network, sap pulses, old T-scar loop, logo stamp on the crate,
  devices (compositor outlines/fills by object index, ring pops, dotted arc + Prunus leaf icon, GN "40" counter),
  18 set-ups on one camera with whips / leaf lens-wipes / push-throughs, DOF + motion blur.
- Four test-sheet rounds (54 frames each) fixed: hidden-before-first-key visibility bug, sun from behind (faces dark),
  macro hands blocking the lens (re-staged knife/pinch/tape from the tip side, f/9 on macros), S15 landing between fruits.
- Grade measured on the latest test frames (NL-K): luma 124–127 (one stop down applied after, target 90–120), p2 8,
  p98 208, SD 50–54, colourfulness 42–43, HSV S 0.40. Final numbers will be taken on the preview.
- **Preview render started 18:54**: 540×960, every 2nd frame (30 fps), 6 spp + OIDN, motion blur.
  Measured 11 s/frame at 4 threads; 1173 frames → **ETA ≈ 22:30 UTC**. Then: watch every page, checks, fixes.

## 20:00 UTC (T+2:33)
- Preview pass 1 (started 19:03) reached 223/1173 frames at 28.1 s/frame per worker (2 workers × 2 threads = 14.3 s/frame).
  Watching those frames found faults, so it was stopped and restarted after fixes:
  - S01 end: the knife hand retracted toward the lens (giant blurred fingers, ~8 frames) → now retracts toward him, out of frame top.
  - S02: the pull-back passed through the plum branch (1 black frame + a lime smear) → routed over/clear of the branch.
  - S03: pinch hand filled ~45% of the frame → wider framing; the whole hand + arm-to-edge now reads cleanly.
  - S10: lime speckle on motion-blurred fruit outlines → coverage threshold on the index masks; peach outline replaced by a 3D ring.
  - S12: an almond swept past the lens on the branch ride → camera path moved clear.
  - Fruit close-ups (S09/S10/S15/S16) to f/8–f/11 (the earlier f/5.6 left the fruit soft).
- **Preview pass 2 started 20:00**, same settings (540×960, 30 fps, 6 spp + OIDN, motion blur). Measured 14.3 s/frame →
  **ETA ≈ 00:40 UTC**. Package trial: 71 MB packed (JPEG recompression of non-alpha textures, debris decimation).
- SFX: 68 CC0 Freesound cues on visible actions (knife, tape, whips, pops, rustles, root/vein shimmer, palm pat) + a low leaf bed.

## 20:57 UTC (T+3:30)
- Pass 2: 234/1173 frames (film frames 1–~235 and 1173–~1407), 28.7 s/frame per worker → 14.3 s/frame overall, **ETA ≈ 00:40 UTC**.
- Watched every pass-2 frame so far (contact pages): the S01 hook (knife scoring the T, sap, lime outline) is clean; the hand now
  leaves upward; the S02 pull-back passes the plums cleanly; S03 pinch shows the whole hand placing the bud (pink outline);
  S10 almond / peach ring / plum outline clean (no speckle); S11 canopy burst with the Grafter looking up; S12 branch ride clear.
- Open notes: S03 bud is small in frame (the hand carries the beat); S11 face holds ~1.6 s with little expression change.

## 21:10 UTC: director notes (S11 face hold, S03 bud size) fixed
- S11 (f1259–1357): face beats every 14–18 f (hopeful → aha brow raise → awe, eyes wide + jaw open → awe smile → knowing →
  aha → warm), blinks f1298/f1340, head tilts alternating ±3–4° on keys about every 25 f. Checked on test frames.
- S03 (f185–255): camera ~25% closer (78 mm); the bud + pink outline now read, the hand still places it.
- Re-rendering only f185–255 and f1201–1399 (body keys interpolate into the neighbouring shots), spliced into pass 2.
  Pass-2 ETA moves to ≈01:15 UTC. (A direct reply to the director session was refused by the platform, so it is logged here.)

## 22:00 UTC (T+4:33)
- Pass 2 had reached 397/1173 frames (film 1–397, 1173–1567). Recent rate with the parallel range re-render: 48 s/frame per
  worker; without it 28.7 s/frame per worker = 14.3 s/frame overall.
- Watched the new frames (film 237–397 and 1409–1567). Faults found and fixed:
  - S12 f1372–1525: the trunk sap pulses read as straight glowing sticks off the bark → trunk pulses removed (branch pulses
    stay on the bark); the trunk highlight is now a 3D cyan ring round the trunk at f1478–1522 (index-pass outlines on the tree
    instance never showed). Same for the S14 tree beat (lime ring f1680–1716).
  - S03 f256–336 (peach tree): grey blurred blob bottom-left and blotchy lime fills on small peaches → camera raised, one lime
    ring on a single peach instead.
- Director notes (S11 face hold, S03 bud size): fixed and spliced in (f185–255, f1201–1357 re-rendered).
- Workers restarted at 22:00 on the fixed file; they skip finished frames, and f257–335 + f1359–1525 were cleared to re-render.
  283/1173 frames valid now. 890 left × 14.3 s → **ETA ≈ 01:35 UTC**.

## 23:02 UTC (T+5:35)
- **Lost ~1 h**: the container was reclaimed at ~22:05 (the session went idle when the background wait job hit its 2 h limit),
  so both render workers died after 20 frames. Container rebooted 23:01; workers relaunched at 23:01 (they resume, finished
  frames are kept) and a background keep-alive wait task now runs continuously.
- 303/1173 frames valid. Rate 27.5 s/frame per worker → 13.8 s/frame overall. 870 left → **ETA ≈ 02:25 UTC**.
- Watched the 20 new frames (S03 peach-tree view f257–277 with the new single-peach ring, S12 start f1359–1375): clean.

## 23:23 UTC: partial preview for the director (requested "client wants to see it now")
- `review/partial_now.mp4`: every pass-2 frame rendered so far, in film order, gaps skipped: film f1–429 (S01–S04 start),
  f1173–1461 (S10–S12), f1527–1579 (S13 start) = 387 frames, 12.9 s, 540×960 30 fps, with the VO+SFX mix slice and
  the fixed-style captions for each run (sync holds inside each run; the cuts between runs are gaps, not edits).
- Not a delivery: not yet watched as one film, S05–S09 and S13 end–S18 still rendering (ETA ≈ 02:25 UTC). Render keeps running.

## 00:05 UTC (T+6:38)
- Workers alive since 23:01 (keep-alive task running). Rate 25.2 s/frame per worker → 12.6 s/frame overall.
- Watched the 199 frames rendered since 23:22 (S04 end, S05 tape, S06 cross-section, S12 trunk ring, S13 roots, S14 start).
  Faults found and fixed:
  - Leaf lens-wipes (S03 f185, S05 f462, S11 f1259, S14 f1722, S15 f1789, S17 f2013) rendered as a translucent ghost
    (double exposure) → all converted to blurred whips.
  - S13→S14 f1650–1673: root pulses rose above ground as white streaks in front of the trunk → stop at ground, hidden at f1656.
  - S14 f1700–1745: branches crossed the lens + a flat lime ring floating edge-on → camera re-routed clear, ring removed.
  - S06 vein fusion checked at f615/630/660/700: the cambium ring + radial fusion lines glow as planned (no change).
- Workers restarted 00:05 on the fixed file; 113 affected frames cleared. 498/1173 valid, 675 left → **ETA ≈ 02:30 UTC**.

## 01:01 UTC (T+7:34)
- Container restarted at 00:41 (not an idle reclaim); workers + keep-alive relaunched 00:41, all frames on disk verified intact.
- Rate 23.5 s/frame per worker → 11.7 s/frame overall.
- Watched the 255 frames rendered since 00:05 (S03/S05 whips, S05 tape, S06 cross-section, S07 shoot growth + outline, S08 start,
  S13 roots, S14, S15 fruit landings). Fixed: S14 crane still grazed branches and the awe close-up sat under his chin (eyes hidden)
  → crane moved to his left clear of the plum branch, face camera raised (eyes + awe now read). S14 (f1673–1789) re-rendering.
- Workers restarted 01:01 on the fixed file. 702/1173 valid, 471 left × 11.7 s → **ETA ≈ 02:35 UTC**.

## 01:57 UTC (T+8:30)
- 867 frames had rendered by 01:52 (rate in this stretch 37.2 s/frame per worker → 18.6 s/frame overall; S08–S09 and S15–S16
  are the heaviest shots).
- Watched the 165 new frames (S07 shoot + outline, S08 face CU + cuts, S14 crane + awe face, S15 fruit landings). Fixed:
  - S08 f941–1006: the macro cameras sat in his forearm's path (giant blurred arm for several frames) and the lime cut-rings
    blew up to frame size → re-staged as a side medium (his hand, knife and branch read clearly), rings made smaller.
  - S14: the climb still grazed a branch at the start, and the f1722 vertical whip read as a ghost → climb routed up his left,
    f1722 is now a continuous move; camera checked ≥ 0.40 m from every bone through f1722–1750.
  - S14 awe face now reads (eyes visible, mouth open, then a smile).
- Workers restarted 01:56; f939–1007 and f1673–1789 cleared. 787/1173 valid, 386 left → **ETA ≈ 03:45 UTC**.

## 02:55 UTC (T+9:28)
- Container restarted again at 02:42 (workers + keep-alive relaunched at 02:42; frames verified intact).
- 988 frames had rendered by 02:52; recent rate 32.8 s/frame per worker (≈16.4 s/frame overall).
- Watched the 201 new frames (S08 side-medium cuts: clean; S09 cherry growth + red outline: clean; S14 awe face: reads;
  S16 fork ring + cupping hand: reads, the forearm mark is leaf shadow; S17 start). Faults found and fixed:
  - **Root cause of the "ghost" frames** at whips and set jumps (f1259, 1675, 1722 …): the motion-blur window straddled the
    camera jump. Camera keys are now held (constant) on the frame before every jump and motion blur samples from the frame
    start, so no frame mixes both sides of a jump. Verified at f1525/1527 and f1673/1675.
  - S09 pinch hand too large → same wider macro as S03.
- Workers restarted 02:55 on the fixed file; ±3 frames around all 25 camera jumps + f1005–1051 cleared (99 frames).
  900/1173 valid, 273 left × ~16 s → **ETA ≈ 04:10 UTC**.

## 03:55 UTC (T+10:28)
- 1149 frames had rendered by 03:47 (rate 24.9 s/frame per worker). Watched the 249 new ones: transitions are clean now (no
  ghost frames), S08 side-medium cuts, S09 cherries, S10–S11, S13 roots, S14 awe face, S15 fruit track, S16 fork + cupping
  hand, S17 profile: all read.
- **S18 (payoff) re-staged**: in the orbit he was hidden behind the trunk's leaning stems, the "40" counter was above the
  frame and the palm-on-trunk ending was lost in branches → he now stands clear in front of the loaded tree, the orbit runs on
  the open side, the counter (camera-facing) counts 1→40 beside him, he presents the tree on "40", then looks up with a
  proud smile while the camera rises into the fruit (the palm/scar loop is dropped, simplify rule). The crate with the
  DA KRAS FILMS stamp is in the foreground of the opening orbit (f2161–~2240, ≈1.3–1.5 s readable).
- Grade measured on the 1078 finished frames (every 3rd): luma mean 91.8 / median 84 (target 90–120), p2 5.6 (8–25),
  p98 194, SD 53 (≥48), colourfulness 51 (38–70), HSV S 0.54 (0.30–0.48). Slightly dark median and slightly saturated; the
  preview reflects the .blend exactly (no separate post grade).
- SFX cues updated to the final staging (whips replace the leaf wipes, no palm pat). Workers restarted 03:53 for S18 only
  (95 frames) → **ETA ≈ 04:20 UTC**; checks (clip_scan, limb_check_film) running at low priority.

## 04:45 UTC (T+11:18): preview complete, package pushed (director review pending)
- All 1173 preview frames rendered (last at 04:16). Watched the assembled preview end to end (14 contact pages, every frame,
  with captions): every VO phrase has its picture, transitions clean, S18 payoff reads ("40" counter, present gesture, logo crate).
- Checks: cast-rig arm check 0 hits; clip_scan flags are false positives on this rig (hand-to-head/neck/foot ≥ 0.20 m);
  pipeline limb_check/body_prop_cross select MPFB rigs only (not applicable); style_check PASS 4/5; grade luma 92 mean /
  86 median, p2 4.6, p98 195, SD 55, colourfulness 51, S 0.55.
- Package: `FortyFruitTree_v201_60fps.blend` 71 MB packed (factory-startup load OK, frames 1–2345, VO packed, no libs),
  re-render vs preview RMSE 1.2–4.2 %; final-settings frame 1301 = **7 min 07 s** on 4 CPU cores (clean).
  `FortyFruitTree_v201_preview.mp4` (540×960 30 fps, VO + SFX + captions), `FortyFruitTree_v201_2K.mp4` (85 MB).
- Known limits listed in README.md. Status: ON HOLD until the director reviews. Nothing sent to the client.
