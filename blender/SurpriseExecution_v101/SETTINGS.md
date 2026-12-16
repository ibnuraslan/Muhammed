# C24 SurpriseExecution v101: render settings

- File: `SurpriseExecution_v101_60fps.blend` (all textures packed, compressed). Open with `--factory-startup` is fine.
- Scene `C24`, camera `CAM` (one continuous camera, Track To `CAM_TARGET`, level horizon).
- **Frame range 1–3337** (55.6 s at 60 fps), timed to the client VO (`blender/briefs/batch3/vo/C24_VO.mp3`), see `TIMING.md`. To re-sync later use
  `blender/pipeline/retime_to_vo.py` using the sentence start frames in TIMING.md (camera, characters and card shader values are keyframes;
  no Scene-Time nodes, particles or Build modifiers are used, so a keyframe retime moves everything).
- 1080×1920, 60 fps, Cycles CPU/GPU, 64 samples, adaptive threshold 0.02, OpenImageDenoise, motion blur 0.5 shutter.
- Bounces: max 6, diffuse 3, glossy 3, transmission 4, transparent 8. Caustics off.
- Colour: AgX, look Punchy, exposure +0.35; compositor grade: Hue/Sat ×1.15, S-curve, soft bloom (Glare, threshold 1.0, strength 0.22).
  Compositor device is set to CPU (a GPU compositor setting made the file fail to open headless).
- Output: set the render path/format on the farm (PNG sequence recommended).
