# ConcreteDrain_v202 (C22): director rework of v201 — build status log

## 18:55 UTC, Dec 23
- Director review of v201 (not acceptable): the VO says "she/her" but MAIN played the homeowner. v202 recasts:
  **WOMAN = the homeowner** (pours, believes, gets the fine; rig from `claude/cast-nl-rigs`, READY), **MAIN = her neighbour**
  (watches her pour and shakes his head, his yard floods next door, swats the mosquitoes, reacts to the fine; target 25–35 %).
- Other director faults to fix: (1) f286–361 grey blob inside the pipe → a readable pipe cross-section filling with
  concrete, outlined; (2) grade too bright/washed out → darker with real blacks (NL-K luma 90–120), rendered natively,
  no preview LUT; (3) MAIN's eyes read as dark glasses/sockets (0:36–0:37) → eye shading + catchlight fix;
  (4) f1141–1261 long empty pipe travel → cut, land on the outfall/pond.
- v201 is left untouched. Full re-render needed (both rigs on screen in most beats).

## 19:20 UTC
- Recast built: WOMAN (cast_nl rig appended, existing IK reused, heights scaled 1.68/1.78 in the shared performance code)
  plays every homeowner beat; MAIN plays the neighbour: insert MCU shaking his head at the pour (f128–169), background of her
  B5–B7 shots, his own flooded yard next door (B13 from f1594, B14, B15 at his grey 2-storey house x=+20.5), a reaction
  MCU at the fine (f2229–2261) and the end two-shot. Estimated MAIN share ≈ 27 %.
- Fixes in: (1) B4 f282–372 now a clean cross-section of her riser + trunk filling with concrete (lime outline), black
  void behind the half pipes lined, overlapping slabs (rendered black) split; (2) grade rendered natively: exposure −0.5,
  S-curve with real blacks (test frames: p2 13, SD 51.7, style 4/5 PASS; luma ≈ 122, the brief's teal sky keeps it at the
  top of 90–120); (3) camera catchlight + face key per actor (eyes read); (4) B10 lands on the outfall/pond, no pipe travel.
- **Full preview render started 19:20** (2 workers × 2 threads, 540×960, 6 spp). ETA ≈ 21:50 UTC.

## 20:20 UTC
- Render pass at ≈ 8 frames/min (2 workers). Watching the pages as they land; fixed and re-queued:
  - MAIN's house next door was never there: every neighbouring 2-storey had been rotated about its import root, so they all
    stood across the street; his yard read as empty grass and sky. His house now stands at x = 15–26 behind him (B13–B15
    re-rendered from f1551).
  - The camera catchlight glinted on the wet concrete in the box/section dive (f247–371) → switched off there (re-queued).
  - The street-water rings blew up into white discs at the close inlet shot (f1551–1599) → removed.
- ETA for the full preview ≈ 22:15 UTC.

## 21:15 UTC
- 718/1228 preview frames rendered (≈ 6 frames/min overall with the re-queues). Pages watched so far: B1–B7 (WOMAN pours,
  MAIN's head-shake insert and background presence), the section, B13–B15 at MAIN's own flooded house next door: clean.
- ETA for the full preview ≈ 22:40 UTC, then the full watch, package, checks and push.

## 22:05 UTC
- Preview: ≈ 1070/1228 frames; last ranges (f247–371 re-render, B16–B17) running. ETA ≈ 22:25 UTC.
- Package built from the final scripts: **89.2 MB** (two rigs pushed it to 120 MB; fixed by deduplicating repeated glTF
  meshes/images, dropping unused Poly Haven LOD leftovers and never-animated face keys, character maps at 2k, prop data maps
  at 512). The package-vs-preview frame comparison runs after the preview completes.

## 23:20 UTC: DONE, pushed for director review (NOT client-approved, nothing sent to the client)
- Full v202 preview rendered (all 1228 frames from the final scripts; the 54 frames that show MAIN's house in the background
  re-rendered after the house fix) and watched start to finish (13 contact pages). Preview + 2K + packed .blend (89.2 MB) pushed.
- Last fixes: f262–281 dark pipe-mouth frames → cut to the cross-section at f265 (2 dark frames remain at f259–261).
- Checks: limb check MAIN 0 / WOMAN 0; grade luma 114.9, p2 10.8, SD 48.9, style 4/5; package vs preview 1.1–3.6/255.
  body_prop_cross: WOMAN's wrists at the barrow grips (known limit 6).
- NATURAL POSTURE RULE checked: no kneeling/low poses in C22. SPLIT RENDERING: not needed for this preview (already fully
  rendered here); `scripts/range_render.py` renders any range from the packed file if the final render is split.
- SEATING RULE (commit 23e87173) checked: no seated frames in C22 (no chairs, sofas or stools; nobody sits).
