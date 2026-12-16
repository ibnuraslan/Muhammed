# C28 RealWinnie_v101: beat table (no VO yet)

Timed from the script at 2.5 words/s + 0.5 s per sentence break, 60 fps, frame = 1 + round(t*60). Film f1-3744 (62.4 s incl. 1.5 s logo tail).
When the client VO arrives: fill `TIMING.anchors.json` (each shot's start frame -> the second its first word is spoken) and run
`blender -b RealWinnie_v101_60fps.blend --python ../pipeline/retime_to_vo.py -- TIMING.anchors.json VO.mp3 out.blend`.
NOTE: the bears, crows and child use NLA strips (Sketchfab animation clips). retime_to_vo.py warps keyframes only, so after a retime also shift each NLA strip's frame_start/frame_end through the same anchors (or rebuild with scripts/build.py using the new shot frames, which is the clean path: every shot range is the SH table at the top of scripts/build.py).

| # | Sentence | Words | VO s | VO frames | Shot frames |
|---|---|---|---|---|---|
| 1 | A hunter shot a bear and then discovered she had left behind a cub. | 14 | 0.0-5.6 | 1-337 | 1-366 |
| 2 | Feeling guilty, he took the young bear back with him instead of leaving her alone. | 15 | 6.1-12.1 | 367-727 | 367-756 |
| 3 | The cub was eventually sold to a soldier, who named her Winnie and made her the mascot of his military unit. | 21 | 12.6-21.0 | 757-1261 | 757-1290 |
| 4 | But when the soldiers were sent overseas to fight, Winnie couldn't go with them. | 14 | 21.5-27.1 | 1291-1627 | 1291-1656 |
| 5 | So he left her at a zoo where she quickly became famous for being unusually friendly with visitors. | 18 | 27.6-34.8 | 1657-2089 | 1657-2118 |
| 6 | Children could even get close enough to climb onto her back. | 11 | 35.3-39.7 | 2119-2383 | 2119-2412 |
| 7 | One of those children was a boy named Christopher. | 9 | 40.2-43.8 | 2413-2629 | 2413-2658 |
| 8 | He became so fascinated by Winnie that he renamed his own teddy bear after her. | 15 | 44.3-50.3 | 2659-3019 | 2659-3048 |
| 9 | Then his father began writing stories about Christopher and his bear. | 11 | 50.8-55.2 | 3049-3313 | 3049-3342 |
| 10 | And that real zoo animal eventually became the inspiration for Winnie the Pooh. | 13 | 55.7-60.9 | 3343-3655 | 3343-3744 |
