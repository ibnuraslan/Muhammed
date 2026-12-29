# SETTINGS: WTF-009_v203_60fps.blend
- Resolution 1080×1920 @ 100 %, **60 fps, frame range 1–2014** (VO ends at f1894 = 31.56 s; the film ends on MAIN at f2014 with the camera moving).
- Cycles CPU, 64 max samples, adaptive threshold 0.04, OpenImageDenoise; bounces 6 (diffuse 3, glossy 3, transmission 6, transparent 16), caustics off.
- Motion blur 0.5 (start), persistent data, simplify subdivision 2, texture limit 2048. Output PNG to `//render/WTF-009_v203_`.
- VO strip `VO` (WTF-009_v203_VO.mp3, packed). Everything packed incl. the OLDER rig; no libraries; opens with `--factory-startup`.
- Shots (one camera, hard cuts): S1 lab 1–157, A1 artery 158–336, M1 lab 337–386, P1 clinic 387–493, A2 494–700, P2 clinic 701–776,
  A3 777–866, S5 clinic 867–1080, artery 1081–1199, CA clinic 1200–1290, artery 1291–1400, CB clinic 1401–1460, artery 1461–1510, S7 lab 1511–2014. View exposure −0.45 in lab/clinic shots (keyed), 0 in the artery.
- No logos anywhere; no end card. The CC-BY credit is one small line added in post over the last 2 s (scripts/assemble.sh, timing/captions/credit_*.png).
- Preview (split render): 540×960, 8 spp + OIDN, every 2nd frame → 30 fps (`render_range.sh`); grade, captions, SFX and credit in `scripts/assemble.sh`.
