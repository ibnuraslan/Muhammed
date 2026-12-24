# WTF-020_v201 "One Worm, 500 Branches": build status log
Branch `claude/wtf-020-v201`. Nothing has been sent to the client. No paid renders.

## 09:25 UTC Dec 24 (T+0:35)
- Read CLAUDE.md, LESSONS_LEARNED, the sheet brief, the batch3_nl cast brief (split rendering protocol).
- VO transcribed (faster-whisper small.en): 100 words, 0.00–32.06 s, matches the script word for word. Built to the VO from the start.
- Director plan (fast) written + self-audited PASS: `blender/director/plans/WTF-020_PLAN.md`.
- Build (`scripts/build.py`, `worm.py`, `camera.py`; rebuild ≈ 20 s): bright boat deck (aqua cloudless sky, teal sea, Poly Haven CC0 table,
  lifebuoy, barrel, life jacket, knife on the tray, sea marker), MAIN = the marine biologist (stands, palms on the table, no grips, no
  kneeling, no crossed arms), lumpy demosponge in two pre-cut halves that topple open on the tray (cut faces show the worm canals).
  Macro cut face (displaced canals from a rasterised tree mask), procedural worm tree (239 curve segments, 44 wriggling tails, segment
  rings, glow pulse tips → head, regrowth along the tunnels), head with palps/antennae/4 eyes, lengthwise-cut gut fork (open half tube,
  glowing gut splitting with the body), counter 1→500+, three stolons that swell, grow eyes, detach and swim off. Tags: ONE HEAD, GUT, EYES.
- Plan deviations (time budget): hard cuts between shots (as in the WTF-005 pattern) instead of the lens pass / 180° roll; no seawater
  dish (no glass/transmission cost); the "roots" beat is a top-down with the head at the top instead of a rolling camera + line-art tree.
- Motion proxy (216 px, every 6th frame) watched; fixed: upright knife blocking the lens, flat slab (mask image not packed), halves
  showing their outsides (material index reset), headless crane at the end of S1, empty upper half in S2, empty tunnels tinted like
  the worm, arms spread wide, tiny stolon eyes, near-empty S11.
- Package `WTF-020_v201_60fps.blend` (30.9 MB, frames 1–1980, factory-startup check OK, all packed). `RENDER_READY.md` written.
  Measured 9–12 s/frame at 540×960 8 spp. Range 1 rendering here.

## 10:25 UTC (T+1:35)
- Limb / prop check on the package (every 6th frame, 330 frames; arms vs torso/legs/other arm, body vs tray, sponge halves, table): **0 hits** (`checks/limb_Main.json`).
- Range 1 (f1–495) rendered here (~10 s/frame) and pushed: `segments/seg_1_495.mkv`; **watched all 248 preview frames**: clean
  (note: a jar cap enters the bottom edge for ~0.15 s around f101–109; the glow pulse in S3 is subtle).
- Style gate on raw frames: deck 3/5, macro 1–3/5 (pale cream cut face) → per-shot grade at assembly (macro stronger, deck milder to keep skin).
- The director's helpers had not appeared, so one helper session renders range 2 (f497–991); a second helper start was refused by a
  session limit, so range 4 (f1489–1980, started 10:13) and then range 3 (f993–1487) render here. ETA all segments ≈ 11:50 UTC.
