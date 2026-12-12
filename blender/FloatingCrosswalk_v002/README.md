# FloatingCrosswalk_v002: The Crosswalk That Looks Like It's Floating (batch 3, film C15), fix round 1

**Status: the director's fix round 1, built and checked. The render check passed and the preview was watched start to finish.**
- **Preview:** `review/preview.mp4` is exactly this build: every 5th frame, with the VO and the SFX bed.
- **Source version:** v001 (`../FloatingCrosswalk_v001`) is untouched.
- **How v002 is built:** it is v001's scene with two extra stages:
  - `scripts/13_camera_v2.py` re-keys the one camera inside the ranges below, blending in and out of the v001 path, so there are still no cuts.
  - `scripts/14_traffic.py` adds the oncoming car.

  The build order is v001 stages 01–12, then 13, 14 and `03_package`. `render_check` verifies the package.
- **Other files:** frames 1–2146 at 60 fps on the client's VO (35.1 s). The render sheet is `SETTINGS.md`, attribution is in `CREDITS.md`, and the beat frames are in `beats.json`.

## Fix round 1 (the director's notes on v001)
1. **The overhead must prove the stripes are flat paint (f500–750).**
   - The top view is now a dolly-zoom to a near-orthographic shot: 24 mm at 13.5 m to 135 mm at about 76 m, with the framing fixed (f560–625). The perspective flattens, and the view holds on the top-down pattern.
   - An oncoming car drives straight across the painted shapes in the top view (f600–690), with no bump.
     - It is a linked copy of the parked Riverside '88 (CC-BY, credited), so it adds almost nothing to the file.
     - It waits under the road until f560 and leaves every later shot behind the camera.
   - On the way down, the lens stays long (50 → 40 mm) so the shapes don't turn back into tall bars.
2. **No static driver's-eye stretch (f746–1290).**
   - The camera swoops down onto the design axis.
   - It then drives in on a fixed 24–30 mm lens while descending from 3 m to the design eye height (1.2 m). The crosswalk grows, and the skewed paint visibly rises into blocks on "rise".
   - It arrives at the design eye on "And that's exactly the point" (f1107) and keeps creeping forward until the turn.
   - The turn to the oncoming red car now pans across the right-hand buildings. The v001 turn went through a gap in the left-hand buildings that showed bare ground to the horizon (f1266–1271).
3. **The red car never fills the frame (f1580–1880).**
   - The move from the driver's window round the car's front is routed 2.2 m wider and 1.3 m higher. From f1581 the car is 30 % of the frame or less (measured with a ray grid over the car's meshes).
   - The hood view is moved 30 cm forward and 12 cm up. The camera is 45 cm or more from the body, and no hood is in frame (v001: 32–39 cm, up to 28 %).
   - The window close-up of the acting driver (about f1376–1570) is kept as the brief asks. The camera stays 55 cm or more from the car there.
4. **Opening POV: both hands fully in frame on the wheel (f1–37).** The camera pulls back 10 cm, rises 4 cm and tilts down 6°, on a 17 mm lens. Every wrist and fingertip is at least 6 % inside the frame, then it blends back to the v001 move by f62.

The fixes from v001 all carry over: hands and grips, van logos on the body, no stray tree, and an image de-dup by pixels.

## Self-QC on this exact file
- **clip_scan:** see the report below.
- **body_prop_cross:** the same as v001. The 3 frames at 475–481 are painter 2's fingertips just inside the pole in a closed fist, which is grip contact. The rigs are unchanged from v001.
- **qa_check:** the POV frames 1–43 flag "inside the head". The pulled-back camera sits inside the driver's head, but his head and hair are masked in render; the rendered frames show a clean POV.
- **Moving preview:** watched page by page with the VO.
- **Independent review:** a fresh reviewer harsh-read every contact page after each build.

Render check: PASS
- File `FloatingCrosswalk_v002_60fps.blend`, md5 `6c43c265b2b130fe6fc6b0003c59e7bb`, 94.0 MB, opens with `--factory-startup`.
- Libraries 0, every image packed, the VO packed as a sound strip at frame 1, drivers 0.
- One camera (`FilmCam`), 1080×1920 at 100 %, 60 fps, frames 1–2146, PNG to `//render/`.
- Test frames 300 / 640 / 1100 / 2120 at full resolution: 54 / 41 / 30 / 48 s. No black, pink or missing-texture pixels (texture check CLEAN).
