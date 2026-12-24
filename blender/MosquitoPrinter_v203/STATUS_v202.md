# MosquitoPrinter_v202 status (v201 log: STATUS_v201.md)

## 08:50 UTC Dec 24
- Director review of v201: FAIL on audio (mix too loud, peak −1 dB), near-empty frames at 0:02.25 and 0:15.75–16.25, static ending.
- Fixes in `scripts/camera.py` (S2b, 7a, 13c) and `scripts/mix_sfx.py` (SFX −6 dB relative to the VO, VO 1:1, no normalisation).
- Test frames checked; the three ranges (98 preview frames) re-rendered as EXR on top of v201's watched frames.

## 09:20 UTC Dec 24: v202 delivered to the branch
- Re-rendered ranges watched (S2b slide behind the tweezers, 7a needle fills the frame, 13c push-in with both characters in frame).
- style_check on the v202 preview: PASS 4/5. Preview audio peak −4.0 dB after AAC (mix −3.7 dBFS; v201 −1.0).
- Packed .blend 93.1 MB, sound strip = v202 mix; factory-startup renders of f137/f2151 match the preview (0.1 / 4.8 levels).
- Limb checks: v202 changes are camera and audio only (no pose changes); v201 final-file results (MAIN 0, WOMAN 0) carried in checks/.
- Nothing sent to the client.
