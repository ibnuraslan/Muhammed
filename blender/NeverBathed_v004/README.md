# NeverBathed_v004 (B31): the man who refused to bathe for 60 years, in the animated look

> **SUPERSEDED: do not render.** Use `../NeverBathed_v005/` instead. This v004 package buries the 1a clay pots and floor (frames 1-84).

**Status: SUPERSEDED by v005 (do not render).** No render has been submitted.

v004 rebuilds v003, which the client never rendered, in the new style (`blender/STYLE_ANIMATED.md`: bright, clean CGI,
neither photoreal nor cartoon). It keeps the client's VO and timing exactly: frames **1–1728**, the same 20 beats
(`beats.json`), and no time warp. The source `../NeverBathed_v003/` is untouched.

```
Render check: PASS
  file            NeverBathed_v004_60fps.blend  (41 MB, md5 36e0bb5c29b8e0436f1466d5e7f503dc)
  opens           blender --factory-startup -b: no errors, no missing files, 0 libraries, all images + VO packed
  scene           camera CAM (the only camera, no camera markers), 1080x1920 @ 100 %, 60 fps, frames 1-1728,
                  Cycles 24 spp adaptive 0.05 + OIDN, PNG to //render/NeverBathed_v004_, VO strip present
  test frames     1 / 864 / 1728 (start / middle / end) rendered full-res from this file: none black, empty or pink
  worst frame     1158 (beard close-up): 90.6 s on 4 CPU cores (89.5 s on this exact file); limit 120 s
  finger scan     every frame 1-1728: 0 fingertips inside any surface; 1195 fingertip contacts at 0-3 mm
  person on screen longest stretch without a person 0.15 s (limit 0.7 s)
  whips / flashes whips 14 frames = 0.23 s, white flashes 0.17 s (limit 0.25 s); time warp none (1.0x)
```

## What changed from v003
- **Look.** The colour transform is AgX Punchy at exposure −1.3. Sand and adobe are saturated and clean, and the
  doors are cobalt. The sky is bright blue with a few soft clouds, and turns to a dusk sky for the last shot. Bump is
  low and the minimum roughness is 0.35. There is no depth of field and no motion blur.
- **Garments.** The procedural tunics are gone. Everyone wears only real MakeHuman CC0 clothes:
  - the hermit wears `male_worksuit01`, olive green when young and darker and worn when old;
  - villager 1 wears `male_casualsuit03` in teal;
  - villager 2 wears `male_casualsuit01` in brick red.

  In v003 both hermit worksuits had holes cut in them, hidden by the tunic. Each was refitted to its body with MPFB.
- **One continuous camera.** A single baked camera (`CAM`) replaces the 20 marker-bound shot cameras. The shot
  changes are now:
  - fast whip-tilts up into the sky and down into the next place, 0.23 s each;
  - two 0.17 s white flashes: the age change at 223 (young to old) and the day-to-dusk ending at 1622;
  - two continuous fly-in moves, 7a→7b and 9a→9b. For 9a→9b, the 9b walk is moved 0.41 m forward so the walk is
    one continuous walk.
- **No empty insert.** In v003, the dung-cake insert (7a) had no person for 1.4 s. The hermit now sits behind the
  cakes with the pipe at his lips. The camera starts low behind the cakes and flies into the 7b pipe close-up.
- **Logo.** DA KRAS FILMS appears twice:
  - on the 3b crates (frames ~458–517);
  - on a new crate stack in the lane, flat-on and in full for about 2 s (frames ~1224–1345).
- **Fingers.** The scan finds every fingertip within reach of a surface on every frame. The v003 animation had 2159
  fingertip-frames inside surfaces, up to 20 mm deep:
  - fingertips brushing into the trousers on walks;
  - hands on the thighs while seated;
  - hands in the pit floor;
  - the villager's hanging hand.

  `scripts/03_fix_fingers.py` moves each hand's IK control so that the deepest fingertip sits 1.5 mm above the
  surface. It also pulls the villager's grip onto the hermit's shoulders in the bath to 0.4–2.9 mm. Close-up crops
  of the hand contacts are in `review/hand_closeups/`.
- **Render speed.** v003's settings measured 135–275 s per frame here. To get every frame under 120 s:
  - the hair and beard use a plain Principled shader, with half the strands at 1.35× radius;
  - Cycles is set to 24 samples with adaptive sampling.
- **Fixes from watching the preview.**
  - The village ground's far edge drew a dark line on the 6a horizon. It is now hidden in 6a, and the road ground
    is extended.
  - A dry-grass tuft crossed the lens in 7a. It is now hidden for 7a and 7b.
  - The pit blanket read as pink. It is now a brick red-brown.

## Files
- `NeverBathed_v004_60fps.blend`: the farm package, with textures and VO packed.
- `NeverBathed_v004_VO.mp3`: the client VO, identical to v003.
- `beats.json`: unchanged.
- `SETTINGS.md`: render settings, the measured frame times and the logo frames. `CREDITS.md`: the asset credits.
- `review/preview.mp4`: the full moving preview with VO, every 5th frame, 270×480, Cycles 4 spp + OIDN, from this
  exact file. Frames 596–931 were re-rendered after the last fixes and spliced in.
- `review/pages/p01–p07.jpg`: every preview frame, 50 per page. All seven pages were watched.
- `review/finger_scan.json`: the per-frame finger scan of this exact file. `review/person_check.json`: the
  person-on-screen, flash and whip check. `review/hand_closeups/`: 57 close-up crops of fingertip contacts.
- `scripts/`: the build from the v003 package. Run in order:
  1. `pipeline/anim_look.py --no-sky`
  2. `01_restyle.py`
  3. `02_one_camera.py`
  4. `03_fix_fingers.py`
  5. `04_render_speed.py`
  6. `05_review_fixes.py`
  7. `pipeline/package_for_farm.py`

  The checks are `finger_scan.py` and `person_check.py`.

## Known items for the director
- The hermit's fingernails read dark (dirty) in some hand close-ups, for example 1246 and 1310–1376. The nails come
  from v003's skin texture.
- The dead hare in 6a is a smooth, tan, stylised shape.
- In 5b the hermit lies in the pit for 1.5 s while the camera slowly cranes up. This is v003's staging.
- In 2b and 3a the lane crate's logo is partly at the frame edge. It is read in full in 9a.
