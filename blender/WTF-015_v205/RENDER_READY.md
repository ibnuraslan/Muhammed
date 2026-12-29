# RENDER_READY: WTF-015_v204 (split preview render, director protocol)

**Build is final for preview and was built to the client VO from the start** (`blender/director/vo/WTF-015_VO.mp3`, 44.5 s;
transcript `timing/WTF-015_VO.words.json`; "Goodbye" is missing from the transcript and sits at 42.16-42.50 s by silence detection). No retime needed.
Director plan: `blender/director/plans/WTF-015_PLAN.md` (audit PASS, pass 2).

- File: `WTF-015_v204_60fps.blend` (95.1 MB, everything packed incl. the VO; opens with `--factory-startup`, no libraries, no add-ons).
- Total range: **film frames 1-2791 @ 60 fps** (46.5 s: VO 0.00-44.20 s, then the final shot continues to 46.5 s under the one-line credit). The preview renders every
  2nd frame (odd frames) -> **1396 frames @ 30 fps**, 540x960.
- Render a range: `./render_range.sh START END` -> `segments/seg_START_END.mkv` (ffv1 lossless). Push only the .mkv (frames are git-ignored).

| Range | Film frames | Preview frames | Who |
|---|---|---|---|
| 1 | 1-697 | 349 | **this build session (started)** |
| 2 | 699-1395 | 349 | helper |
| 3 | 1397-2093 | 349 | helper |
| 4 | 2095-2791 | 349 | helper |

Expected speed: **~8 s/frame with 4 CPU threads** (measured on the packed file, film frames 1301/1303, factory startup) -> ~47 min per range.
Settings inside the script: Cycles 6 spp + OIDN, bounces 4/2/2/8, no motion blur (hard cuts between sets), persistent data on.
