# ESC-005_v201 "One Year's Airline Passengers in One Line": build status log

## 20:20 UTC, Dec 23 (T+0:15)
- Read CLAUDE.md, LESSONS_LEARNED, PRODUCTION_RULES, STYLE_ANIMATED, sheet_dec23 BRIEF + SCRIPTS (ESC-005), batch3_nl CAST_AND_BRIEF.
- Director plan written and audited (pass 2 = PASS): `blender/director/plans/ESC005_OneLine_PLAN.md` (31 beats, f1–4270, MAIN ≈85%).
  Corrected by the build session: MAIN keeps his fixed costume (mustard tee, off-white chinos), not the orange tee the plan proposed.
- No VO yet: timed from the script (TIMING.md). Retime when ESC-005_VO.mp3 lands.
- Blender 5.2.2 installed in the container. MAIN rig extracted from the packed C27 file (animation/constraints cleared, recentred).
  WOMAN/OLDER/SECOND rigs (cast-nl-rigs, READY) fetched for the queue crowd as baked, posed, recoloured instances.
- Assets fetched: Sketchfab CC-BY (airliner, Earth, sailboat, bicycle, conveyor, 3 suitcases, stroller) + Poly Haven CC0
  (marble, floor tiles, plaster, 2 potted plants, trash can, armchair, sky HDRI).
- Next: set + crowd + counters, then the film script. No render timing measured yet.

## 20:45 UTC (T+0:40)
- Rig work: MAIN extracted with his helper constraints (twist/shoulder/arm-swing) kept; new planted-foot leg IK
  (`scripts/main_char.py`): feet locked in stance (max 4.5 mm drift measured over a 3 m walk), knee pole angles solved per leg
  (L 135°, R 0°), turn-on-the-spot with two steps (no slide-turns), treadmill walk for the turning globe (globe spin matched
  to the stance speed, 0.88 m/s). DA KRAS FILMS printed on his chest (UV projected from the rest pose, moves with the shirt).
- Crowd: 27 baked static variants of WOMAN/OLDER/SECOND (2 poses × 3 shirt colours, near + far LOD), instanced with
  Geometry Nodes along the queue path (312 near in the hall, 3,600+ far to the horizon, near-LOD again at the tail).
  Five more RIGGED passengers (cast_nl) step up one slot per second and walk through the arch (crossings f1264–1504).
- Set (`scripts/set.py`): bright teal terrazzo hall, glass wall onto the apron, checkpoint (arch with pass light, x-ray belts
  + trays, flap barrier, green button), counter tower (double-sided), stanchion serpentine, open hangar doors, road + verge
  + trees to the horizon, 100-gate concourse, globe stage (CC-BY Earth) with its own gradient sky.
- Film (`scripts/film.py` → `acting.py` → `camera.py`, rebuilds in ~1 min): 31 beats from the plan, one camera in
  8 PCHIP segments, joins hidden in fast pans to sky (max pan 30°/frame), counters as flap-spin text states.
- Blocking pass rendering now (216 px wide, every 10th frame, ~5 s/frame/worker, 2 workers): ETA ≈ 21:10 UTC.

## 21:30 UTC (T+1:25)
- Blocking pass (216 px, every 10th frame) watched as contact sheets; faults found and fixed in the scripts:
  - every rotated stanchion belt was misplaced (box() applied its location into the mesh, so rotations pivoted on the world
    origin) → orange belts crossing the hall near the lens; fixed in set.py.
  - globe stage rendered black: the glTF importer's own "Earth" node was re-parented instead of my root, so the planet stayed
    8.5 km wide around the camera; the Earth material was also fully metallic → fixed (root by stored name, metallic 0).
  - B07 fly-out skimmed past MAIN's head → camera rises above him first.
  - B02/B03: tower pole filled half the frame, MAIN on the edge; B03 seen from behind with the point reading as a fist →
    re-staged: MAIN turns to present and points at the arch with his left hand, camera in front.
  - B04 tower beat was a near-empty wall frame → closer, the 5,000,000,000+ panel now reads.
  - concourse dolly passed through a gate queue → camera kept outside the queues (x ≥ CX+5).
  - roadside trees were primitive cones → CC-BY oak (Sketchfab, massive-graphisme) + crop-field patches; coplanar fields
    rendered black → each field on its own height.
  - globe clutter: fewer trail rings, smaller badges, the plane leaves before the close push (it filled the lens at f3841).
  - final shot: closer, MAIN and the arch both in frame.
