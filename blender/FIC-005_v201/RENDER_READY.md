# FIC-005 v201: RENDER READY (split preview rendering)

- Build: final, retimed to the client VO (`FIC-005_v201_VO.mp3`, 51.49 s). Packed file: `FIC-005_v201_60fps.blend`
  (216.9 MB, **Git LFS**, build 28: director full audit, animated WOMAN visitor kept, scene end frame 3138; opens with `--factory-startup`, all images packed).
- Note: `segments/*.mkv` are from the earlier build 14 and are SUPERSEDED. The current preview/2K were assembled from build 25–28 frames.
- Film range: **frames 1–3138 @ 60 fps** (52.3 s). The preview renders the **odd frames** (30 fps) at 540×960: 1569 frames.
- Script: `./render_range.sh START END [path/to/blender]` renders the odd frames in START..END with the exact preview settings
  (4 spp + OIDN, bounces 4/2/2, texture limit 1024) and writes the lossless segment `segments/seg_START_END.mkv` (FFV1).
  Push only the .mkv (not the frame PNGs).
- Suggested split (4 equal ranges, ~392 frames each):
  1. 1–785 (**rendering here** in this session)
  2. 787–1569
  3. 1571–2353
  4. 2355–3138
- Expected speed: 5.7–9 s/frame on 4 CPU threads (hall 6–7 s, back-lot fire 8–9 s): ~45–60 min per range.
- Needs Blender 5.2.2 and ffmpeg. Memory peak ~6 GB.
