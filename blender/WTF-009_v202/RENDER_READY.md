# RENDER_READY: WTF-009_v202 (director full audit, Dec 28): split re-render of the CHANGED ranges only

- File: `WTF-009_v202_60fps.blend` (md5 2fd3f50888e02a0141e3420d06ccabcc, 74 MB, all packed incl. the VO and the OLDER rig; factory-startup OK).
- Film frames 1–2014 @ 60 fps; preview = odd frames, 540×960, 30 fps. `./render_range.sh START END` renders the odd frames of one range
  and writes `segments/jpg_START_END.tar` (JPEG frames). **Push only the .tar** (the repo is close to its size quota; no .mkv).
- Unchanged and reused from v201 (checked: v202 renders them identically, mean diff ≈ 2/255): A2 f494–700, A3 f777–866, S6 f1019–1510.

| Job | Ranges (film frames) | Frames | Content | Who |
|---|---|---|---|---|
| 1 | 1–336 | 168 | lab hook (dark hair, exposure) + hero robot / injection | build session |
| 2 | 337–493, then 701–776 | 117 | M1 MAIN at the microscope, P1 + P2 patient clutching his chest | helper |
| 3 | 867–1018, then 1511–1701 | 172 | S5 clinic ring magnet, S7 first half | helper |
| 4 | 1703–2014 | 156 | S7 second half (pointing, ending) | helper |