- Spot checks at 540 px OK (hook tower + full DA KRAS FILMS plaque, point at the arch, fly-back fields, last passenger).
- Captions (64 chunks, fixed style, script-timed) and the SFX library (21 CC0 Freesound clips) are ready.
- **Full preview render started 21:30**: 540×960, odd frames (30 fps), 8 spp + OIDN, 2 workers × 2 threads.
  Measured ~16 s/frame per process at 4 threads (interiors), ~4 s on the fly-back → ETA ≈ 03:30–04:30 UTC.

## 22:05 UTC (T+2:00)
- Style gate failed on the blocking frames (S 0.18, vivid 0.07, contrast 0.148; NL-K luma 154, p2 57, SD 39): neutral white
  walls and a pale floor. Fixed with colour from the set, not global saturation: teal plaster walls, warm sand terrazzo,
  AgX Medium High Contrast, exposure −1.0, C27's NL-K compositor grade (S-curve with a black point, sat 1.15, vignette).
  20 test frames across the film: **style_check PASS 5/5** (S 0.40, vivid 0.34, contrast 0.197); NL-K p2 21, p98 207,
  SD 48.8, colourfulness 66, S 0.43 (luma 137 at −0.85 before the last −0.15 step).
- Render cost profiled: scene evaluation is <1 s/frame; path tracing dominates. 5 spp + OIDN with decorative emitters
  unsampled looks the same as 8 spp and is ~35 % faster.
- **Preview restarted 22:05** (540×960, odd frames, 5 spp, 2 workers × 2 threads, ~19 s/frame/worker) → ETA ≈ 03:40 UTC.
  Watching pages as they complete; faults go into one batched re-render of the changed ranges.

## 23:00 UTC (T+2:55): to the director
- New rules (CAST_AND_BRIEF 2369d772) read. SEATING / NATURAL POSTURE: this film has no seated or kneeling poses (the hall
  armchairs are empty props), so nothing changes.
- Deadline (~3 h): the 540×960 preview is path-tracing bound at ~10 s/frame total (measured; faster bounce settings darken the
  faces and save only 27 %, so they are not used). A full 30 fps pass needs ~6 h more. Plan: every 4th frame first → a
  complete 15 fps review cut in ≈2.5–3 h (with captions + SFX), then the fill to 30 fps for the deliverable.
- Preview fixes made while watching: hook now opens close on MAIN's face + chest logo and pulls back to the jet; the
  generations walk follows MAIN (face to the lens while the six numbered stands rise behind him; floor slots added);
  the flap barrier stays open to the end (the gate never stops).

## 23:40 UTC: VO retime + split rendering
- VO (93d117d9) fetched and transcribed (faster-whisper small.en): **184/184 words match the script** (only "2.5" is split
  into two tokens by the transcriber). VO 60.53 s, speech 0.00–60.16 s.
- Retimed with `pipeline/retime_to_vo.py` on 21 anchors (sentence starts + the key beats: 5 billion, 2.5 million km, the
  button press, 160 years, 100 gates, walk/cycle/sail/fly, "reaching security"); anchors in `ESC-005_v201.anchors.json`.
  Local speed 0.69–1.35× wherever a character moves (the 1.43–1.47× stretch is the camera-only fly-back with MAIN
  standing). Camera segment joins forced CONSTANT so every join stays a one-frame hidden cut after the warp.
  New range **1–3647**. Captions rebuilt from the VO words (64 chunks); SFX cues mapped through the same anchors.
- Split rendering per CAST_AND_BRIEF d05f9ff1: packed build pushed as `pack/…part_00..02` (+ sha256), `render_range.sh`,
  `RENDER_READY.md`. Packed file checked with --factory-startup (8 test frames across the film, all assets present).
- This session renders **range 1 (f1–911)** now: 10.8 s/frame → ETA ≈ 00:55 UTC. Hand/limb check (all 6 rigs, every
  10th frame) running alongside.
- Package size: 250 MB packed (4 full cast rigs with face keys + baked crowd). Getting under 95 MB would need geometry
  decimation, i.e. a file different from the one being watched, so the delivered .blend will go up as one Git LFS file
  instead (LFS is set up in this repo). Flagged for the director.

## 00:15 UTC
- Hand/limb check (6 rigs, every 10th frame, then every 2nd frame on the hit ranges): 3 contacts on MAIN found and fixed
  (hands overlapping in the "close together" gesture; right hand clipping the green button rim on the approach; forearm
  through the concourse pedestal on the release). Re-check of 600–760, 1000–1100, 2190–2290 every 2nd frame: **0 hits**.
  Pack v2 pushed (sha256 018314ea…); only film ranges 611–741, 1025–1111, 2195–2261 differ from pack v1 and this session
  re-renders those itself.
- Range 1 (f1–911): 160/456 frames, 10.8–11.7 s/frame → ETA ≈ 01:08 UTC. Watched f1–313 (every frame): clean.
- No helper segments on the branch yet. If none have landed by ≈ 01:10 this session starts range 2 itself.

