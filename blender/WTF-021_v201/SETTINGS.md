# SETTINGS: WTF-021_v201 "Levitating Objects With Sound"

| Setting | Value |
|---|---|
| File | `WTF-021_v201_60fps.blend` (91 MB, everything packed incl. the VO; opens with `--factory-startup`, no libraries) |
| Resolution | 1080 × 1920, 100 % |
| Frame rate | 60 fps |
| **Frame range** | **1 – 2070** (34.50 s; the VO is 32.52 s, the last word ends at 32.22 s ≈ f1934; end card 32.6 s → 34.5 s with the camera and ball still moving) |
| Engine | Cycles (CPU or GPU) |
| Samples | 96, adaptive (threshold 0.03), OpenImageDenoise |
| Light paths | max 6, diffuse 3, glossy 3, transmission 6, transparent 12; caustics off |
| Motion blur | off |
| Colour | AgX, look "AgX - High Contrast", exposure −0.15 |
| Compositor | off (all highlight devices are rendered geometry: emissive rings, node discs, pulses, arrows, transducer ripple) |
| Simplify | texture limit 2048, subdivision 2 |
| Output | PNG 8-bit RGB → `//render/WTF021_####.png` |
| Camera | `FilmCam` (one camera, keyed every frame) |
| Audio | Sequencer channel 1 = the client VO (packed). The delivered audio is VO + SFX stem (`scripts/mix.py`), peak −7.0 dBFS. |

## Measured render time (this 4-core cloud CPU, no GPU)
- Preview (540×960, 8 spp + OIDN): 16.9 s per frame at 4 threads (f1061); 30–35 s per frame per 2-thread worker.
- Final settings (1080×1920, 96 spp adaptive) were not rendered here (no paid/GPU render). Expect roughly 4–6 CPU-minutes per
  frame on this CPU; a GPU farm node is typically 10–30× faster.

## Logo
- DA KRAS FILMS sticker on the back of the laptop lid: readable 16.6 – 19.3 s (f997–f1159, ≈2.7 s), again at 3.3–4.3 s while he types, and in the background of the end card (32.8 s →).
- DA KRAS FILMS label on the front of the array box (faces MAIN; small in the background shots).
