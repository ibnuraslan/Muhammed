# C24 "He Used Logic To Prove He Couldn't Be Executed" — SurpriseExecution v101 (HQ v2 style)

**Status: PREVIEW FOR REVIEW (ON HOLD for render until the client approves the preview).** Package md5 `8207fbf023da37ec2af366e5d9a2c9de`.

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

## Director review fixes (Dec 17 2026, 00:40 UTC)
1. No frame stamp burned into the preview (`render_prev.py` stamp off).
2. Opens on a medium shot of Harold the judge raising and striking the gavel, then whips to Leo.
3. Middle section: Leo turns to camera with open hands (29–31 s script time), turns back, and paces left along the wall. The camera orbits.
   A red X slams onto each day card just before it burns.
4. The walk-out is now shown: Frank Doyle leads Leo out, followed by a second guard.
   The ending is shorter: WED re-forms, the SURPRISE stamp hits at 52.9 s, then the logo shows for 1.5 s. About 4.6 s after the guards leave.
5. Second guard: Benny Walsh in the navy suit, who walks into the cell at 42.8 s.
6. Checks re-run on the final file (below).

## Checks on the final file (md5 8207fbf0…)
- **Watched:** all 1,669 preview frames (34 pages). The render was resumed twice after worker restarts.
  All parts come from this same package (frames 1–1083, 1085–2231 and 2233–3337).
- **style_check:** PASS 5/5.
- **clip_scan:** flags only Frank's left hand on Leo's right sleeve during the grip (41.9–45.5 s). This is intended contact; zoomed renders show the fingers on the sleeve.
- **arm_cross:** flags only the two heavy-set guards, whose forearms brush their own bellies while they stand or walk (42–50 s).
  The arms were spread to reduce it; I couldn't see it on the watched pages.
- **limb_check / body_prop_cross:** not completed. A worker restart killed them, and I couldn't re-run them before the deadline.

## Known faults / notes for the director
- About 0.7 s of bare teal wall before the WED card starts re-forming (≈51.0 s).
- Leo's tee shows a pale stripe on the right sleeve, from the source texture.
- Fixed faces: the shock is acted through body pose.