## 01:05 UTC
- Watching range 1 (f1–581 seen) found a real fault: MAIN's arm IK influence ramped linearly across long gaps between
  gestures, so his arms slowly rose outward toward poses keyed for later beats (seen at f451–461 from the top-down crane;
  the same ramp ran under f1–620 and f2255–3570). Fixed in acting.py (influence held across gaps, 12-frame ease-in);
  spot renders at f455, f2601, f3301 show the arms correct. Also raised three camera keys in B04 (counter panel now
  dominates its frame; MAIN no longer at the bottom edge).
- **Pack v3 pushed** (sha256 ce85b541…); RENDER_READY.md says every range must come from v3. Range 1 restarted from v3
  (≈ 82 min → ≈ 02:30 UTC). No helper segments on the branch so far.
- Honest deadline note: if no helper renders ranges 2–4, one machine needs ≈ 5.5 h more for the full 30 fps preview.

## 02:30 UTC
- Range 1 from v3 finished 02:14 (456 frames) and watched start to finish. Notes: hall, queue, crane and globe beats
  clean; the arms are fixed. **Fault: the outdoor road shot (f761–827)**: black oak trees (transparent bounce limit),
  apron blown out to flat white, neon grass.
- Fixed as pack v4 (`scripts/fix_outdoor.py` on v3; Poly Haven CC0 concrete_pavement and grass_ground, transparent
  bounces 64 in both the farm file and the preview script). Test renders of f781/f811 from the packed v4 under
  factory-startup: trees green, apron reads as concrete slabs, grass natural.
- Range 2 restarted from v4 (≈ 80 min). Range 1 frames that see outdoors (glass wall included) are being identified by
  raycast and will be re-rendered from v4.
- Deadline: the 03:07 UTC target will be missed. With one machine, ranges 2–4 plus the range 1 fixes need ≈ 4.5 h more.
  No helper segments on the branch.

## 03:10 UTC
- Range 2 (v4): 150/456 frames, watched f913–1211. Globe beat, green-button press and walk-through clean. Found the
  camera grazing the arch's left leg at f1083–1113 (white slab up to 60 % of the frame for 0.4 s) → pack v5 (camera
  dolly-back on f1073–1123 only; tests at f1081–1109 show the arch reading as an arch, the woman in green visible).
  Those 26 frames are re-rendering from v5 now.
- SFX cues and the VO+SFX mix regenerated from the final film (54 MAIN steps, 5 crossings).
- Queue on this machine: range 2 → range 1 (v4/v5, all of it: 346/456 frames see the outdoors through the glass) →
  range 3 → range 4. ETA for all frames ≈ 07:30 UTC unless helpers push segments. 03:07 target missed.

## 03:45 UTC
- Range 2: 330/456 frames, watched f913–1523. The v5 arch fix is spliced and joins cleanly. Found a second near-graze:
  the camera skimming the x-ray housing top at f1347–1365 → pack v6 (camera dolly-back + lift on f1337–1377 only;
  tests show the housing reading as a machine with the hall around it). Those 21 frames are re-rendering from v6.
- Rest of f1211–1523 clean (walk-throughs, generations tower board counting up, MAIN looking up at it).
- Queue unchanged: range 2 → range 1 → range 3 → range 4 on this machine; no helper segments on the branch.

## 04:10 UTC
- **Range 2 (f913–1823) finished and watched every frame**: 456 frames, segment `seg_913_1823.mkv` (local, 160+ MB, too
  big for a plain git file; this session assembles). Includes the v5 arch and v6 x-ray camera fixes (joins clean).
  Notes: f1549–1625 MAIN stands still ≈ 2.5 s in front of the queue (VO beat, no fault); the generations walk
  f1647–1823 is clean.
- Range 1 re-render from v6 started 04:10 (≈ 85 min → ≈ 05:35). Then range 3, range 4 (≈ 85 min each) unless a
  helper pushes them. Full preview ETA ≈ 08:30 UTC, then assembly + watch + 2K.

## 04:35 UTC
- Near-geometry scan of ranges 3–4 (before rendering) found 2 faults, both fixed in pack v7 and verified by test renders:
  camera crossing the hall doorway at the top trim (f2467) and the jet token sweeping across the lens (f3285–3293).
- Range 1 re-render from v6: in progress (unaffected by v7). Ranges 3–4 will render from v7.

## 05:45 UTC
- **Range 1 (f1–911) re-rendered from v6 and watched every frame**: outdoor road shot fixed (green oaks, concrete apron,
  natural grass), hall/crane/queue/globe beats clean. A stale lock from the relay restart had skipped f395; rendered and
  `render_range.sh` now clears stale locks on resume. Segment `seg_1_911.mkv` done.
