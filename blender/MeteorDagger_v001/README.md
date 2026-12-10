# MeteorDagger_v001: "The Dagger That Shouldn't Exist" (C04), synced to your voiceover

**Status: READY. Signed off by the director after watching the full moving preview `review/preview.mp4`.**

One continuous camera tells the story, with a readable person in every stretch:
- In the tomb, the archaeologist lifts the shroud, and the gold mask is in frame from frame 1.
- During the valley time-lapse, the camera stays close on the archaeologist at the door while the days race by.
- The smith forges bronze at a real anvil.
- In the museum, a visitor leans in at the case, her face seen 3/4.
- In the lab: the DA KRAS FILMS logo, the scientist's amazed face, and the crosshatch pattern on the monitor.
- In space (2 s): the same pattern, as a small polished window in a pitted meteorite.
- The smith, standing in the open desert, watches the meteorite streak down and strike; we see his awed face, then the fireball, dust plume and shockwave past his shoulder.
- He forges the meteoric iron.
- Back on the mask, then up through the ceiling to the archaeologist under the night sky: his upturned face with two shooting stars.

Director check: the full moving preview (every 5th frame, VO + SFX) was watched start to finish after the last change.
The test frames below were rendered at full resolution from this exact file.

Render:
- Frames **1–2010** at 60 fps (33.5 s). Join the frames into a video at **60 fps**.
- Audio: `MeteorDagger_v001_VO.mp3` (also packed as a sound strip at frame 1). Mix the subtle SFX bed `review/sfx_mix.wav` under it at frame 1; it already sits about 12 dB under the VO and is ducked.
- Settings: `SETTINGS.md`. Credits: `CREDITS.md`.

## Render check: PASS
`blender --factory-startup -b MeteorDagger_v001_60fps.blend --python scripts/render_check.py -- <out> <frames>`, run on a 4-core CPU.
The heaviest frames were found with a quarter-resolution survey of every 60th frame plus the impact shots, then rendered at full resolution:

| Frame | Shot | Time |
|---|---|---|
| 1604 | zoom into the impact fireball (heaviest) | 95 s |
| 1201 | lab monitor and scientist | 90 s |
| 181 | tomb, his face over the mummy | 89 s |
| 1680 | forge, smith at the anvil | 84 s |
| 61 | tomb, shroud and mask | 75 s |
| 1001 | logo hold | 75 s |
| 1940 | night ending, shooting star | 70 s |
| 1600 | impact plume | 55 s |
| 1570 | impact past the smith's shoulder | 40 s |
| 1440 | the smith's awed face | 38 s |

The file checks also passed:
- 0 linked libraries, 0 unpacked images, 0 drivers, 0 texts;
- the VO is packed;
- there is one camera, `CAM_Film`, and no markers;
- 1080×1920 at 100 %, 60 fps, frames 1–2010;
- Cycles at 12 samples (adaptive, threshold 0.08) with OIDN;
- AgX Punchy colour;
- PNG output to `//render/`.

A contact sheet of the test frames (f61, 1001, 1440, 1570, 1604, 1940) is in `review/render_check_sheet.jpg`.
The file is 96 MB (md5 e6f05796d0a57995029fa8d3d6349658).
