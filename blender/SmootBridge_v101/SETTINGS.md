# C29 SmootBridge v101: render settings (RenderStreet)

- File: `SmootBridge_v101_60fps.blend` (everything packed incl. the VO strip, compressed, 94 MiB). Scene "Scene", ONE camera "Camera".
- 1080×1920, 60 fps, frames 1–2797 (46.6 s), timed to the client VO, Cycles 128 samples, adaptive threshold 0.02, OIDN denoise.
- Motion blur on, shutter 0.5, position START (keeps the matched move into the map world at f2016→2017 clean).
- Colour: AgX, look AgX - Punchy, exposure +0.35; compositor grade (saturation ×1.32, soft S-curve, light bloom), compositor device CPU.
- Output: PNG sequence to `//render/SmootBridge_v101_`.
- VO strip in the .blend (SmootBridge_v101_VO.mp3); no captions or SFX in the .blend (the preview has both; SFX recipe in scripts/mix_audio.py).
- Logo: DA KRAS FILMS label on the paint can, in shot ~f1100–1300, fully readable ~f1130–1290 (>2.5 s).
- Rebuild from scripts: `scripts/make_ui.py` → `scripts/build_set.py` → `scripts/anim.py` → `pipeline/package_for_farm.py` → `scripts/slim_for_git.py` → `pipeline/retime_to_vo.py` (vo_anchors.json).
  Characters: `scripts/prep.py` + `scripts/rig.py` on the cast GLBs (Adam 1.70 m, Benny 1.75 m, Leo 1.86 m).
