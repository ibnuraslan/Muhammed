# FIC-002_v201: RENDER READY (split preview render, director protocol)
- File: `blender/FIC-002_v201/FIC-002_v201_60fps.blend.part0` + `.part1` (+ `.sha256`): the packed 172.6 MB .blend split under
  GitHub's 100 MB limit; `render_range.sh` reassembles it to /tmp and verifies the checksum. Factory-startup clean, retimed to the client VO.
- Script: `bash blender/FIC-002_v201/render_range.sh START END` (odd frames START..END, 540×960, 3 spp + OIDN, no motion blur,
  compositor devices on) → `blender/FIC-002_v201/segments/seg_START_END.mkv` (ffv1, 30 fps). Push only the .mkv.
- Total range: film frames **1–2781** (60 fps), preview = odd frames = **1391 frames** at 30 fps.
- Split into 4 equal ranges (each start odd):
  | Range | Frames | Preview frames | Who |
  |---|---|---|---|
  | 1 | 1–695 | 348 | this session (rendering now) |
  | 2 | 697–1391 | 348 | helper |
  | 3 | 1393–2087 | 348 | helper |
  | 4 | 2089–2781 | 347 | helper |
- Expected speed: ~11 s/frame on 4 CPU threads (one process), ~7–8 s/frame effective with the script's 2 processes
  → ~45 min per range on a 4-core container.
