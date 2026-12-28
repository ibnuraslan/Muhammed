# SETTINGS: ESC-002_v204 "Turn One Year of Steel Into a 1 cm Wire"

| Setting | Value |
|---|---|
| File | `ESC-002_v204_60fps.blend` (39 MB, everything packed incl. the client VO; opens with factory startup, no libraries; md5 e1ee2976d85bda7c056639a717e31964) |
| Resolution | 1080 × 1920, 100 % |
| Frame rate | 60 fps |
| **Frame range** | **1 – 2742** (45.7 s; retimed to the client VO `ESC-002_v204_VO.mp3`, 44.43 s, last word ends 44.18 s) |
| Engine | Cycles, CPU or GPU |
| Samples | 96, adaptive (threshold 0.03), OpenImageDenoise |
| Light paths | max 6, diffuse 3, glossy 3, transmission 6, transparent 16; caustics off; persistent data on |
| Motion blur | on, shutter 0.5, position START (camera held on every hard reframe) |
| Colour | AgX, look "AgX - Medium High Contrast", exposure +0.6 |
| World | camera rays see an aqua sky (#2CD3D9 zenith, #B8D8E0 horizon, no clouds); lighting + reflections keep the HDRI |
| Compositor | on: number labels (image overlays, resolution-driven), fog glow, curve, saturation 1.08, vignette; device CPU |
| Output | PNG 8-bit RGB → `//render/ESC002_####.png` |
| Camera | `FilmCam` (one camera, keyed every frame as quaternions; hard reframes are held keys, CONSTANT at the jump) |
| MAIN in space | camera-locked in both space sequences (GROOT keyed every frame from the camera); do not re-key the camera without re-running film_cam.py |

## Measured render time
- Preview (540×960, 6 spp + OIDN, motion blur, compositor): 55–78 s per frame per 1-thread worker (4 workers) on the 4-core cloud CPU.
- Final settings not rendered here (no paid or GPU render). Expect several CPU-minutes per 1080×1920 frame on this CPU.

## Audio, captions, credits (not inside the render)
- VO in the sequencer for sync. The mix (VO + 86 CC0 SFX cues + 5 beds on visible sources, SFX 6 dB under the VO, peak −6.5 dBFS)
  is `scripts/mix_sfx.py`; captions (fixed style, `scripts/captions.py`) and the one-line CC-BY credit is `scripts/credit_line.py` (no end card, client rule Dec 28); assembly
  `scripts/assemble_final.sh`. For the final: render the PNGs, encode, run assemble_final.sh at 1080 or 1440 width.

## Logo
- DA KRAS FILMS decal on the spool flange: readable ≈19.4–21.4 s (VO f1165–1290) and from ≈42.5 s to the end (final push).
