# InsuranceLegs_v002 (batch 3, C14 "He Destroyed His Own Legs For Insurance Money")

**Status: READY.** Signed off by the director (blend md5 `6e2c32b48352f49abab2a52a8d0e45ec`, preview watched). Finger-scan fixes on top of v001 (md5 `f66e63022ed654dc8af2852633a0100e`, now superseded). Render check PASS; finger/contact scan clean on screen: see `review/selfqc_v002_fingerscan.md`.

**What changed from v001:**
- Grips fitted to the bars (gurney bar, bike grips, stamp knob), with the bike levers removed.
- The office desk restored under its props, with the hands settled on it.
- Lap hands settled on the blanket.
- The Doc moved out of the scan counter.
- The cooler widened round Rick's shins.
- Smooth (BEZIER) motion after the hidden relocations: v001 stepped and made Rick slide on the bike.
- Packager de-dups only pixel-identical images.
- Retimed to `InsuranceLegs_v002_VO.mp3` (38.6 s). Frames **1–2371** at 60 fps. Retime map: `vo_anchors.json`.
- `review/preview.mp4` is the moving preview of the exact packed file, every 5th frame, with the VO and the SFX bed. Every-frame previews of the changed ranges: `review/preview_ride_f360-670_everyframe.mp4`, `review/preview_scanroom_f900-960_everyframe.mp4`, `review/preview_stamp_f2100-2210_everyframe.mp4`. The self-QC notes are `review/selfqc_round1.md` to `review/selfqc_round7.md` (v001) and `review/selfqc_v002_fingerscan.md`.

## Render check: PASS
`InsuranceLegs_v002_60fps.blend` md5 `6e2c32b48352f49abab2a52a8d0e45ec`.
Run on the exact delivered file with `blender --factory-startup -b InsuranceLegs_v002_60fps.blend --python scripts/render_check.py -- out 112,371,534,1100,1510,2158`:
- 0 linked libraries, 0 unpacked images, 0 drivers, 0 text blocks.
- VO packed as a sound strip at frame 1.
- One camera (`CAM_Film`), with no markers.
- 1080×1920 at 100 %, 60 fps, frames 1–2371. Output `//render/InsuranceLegs_v002_####.png`.
- Cycles: 20 adaptive samples, OIDN, AgX Punchy, persistent data.
- Full-res times on a CPU-only cloud box (no GPU): f112 **95 s**, f371 **59 s**, f534 **62 s**, f1100 **62 s**, f1510 **77 s**, f2158 **80 s**. All are within the 120 s/frame limit.

## The film: one continuous camera through one connected world
1. **ER (f1–358).** The doors burst open and a gurney charges the lens. Rick lies under a frost-crusted blue blanket while Dr. Hale pushes. They go through the OR doors and the red surgery lamp snaps on.
2. **The claim (f366–663).** The camera flies out of the corridor window as Rick's motorcycle passes right outside, and swoops in behind it on the snowy night road. Frost grows on his jeans. The logo is on the top case.
3. **Doubt (f663–1068).** As night turns to day, the camera races into town and in through the scan-room window. Dr. Hale points at two leg scans with identical frost bands, and a level line snaps across them. He walks to the window; over his shoulder we watch the street thermometer's needle stop short of the frost zone, then the camera rises over him and flies out past the gauge.
4. **The truth (f1204–1696).** Across the street the garage door rolls up on Rick, his feet in a cooler of dry ice with fog spilling round it. The clock behind him spins 10 hours. He shivers and rubs his knees.
5. **The dream (f1696–1924).** The camera rises past the bulb through the skylight and over the roof into the office window. The office is gold, and banknotes rain round Rick in a wheelchair, his arms up.
6. **Reality (f1924–2371).** The gold drapes sink into the floor and a gust sucks the notes out of the window. The agent slides over a $7,000 cheque, slams a FRAUD stamp on it, and drags it back. It ends on Rick's face.

## Build
- **Scripts:** `scripts/00_textures.py` → `01_build.py` → `02_animate.py` (+ `02c_camera.py`) → `03_package.py`. Then `04_sfx.py`, plus `preview_range.py` and `render_check.py`.
- **VO retime:** `blender -b B.blend --python ../pipeline/retime_to_vo.py -- vo_anchors.json InsuranceLegs_v002_VO.mp3 R.blend` (the `fix_scene_time.py` audit lists no raw-clock sources), then `03_package.py` on R.blend, and `04_sfx.py review/sfx_mix.wav vo_anchors.json`.
- **Characters:** MPFB, with real CC0 MakeHuman garments.
- **Hands (v002):**
  - Dr. Hale's push bar, Rick's handlebar grips and the stamp knob use grips fitted to the bar radius (`scripts/barwrap.py`), refitted per keyed frame. The fingers stop at the bar surface (0.8 mm) and at the bike.
  - Desk and lap hands are settled to a ~1.8 mm contact gap.
  - The stamp hand arrives and leaves open.
- **Contact scan:** `scripts/fingerscan.py` + `scripts/fingerscan_verify.py` (see `review/selfqc_v002_fingerscan.md`).
- **Effects:** all driven by keyframes (snow, fog, money, frost, lamp), so they follow a VO retime.
- **SFX:** `review/sfx_mix.wav`, fully synthesised with numpy in `scripts/04_sfx.py`, so CC0 with no third-party samples. Peaks are at −18 dBFS, with no music.
