# C26 MosquitoPrinter_v101: beat table (timed to the client VO)

Source of truth: `blender/briefs/batch3/vo/C26_VO.mp3` (36.28 s) + `C26_VO.words.json`. 60 fps, frame = 1 + round(s × 60).
Film: frames **1–2239** (37.3 s): VO ends 35.88 s, then a 1.4 s logo tail.
The build keys everything on the plan's script timeline (frames 1–2928) and `scripts/build.py` warps every keyframe
piecewise-linearly onto the VO sentence starts below (old frame → new second), then adds the VO strip.

| # | Sentence (VO) | VO start s | VO end s | Start f | End f | Old (script) start f |
|---|---|---|---|---|---|---|
| S1 | Scientists removed the feeding tube from a mosquito and discovered something extremely useful. | 0.00 | 4.86 | 1 | 293 | 1 |
| S2 | The tube was hollow, perfectly straight, and incredibly thin. | 5.68 | 9.26 | 342 | 557 | 343 |
| S3 | The problem was that it was far too fragile to use on its own. | 9.86 | 13.02 | 593 | 782 | 589 |
| S4 | So they coated it in resin to strengthen it, attached it to the end of a needle, and built a tiny printing system around it. | 13.70 | 19.96 | 823 | 1199 | 955 |
| S5 | When ink was pushed through the mosquito tube, the printer could create lines thinner than a grain of sand. | 20.52 | 25.70 | 1232 | 1543 | 1585 |
| S6 | That allowed it to build structures far smaller than most normal printers could produce. | 26.16 | 30.26 | 1571 | 1817 | 2071 |
| S7 | So one of the smallest feeding tools in nature ended up becoming the nozzle of a 3D printer. | 31.20 | 35.88 | 1873 | 2154 | 2437 |
| tail | logo hold | 35.88 | 37.30 | 2154 | 2239 | 2869 |

Scene swaps inside the one continuous camera (VO frames): whip ~f142, slide-lamp light-wipe ~f228, match-move on the tube's cut end ~f371,
UV-cure flash ~f878 (same island), UV joint-cure flash ~f1000 into the lab. Logo plate readable ~f2069–2239 (2.8 s).
