# C23 — He Survived 133 Days At Sea By Turning Everything Into Bait (`Raft133Days_v001`)

**Status: PREVIEW FOR DIRECTOR REVIEW. Not packaged yet** (waiting for the client VO, `blender/briefs/batch3/vo/C23_VO.mp3`).
Per the brief, the `.blend` is pushed only on PASS and after the retime to the client VO.

- 1080×1920, 60 fps, Cycles, one continuous camera, frames **1–3324** (55.4 s), blocked at 2.4 words/s from 0.3 s.
- The scene plan and beat table are in `review/scene_plan.md`.

## Review files
- `review/preview.mp4`: the full film, every 5th frame (12 fps), 270×480, with the SFX bed. No VO yet. Rendered from the
  current build. Motion blur is off in the preview for speed and is on in the delivery settings.
- `review/pages/p01–p14.jpg`: every preview frame, frame-numbered (watched start to finish, 3 rounds).
- `review/sfx_mix.wav`: the SFX bed only, full length, aligned to frame 1, 48 kHz stereo, peak −15 dBFS (≈12 dB under a
  −3 dBFS VO), no music.
- `review/hand_crops_fullres.jpg`: full-resolution renders (1080×1920, delivery settings) of the hand beats: spring pull (100),
  hook bend (300), gull grab (1440), tin blow (2144), tally scratch (2990), rescue clasp (3200).
- `review/blocking_board.jpg`: the first blocking board.

## Build (reproducible)
`scripts/01_chars.py` (MPFB) → `02_scene.py` (raft, ocean, underwater, sky, models) → `03a_setup.py` (eye fix, wardrobe,
IK rigs) → `03b_anim.py` (all animation, prop bakes, camera) → `final_render_settings.py` (farm settings).
`sfx.py` synthesises the SFX bed. `reach.py` checks wrist-to-IK reach (the remaining misses are listed below).

## Render settings and measured time
Cycles 12 samples, adaptive 0.06, OIDN; bounces 4/2/2/4, transparent 8; simplify subdivision 1, textures 1024; motion blur
0.35; the underwater volume is kept local (18×18×8 m).
Measured full-resolution frames on this 4-core container: 1st frame 103 s, 534 (underwater) 107 s, 2470 (night) 57 s,
100: 119 s, 300: 95 s, 1440: 80 s, 2144: 67 s, 2990: 84 s, 3200: 79 s. **All are at or under 120 s.**

## SFX sources
All sound is synthesised in code (`scripts/sfx.py`, numpy): sea bed, spring twang, wire scrape, splashes, bubbles, tuna
thump, knife saw, gull calls and flaps, shark bite and jaw snap, tin blows, torpedo whoosh, explosion boom and fire
crackle, nail scratches, boat engine. There are no recorded samples, so it is CC0.

## Known issues (frames in the film timeline)
- 2125–2210: on the up-swings the water tin passes close in front of his face (the hits themselves land on the shark's
  head with his hand on the handle). Next fix: swing out to the side.
- 541 and 596–616: brief pale underwater frames while the line is yanked up (about 0.4 s).
- The hair (MPFB `short01`) reads a little like a cap from above (2251–2296).
- His ageing and thinness across the 133 days are not shown yet (the director asked for it). Planned for the time-lapse
  2694–2963 (stubble and shading, thinner body shape key).
- The rescuer kneels on the bow rail (3150–3324); the hand clasp itself is clean.
- Reach check: the wrist misses its target by 5–16 cm on a few short ranges (knife pickup 869–873, strip placing 985–1061,
  gull grab 1401–1413, tally 3045–3097, rescuer reach 3137–3189). They were checked in the preview and read as near
  contact. They will be tightened in the fix round.
