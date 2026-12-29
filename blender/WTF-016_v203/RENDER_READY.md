# RENDER_READY: WTF-016_v203 (client rule Dec 28 + director full audit, 12 points)

- File: `WTF-016_v203_60fps.blend` (md5 4bebbe3c053685abb5c2686da1fbb205, 91.5 MB, everything packed, opens with `--factory-startup`:
  no missing images, no libraries; camera `Cam`, 1080×1920 @ 100 %, 60 fps, f1–2220, VO strip present).
- Split preview render: `./render_range.sh START END` (540×960, every 2nd frame from an odd frame = 30 fps, 8 spp + OIDN →
  `segments/seg_START_END.mkv`, ffv1 lossless). Push only the .mkv (frames_* are git-ignored).

| Job | Film frames | Preview frames | Who |
|---|---|---|---|
| A | 1–443 | 222 | helper |
| B | 445–887 | 222 | helper |
| C | 889–1331 | 222 | helper |
| D | 1333–1775 | 222 | helper |
| E | 1777–2220 | 222 | this build session |

Assembly: `scripts/assemble.sh segments OUT.mp4 [540|1440]` (grade, captions, the ONE small CC-BY line over 35.0–37.0 s, `timing/mix.wav`).
