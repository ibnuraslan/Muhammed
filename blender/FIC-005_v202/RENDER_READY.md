# FIC-005 v202: RENDER READY

- Build 31 (director final review, Dec 29), retimed to the client VO (`FIC-005_v202_VO.mp3`, 51.49 s).
- Packed file: `FIC-005_v202_60fps.blend` (220.9 MB, **Git LFS**). It opens with `--factory-startup`, has every image packed, and runs frames **1–3138 @ 60 fps** (52.3 s).
- The fire is a procedural volume (Principled Volume + 4D noise). There is no simulation cache, so nothing outside the .blend is needed.
  Volumes make the back-lot fire frames slower than the hall frames.
- The preview/2K were assembled from local 540×960 renders: the v202 changed frames (1133 odd frames from build 31) plus unchanged
  v201 frames (opening, crate beat, the walk through the door). Exact preview settings: `render_range.sh` (4 spp + OIDN, bounces 4/2/2).
- No segments are pushed for v202 (the repository is close to its size quota).
