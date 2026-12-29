# SETTINGS: WTF-013_v203 "The Caterpillar That Wears Its Victims' Body Parts"

| Setting | Value |
|---|---|
| File | `WTF-013_v203_60fps.blend` (31.8 MB, everything packed incl. the client VO; opens with `--factory-startup`) |
| Resolution | 1080 × 1920, 100 % |
| Frame rate | 60 fps |
| **Frame range** | **1 – 1700** (28.33 s; the client VO is 26.59 s, the last word ends at 26.34 s ≈ f1581; f1581–1700 = moving end under the credit panel) |
| Engine | Cycles, CPU or GPU |
| Samples | 64, adaptive (threshold 0.03), OpenImageDenoise |
| Light paths | max 6, diffuse 3, glossy 3, transmission 6, transparent 12; caustics off |
| Motion blur | on, shutter 0.3 (camera keyed every frame as quaternions) |
| Depth of field | keyed per shot: macro inserts 55 mm f/40 (focus keyed per frame); MAIN shots 50–60 mm f/5.6 |
| Colour | AgX, look "Punchy", exposure +0.5, display S-curve (0.25→0.10, 0.75→0.95) for the style gate |
| Output | PNG 8-bit RGB → `//render/WTF013_####.png` |
| MAIN lights | FaceKey (area 4.5 W), FaceFill (1.5 W), HairRim (4 W): light linking to the CHAR collection only |
| Camera | `FilmCam` (one camera, 11 shots joined by hard cuts: CONSTANT keys at each shot end) |

## Audio and captions (not inside the render)
The VO strip is in the sequencer for sync. The finished mix (VO + 41 CC0 SFX cues on visible actions, peak −6.9 dBFS, no room tone)
is `scripts/mix_sfx.py`; captions (client fixed style) + ONE small credit line (fontsize 0.008×H, white 55 %, soft shadow,
~60 px above the bottom, last 2 s only; text in `scripts/credit_line.txt`): `scripts/captions.py`; composite with
`scripts/assemble_segments.sh`.

## No logo, no end card
Client rule Dec 28: no logo card, end card, white box or title. The film ends on MAIN with the camera moving.
