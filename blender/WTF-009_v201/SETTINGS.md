# SETTINGS: WTF-009_v201_60fps.blend
- Resolution 1080×1920 @ 100 %, **60 fps, frame range 1–2014** (VO ends at f1894 = 31.56 s; f1895–2014 = moving tail under the end card).
- Cycles CPU, 64 max samples, adaptive threshold 0.04, OpenImageDenoise; bounces 6 (diffuse 3, glossy 3, transmission 6, transparent 16), caustics off.
- Motion blur 0.5 (start), persistent data, simplify subdivision 2, texture limit 2048. Output PNG to `//render/WTF-009_v201_`.
- VO strip `VO` (WTF-009_v201_VO.mp3, packed) at frame 1. Everything packed, no libraries; opens with `--factory-startup`.
- Camera `CAM` (one camera; hard cuts lab ⇄ artery at f157/158, f866/867, f1018/1019, f1510/1511, each shot one continuous move).
- Logo: DA KRAS FILMS print on the control box front, readable in S5 (f867–1018) and S7 (f1511–2014).
- Preview (split render): 540×960, 8 spp + OIDN, every 2nd frame → 30 fps (`render_range.sh`); post grade, captions, SFX and the end card in `scripts/assemble.sh`.
- Measured full-res test render on 4 CPU threads at 16 spp: 93–157 s/frame (the farm settings use 64 max adaptive samples).
- Package md5 b106cdb3dd240d7b79cd5a4c474a3e5e.
