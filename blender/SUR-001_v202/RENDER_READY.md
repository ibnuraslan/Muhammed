# RENDER_READY: SUR-001_v201 (split preview render, director protocol)

**Build is final and retimed to the client VO** (`blender/director/vo/SUR-001_VO.mp3`, commit 93d117d9; transcript in
`timing/SUR-001_VO.words.json`, anchors `timing/SUR-001.anchors.json`).

- File: `SUR-001_v201_60fps.blend` (94.7 MB, everything packed incl. the VO; opens with `--factory-startup`, no libraries).
- Total range: **film frames 1–3745 @ 60 fps** (62.4 s; VO 0.00–59.30 s + logo tail). The preview renders every 2nd frame
  (odd frames) → **1873 frames @ 30 fps**, 540×960.
- Render a range: `./render_range.sh START END` → `segments/seg_START_END.mkv` (ffv1 lossless). Only push the .mkv (frames are git-ignored).

| Range | Film frames | Preview frames | Who |
|---|---|---|---|
| 1 | 1–937 | 469 | **this build session (queued after range 2)** |
| 2 | 939–1873 | 468 | **this build session (rendering since 01:34 UTC)**, unless a helper pushes it first |
| 3 | 1875–2809 | 468 | helper |
| 4 | 2811–3745 | 468 | helper |

Expected speed: **~9 s/frame with 4 CPU threads** (measured, film frame 1501) → ~70 min per range on a 4-core container.
Settings inside the script: Cycles 6 spp + OIDN, bounces 4/2/2/8, motion blur 0.5 (start), persistent data on.

**VO MISMATCH (for the director):** the recorded VO ends after "...and he could still move his arms and legs." The script's last two
lines ("The knife had passed straight through his eye and deep into his brain... without taking away his ability to talk, think, or
move.") are **not in the recording**. The film follows the VO as recorded: S17 is a 2.8 s tail (MAIN smiling, the logo on his gown).
If those lines are re-recorded, the plan's S17 is still in the scripts (anchors only).
