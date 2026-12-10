# RaisedByDogs_v003: "The Girl Who Lived With Dogs" (batch 3, C05)

**Status: v003 delivered, awaiting director sign-off.** It is the texture fix of the signed-off v002 (v002 untouched). Package md5 `8120574cac95d3dd513396a696736499`. Render check: PASS (below).
The deliverable is `RaisedByDogs_v003_60fps.blend`, and its render sheet is `SETTINGS.md`.

## The film
One continuous camera, 1080×1920, 60 fps, Cycles, AgX Punchy. It is timed to the client's voiceover (`RaisedByDogs_v003_VO.mp3`, 39.2 s):
- word timings are in `scripts/vo_words.json`
- the film ends 0.5 s after the last word, at frame 2357
- `beats.json` holds the end frame for the farm

The voiceover is packed into the file as a sound strip on channel 1. A subtle synthesised SFX bed is packed on channel 2; it is also `review/sfx_mix.wav`.

## Cast
- **The girl**: one MPFB model with a ponytail and a real CC0 MakeHuman jacket and jeans that fade and dirty over the years.
  - In the flashback she is a small child (rig scale 0.7), and she grows to full size during the time-lapse.
  - In the room she wears a striped blouse.
- **The pack**: four dogs from one rigged PitBull model (CC-BY, see `CREDITS.md`).
  - They are recoloured black, tan, chocolate and slate grey, so none disappears against the snow.
  - Their own clips play at real speed. The black dog's jaw opens on every bark.
- **Two rescuers** wear generic saturated orange hi-vis jackets with grey reflective bands and no emission.

## Scene changes
The camera is one continuous move. Scene changes happen at the peak of a white flash from a light that fills the frame:
- the flashlight at f369, into the flashback
- the headlights at f2039, into the room

These are the only two camera jumps, and each is hidden under full white.

## v003: texture fix (packager de-dup)
- **Cause:** `03_package.py` merged images that had the same base name and size (for example GLB "Image_0", "Image_0.001"). In v002 that merged 44 different textures. The fence, posts, pine branches, van, dog bowls, meat, torch, old table and chair (14 materials) rendered with another model's texture.
- **Fix:** images are now merged only when their pixels, size, colour space and alpha match (md5 of the pixels). Only 7 true duplicates are merged: the second bowl and the second torch.
- **Check:** for every image texture node (108 nodes), a 32×32 block average from the packed file is compared with the unpacked source. v002 had 45 nodes wrong; v003 has 0.
- Full-res renders of f640, f1240, f1546 (van and fence), f1990 and f2121 (table and chair): `review/render_check/`. The v002-vs-v003 comparison is `review/texture_v002_vs_v003.jpg`; in v002 the fence rendered as an opaque wall hiding the van and the rescuers, and the table was black. The preview (`review/preview.mp4`) was rendered from the unpacked source, so it already shows the correct textures.
- The scene, animation and camera are the same as the signed-off v002 (the same source file, `B2`). Only the packing step changed.

## v002: finger scan (client rule: no fingers inside surfaces)
- **Cause:** on all fours, the girl's wrist limit (±60°) stopped her palm lying flat, so her fingers pointed down up to 7 cm into the snow. In the room her palms also dipped up to 6 mm into the table top.
- **Fix in `02_animate.py`:**
  - Her wrist follows its IK target, so the palm lies flat.
  - A per-frame correction pass lifts the hand target wherever the lowest hand vertex (fingers, palm or wrist) would go below the snow or table top. It is lifted to 2–4 mm above the surface.
  - Her table palms rest on the top.
- **Scan** (`scripts/finger_scan.py`, results in `review/finger_scan.txt`):
  - Ground: every frame from 1 to 2038, for the girl and both rescuers, 3150 hand-frames. The minimum is −0.5 mm, which is contact within the mesh's precision.
  - Table: every frame from 2039 to 2357. The minimum gap is 2.2 mm, and no frame goes below the top.
- **Crops:** full-resolution contact crops are in `review/finger_contacts_fullres.jpg`.

## Director's notes (after b955b20)
- **Time-lapse ground:** the snow now stays white in every frame. The season colours (green and brown ground) were removed. I checked every second frame of f700–900: `review/snow_f700_900_every2.jpg`.
- **White flashes:** shortened to about 0.22 s each, fully white for 4 frames.

v001 package md5: `89990f0460c05ed337c316dde47b74c4`

## Logo
DA KRAS FILMS is on the van's driver door. It is large and sharp from about f1556 to f1660 (1.7 s).

## Known, accepted (should-fix from the last review)
- At about f1726–1736 the camera swoops fast from overhead to eye level. It is a motion-blurred whip.
- At about f461–466 there is a fast orbit at the kennel door.
- At about f1066–1096 the tan dog eats close beside her. There is no contact, but from this angle they overlap.

## Render check: PASS
`render_check.py` ran on the exact delivered file in factory-startup Blender 5.2.2 headless, on 4 CPU threads:

| Check | Result |
|---|---|
| Libraries | 0 |
| Unpacked images | none |
| Sounds | VO and SFX, both packed |
| VO strip | channel 1 from frame 1 |
| Drivers / texts | 0 / none |
| Camera | `Cam` only, no markers |
| Resolution | 1080×1920 at 100% |
| Frame rate | 60 fps |
| Frames | 1–2357 |
| Output | PNG `//render/RaisedByDogs_v003_####.png` |
| Engine | Cycles, 12 spp adaptive (0.1), OIDN, AgX Punchy, persistent data |

Full-resolution test frames (images in `review/render_check/`):

| Frame | Scene | Time |
|---|---|---|
| f640 | kennel at night | 79 s |
| f1240 | eating, day | 51 s |
| f1990 | the kneel at night | 65 s |
| f1546 | van and fence, night | 64 s |
| f2121 | table and chair | 42 s |

The budget is 120 s per frame.

## Scripts (`scripts/`)
| Script | What it does |
|---|---|
| `00_dogprep.py` | Builds the dog library |
| `01_build.py` | Builds the sets, characters and look |
| `02_animate.py` (+ `lib_girl.py`, `lib_story.py`, `lib_anim.py`) | Staging and acting |
| `02c_camera.py` | The one camera |
| `03_package.py` | Packs the file, the VO and SFX strips and the render settings |
| `render_check.py` | Checks the delivered file |
| `cam_check.py`, `proximity_check.py` | Camera continuity and dog/girl/bowl/camera clearance |
| `sfx.py` | Synthesises the SFX bed |
| `frames.py` | Renders review stills |

Review history: `review/qc_report.md`.
