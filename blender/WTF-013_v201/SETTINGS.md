# SETTINGS: WTF-013_v201 "The Caterpillar That Wears Its Victims' Body Parts"

| Setting | Value |
|---|---|
| File | `WTF-013_v201_60fps.blend` (31.8 MB, everything packed incl. the client VO; opens with `--factory-startup`) |
| Resolution | 1080 × 1920, 100 % |
| Frame rate | 60 fps |
| **Frame range** | **1 – 1700** (28.33 s; the client VO is 26.59 s, the last word ends at 26.34 s ≈ f1581; f1581–1700 = moving end under the credit panel) |
| Engine | Cycles, CPU or GPU |
| Samples | 64, adaptive (threshold 0.03), OpenImageDenoise |
| Light paths | max 6, diffuse 3, glossy 3, transmission 6, transparent 12; caustics off |
| Motion blur | on, shutter 0.3 (camera keyed every frame as quaternions) |
| Depth of field | off (everything sharp, client rule: no blur) |
| Colour | AgX, look "Punchy", exposure +0.5, display S-curve (0.25→0.185, 0.75→0.855) for the style gate |
| Output | PNG 8-bit RGB → `//render/WTF013_####.png` |
| Camera | `FilmCam` (one camera; hard jumps are 2-frame whips) |

## Audio and captions (not inside the render)
The VO strip is in the sequencer for sync. The finished mix (VO + 41 CC0 SFX cues on visible actions, peak −6.9 dBFS, no room tone)
is `scripts/mix_sfx.py`; captions (client fixed style, 34 chunks) + the end card (aqua lower-third panel with the DA KRAS FILMS logo
and the CC0 credit lines, over the moving last 2 s, f1585–1700): `scripts/captions.py`; composite with `scripts/assemble_segments.sh`.

## Logo (DA KRAS FILMS)
On the end-card panel (lower third), 26.40–28.33 s (≈1.9 s), MAIN's face moving above it.
