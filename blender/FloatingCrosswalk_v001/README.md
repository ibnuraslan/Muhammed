# FloatingCrosswalk_v001: The Crosswalk That Looks Like It's Floating (batch 3, film C15)

**Status:** built to the client's VO. The render check passed, and the preview was watched start to finish.
- **Preview:** `review/preview.mp4` is exactly this build: every 5th frame, with the VO plus the SFX bed.

One driver per car, two painters, the painters' van and one continuous camera, built to the client's VO (35.1 s), frames **1–2146** at 60 fps.
- **Render sheet:** `SETTINGS.md`.
- **Attribution:** `CREDITS.md`, with ready-to-paste CC-BY lines.
- **Beat frames:** `beats.json`.
- **Scripts:** in `scripts/`, run in number order. `03_package` writes the delivered file and `render_check` verifies it.

## The film (in VO order)
1. **0–3.5 s, "They paint ordinary white crosswalk stripes onto the road".**
   - The driver's POV inside the blue car, hands on the wheel, slamming on the brakes at a crosswalk that seems to float.
   - The camera carries on out over the hood, skims the stripes and whips up the street.
2. **3.5–7.7 s, "then add carefully placed dark shapes underneath and beside them".**
   - Painter 1 rolls a white stripe two-handed, with the van and its DA KRAS FILMS doors behind him.
   - The camera skims the fresh paint to painter 2, who rolls the dark shapes.
3. **7.7–10.9 s, "From above, it looks like nothing more than a strange pattern".**
   - A drone shot straight down: stretched stripes with long dark wedges.
   - The painters carry their rollers to the kerb.
4. **10.9–18.4 s, "But when a driver approaches from the correct angle… rise off the road like solid blocks".**
   - One swoop down to the driver's eye point.
   - The flat paint rises into solid floating blocks, with a slow push-in.
5. **18.4–20.7 s, "And that's exactly the point".** Holding on the blocks at the eye point, with the van logo behind.
6. **20.7–27.3 s, "Drivers who might normally speed… slow down".**
   - The red car overtakes the camera at speed.
   - Its driver's face at the open window: eyes wide, hands on the wheel.
   - It brakes for the "barrier".
7. **27.3–33.3 s, "So instead of installing an actual barrier… disappears the moment you look at it".**
   - Over the red hood: the blocks are a wall across the road.
   - The camera slides off the axis and the blocks collapse into flat skewed paint.
8. **33.3–35.8 s, "from anywhere except the driver's seat".** END: low at the road, the red car's tyres roll over the flat paint.

## Fixes after the first build (self-QC and the director's notes)
- **Hands (`05`–`07`, `11_unclip`):**
  - Grips are solved around the pole and the rim; wrist limits are off on gripping hands.
  - Pole tops are extended so the thumbs clear the end caps.
  - Rollers move off the painters' bodies.
  - The red car's wheel is turned 60° so its spokes clear the hands.
  - The painters' sudden 84–133° walk turns are eased over 24 frames. The edge values are pinned, so the hand targets keep their post-turn positions; an earlier pass had left a forearm inside the torso.
  - Carried rollers ride the right shoulder.
- **Logo (`12_logo`):** the van decals are conformed to the body. The side logo had floated about 30 cm off the van, and the rear logo had cast a ghost shadow.
- **Package (`03_package`):**
  - The instancing prototypes (tree, lamp and pedestrian light, parked under the ground) are removed with their whole hierarchy first. Removing the parent first had left a full tree standing on crosswalk B.
  - Images are de-duplicated by pixel hash, never by name.
  - The sky HDRI is stored as Radiance HDR, which keeps the file under 95 MB.

## Self-QC on this exact file
- **clip_scan:** no bad ranges.
- **body_prop_cross:** 3 frames, 475–481. These are painter 2's fingertips just inside the pole in a closed fist (checked in close-ups). This is grip contact, not a visible clip.
- **limb_check:** 546 points remain. They are:
  - the known 2–3-point upper-arm/shoulder points of the check;
  - the painters' elbows against the overalls at 1–169;
  - short bursts next to the eased turns, at 547–555 and 615–625. In close-ups no arm goes into the body, and the camera is top-down there with the painters small.
- **Moving preview:** watched page by page with the VO.
- **Independent review:** a fresh reviewer harsh-read every contact page.

Render check: PASS
- File `FloatingCrosswalk_v001_60fps.blend`, md5 `480153e32c56320d37dcf564c66ff686`, 94.0 MB, opens with `--factory-startup`.
- Libraries 0, every image packed, the VO packed as a sound strip at frame 1, drivers 0.
- One camera (`FilmCam`), 1080×1920 at 100 %, 60 fps, frames 1–2146, PNG to `//render/`.
- Test frames 300 / 1100 / 2120 at full resolution: 52 / 32 / 43 s, no black, pink or missing-texture pixels (texture check CLEAN).
