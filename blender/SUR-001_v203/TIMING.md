# TIMING: SUR-001_v201

> **Superseded: the film is now retimed to the client VO.** Final range **1–3745 @ 60 fps** (VO 0.00–59.30 s + a 2.8 s S17 tail).
> Anchors: `timing/SUR-001.anchors.json`; transcript: `timing/SUR-001_VO.words.json`. The VO stops after "...move his arms and legs";
> the last two script lines (B26–B27) are not in the recording, so S17 is a short tail. The pre-VO table below is kept for reference.

## Pre-VO timing (script-timed)
The client has not recorded the VO. The film is timed from the script as the brief says: **2.7 words/s + 0.4 s per line break**,
starting at 0.0 s (205 words, 27 lines → speech 0.00–86.33 s, plus a 2.0 s logo tail). Frames: **1–5301 @ 60 fps** (frame = 1 + round(s × 60)).
Word timings: `timing/words_script_timed.json`; caption chunks: `timing/captions.json`. Beat table: `blender/director/plans/SUR-001_PLAN.md`.

| Beat | Start s | Start f | Shot | Line |
|---|---|---|---|---|
| B01 | 0.00 | 1 | S1 | The knife went straight through his right eye... |
| B02 | 3.36 | 203 | S2 | and buried itself deep inside his brain. |
| B03–B04 | 6.36 | 382 | S3 | But instead of collapsing... the man kept talking. |
| B05 | 10.12 | 608 | S4 | He could answer questions and move his arms and legs. |
| B06 | 14.22 | 854 | S5 | And the knife was still sticking out of his face. |
| B07 | 18.33 | 1101 | S6 | Doctors scanned his head and found the blade had gone through his brain... |
| B08 | 23.54 | 1413 | S7 | stopping dangerously close to a major artery. |
| B09 | 26.53 | 1593 | S8 | They couldn't just pull it out. |
| B10 | 29.16 | 1750 | S9 | Because even the slightest movement could slice the artery open inside his skull. (portal 1 at f1800/1801) |
| B11–B12 | 34.37 | 2063 | S10 | So surgeons removed part of his skull... access to the blood vessels beside it. (back out at f2509/2510) |
| B13–B14 | 42.21 | 2533 | S11 | Then they began sliding the knife backwards... through the exact path it had entered. |
| B15–B17 | 48.19 | 2893 | S12 | Millimeter by millimeter. ...if the blade shifted sideways... cut into the artery. |
| B18 | 55.69 | 3342 | S13 | Eventually, the entire knife was pulled free. |
| B19–B20 | 58.68 | 3522 | S14 | Then the doctors had to wait... (portal 2 at f3540/3541) |
| B21–B22 | 65.41 | 3925 | S15 | But the next morning... he opened his eyes. |
| B23–B25 | 69.17 | 4151 | S16 | He could speak normally... understand... move his arms and legs. |
| B26–B27 | 77.41 | 4645 | S17 | The knife had passed straight through... talk, think, or move. |

## When the VO lands (`blender/director/vo/SUR-001_VO.mp3` on claude/beautiful-ptolemy-c5vrcq)
1. Transcribe (`blender/pipeline/transcribe.py`), write anchors (one per beat start above → the VO word time).
2. Retime with `blender/pipeline/retime_to_vo.py -- anchors.json VO.mp3 out.blend`. Character acting is extended at 1× where a beat grows
   (no stretch); camera-only stretches are fine. The portal frames move with the anchors (keep the hold keys CONSTANT).
3. Re-render the two portal stills (`scripts/portal.py`), rebuild captions from the transcript (`scripts/captions.py`) and the SFX mix
   with the VO (`scripts/mix_sfx.py SFX VO.mp3 out.wav FEND`), update SETTINGS.md frame range.
No Scene-Time geometry nodes or particles are used (no `fix_scene_time.py` step needed).
