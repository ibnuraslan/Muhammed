# SETTINGS — GorillaReunion_v001 (C17)
- Resolution 1080×1920 @100 %, 60 fps, Cycles, ONE camera ("Cam", Track To "CamTarget", world-up)
- Frame range: 1–2185 (36.4 s), retimed to the client VO `blender/briefs/batch3/vo/C17_VO.mp3` (35.9 s, speech 0.1–35.6 s) with `vo_anchors.json` + `pipeline/retime_to_vo.py`
- Samples: adaptive, max 64, threshold 0.04, OIDN denoise; bounces 6/3/3/6, transparent 16, caustics off; persistent data on
- Motion blur ON (shutter 0.35) per the batch-3 quality bar; DOF on (f/2.8 macros, f/4–8 elsewhere)
- Colour: AgX, look Punchy
- Output: PNG to //render/GorillaReunion_
- Logo: DA KRAS FILMS on the green supply crate, readable frames ~162–258 (≈1.6 s)
- Beats (frames, on the VO): S1 11, S2 393, S3 605, S4 866, S5 1083, S6 1413, S7 1689, S8 1936 (beats.json; word timings in review/C17_VO_words.txt, forced alignment with pocketsphinx because the whisper model download is blocked here)
