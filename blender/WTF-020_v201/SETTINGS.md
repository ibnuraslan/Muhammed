# WTF-020_v201 render settings (RenderStreet)
- File: `WTF-020_v201_60fps.blend` (packed, factory-startup safe). Scene camera `Cam` (one camera object; hard cuts are keyed CONSTANT).
- **Frame range 1–1980** at 60 fps (33.0 s). Resolution 1080×1920, 100 %.
- Cycles CPU/GPU, 96 spp adaptive (threshold 0.03) + OpenImageDenoise, bounces 6 (diffuse 3, glossy 3, transparent 32), caustics off.
- Motion blur 0.5 (start). Colour: AgX, look "AgX - Punchy". Output PNG 8-bit RGB to `//render/WTF020_`.
- Audio: VO strip packed in the sequencer (the final mix with SFX is `timing/mix.wav`, peak −6.5 dBFS).
- Captions, logo (31.7–33.0 s) and the 2 s end card with the credit line are post overlays (`scripts/assemble.sh`), not in the .blend.
