# WTF-016_v201 render settings (RenderStreet)
- File: `WTF-016_v202_60fps.blend` (md5 d600addc2b02f363d3a96802e381e4cf). Scene camera `Cam` (one camera, hard cuts between shots baked as constant keys).
- **Frame range 1–2220**, 60 fps, 1080×1920 at 100 %, PNG 8-bit RGB, output `//render/WTF016_`.
- Cycles CPU/GPU, 96 spp adaptive (threshold 0.03) + OpenImageDenoise, bounces 6 (diffuse 3, glossy 3, transparent 32), caustics off,
  motion blur 0.5 (start).
- VO strip packed: `WTF-016_v201_VO.mp3` from frame 1. The final mix (VO + SFX, peak −6.6 dBFS) is `timing/mix.wav`.
- Captions and the 2 s end card (35.0–37.0 s, CC-BY line) are post overlays (`timing/captions/`, `scripts/assemble.sh`), not in the .blend.
- Logo frames: DA KRAS FILMS on the welcome plaque under the print (S2 f238–315, S3b f521–658, S4 f659–735, S9 f1850–2220). The doormat logo is no longer framed (S1 opens on MAIN).
  (f553–658, f659–735, f1850–2220).
- Measured: 540×960 8 spp preview frames 8–16 s on 4 CPU threads.
