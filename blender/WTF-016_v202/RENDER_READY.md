# RENDER_READY: WTF-016_v202 (director review fixes, re-render ONLY the changed ranges)

- File: `WTF-016_v202_60fps.blend` (md5 d600addc2b02f363d3a96802e381e4cf). = the v201 package patched by `scripts/v202_patch.py`; frames outside the changed
  ranges are identical to v201, so the v201 segments are kept and only these ranges are re-rendered and spliced in.
- Render: `./render_range.sh START END` (540×960 odd frames → `segments/seg_START_END.mkv`, ffv1). Push only the .mkv.

| Job | Film frames | Preview frames | Who |
|---|---|---|---|
| A | 1–215 | 108 | helper |
| B | 217–431 | 108 | helper |
| C | 521–657 and 1251–1343 (two runs) | 69 + 47 | helper |
| D | 1345–1599 | 128 | helper |
| E | 1601–1849 | 125 | this build session |

Expected 8–16 s/frame on 4 threads (≈ 25–35 min per job).
