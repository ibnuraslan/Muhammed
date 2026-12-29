# WTF-021_v202 — RENDER READY (preview split render)
Packed file `WTF-021_v202_60fps.blend` (factory-startup verified, frames 1–2070, VO packed). Preview = odd film frames (30 fps), 1035 frames.
```
cd blender/WTF-021_v202 && ./render_range.sh START END     # -> segments/seg_START_END.mkv (lossless FFV1)
```
| Range | Film frames | Who |
|---|---|---|
| 1 | 1 – 518 | build session |
| 2 | 519 – 1036 | helper |
| 3 | 1037 – 1554 | helper |
| 4 | 1555 – 2070 | helper |
Expected ≈ 15 s per preview frame of wall time on a 4-core box (two 2-thread workers) → ≈ 65 min per range.
