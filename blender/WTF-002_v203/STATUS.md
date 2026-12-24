# WTF-002_v203: director review of v202 (one fix); v201 and v202 kept untouched

Director review of v202: FAIL on one point. During "a tiny crack / a giant cockroach / starts crawling / toward you" (≈3.0–7.5 s)
the roach was a tiny speck in a wide, mostly empty crack shot.
Fix:
- Roach #1 now emerges earlier on the same path (keys retimed 240/290/330 → 190/232/262, same points, so the walk cycle and every
  frame after f482 are unchanged): antennae on "a tiny crack" (f227), body out on "giant cockroach".
- The camera goes in close on the crack (f226/f262), then holds just ahead of the roach as it crawls (roach-relative framings at
  f300/f360/f420, lens 36→46): about a quarter of the frame by 4.4 s and about half the frame width by 7 s; then the existing
  pull-out to MAIN's shoulder ("toward you").
- Only f175–547 re-rendered (range 1); ranges 2–4 segments copied from v202 unchanged. Camera ray check: 0 near hits.
- Deliverables: `WTF-002_v203_60fps.blend` (76.6 MB, packed), `WTF-002_v203_preview.mp4` (540×960, 45.17 s incl. 2 s credit end card),
  `WTF-002_v203_2K.mp4` (1440×2560, 87 MB), lossless segments (LFS). Style gate on the full v203 preview: PASS 5/5; audio peak −7.5 dBFS.
  Watched 2.5–8.0 s frame by frame (every 4th preview frame) after assembly.
