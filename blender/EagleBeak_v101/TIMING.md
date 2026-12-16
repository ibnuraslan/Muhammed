# EagleBeak_v101: beat table, timed to the client VO

Source: `EagleBeak_v101_VO.mp3` (= `blender/briefs/batch3/vo/C21_VO.mp3`, 28.19 s) and `C21_VO.words.json`.
60 fps, frame = 1 + round(seconds × 60). Film frames **1–1735 (28.9 s, 0.7 s tail after the last word)**.
The shots were authored on a script-timed 42 s layout and warped onto the VO with piecewise-linear anchors
(`VO_ANCHORS` in `scripts/anim.py`: authored frame → VO second); camera cuts and visibility keys move with them.

| # | VO phrase | VO start–end (s) | Frames | Shot / action |
|---|---|---|---|---|
| 1a | "A bullet shattered the front of an eagle's upper beak," | 0.00–2.82 | 1–170 | S1 sky, bullet-time; tip shatters f29 (0.46 s, "shattered") |
| 1b | "leaving her unable to eat properly" | 2.82–4.14 | 170–249 | S2 clinic, bite 1: meat slips, drops in the bowl (4.2 s) |
| 1c | "because food kept slipping out of her mouth." | 4.14–7.06 | 249–425 | S2 bite 2 slips (5.8 s), head shake |
| 2a | "So rescuers first made a mold of what remained," | 7.06–9.62 | 425–578 | S3 Adam + Mia lean in (425–515); S4 putty to the stump |
| 2b | "giving them the exact shape they needed to rebuild." | 9.62–12.72 | 578–764 | S4 putty pressed (9.75 s), pulled away |
| 3a | "They designed the missing section," | 12.72–14.40 | 764–865 | S5 CAD screen, orange section snaps on |
| 3b | "3D printed a replacement," | 14.40–16.06 | 865–965 | S6 the tip prints layer by layer |
| 3c | "and attached a small metal pin to the damaged beak." | 16.06–19.32 | 965–1160 | S7 pin pushed in (seats 17.8 s) |
| 4a | "The new piece was then slid into place" | 19.32–21.02 | 1160–1262 | S8 printed tip slides home (20.6 s) |
| 4b | "and secured with dental glue." | 21.02–23.14 | 1262–1389 | S8 glue bead on the seam, head shake |
| 5a | "And after losing the part of her beak she needed most," | 23.14–25.80 | 1389–1549 | S9 outdoors, the new beak in profile |
| 5b | "she was finally able to eat normally again." | 25.80–28.19 | 1549–1735 | S9 tears into the fish (26.3 s), swallows, head up |

Hard cuts (VO-timed frames): 170, 515, 764, 865, 965, 1389.
