# RENDER_READY: ESC-004_v205 (split preview render, director protocol of Dec 24)

- File: `ESC-004_v205_60fps.blend` (38.9 MB, everything packed incl. the VO; opens with factory startup). Timed to the client VO.
- **Total frame range: 1 – 6037** (60 fps). The preview renders every odd frame (30 fps): 3019 frames.
- Command (run in `blender/ESC-004_v205/`): `./render_range.sh START END` → `segments/seg_START_END.mkv` (lossless FFV1).
  Settings are fixed inside `scripts/render_range.py`: 540×960, 4 spp + OIDN, bounces 3/2/2, transparent 8, no motion blur.

| Range | START | END | odd frames | who |
|---|---|---|---|---|
| 1 | 1 | 1510 | 755 | this session (ESC-004 build) |
| 2 | 1511 | 3020 | 755 | helper |
| 3 | 3021 | 4530 | 755 | helper |
| 4 | 4531 | 6037 | 754 | helper |

- Expected cost on a 4-core cloud CPU: ~5 s/frame with the 2×2 split in the script → ~63 min per range.
- Push only `segments/seg_START_END.mkv` (not the PNG frames) to branch `claude/esc-004-v201 (this film keeps its branch)`.

## v202 patch ranges (rendered by this session, 30 fps)
445–1139, 1245–1591, 2523–3135, 4143–4509, 4951–5701. Everything else reuses the v201 segments (`../ESC-004_v201/segments`).

## v203 patch ranges (this session, 30 fps)
179–377, 521–1657, 2359–2452, 2559–4143, 4639–5075, 5279–5700. Base: v201 + v202 segments.

## v204 patch ranges (30 fps)
1431–1499, 1501–1869, 1899–2309, 2311–2359, 2559–3133, 3647–4050, 4143–4509, 4733–4951, 4953–5073, 5075–5700, 5701–5873. Base: v201 + v202 + v203 segments.

## v205 patch ranges (30 fps)
997–1153, 1327–1505, 2817–2975, 4729–5467. Base: v201 + v202 + v203 + v204 segments.
