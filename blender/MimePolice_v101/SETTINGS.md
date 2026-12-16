# C31 MimePolice v101: render settings

| Setting | Value |
|---|---|
| File | `MimePolice_v101_60fps.blend` (all textures, fonts packed; opens with factory settings) |
| Frame range | **1-2796** (46.6 s at 60 fps; VO 44.4 s + bow tail) |
| Resolution | 1080 x 1920 (9:16), 100 % |
| Engine | Cycles, 128 samples, OpenImageDenoise, motion blur 0.5 shutter |
| Colour | AgX, look "AgX - Punchy", exposure +0.4 |
| Cameras | one per shot, switched by timeline markers S01...S11 (already bound) |
| Audio | client VO `C31_VO.mp3` packed in the .blend as a sound strip from frame 1; see `TIMING.md` |

Retime to the VO when it arrives: `blender/pipeline/retime_to_vo.py` with `MimePolice_v101.anchors.json`, then update the frame range above.
Preview: `preview/MimePolice_v101_preview.mp4` (540x960, 30 fps, captions burned in, frame numbers = film frames).
