# MeteorDagger_v001: "The Dagger That Shouldn't Exist" (C04), synced to your voiceover

**Status: READY TO RENDER, pending director sign-off on the moving preview `review/preview.mp4`.**

One continuous camera tells the story:
- In the tomb, the archaeologist lifts the shroud, and the gold mask is in frame from frame 1.
- The valley runs through a time-lapse, with the archaeologist at the door.
- The smith forges at a real anvil, with a hammer and tongs.
- A museum curator leans in at the case.
- In the lab, the scan shows the DA KRAS FILMS logo, the scientist's amazed face and the crosshatch pattern on the monitor.
- In space, the pattern returns as a small polished window in a pitted meteorite; then comes the plasma fall.
- At the impact: a fireball, a dust plume, a shockwave ring and a crater.
- The forge appears once more.
- The ending moves from the mask hero shot, up through the ceiling, to the archaeologist under the stars with two shooting stars.

Director check: the full moving preview (every 5th frame, VO + SFX) was watched start to finish after the last change.
The test frames below were rendered at full resolution from this exact file.

Render:
- Frames **1–2010** at 60 fps (33.5 s). Join the frames into a video at **60 fps**.
- Audio: `MeteorDagger_v001_VO.mp3` (also packed as a sound strip at frame 1). Mix the subtle SFX bed `review/sfx_mix.wav` under it at frame 1; it already sits about 12 dB under the VO and is ducked.
- Settings: `SETTINGS.md`. Credits: `CREDITS.md`.

## Render check: PASS
`blender --factory-startup -b MeteorDagger_v001_60fps.blend --python scripts/render_check.py -- <out> 1600,1595,1201,61,1001,1781,1680`, run on a 4-core CPU:

| Frame | Shot | Time |
|---|---|---|
| 1600 | impact plume (heaviest shot) | 112 s |
| 1595 | impact fireball | 98 s |
| 1201 | lab monitor and scientist | 83 s |
| 61 | tomb, shroud and mask | 68 s |
| 1680 | forge, smith at the anvil | 76 s |
| 1001 | logo hold | 64 s |
| 1781 | mask hero | 44 s |

The file checks also passed:
- 0 linked libraries, 0 unpacked images, 0 drivers, 0 texts;
- the VO is packed;
- there is one camera, `CAM_Film`, and no markers;
- 1080×1920 at 100 %, 60 fps, frames 1–2010;
- Cycles at 12 samples (adaptive, threshold 0.08) with OIDN;
- AgX Punchy colour;
- PNG output to `//render/`.

A contact sheet of the test frames (f61, 1001, 1201, 1600, 1680, 1781) is in `review/render_check_f61_f1001_f1201_f1600_f1781.jpg`. The file is 94 MB (md5 9c9e768c80af795d909f63269f35b2d2).
