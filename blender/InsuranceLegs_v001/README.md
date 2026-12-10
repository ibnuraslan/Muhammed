# InsuranceLegs_v001 (batch 3, C14 "He Destroyed His Own Legs For Insurance Money")

**Status: SUPERSEDED by `InsuranceLegs_v002`** (finger/contact scan fixes; v002 md5 `6e2c32b48352f49abab2a52a8d0e45ec`). Do not render this version. It was signed off at commit ff3cf09 (blend md5 `f66e63022ed654dc8af2852633a0100e`).
- Retimed to `InsuranceLegs_v001_VO.mp3` (38.6 s). Frames **1–2371** at 60 fps. Retime map: `vo_anchors.json`.
- `review/preview.mp4` is the moving preview of the exact packed file, every 5th frame, with the VO and the SFX bed. The self-QC notes are `review/selfqc_round1.md` to `review/selfqc_round7.md`.

## Render check: PASS
`InsuranceLegs_v001_60fps.blend` md5 `f66e63022ed654dc8af2852633a0100e`.
Run on the exact delivered file with `blender --factory-startup -b InsuranceLegs_v001_60fps.blend --python scripts/render_check.py -- out 112,371,534,1100,1510,2158`:
- 0 linked libraries, 0 unpacked images, 0 drivers, 0 text blocks.
- VO packed as a sound strip at frame 1.
- One camera (`CAM_Film`), with no markers.
- 1080×1920 at 100 %, 60 fps, frames 1–2371. Output `//render/InsuranceLegs_v001_####.png`.
- Cycles: 20 adaptive samples, OIDN, AgX Punchy, persistent data.
- Full-res times on a CPU-only cloud box (no GPU): f112 **93 s**, f371 **60 s**, f534 **64 s**, f1100 **59 s**, f1510 **76 s**, f2158 **82 s**. All are within the 120 s/frame limit.

## The film: one continuous camera through one connected world
1. **ER (f1–358).** The doors burst open and a gurney charges the lens. Rick lies under a frost-crusted blue blanket while Dr. Hale pushes. They go through the OR doors and the red surgery lamp snaps on.
2. **The claim (f366–663).** The camera flies out of the corridor window as Rick's motorcycle passes right outside, and swoops in behind it on the snowy night road. Frost grows on his jeans. The logo is on the top case.
3. **Doubt (f663–1068).** As night turns to day, the camera races into town and in through the scan-room window. Dr. Hale points at two leg scans with identical frost bands, and a level line snaps across them. He walks to the window; over his shoulder we watch the street thermometer's needle stop short of the frost zone, then the camera rises over him and flies out past the gauge.
4. **The truth (f1204–1696).** Across the street the garage door rolls up on Rick, his feet in a cooler of dry ice with fog spilling round it. The clock behind him spins 10 hours. He shivers and rubs his knees.
5. **The dream (f1696–1924).** The camera rises past the bulb through the skylight and over the roof into the office window. The office is gold, and banknotes rain round Rick in a wheelchair, his arms up.
6. **Reality (f1924–2371).** The gold drapes sink into the floor and a gust sucks the notes out of the window. The agent slides over a $7,000 cheque, slams a FRAUD stamp on it, and drags it back. It ends on Rick's face.

## Build
- **Scripts:** `scripts/00_textures.py` → `01_build.py` → `02_animate.py` (+ `02c_camera.py`) → `03_package.py`. Then `04_sfx.py`, plus `preview_range.py` and `render_check.py`.
- **VO retime:** `blender -b B.blend --python ../pipeline/retime_to_vo.py -- vo_anchors.json InsuranceLegs_v001_VO.mp3 R.blend` (the `fix_scene_time.py` audit lists no raw-clock sources), then `03_package.py` on R.blend, and `04_sfx.py review/sfx_mix.wav vo_anchors.json`.
- **Characters:** MPFB, with real CC0 MakeHuman garments.
- **Hands:**
  - Dr. Hale's push bar is a calibrated wrap grip.
  - Rick's handlebar grips use calibrated wrap grips.
  - The agent moves the cheque with a flat hand on it.
  - The stamp is driven by her fist: one neutral-wrist grip, exact on the cheque at the slam.
- **Effects:** all driven by keyframes (snow, fog, money, frost, lamp), so they follow a VO retime.
- **SFX:** `review/sfx_mix.wav`, fully synthesised with numpy in `scripts/04_sfx.py`, so CC0 with no third-party samples. Peaks are at −18 dBFS, with no music.
