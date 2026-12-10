# InsuranceLegs_v001 (batch 3, C14 "He Destroyed His Own Legs For Insurance Money")

**Status: IN REVIEW.** Do not render.
- The blocking timeline is at 2.4 words/s (frames 1–2855). The client VO for C14 hasn't arrived, so there is no retime yet.
- The `.blend` will be pushed only after the VO retime, a PASS on the watched preview, and the render check.

`review/preview.mp4` is the latest moving preview. It shows every 5th frame, comes from the exact packed build, and carries the SFX bed. The self-QC notes are `review/selfqc_round1.md` and `review/selfqc_round2.md`.

## The film: one continuous camera through one connected world
1. **ER (f1–470).** The doors burst open and a gurney charges the lens. Rick lies under a frost-crusted blue blanket while Dr. Hale pushes. They go through the OR doors and the red surgery lamp snaps on.
2. **The claim (f480–830).** The camera flies out of the corridor window into the snowy night road and comes up behind Rick's motorcycle. Frost grows on his jeans. The logo is on the top case.
3. **Doubt (f830–1320).** As night turns to day, the camera races into town and in through the scan-room window. Dr. Hale points at two leg scans with identical frost bands, and a level line snaps across them. He walks to the window, and the camera flies out to the street thermometer, where the needle stops short of the frost zone.
4. **The truth (f1440–1980).** Across the street the garage door rolls up on Rick, his feet in a cooler of dry ice with fog spilling round it. The clock behind him spins 10 hours. He shivers and rubs his knees.
5. **The dream (f1980–2270).** The camera rises past the bulb through the skylight and over the roof into the office window. The office is gold, and banknotes rain round Rick in a wheelchair, his arms up.
6. **Reality (f2270–2855).** The gold drapes sink into the floor and a gust sucks the notes out of the window. The agent slides over a $7,000 cheque, slams a FRAUD stamp on it, and drags it back. It ends on Rick's face.

## Build
- **Scripts:** `scripts/00_textures.py` → `01_build.py` → `02_animate.py` (+ `02c_camera.py`) → `03_package.py`. Then `04_sfx.py`, plus `preview_range.py` and `render_check.py`.
- **Characters:** MPFB, with real CC0 MakeHuman garments.
- **Hands:**
  - Dr. Hale's push bar is a calibrated wrap grip.
  - Rick's handlebar grips use calibrated wrap grips.
  - The agent moves the cheque with a flat hand on it.
  - The stamp is driven by her fist: one neutral-wrist grip, exact on the cheque at the slam.
- **Effects:** all driven by keyframes (snow, fog, money, frost, lamp), so they follow a VO retime.
- **SFX:** `review/sfx_mix.wav`, fully synthesised with numpy in `scripts/04_sfx.py`, so CC0 with no third-party samples. Peaks are at −18 dBFS, with no music.
