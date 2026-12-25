# ESC-001 timing (no client VO yet)
Timed from the script per the brief: 2.7 words/s + 0.4 s per sentence break → VO 0.00–65.08 s, plus a 1.2 s loop tail.
Film frames 1–3979 at 60 fps (frame = 1 + round(s × 60)). Word timings: `ESC001_words_script.json` (scripts/words.py spreads each
plan phrase evenly over its beat window). The plan's beat table is in `blender/director/plans/ESC-001_PLAN.md`.

| B | s | frames | phrase |
|---|---|---|---|
| 01 | 0.00–1.85 | 1–112 | If the internet suddenly disappeared |
| 02 | 1.85–5.56 | 112–334 | and every email sent around the world in one day |
| 03 | 5.56–8.52 | 334–512 | had to be printed and delivered by hand, |
| 04 | 8.52–11.48 | 512–690 | you'd need roughly 392 billion sheets of paper, |
| 05 | 11.48–13.70 | 690–823 | weighing close to 2 million tonnes. |
| 06 | 14.10–16.70 | 847–1003 | Even if each truck carried 20 tonnes, |
| 07 | 16.70–19.29 | 1003–1158 | you'd need almost 100,000 fully loaded trucks |
| 08 | 19.29–21.51 | 1158–1292 | just to move one day's emails. |
| 09 | 21.91–23.76 | 1316–1427 | Park them one behind another, |
| 10 | 23.76–27.10 | 1427–1627 | and if the traffic jam started in Washington, D.C., |
| 11 | 27.10–30.43 | 1627–1827 | it could stretch almost all the way to Miami. |
| 12 | 30.83–33.79 | 1851–2029 | But delivering them is only half the problem. |
| 13 | 34.19–36.79 | 2053–2208 | If one person tried reading every email, |
| 14 | 36.79–39.38 | 2208–2364 | spending just five seconds on each one |
| 15 | 39.38–40.49 | 2364–2430 | without ever sleeping, |
| 16 | 40.49–43.82 | 2430–2630 | they'd still be reading more than 60,000 years later. |
| 17 | 44.22–47.19 | 2654–2832 | So give the job to one million people. |
| 18 | 47.59–50.18 | 2856–3012 | Even with all one million reading nonstop, |
| 19 | 50.18–52.77 | 3012–3167 | it would take them around 23 days |
| 20 | 52.77–56.10 | 3167–3367 | to finish the emails from just that one day. |
| 21 | 56.50–57.61 | 3391–3458 | And by then... |
| 22 | 58.01–62.46 | 3482–3749 | more than 9 trillion new emails would already be waiting for them. |
| 23 | 62.86–65.08 | 3773–3906 | And nobody has even started replying. |
| tail | 65.08–66.30 | 3906–3979 | (silence, loops to frame 1) |

## When the VO lands (`blender/director/vo/ESC-001_VO.mp3` on claude/beautiful-ptolemy-c5vrcq)
1. `pipeline/transcribe.py` → word timestamps; build an anchors file mapping each beat start above to the VO word time.
2. `pipeline/retime_to_vo.py -- anchors.json ESC-001_VO.mp3 out.blend`, then `pipeline/fix_scene_time.py` (no Scene Time
   nodes are used in this film; the counters, convoy and doors are keyed, so they follow the retime).
3. Re-run `scripts/captions.py` with the transcript, `scripts/mix_sfx.py` with the VO, update SETTINGS.md (frame range).
Character animation must not be time-stretched more than slightly; extend holds at 1× where the VO is slower.
