# C31 MimePolice_v201 — "A City Replaced Traffic Police With Mimes"

Vertical 1080×1920, 60 fps, 45.0 s (frames 1–2700), Cycles, one continuous camera, timed to the client's VO (`C31_VO.mp3`, 44.43 s).
Director plan (passed its audit): `blender/director/plans/MimePolice_v201_PLAN.md`.

## Files
| File | What |
|---|---|
| `MimePolice_v201_60fps.blend.part_aa` + `.part_ab` | The packed render file, split for git (<100 MB a file). Rebuild with `cat`, check with `.sha256`, see SETTINGS.md |
| `MimePolice_v201_preview_540x960_30fps.mp4` | Watched preview: every 2nd frame, 6 spp + denoise, VO + SFX mix + fixed-style captions + CC-BY credit line |
| `MimePolice_v201_2K_1440x2560.mp4` | 2K delivery cut (≤95 MB): the preview frames upscaled (Lanczos + light unsharp) with the captions rebuilt at 1440 px, same mix |
| `SETTINGS.md` | Render settings, frame range, reassembly, measured render time |
| `CREDITS.md` | Cast rigs, set models, HDRI, fonts, every SFX (CC0 / CC-BY) |
| `STATUS.md` | Hourly build log (measured s/frame, ETA, faults found and fixed) |
| `scripts/` | Everything that builds the film from the set up: `set.py` → `film.py` (+ `actors.py`, `mime_look.py`, `shots.py`, `devices.py`, `camera.py`) → `package.py`/`slim.py`; audio `fetch_sfx.py`/`mix_sfx.py`; captions `captions.py`; checks `rig_limb_check.py`, `bpc_multi.py`, `who_in_frame.py`, `hand_crops.py`, `grade_metrics.py` |
| `tex/` | Generated textures (thumbs-down card, banknote, taxi decal, checker, ticket pad, chart title) |

## Cast (roles from `blender/briefs/batch3_nl/CAST_AND_BRIEF.md`)
- **MAIN** — the mime (lead): white greasepaint, black eye marks, red lips, Breton stripes, white gloves, beret.
- **SECOND** — the corrupt cop (navy uniform, cap).
- **OLDER** — the mayor (dark suit).
- **WOMAN** — the pedestrian (jaywalk / card line).
- **Taxi driver** — **stand-in**: YOUNG was not READY at delivery, so the driver is the base body in a cream shirt, shown
  only small through the cab window in wide shots; every close-up of him is staged faceless (hands, arm on the sill, grille).
  When the official YOUNG rig is READY: point `YOUNG` in `rigs.json` at it (collection `Young`), rebuild; the faceless camera
  override in `camera.py` switches off by itself, and only the driver frames need a re-render.

## Checks run on this version
style_check, grade metrics, rig limb check (all actors), clip scan, body_prop_cross (props + taxi seat for the driver),
hand crops at full resolution, and a frame-by-frame watch of the assembled preview. Details and results in STATUS.md.
