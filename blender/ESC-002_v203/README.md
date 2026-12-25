# ESC-002_v203: "Turn One Year of Steel Into a 1 cm Wire" (director-review fixes of v202)

**Status: built, preview watched start to finish by the build session. ON HOLD until the director re-reviews. Nothing sent to the client.**
Source version `blender/ESC-002_v202/` is untouched.

## Files
- `ESC-002_v203_60fps.blend`: packed RenderStreet file, 1080×1920 60 fps, frames 1–2742 (see SETTINGS.md).
- `ESC-002_v203_preview.mp4` (540×960 30 fps, client VO + SFX + captions + 2 s credit end card, 47.7 s) and `ESC-002_v203_2K.mp4` (1440×2560, 79 MB).
- `ESC-002_v203_VO.mp3`, `segments/` (4 lossless FFV1 segments), `CREDITS.md`, `STATUS.md`, `scripts/` (same build chain as v202, with the fixes).

## Director review (v202 FAIL) → fixes in v203
| Item | Fix |
|---|---|
| 1a) No character 0:09.25–0:17.75 (Earth + wire graphics) | MAIN floats in the left foreground of the whole first space sequence (camera-locked, f/16 so he and Earth are both sharp); he watches Earth, reacts about every second, points along the giant line and opens a "whoa" palm at ÷ 8.1 billion |
| 1b) No character 0:34.25–0:39.75 (Earth + km counter) | same set-up in the second space sequence: he traces the chain around Earth with a point, then an open palm at ×2 |
| 2) Near-empty 0:22.25–0:22.75 | the crane rises over MAIN's shoulder (arms out to the stands) |
| 2) Near-empty 0:25.5 | the flag whip lands behind MAIN at the flag |
| 2) Stands + sky only 0:30.75–0:31.5 | the camera stays low behind MAIN as he looks up and points, cart and logo beside him |
| 2) Empty stadium corner 0:40.0–0:40.5 | the arrival lands on MAIN beside the cart and pushes in to him and the logo |
| Extra (found in the build session's own watch) | two aerials still ran > 2 s without a readable MAIN (0:25.5–0:28.75, 0:31.75–0:34.25): each now has a 0.5 s reaction cut to him: 0:26.5 head-and-shoulders at the wheel during the fast lap (camera rides the cart), 0:33.0 low angle as he points up at the chain |

## Checks
| Check | Result |
|---|---|
| Watched every re-rendered preview frame (contact pages) + the assembled video at 4 fps with timecodes | done; longest stretch without a readable MAIN is now about 1.5 s (0:27.0–0:28.5) |
| Re-render list | per-frame diff of camera + MAIN bones (v202 vs v203): 709 frames + 31 for the reaction cuts; the other preview frames are the watched v202 frames (identical by construction; the breathing pass keeps v202's random sequence) |
| Cut edges | after the VO retime every camera jump lands at a film-frame fraction ≥ 0.5, so no frame's motion blur mixes two shots (checked on the frames either side of each cut) |
| style_check.py on the preview | PASS 5/5 |
| Audio | peak −6.5 dBFS, SFX 6 dB under the VO (mix unchanged from v202) |
| Factory-startup load / packed / frame range / camera / VO strip | PASS |

## Known limits
1. In the space sequences MAIN's face is mostly 3/4 to profile (he faces Earth); it is small at preview size.
2. In the 0:26.5 cart cut the windscreen shows as a faint glass band across his shirt.
3. The "346 m" and field-of-pitches aerials keep MAIN small (he is in the cart / at the cutter) between the reaction cuts.
4. As in v202: the flag beat is slightly dark; stylised space beats; crowd = decimated MAIN proxies; retimed with sentence-level anchors (0.74–1.10×).
