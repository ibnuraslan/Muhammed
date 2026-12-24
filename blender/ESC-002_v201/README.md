# ESC-002_v201: "Turn One Year of Steel Into a 1 cm Wire" (content sheet Dec 23)

**Status: built, preview watched start to finish by the build session. ON HOLD until the director reviews. Nothing sent to the client.**

## Files
- `ESC-002_v201_60fps.blend`: packed RenderStreet file, 1080×1920 60 fps, frames 1–2742 (see SETTINGS.md).
- `ESC-002_v201_preview.mp4`: 540×960 30 fps preview with the client VO, SFX, captions and the 2 s credit end card (47.7 s).
- `ESC-002_v201_2K.mp4`: 1440×2560 upscale of that preview (72 MB).
- `ESC-002_v201_VO.mp3`: the client VO. `segments/`: the four lossless FFV1 preview segments. `CREDITS.md`, `STATUS.md` (build log).
- `scripts/`: rebuild the film (`sets.py` → `film.py` → `film_fx.py` → `film_cam.py`), retime (`make_anchors.py`,
  `ESC002.anchors.json` + `blender/pipeline/retime_to_vo.py`), labels, captions, SFX, render kit, packaging.
  Plan: `blender/director/plans/ESC002_SteelWire_PLAN.md`.

## Checks
| Check | Result |
|---|---|
| Watched every preview frame (contact pages, all 1371 frames) + the assembled video (2 fps, captions/joins/end card) | done, faults fixed (STATUS.md) |
| Cast-rig limb check (arm/hand vs body, L vs R arm, body vs props) on the packed file | 0, except fingers 1–2 cm into the lever knob in the fist grip (intended, checked visually) |
| Seating rule (body vs cart, every 3rd seated frame; front/side/3/4 stills) | 0 |
| style_check.py on the preview | PASS 5/5 |
| Audio | peak −6.5 dBFS, SFX 6 dB under the VO |
| Factory-startup load / packed / frame range / camera / VO strip | PASS |

## Known limits (honest list for the director)
1. **Aqua no-cloud sky rule NOT met** (director rule Dec 24): the world uses a partly-cloudy sky HDRI; fixing it needs a re-render of every sky frame.
2. In the "360 m" beat MAIN sits at the left frame edge, and his pat on the spool reaches far.
3. The line-in-space beat holds a similar framing for ≈3.5 s (slow drift); the space beats are stylised (Earth from a CC-BY map, glowing devices).
4. Crowd fans are decimated MAIN proxies (only seen at a distance); the town is simple (pitches, gable houses).
5. Retimed to the VO with sentence-level anchors (0.74–1.10×); the stadium flag beat is slightly dark (sun eased to keep the shirt from blowing out).
