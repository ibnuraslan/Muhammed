# SETTINGS: WTF-003_v202
- File: `WTF-003_v202_60fps.blend` (94.4 MB, all packed incl. the VO strip; opens with `--factory-startup`, 0 libraries).
- **Frame range: 1–1860 @ 60 fps** (31.0 s). VO 0.00–30.44 s speech, file 30.67 s. Built to the VO from the start (no retime).
- Resolution 1080×1920 at 100 %, camera `FilmCam` (one camera; set changes are whip-pans, frames before a whip frame are CONSTANT).
- Cycles CPU, 96 samples max, adaptive 0.03, OpenImageDenoise, bounces 6/3/3, transmission 6, transparent 12, caustics off,
  motion blur 0.5 (start), simplify subdivision 2, AgX Punchy. Output PNG RGB 8-bit to `//render/WTF003_####`.
- Whip frames (set changes): 274, 464, 572, 716, 824, 967, 1055, 1146, 1308, 1473, 1662; each pan lasts 4 film frames (2 preview frames).
- Logo (DA KRAS FILMS): on MAIN's mug, f600–700 (≈1.7 s, readable facing the camera); on the ward bedside cabinet, f1585–1625.
- Preview render: `render_range.sh` (540×960, 1–3 spp + OIDN, persistent data, every 2nd frame → 30 fps). The preview MP4s carry a post grade (eq saturation 1.6, contrast 1.22, brightness −0.03) that is NOT yet in the .blend (see STATUS.md).
