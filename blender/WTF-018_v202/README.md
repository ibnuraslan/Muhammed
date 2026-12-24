# WTF-018_v202 "The Dolphin That Makes Fish Throw Up" (v201 + director review fixes)
Source version `blender/WTF-018_v201` is untouched. Plan: `blender/director/plans/WTF-018_PLAN.md`. Timing: `TIMING.md` (unchanged).

Changes vs v201 (director review, Dec 24):
1. **Hover (f611–939, ≈ 10.2–15.6 s, "as that happens / stops chasing")**: the dolphin was cut by the left frame edge. Now framed over
   the dolphin's shoulder: the whole dolphin in the foreground, the food cloud beyond, the camera drifting in.
2. **"he's found a way … an entire meal" (f1461–1734, ≈ 24.3–28.9 s)**: the calm tracking hold is replaced by a moving camera
   (orbit, rise, low push-in onto the full belly) while the dolphin swims (swim cycle) beside the trevally.
3. Hull logo moved clear of the tablet clamp (it was partly covered in S3).
Only those frame ranges (and the boat frames for 3) were re-rendered from this package; every other preview frame is identical to v201.

| File | What |
|---|---|
| `WTF-018_v202_60fps.blend` | farm file (md5 b54dae943afd1a19ba16169abd28ed47), packed incl. the VO, f1–1765, 1080×1920 60 fps |
| `WTF-018_v202_preview_540.mp4`, `WTF-018_v202_preview_2K.mp4` | watched previews with VO, SFX, captions, end card |
| `scripts/` | build (`build.py` + `camera.py`), package, captions, SFX mix, assembly, chunked render worker |
