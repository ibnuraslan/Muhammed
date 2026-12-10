# WeepingStatue v004: B03 "The Weeping Jesus Statue", animated-look rebuild

**Status: AWAITING DIRECTOR REVIEW** (not yet approved; do not send to the client or the farm before the director's OK).

Vertical true-story short, 1080 × 1920, 60 fps, Cycles, timed to the client VO (`WeepingStatue_v004_VO.mp3`, the same
recording as v003, md5 97ffb2a4b819d59c386f0e6cbc6ed55a). The client never rendered v003. This version restyles every
shot to the animated look (`blender/STYLE_ANIMATED.md`; approved references HeadsetBullet v004, PrisonKeyCake v004) and
fixes the faults found on the way. The source `blender/WeepingStatue_v003/` is untouched.

**Timing is v003's, frame for frame:** the same 18 shot blocks at the same VO word frames (`beats.json`, `shots_vo.json`),
frame range 1–1724, no retime and no time warp. Where people were added to a shot, they play their own acting from
another shot at 1× (copied, never stretched).

## Files
- `WeepingStatue_v004_60fps.blend`: the render package (textures and VO packed, factory-startup clean, one camera `CAM`).
- `WeepingStatue_v004_VO.mp3`: client VO (unchanged).
- `beats.json`, `shots_vo.json`: shot start frames at `1 + round(word_s × 60)` (unchanged from v003).
- `review/preview.mp4`: moving preview (every 5th frame, 270 × 480, Cycles 4 spp + OIDN, frame numbers burned in, with VO).
- `review/pages/`: the contact pages of every preview frame (all watched).
- `review/qa/`: check reports (finger scan, person gap, camera, render check).
- `scripts/`: the v004 build on top of the v003 package (see "Build").

_Work in progress: the package, preview and checks are being finished; this README is completed with the final commit._
