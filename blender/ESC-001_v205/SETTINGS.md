# SETTINGS: ESC-001_v205 "Print Every Email Sent in One Day"

| Setting | Value |
|---|---|
| File | `ESC-001_v205_60fps.blend` (93 MB, everything packed incl. the client VO; opens with `--factory-startup`) |
| Resolution | 1080 × 1920, 100 % |
| Frame rate | 60 fps |
| **Frame range** | **1 – 3374** (56.22 s; the client VO is 55.33 s, the last word ends at 55.00 s ≈ f3301; 1.2 s loop tail) |
| Engine | Cycles, CPU or GPU |
| Samples | 96, adaptive (threshold 0.03), OpenImageDenoise |
| Light paths | max 6, diffuse 3, glossy 3, transmission 6, transparent 12; caustics off |
| Motion blur | on, shutter 0.5 (0.18 over f380–720, the fast desk/tower/pallet-bay moves; camera keyed every frame as quaternions; shot-join whips 2 frames) |
| Colour | AgX, look "Medium High Contrast", exposure +0.55; the camera sees an aqua cloudless gradient sky (director rule), the HDRI lights the scene |
| Compositor | on (fog glow, S-curve, saturation 1.12, vignette; the highlight-outline devices are OFF per the director rule); device CPU |
| Output | PNG 8-bit RGB → `//render/ESC001_####.png` |
| Camera | `FilmCam` (one camera) |

## Audio and captions (not inside the render)
The VO strip is in the sequencer for sync. The finished mix (VO + 95 CC0 SFX cues on visible sources, SFX ~6 dB under the VO peak, no bed; peak −6.0 dBFS) is
`scripts/mix_sfx.py`; captions (client fixed style) + ONE small CC-BY credit line (0.008×H, white 55 %, soft shadow, 60 px @1920 above the bottom) over
the last 2 s of the final shot (54.23–56.23 s), no end card: `scripts/captions.py`; composite with `scripts/assemble_final.sh CAPS AUDIO OUT W`.

## Measured render time
Preview (540×960, 6 spp + OIDN, motion blur, compositor): ≈ 24 s per frame per 2-thread worker on the 4-core cloud CPU.
Final settings were not rendered here (no paid render). Expect several CPU-minutes per 1080×1920 frame; a GPU node is 10–30× faster.

## Logo (DA KRAS FILMS), VO timeline
- Ream wrappers on the pallet stacks beside the scale: readable ≈ 11.0–12.9 s (≥1.5 s).
- Trailer roll door (upper half, with "MAX 20 t"): ≈ 14.2–15.4 s as it rolls down and he pats it; again through the dock
  doorway ≈ 19.6–20.6 s.
- Logo box on the desk: ≈ 4.0–7.0 s and 53.2–53.9 s.
