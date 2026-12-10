# PaperclipHouse_v004: farm render sheet

These values were read back from `PaperclipHouse_v004_60fps.blend` (md5 `6ba82b0fdb4985adee14bf2b538f9949`), opened in factory-startup Blender 5.2.2 with no add-ons (see "Render check" in README.md).

| Item | Value |
|---|---|
| File | `PaperclipHouse_v004_60fps.blend`: 82 MB, compressed. Every image and the VO are packed. It's a normal git file (no LFS). |
| Blender | 5.2.2 LTS |
| Engine | Cycles. The device is saved as CPU; GPU is fine. |
| Resolution | 1080 × 1920 at 100 % |
| Frame rate | 60 fps (fps_base 1.0) |
| Frame range | **1–2000**, step 1 (33.3 s). It's built to the client's voiceover, and the timing is identical to v003. |
| Camera | One camera (`Camera`). Shot changes are in-camera transitions of at most 10 frames: whip pans inside a set, white flashes between sets. There are no camera markers and no time warp. |
| Samples | Adaptive, max 32, noise threshold 0.05; OpenImageDenoise with albedo and normal passes (prefilter Accurate) |
| Fast GI | On, 1 bounce (Cycles fast GI approximation). This is needed to keep every frame under 120 s on 4 CPU cores, and it doesn't visibly change the look (tested on f656). |
| Light paths | Max 6: diffuse 3, glossy 3, transmission 6, transparent 12. Caustics are off. Persistent data is on. |
| Simplify | Texture limit 2048 px; render subdivision 2 |
| Motion blur | Off (the animated look) |
| Colour | AgX, look "Punchy", exposure 0 |
| Output | PNG, RGB, 8-bit, to `//render/PaperclipHouse_v004_####.png` |
| Audio | `PaperclipHouse_v004_VO.mp3` (the client's recording, byte-identical to v003) is packed as a sound strip from frame 1. Add the mp3 at frame 1 when you encode at 60 fps. |
| Caches / sims | None: no simulations, particles, linked libraries, drivers or Python. (v003 carried two broken drivers on a tool-chest lock; they were removed and their values kept.) |
| Animated values | These are keyed; don't override them:<br>• the camera (one key per frame, constant interpolation)<br>• the `FlashCard` mix factor and its visibility (render and viewport keyed together)<br>• object visibility per shot |
| Constraints | IK on the arms and legs; Limit Rotation on the wrists and fingers (MPFB rigs) |
| Add-ons | None needed. |

## Logo frames
- **The hero's T-shirt:** a white DA KRAS FILMS print on his purple top, readable on 1,729 frames:
  - S02, f125–247: front-on and large, behind the counter (2.05 s)
  - the S11 close-up, f900–975
  - the S24 close-up, f1562–1617
- **Studio panels:** the white logo on the magenta panels in S14 (f1037–1096), S21 (f1255–1342) and S22 (f1350–1416).
- **Van side:** the white logo in S13 (f980–1031, unchanged from v003).

## Test frames before the full job
- **190:** S02, hands on the counter, the T-shirt logo front-on
- **656:** the S08 keg party
- **938:** the S11 close-up with the fir forest (the slowest frame measured)
- **1000:** the van-side logo
- **1300:** S21 in the studio, the panel logo and the thumbs-up
- **1960:** the house reveal
