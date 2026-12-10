# BalconyToddler_v004: animated-look rebuild, one continuous camera

**Status: AWAITING DIRECTOR REVIEW.** Nothing has been submitted to the farm.

Branch `claude/b2v4-balcony-toddler`. Rebuilt from the untouched `../BalconyToddler_v003/` package (the client never rendered v003).
The client's voiceover and timing are unchanged: frames **1–1751** at 60 fps (29.2 s). `BalconyToddler_v004_VO.mp3` is byte-identical to v003's, and `beats.json` is the same.
There is no time warp anywhere: every change below plays at 1×.

- `BalconyToddler_v004_60fps.blend`: the farm package, 47 MB, md5 `36871182d05cf3a3b9cc94ba5a5288ae`
- `SETTINGS.md`: render settings, beat frames and logo frames. `CREDITS.md`: asset credits.
- `review/preview.mp4`: the moving preview with the VO, rendered from this exact package (every 5th frame, 270×480). I watched every contact page.
- `review/`: also holds the render-check frames, hand close-up sheets and the finger-scan summary.
- `scripts/build.sh`: the full build order from v003, with every script it runs.

## Render check: PASS
These checks ran on the exact delivered file (md5 `36871182…`) in Blender 5.2.2 with `--factory-startup`:
- **Opens clean.** No errors and no missing files. No linked libraries, no unpacked or missing images, sounds or fonts, and no drivers. The only console line is the machine's own "CUEW" notice (this cloud box has no GPU).
- **Scene.** One camera, `CAM_Film`, and no camera markers. 1080×1920 at 100 %, 60 fps, frames 1–1751. PNG output to `//render/BalconyToddler_v004_####.png`. The VO strip starts at frame 1.
- **Test frames.** Frames 1, 893 and 1751 were rendered at full resolution. None is black, empty or pink (`review/render_check_f1_f893_f1751.jpg`).
- **Texture check: CLEAN.** 29 full-resolution frames across the film (every beat, both whips, the fly-through and the logo wide) show no wrong, swapped or pink textures. No image de-duplication or remapping is done anywhere in the build.
- **Frame time (4 cores, Cycles CPU, 36 samples): worst 102.8 s**, under the 120 s limit.
  - 29 full-resolution frames were timed (every beat's middle, the whips, the fly-through and the logo wide). The worst was 102.8 s at f1751, the end shot.
  - That pass ran on the same render settings just before the two preview fixes, which touch only one head and the camera path.
  - On the delivered file, f1, 893, 1751, 1330 and 1666 took 84.4 / 63.6 / 101.6 / 97.9 / 102.4 s.
  - At v003's 48 samples the interiors took up to 145 s. At 36 samples a side-by-side render of the slowest frame looks the same.

## What changed from v003
### Look (STYLE_ANIMATED.md)
- `pipeline/anim_look.py` was run first: AgX Punchy, sky-gradient backdrop for camera rays, saturation ×1.25, bump ×0.35, roughness at least 0.35, motion blur off.
- `scripts/01_look.py` then sets deep, clean colours:
  - a terracotta building with a navy-painted balcony cage and cream frames;
  - teal, purple and ochre buildings across the street, and a blue-grey road;
  - a saturated teal room, a warm yellow hall, a honey floor and a red rug.
- Wardrobe uses the same MakeHuman garments, recoloured only:
  - the toddler wears sunny-yellow pyjamas with red shoes;
  - the other clothes are saturated (the grandmother's striped blouse and green skirt, the climber's blue shirt and jeans, the extras).
- Light is high-key with readable shadows: less flat world fill, a stronger sun, exposure −0.1. The face fills are softer so the grandmother's face is not bleached.

### One continuous camera (was 22 cameras with hard cuts)
- `scripts/02_camera.py` builds `CAM_Film` from v003's 22 framings. Inside each beat it follows the v003 camera exactly. Between beats it travels on a smooth monotone path through empty space with the horizon always level (`scripts/cam_plan.json`).
  - Over the balcony railing and in through the balcony door into the room (f1240–1292).
  - Back out through the door (f1385–1413).
- v003 swapped people and props between shots: the street extras parked 30 m away, the chair tower appeared under the boy, and the grandmother teleported. Every swap now happens while the camera looks elsewhere:
  - up at the boy, or at the facade above him;
  - in two short whips along the facade (f1400–1412 and f1491–1504).
  - A per-frame audit (`scripts/check_cam.py`) confirms that no swap is ever on screen.
- Camera audit on the final file:
  - longest stretch with no person in frame: **10 frames (0.17 s)**;
  - every fast turn lasts at most **14 frames (0.23 s)**, peaking at 22°/frame;
  - nothing comes within 0.35 m of the lens, and no white flashes.
  - Shot S03 (f127–223) is turned 5° so the street wide shows the logo sign.
- Watching the preview found two things, both fixed:
  - At f866 the climbing man's head brushed the boy's shoe. He now leans his head back as he comes up (`08_head.py`), keeping at least 21 mm of clearance.
  - At f1000–1030 the crane-up passed close to his head. The camera now swings out from the wall (`09_cam_detour.py`).

### Continuity for a continuous camera (`scripts/03_anim.py`, all at 1×)
- **Toddler:** the 13 cm body drops at f127 and f224 are now eased in over the 20 frames before. Small foot snaps at f57, 369, 421, 554 and 871 are eased too.
- **Grandmother:** she walks one continuous path from the hallway, through the room door, toward the balcony (f1256–1404, 1.31 m/s). It uses the studio `walk()` generator v003 was built with, instead of three separately keyed walks with a 1.1 m jump at f1353.
- **Climbing man:** the arm snap at f871 ("and grabbed") is now a 12-frame reach, and the finger snap at f915 settles in 12 frames.

### Hands (FINGER SCAN)
The scan (`scripts/finger_scan.py`) measures every fingertip's distal skin on the render surface (armature, clothes masks and subdivision level 1) against every surface near it: set, props, other people and the character's own clothes. It runs on every frame.
- **Final scan, frames 1–1751: 0 fingertips inside any surface.**
- **3,676** touching tip-frames, every one 0–3 mm above its surface.
- 3,538 tip-frames are 3–8 mm from a surface and do not touch it. These are mostly the climbing man's non-gripping fingers and the street extras' hanging hands.
- No two hands of the same person come within 16 mm of each other anywhere.
- I looked at close-up crops (`scripts/hand_crops.py`) of every hand-contact run: first, middle and last frame, 95 crops. The man's and the grandmother's grips were re-staged after that, and I checked them again with new close-ups and film-camera stills (`review/hand_crops_*.jpg`).

v003 had 4,900+ tip-frames inside surfaces. They were fixed by re-staging where needed:
- **Climbing man (S17–S20):** he now holds one shin near the knee and the other near the ankle (`grip_legs.py`). Each finger closes until its pad sits 0.5–2.5 mm on the boy's pyjama, skin or shoe. In v003 his fingertips met behind the legs and floated off them.
- **Grandmother (S25–S26):** she steadies the boy with her palms flat against the outside of his upper arms (`hand_restage2.py`). In v003 her fingers were inside his arm and ribs.
  - Tried and rejected on the scan: hands on his shoulders, palms on his back, hands behind him, hands on her thighs.
  - The pose change is inside the whip at f1497.
- **Street extras:** hands pushed out of their own trousers (`hand_fix.py`). The pointing lady's hand now passes in front of her hair (`07_touchup.py`).
- **Small residues:** curled or opened per finger (`finger_fix.py`).

### Logo (DA KRAS FILMS)
- **White logo on the green shop sign** (new, `04_logo.py`): reads in full, sharp and unobstructed **f133–225 (1.55 s)** in the street wide.
- **Dark logo on the café sign** (from v003): reads in full f651–677.

## Known open items (for the director)
- **The grandmother's hold in the end shots differs from v003.** She steadies the boy by his upper arms instead of holding him under the arms. This was the only clean contact of six stagings tried.
- **Some v003 staging is kept as is:** the street cast still changes between beats (hidden by the camera), the boy's pull-up at f1405 happens inside a whip, and the man leaves the tower off screen.
- **The closing hold (f1581–1751) is about 2.8 s on one framing.** The camera keeps v003's slow push-in and the boy's head moves, but it is the longest hold in the film.
- **Hands at 3–8 mm (not touching):** listed above. If the director wants every near hand on its surface, the extras' hanging hands are the easy ones to move.
