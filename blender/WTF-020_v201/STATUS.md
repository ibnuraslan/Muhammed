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

## 12:12 UTC (T+3:20): preview done, watched
- All segments in: range 1 + 4 + 3 here, range 2 from the helper session. S10 (f1526–1810) re-staged after watching range 4 (the eyes were
  tiny at the right edge and the detached stolons left frame, leaving ~1 s with nothing happening): the camera now tracks the first stolon,
  and the EYES ring/tag sits on its eye. f1527–1809 re-rendered from the final package and spliced losslessly into `seg_1489_1980.mkv`.
- Final 540×960 30 fps preview with VO, SFX and captions: `WTF-020_v201_preview.mp4` (33.0 s film + 2 s end card = 35.0 s);
  2K: `WTF-020_v201_2K.mp4` (1440×2560, 53 MB).
- **Watched:** every rendered preview frame per range (4 × ~248 contact frames), the assembled preview at every 3rd frame with captions, and the
  S10 patch frame by frame.
- Checks: limb/prop 0 hits; style gate on the full preview **PASS 4/5** (saturation 0.35, vivid 25 %, highlights, brightness, teal 57 %;
  contrast 0.142 low); audio peak −6.6 dBFS; deck sky graded to #2CD3D9 (measured 36,215,221 / 34,213,219), macro backdrop ≈ (0,200,218);
  credits only on the end card; logo 31.7–33.0 s; no side gags; SFX only for visible sources (sea, sponge halves landing, wriggle, camera
  moves, tag/counter pops, MAIN's clothes, detach snaps + bubbles, swim swishes).
- Known and accepted (for the director's review):
  - a jar cap enters the bottom edge for ~0.15 s around f101–109;
  - the counter numbers are low-contrast white on light orange, and the "BRANCHES" label under the counter does not show;
  - the S3 glow pulse is subtle;
  - during the detach a stolon passes close to the lens with motion blur for ~4 preview frames (≈ f1745–1752);
  - one caption chunk is a single word ("independently");
  - MAIN's screen share is ≈ 23 % (S1, S6, S9, S12). This is below the plan's 45 % because the lens-pass shots were cut for time.
- Render package: `WTF-020_v201_60fps.blend` (30.9 MB, f1–1980, 1080×1920 60 fps, packed, factory-startup OK). Nothing sent to the client. No paid renders.
