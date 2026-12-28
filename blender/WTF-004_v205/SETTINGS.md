# SETTINGS: WTF-004_v205 ("A Seed Actually Sprouted Inside His Eye")

| Setting | Value |
|---|---|
| File | `WTF-004_v205_60fps.blend` (everything packed incl. the VO strip; opens with factory startup) |
| Resolution | 1080 × 1920, 100 % |
| Frame rate | 60 fps |
| **Frame range** | **1 – 2010** (33.5 s; the VO's last word "eyeball" ends at 32.46 s ≈ f1949) |
| Engine | Cycles, CPU or GPU |
| Samples | 96, adaptive (threshold 0.02), OpenImageDenoise |
| Light paths | max 6, diffuse 3, glossy 3, transparent 16 |
| Motion blur | on, shutter 0.5, position START |
| Colour | AgX, look "AgX - Medium High Contrast", exposure −1.75 |
| Compositor | on (outlines by object index: seed lime, root white, bark amber, needle pink; double-vision POV in f865–1017; fog glow; S-curve; saturation 1.3; vignette); compositor device CPU |
| Output | PNG 8-bit RGB → `//render/WTF-004_####.png` |
| Camera | `FilmCam` (one camera, keyed every frame; hard cuts are held keys) |

## Audio and captions (not inside the render)
- VO in the sequencer for sync only. Mix (VO + SFX + beds): `scripts/mix_sfx.py`. Captions: `scripts/captions.py`.
  CC-BY credit line: ONE small line, 0.008xH, white 55 %, ~60 px (at 1920) from the bottom, last 2 s only (client rule Dec 28): `scripts/credit_overlay.py`. `scripts/assemble_preview.sh` composites them.
- Assembly grade (style gate 5/5): ffmpeg `curves=all='0/0 0.25/0.21 0.7/0.8 0.9/0.97 1/1'` on the rendered frames (in the caption filter, `scripts/captions.py`); use assemble_preview.sh for the final too.
- Preview: 540×960, 30 fps (odd film frames), 4 spp + OIDN (`render_range.sh`).
