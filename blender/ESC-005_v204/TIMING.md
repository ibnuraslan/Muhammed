# ESC-005 timing (no VO yet)
Script timing: 2.7 words/s + 0.4 s per sentence break, frame = 1 + round(s*60), 60 fps. Retime with
`blender/pipeline/retime_to_vo.py` when `blender/director/vo/ESC-005_VO.mp3` lands on claude/beautiful-ptolemy-c5vrcq.

| # | Words | Start s | End s | Start f | End f |
|---|---|---|---|---|---|
| S1 | 31 | 0.00 | 11.48 | 1 | 690 |
| S2 | 16 | 11.88 | 17.81 | 714 | 1069 |
| S3 | 16 | 18.21 | 24.13 | 1093 | 1449 |
| S4 | 13 | 24.53 | 29.35 | 1473 | 1762 |
| S5 | 29 | 29.75 | 40.49 | 1786 | 2430 |
| S6 | 32 | 40.89 | 52.74 | 2454 | 3165 |
| S7 | 47 | 53.14 | 70.55 | 3189 | 4234 |

frame_start 1, frame_end 4270. Beat frames: director plan section 6 (`blender/director/plans/ESC005_OneLine_PLAN.md`).
