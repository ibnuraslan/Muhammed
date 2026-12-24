# WTF-010_v201: "A Robot Powered by Living Muscle" (TRUE WTF sheet, Dec 23)

**Status: built; full preview rendering in this container. NOT client-approved. Director review first. Nothing has been sent to the client.**

## Files
- `WTF-010_v201_60fps.blend`: packed RenderStreet file (1080x1920, 60 fps, frames 1-2085). See `SETTINGS.md`.
- `WTF-010_v201_VO.mp3`: the client's VO (identical to `blender/director/vo/WTF-010_VO.mp3`). `TIMING.md`: beat frames.
- `WTF-010_v201_preview.mp4` / `WTF-010_v201_2K.mp4`: 540x960 30 fps preview with VO, SFX and captions, plus its 1440x2560 upscale (added when watched).
- `CREDITS.md`: Poly Haven CC0 models and Freesound CC0 SFX. `STATUS.md`: build log. `RENDER_READY.md`: split-render ranges.
- `scripts/`: `set.py` (lab set + story props) -> `film.py` (+ `base.py`, `char.py`, `camera.py`) rebuild the film in ~5 s from
  the rig file; `render_range.py` / `../render_range.sh` (preview segments), `captions.py`, `mix_sfx.py`, `assemble.sh`.
- Plan: `blender/director/plans/WTF-010_PLAN.md` (Visual Storytelling Director, audited).

## Story on screen
MAIN (lead scientist, blue latex gloves) claps -> the tiny soft robot in the tank starts swimming -> not a motor (a DC motor on the bench) ->
its two fin tails are driven by the living muscle strip on its back -> two muscle strips grown in a petri dish, joined on a white flexible
frame, contracting against each other -> a week time-lapse (clock spins, day-pad pages flip), the strips thicken -> hands off (open palms)
-> tweezers lay the trained strip on a new robot -> palm on the stimulator button, a cyan pulse runs down the cable, the field plates glow,
the robot turns -> it races past its pale untrained twin -> MAIN nods, hands rising to clap again (loop).

## Checks
| Check | Result |
|---|---|
| Cast-rig limb check (arm vs torso, L vs R arm, hands vs box and desk), every 6th frame | **0 hits** (`checks/rig_limb_check.json`) |
| style_check.py (15 frames across the film) | **PASS 4/5** (`checks/style_check.txt`) |
| Packed / factory-startup / camera / range / VO strip | PASS (no unpacked images, no libraries) |
| Watched | full sweep every 10th frame plus re-sweeps of fixed ranges; the full preview watch is logged in STATUS.md |
