# C25 "She Was Born Without The Ability To Blink" (v101, HQ v2 style)

- **File:** `CantBlink_v101_60fps.blend` (1080x1920, 60 fps, Cycles 128 spp, frames 1-2311 = 38.5 s, all images packed,
  VO strip `CantBlink_v101_VO.mp3` relative). Timed to the client VO (`TIMING.md`, `vo_anchors.json`).
- **Watched preview:** `preview/CantBlink_v101_preview.mp4` (540x960, 30 fps, VO + SFX + captions). Every frame was reviewed
  on contact pages (`preview/pages/`).
- **Plan:** `blender/director/plans/CantBlink_PLAN.md` (audited).
- **Rebuild:** `blender -b --python scripts/build.py -- stage.blend`, then `pipeline/retime_to_vo.py` with `vo_anchors.json`.
- **Cast:** Leo Hartley (doctor, teal scrubs by texture recolour), Mia Chen (adult, final beat only). Her childhood is a POV
  shot (no child face of her). The kids are free CC-BY assets (CREDITS.md).
- **Eye acting** is on a purpose-built anatomical eye-region model (`scripts/eye.py`), not on the cast faces.
- **Mia hair:** dark low-saturation head pixels tinted black-brown, less specular (director review: it read grey).
- **Grade:** Standard view, Medium High Contrast look, exposure -1.1, compositor saturation x1.15.

## Checks (preview)
- style_check: **PASS 5/5** (sat 0.37, vivid 0.33, contrast 0.22, highlights 0.061, cool frames 59%).
- body_prop_cross (OR table, desk, chair, laptop, lockers near the kids): **0 visible crossings**.
- limb_check: ARMBODY flags on Leo/Mia are false positives. The hand-built rig gives the shoulder caps to the clavicle groups,
  which the check counts as torso. Zoomed renders (Leo f520, Mia f2200, front and side) show the arms clear of the body.
- clip_scan: corridor flags on the CC kids are a constant whole-hand count that doesn't change with the arm pose
  (open asset mesh). Zoomed renders show the hands clear. Kid1's arms were widened so the hands stay off his long hoodie.

## Known faults / notes for the director
- The preview is 2 spp + OIDN: brow and lash hair smear slightly. The final 128 spp resolves them.
- The x-ray side-angle frames (about 3-6 s) look a little "plastic".
- The S5 open-eye hold is long and fairly static (the eye glances only).
- Whip pan eye -> corridor: 2 frames show a sliver of the OR table edge (motion blur in the final hides it).
- Kid2's hoodie has a printed Russian slogan from the asset texture (a texture paint-out did not reach it; left as is).
- Comment bubbles at the far left/right edges are partly cropped in the final MCU.
- SFX (CC0, visible source only): school walla under the kids, a chime per comment bubble.
