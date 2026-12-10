# C14 self-QC: round 5 (VO retime, the final package)

The VO `C14_VO.mp3` (38.6 s) was transcribed with faster-whisper small.en. Each beat start is anchored to the first spoken word of its line (`vo_anchors.json`). Speed factors per beat are 0.88–1.65; the fastest is B4, the scan pointing at "the injuries were unusually even". Frames 1–2371.

Preview: `review/preview.mp4`. It shows every 5th frame of the exact packed file, with the VO and SFX mixed. I watched all 10 contact pages start to finish.

## Sync spot checks (word, its time and frame → the picture)
| Word | Time | Frame | Picture |
|---|---|---|---|
| "amputate" | 5.26 s | f317 | the gurney goes through the OR doors; the red lamp comes on at about f360 |
| "motorcycle" | 8.46 s | f509 | Rick rides, logo case in frame |
| "unusually even" | 14.2–14.9 s | f853–895 | the level line snaps across both scans |
| "cold enough" | 17.3 s | f1039 | the camera flies out of the window toward the thermometer |
| "dry ice" | 25.3 s | f1519 | Rick in the garage, feet in the cooler |
| "millions" | 29.96 s | f1799 | the money rain, arms up |
| "$7,000" | 33.7 s | f2023 | the cheque slides over, "$7,000" readable |
| "fraud" | 35.88 s | f2154 | the FRAUD stamp slams at f2158 |
| "pay that back, too" | 37.4–38.3 s | f2245–2299 | the agent drags the cheque back, then Rick's face |

## Picture
Same content as round 4. The retime added no new faults:
- The blinks close at f1670 and f2365.
- The skylight shaft passes in about 0.15 s (f1696–1701).
- The ending holds on Rick's face for 1.2 s after the last word.

## Render check (exact packed file, --factory-startup): PASS
- f112: 90 s. f534: 68 s. f1510: 75 s. f2158: 75 s.
- Full-res JPEGs are in `review/render_check/`. They show a clean wrap grip on the stamp handle with the stamp on the cheque, the logo sharp, and the clock and faces clean.
