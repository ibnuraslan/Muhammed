# WTF-016_v203 render settings (RenderStreet)
- File: `WTF-016_v203_60fps.blend` (md5 71dbadd8641175d51001ea476777f217, 91.5 MB). Scene camera `Cam` (one camera; hard cuts baked as constant keys).
- **Frame range 1–2220**, 60 fps, 1080×1920 at 100 %, PNG 8-bit RGB, output `//render/WTF016_`.
- Cycles CPU/GPU, 96 spp adaptive (threshold 0.03) + OpenImageDenoise, bounces 6 (diffuse 3, glossy 3, transparent 32), caustics off,
  motion blur 0.5 (start).
- VO strip packed from frame 1. Final mix (VO + SFX) = `timing/mix.wav` (peak −6.6 dBFS, 4 kHz high-pass mean −45 dB).
- Captions and the ONE small CC-BY credit line (35.0–37.0 s, 0.008×H, white 55 %, soft shadow, 60 px above the bottom) are post overlays
  (`timing/captions/`, `scripts/assemble.sh`), not in the .blend. **No logo, no end card, no title anywhere** (client rule Dec 28).
- Measured: 540×960 8 spp preview frames ≈ 14 s on 4 CPU threads.
