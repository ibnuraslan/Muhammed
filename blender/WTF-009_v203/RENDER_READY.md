# RENDER_READY: WTF-009_v203 (director final review of v202, Dec 29): re-render only the changed ranges

- File: `WTF-009_v203_60fps.blend` (md5 b3d2335e9d529e3688069be96f7d4dc4, all packed; factory-startup OK). Film frames 1–2014 @ 60 fps; preview = odd frames, 540×960, 30 fps.
- `./render_range.sh START END` → `segments/jpg_START_END.tar` (JPEG frames). Push only the .tar.
- Ranges to render: P1 387–493 and P2 701–776 (patient: pain face, no grin), CA 1200–1290 and CB 1401–1460 (new clinic cutaways that split
  the robot sequence into ≤2 s beats), S7 1511–1761 and 1763–2014 (fist-pump ending; S7 re-rendered whole because the new keys shift MAIN by ~1 cm).
- Everything else is reused from v202 (its frame tars) and v201 (artery), checked identical (MAIN/camera ≤ 0.3 mm in S5).
