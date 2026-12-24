# ESC-002_v202: "Turn One Year of Steel Into a 1 cm Wire" (director-review fixes of v201)

**Status: built, preview watched start to finish by the build session. ON HOLD until the director re-reviews. Nothing sent to the client.**
Source version `blender/ESC-002_v201/` is untouched.

## Files
- `ESC-002_v202_60fps.blend`: packed RenderStreet file, 1080×1920 60 fps, frames 1–2742 (see SETTINGS.md).
- `ESC-002_v202_preview.mp4` (540×960 30 fps, client VO + SFX + captions + 2 s credit end card, 47.7 s) and `ESC-002_v202_2K.mp4` (1440×2560, 76 MB).
- `ESC-002_v202_VO.mp3`, `segments/` (4 lossless FFV1 segments), `CREDITS.md`, `STATUS.md`, `scripts/` (same build chain as v201, with the fixes).

## Director review (v201 FAIL) → fixes in v202
| Item | Fix |
|---|---|
| 1) Clouds in the sky-dive, the stadium shots and the wire-to-sky shot | camera rays see a clean aqua sky (#2CD3D9 / #B8D8E0), cloud cards removed; the space shot opens at orbit distance and the dives stop above Earth's cloud layer; both sky climbs re-aimed so no frame is bare sky |
| 2) Near-empty frames (0:05–0:06.25, ~0:22.5, ~0:29.75) | wire shot over MAIN's shoulder (he follows the glowing tip, framed left throughout); the whip lands on the pitch + stands; the 1 cm tray close-up holds sharp (40 mm, f/16) |
| 3) Static Earth-on-black hold (0:12.5–0:14.5) | a dolly toward Earth along the line (Earth large, the line rushing at the lens); Earth now lit from the camera side in the whole first space sequence (v201 showed a half-dark Earth) |
| 4) Ending zoom into the logo | the last 2 s show MAIN's reaction (smile, raised brow) beside the logo flange, then the credit card |

## Checks
| Check | Result |
|---|---|
| Watched every re-rendered preview frame (contact pages) + the assembled video at 2 fps | done |
| Re-render list | per-frame camera diff + sky ray test + old cloud-card ranges + the space-sequence relight; the remaining frames are the watched v201 frames (identical by construction: lighting unchanged) |
| style_check.py on the preview | PASS 5/5 |
| Audio | peak −6.5 dBFS, SFX 6 dB under the VO |
| Factory-startup load / packed / frame range / camera / VO strip | PASS |

## Known limits
1. In the "360 m" beat MAIN stands at the left frame edge and his pat on the spool reaches far.
2. The flag beat is slightly dark (sun eased so the shirt does not bleach); stylised space beats; crowd = decimated MAIN proxies at a distance.
3. Retimed with sentence-level anchors (0.74–1.10×).
