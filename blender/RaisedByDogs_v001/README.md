# RaisedByDogs_v001: "The Girl Who Lived With Dogs" (batch 3, C05)

**Status: IN REVIEW, not a deliverable yet.** The `.blend` is pushed only after a self-QC PASS and the retime to the
client's VO. Until then `review/preview.mp4` (every 5th frame, 270×480) is the reference for review.

One continuous camera, 1080×1920, 60 fps, Cycles, AgX Punchy. Provisional timing is 2.4 words/s from 0.3 s
(`scripts/vo_words.json`, `beats.json`): frames 1–2902 (48.4 s). The plan is in `review/scene_plan.md`.

## Cast
- **The girl**: one MPFB model. She is a small child (rig scaled 0.8) in the flashback and grows to 1.0 in the time-lapse. She wears a green jacket and jeans (real CC0 MakeHuman garment, fading over the years), with her hair in a ponytail. In the room she wears a striped blouse and skirt.
- **The pack**: four dogs from one rigged PitBull model (CC-BY), recoloured black, fawn, brindle and white. Its own clips (bark, run, walk, eat, idle, sit) play on the NLA at real speed. The teeth were refitted into the mouth.
- **Two rescuers** in hi-vis orange jackets with reflective stripes.

## Scripts (`scripts/`)
- `00_dogprep.py` prepares the dog library (refits the teeth, tongue and claws).
- `01_build.py` builds the sets, characters, pack, props and look.
- `02_animate.py`, with `lib_girl.py` (the all-fours crawl), `lib_story.py`, `lib_anim.py` and `02c_camera.py` (the ONE camera), keys the staging, acting, light eras and camera.
- `03_package.py` and `render_check.py` handle packing and the delivery check.
- `frames.py` renders review stills.

## Scene changes
The camera is one continuous move. Scene changes happen at the peak of a white flash from a light that fills the frame:
- the rescuers' flashlight at T1 (f361, into the flashback)
- the van headlights at T2 (f2486, into the room)

These are the only two camera jumps, and each is hidden under 5 frames of full white.

## Logo
DA KRAS FILMS appears on:
- the van's driver door (B6, reads about f1855–1965)
- the red mug in the room (B8)
