# ESC-005_v201: RENDER READY (split rendering)

Build is final for the preview (retimed to the client VO `blender/director/vo/ESC-005_VO.mp3`, 60.5 s).

- Packed file: `pack/ESC-005_v201_60fps.blend.part_00..02` (GitHub 100 MB limit); `render_range.sh` reassembles them into
  `ESC-005_v201_60fps.blend` and checks `pack_full.sha256` (sha256 672a9900…). Opens with `--factory-startup`, all assets packed.
- Total frame range: **1–3647** (60 fps). Preview = odd frames only (30 fps) = **1824 frames**, 540×960.
- Command: `./render_range.sh START END` (START odd). Output: `segments/seg_START_END.mkv` (ffv1, lossless, 30 fps).
  Push only that .mkv to `claude/esc-005-v201` under `blender/ESC-005_v201/segments/`.
- Blender 5.2.2 at `/opt/blender/blender-5.2.2-linux-x64/blender` (override with `BLENDER=`). One process, all threads.
  Peak RAM ≈ 6–7 GB: do not run two processes on a 16 GB machine.

| Range | Frames (film) | Preview frames | Who |
|---|---|---|---|
| 1 | 1 – 911 | 456 | this session (rendering now) |
| 2 | 913 – 1823 | 456 | helper |
| 3 | 1825 – 2735 | 456 | helper |
| 4 | 2737 – 3647 | 456 | helper |

Expected time at 4 CPU threads (measured on this build): hall/concourse interiors ≈ 10–14 s/frame, globe and fly-back
≈ 4–7 s/frame; first frame ≈ 20 s (scene load). ≈ 60–90 min per range.