- Ranges 1 and 2 are done (912 of 1824 preview frames). Range 3 (v7) started 05:43 → ≈ 07:10; range 4 → ≈ 08:40.
  No helper segments on the branch. Then assembly with VO/SFX/captions, a full watch, and the 2K.

## 06:15 UTC
- Half preview (ranges 1–2, 30.4 s) assembled with VO, SFX and captions and checked from the MP4: captions readable and on
  the beats (button press on "now open just", one passenger per second on "one security gate", year counter on
  "keep running for… more than 160 years").
- Range 3 (v7) at 205/456, watched f1825–2210. One staging fault: MAIN's open palm sat on the belt line behind him and
  read as gripping the rope (f2093–2168) → pack v8 (hand target lifted 0.14 m on f2083–2177), verified by test renders;
  those 48 frames are re-rendering from v8 now.
- ETA: range 3 ≈ 07:20, range 4 ≈ 08:50, then assembly, full watch, 2K.

## 07:05 UTC
- **Range 3 (f1825–2735) finished and watched every frame** (456 frames, includes the v8 palm fix; joins clean):
  generations walk, sign 6 beat, concourse button, 100-gate corridor, fly-out to the road (doorway fix in), the tail
  with the WAIT board counting to 1.5 years. Segment `seg_1825_2735.mkv` done.
- 3 of 4 ranges done (1368 / 1824 preview frames). Range 4 (v8) started 07:04 → ≈ 08:35, then assembly, full watch
  from the final MP4, 2K, packaging. No helper segments arrived.

## 08:00 UTC
- Range 4 watched f2737–3329 as it rendered. Fault: on the globe the jet token (orbit 1.5 m above a 6 m globe) was huge,
  its wing sweeping across MAIN and the lens → pack v9 (jet scaled to 0.35; tests at f3161/f3229 show a small airliner
  circling the globe). Range 4 frames ≥ 3131 deleted and re-rendering from v9 (≈ 50 min → ≈ 08:50).
- Checks on v8: clip_scan: 0 hand-into-other-character and 0 hand-into-clothes hits over the whole film (its "self"
  category flags every frame even at rest, because it is built for MPFB rigs and does not fit these Mixamo meshes; self
  contact is covered by rig_limb_check: 0 hits). body_prop_cross running per area.

## 08:55 UTC
- Range 4 finished from v9 and was watched; the finale (f3377–3647) had two faults: MAIN's left leg stuck straight out
  behind him (stray globe keys on his foot IK target, left by the VO retime) and MAIN drifting off the left edge for
  ≈ 2 s while the woman walks through the arch. An IK-reach scan of every rig/frame found one more stray (the woman's
  feet, f2545–2555). All fixed in pack v10, verified by test renders (MAIN standing naturally, in frame, closing point).
- body_prop_cross, checkpoint area f1001–1449 (arch, flaps, x-ray, conveyors, trays): 0 crossings; other areas running.
- Re-rendering f2545–2555 and f3377–3647 from v10 (≈ 30 min), then assembly, full watch from the MP4, 2K, packaging.

## 10:15 UTC: delivered to the branch (nothing sent to the client)
- All four ranges re-rendered with every fix (packs v3–v11); the final preview MP4 (540 × 960, 30 fps, VO + SFX +
  captions, 60.8 s) assembled from the lossless segments and **watched start to finish**; 2K (1440 × 2560) 88 MB.
- Late finds fixed in v10/v11: stray retime keys (MAIN's left leg stuck out behind him f3379–3537; the woman's feet and
  root f2545–2555), finale framing (MAIN kept in frame), fingertips in the button domes.
- Checks on v11: style_check PASS 5/5, rig_limb_check 0, body_prop_cross 0 after the fix, clip_scan 0 (other/clothes),
  IK reach 0, key spikes 0, Scene Time 0. Render check PASS (f1/f1824/f3647 at 1080 × 1920: 266/320/284 s on CPU).
- Known limit: the .blend is ≈ 250 MB (above the 95 MB guidance), delivered as 3 × 90 MB parts + checksum.

## 10:30 UTC
- Director rule messages from 02:38/02:51 UTC were delivered to this session only at 10:12. Checked: no outlines (OK),
  hook is a moving 3D shot on MAIN (OK). Fixed without re-render: credit line moved to a 2 s end card (MP4s now 62.8 s),
  audio peak −5.2 → −6.6 dB (SFX ≈ 7 dB under VO, bed −44 dB RMS). **Not met: aqua no-cloud sky** (cloudy HDRI); needs
  a full re-render + full watch (≈ 7–8 h on this machine); waiting for a go-ahead.
