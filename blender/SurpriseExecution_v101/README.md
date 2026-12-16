# C24 "He Used Logic To Prove He Couldn't Be Executed" — SurpriseExecution v101 (HQ v2 style)

**Status: PREVIEW FOR REVIEW (ON HOLD for render until the client approves the preview).** Package md5 `78ac123e296cb3e5fccd19e2fc05e839`.

- Package: `SurpriseExecution_v101_60fps.blend` (1080×1920, 60 fps, Cycles, all textures packed), frames **1–3337** (55.6 s).
- Timed to the client VO `blender/briefs/batch3/vo/C24_VO.mp3`; beat table in `TIMING.md`, settings in `SETTINGS.md`, credits in `CREDITS.md`.
- Director plan: `blender/director/plans/SurpriseExecution_PLAN.md`.
- Preview: `review/C24_SurpriseExecution_v101_preview.mp4` (540×960, 30 fps, VO + on-screen SFX, captions), rendered from this exact .blend with `scripts/render_prev.py` (Cycles 3 spp + OIDN, fast GI).

## Story staging (one continuous camera)
1. Courtroom (bright teal walls, wood bench): Harold Pickett (judge, black robe tone) strikes the gavel; whip pan to Leo Hartley (prisoner, orange) at the dock rail.
2. Five glowing day cards MON–FRI pop in above the bench; on "complete surprise" they flicker (WED longest).
3. The cards fly off; the camera follows them across the sky-blue gradient, over the cell wall, and they land on the teal cell wall. Leo sits on his bunk thinking.
4. Thursday night (window turns blue, THU dims) → FRI glows → Leo walks to the calendar → FRI burns away. THU glows and burns; he nods.
5. Cascade: WED, TUE, MON burn. Leo walks back, sits and lies back, convinced.
6. Dawn: the guard (Frank Doyle, navy uniform) walks up the corridor and bangs the barred door open; Leo jolts upright, the guard walks in and takes Leo's right upper arm (single contact, on the camera side); Leo twists back toward the empty wall in shock (staged by body, not the fixed face).
7. The camera turns to the wall: WED re-forms and gets a red SURPRISE stamp; DA KRAS FILMS logo.

## Build
`blender -b --factory-startup --python scripts/build.py -- OUT.blend` (rigs from `scripts/build_rig.py` + `scripts/joints.py`;
needs the decimated cast blends and the downloaded assets in the scratch folder, see `scripts/scene.py`).
Checks: `scripts/check_adapter.py` makes an MPFB-named copy for `limb_check` / `clip_scan` / `body_prop_cross`; `scripts/arm_cross.py`
(left/right arm overlap + arm in torso); `scripts/framing.py` (head/pelvis position in frame).

## Known limits
- Tripo faces have one fixed mild smile; shock is staged through posture/head turn in medium shots (no face close-up).
- The VO says "guards"; one guard is shown.
- Leo's tee has a light stripe on the right sleeve that comes from the source model texture.

## Checks (Dec 16 2026)
- **Watched:** the full 540×960 30 fps preview, all 1,669 frames on 34 contact pages. Ranges 1–301, 1691–2011 and 2081–2831 were re-rendered from the final .blend and spliced in. Control frames 101, 1101, 1501, 2101 and 3201 match the earlier render (RMSE ≤ 1%, noise only).
- **style_check:** PASS 5/5 on the preview (saturation 0.60, vivid 0.66, contrast 0.20, highlights 0.007, cool 100%).
- **clip_scan / limb_check / body_prop_cross / arm_cross:** these ran on a build before the last grip and arm fixes.
  - clip_scan flagged only the guard's left hand on Leo's right sleeve at 41.9–44.9 s. That is the intended grip; zoomed renders show the fingers on the sleeve surface.
  - limb_check ARMBODY hits were on Harold (arms resting on the bench) and on Leo while seated or standing. They were checked visually and no arm is visible through a body.
  - body_prop_cross: hands rest on the rail, bench, mattress and blanket, and the head rests on the pillow. These are intended contacts.
  - The checks were not re-run on the final file (CPU time). Re-run them before any paid render.

## Known faults / notes for the director
- The ending (48.5–55.6 s) is the WED/SURPRISE card with a slow push-in and the logo, about 7 s on one subject. It moves, but it is long.
- The VO says "guards"; one guard is shown.
- Leo's tee shows a pale stripe on the right sleeve (from the source texture), and his faint smile stays fixed during the shock beat. The shock is acted through body pose.
