# C26 MosquitoPrinter_v101: beat table (no VO yet)

Timing rule (HQ_V2_BRIEF §1): 2.5 words/s of narration + 0.5 s per sentence break, 60 fps, frame = 1 + round(s × 60).
Film: frames 1–2928 (48.8 s): 47.8 s narration + 1.0 s logo tail. Retime later with `blender/pipeline/retime_to_vo.py`
(anchors = the sentence starts below). Plan: `blender/director/plans/MosquitoPrinter_PLAN.md`.

| # | Sentence | Words | Start s | End s | Start f | End f | Shot / picture |
|---|---|---|---|---|---|---|---|
| S1 | Scientists removed the feeding tube from a mosquito and discovered something extremely useful. | 13 | 0.0 | 5.2 | 1 | 312 | Bite macro (f1–141), whip to lab, Mia at the microscope (f142–227), light-wipe into the microscope field: tweezers draw the tube out (f229–342) |
| S2 | The tube was hollow, perfectly straight, and incredibly thin. | 9 | 5.7 | 9.3 | 343 | 558 | Tube lifted, push into the cut end, match-move (f372) into the bore fly-through, exit, lateral slide to a wide (thin vs. tweezers) |
| S3 | The problem was that it was far too fragile to use on its own. | 14 | 9.8 | 15.4 | 589 | 924 | Probe presses, tube bows and glows orange-red, springs back (orbit) |
| S4 | So they coated it in resin to strengthen it, attached it to the end of a needle, and built a tiny printing system around it. | 25 | 15.9 | 25.9 | 955 | 1554 | Resin wave + UV flash (f1140), needle docks (f1170–1290), joint UV flash (f1320) → lab nozzle macro, pull up the needle, over Adam's shoulder |
| S5 | When ink was pushed through the mosquito tube, the printer could create lines thinner than a grain of sand. | 19 | 26.4 | 34.0 | 1585 | 2040 | Plunger steps, drop to the tip, orange line drawn past a sand grain |
| S6 | That allowed it to build structures far smaller than most normal printers could produce. | 14 | 34.5 | 40.1 | 2071 | 2406 | Honeycomb rises layer by layer, nozzle zig-zags, crane-up orbit |
| S7 | So one of the smallest feeding tools in nature... ended up becoming the nozzle of a 3D printer. | 18 | 40.6 | 47.8 | 2437 | 2868 | Rise up the nozzle → machine → lab wide (Mia, Adam, printer), DA KRAS FILMS logo f2700–2928 |
| tail | (logo hold, camera drifting) | | 47.8 | 48.8 | 2869 | 2928 | |

Island swaps (all inside one continuous camera): f141→142 whip (motion blur), f228 slide-lamp light-wipe,
f371→372 match-move on the tube's cut end, f1140 UV-cure flash (same island), f1320 UV joint-cure flash → lab.
