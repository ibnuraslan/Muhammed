# VenomMan_v003: C13 "He Injected Himself With Snake Venom For 20 Years" (READY TO RENDER)

**Status: READY**: signed off by the director on commit 8f065e3c (md5 `4db75f1d346f82f2192e28f7a5272882`). This is the finger-rule fix of v002 78da1284.

v003 changes only the hands on surfaces (the director's finger rule):
- Every resting hand (his on the room table and the map rim, hers on the lab bench and the map rim) now rests flat. After placement, its lowest vertex is measured against the surface under it (the rim, the raised land and the ocean) and lifted to 1-2 mm above it.
- Lift-off keys stop the hands dipping into the surface on the way to or from a pose.
- The shield dome is lower and stays inside the map, so it never takes in their hands.
- Scan (`scripts/fingerscan_inside.py`): every frame 1-2300, every hand vertex (fingers, metacarpals, wrist) of both characters, tested against the room table, the lab bench, the map table, land, ocean and shield. A vertex counts as penetrating if an upward ray from it crosses the surface an odd number of times (it is inside the mesh). Result: 0 vertices inside on any frame (v002 had up to 50-60 mm).
- Full-resolution contact crops: `review/finger_contacts_fullres.jpg` (frames 1, 120, 1965, 2060, 2290).

The last combined pass agreed with the director, built from VenomMan_v001 (kept untouched) and timed to the client voiceover `VenomMan_v003_VO.mp3` (38.0 s).

What changed from v001:
- Built to the VO: the 12 beats start on the VO's pauses (B9, B11 and B12 interpolated by syllable count, within about 0.25 s).
- The yard: no snake head is ever in frame except the rattlesnake's strike.
  - The mamba (olive, scaled) and the cobra (brown, banded) are a montage: their bodies slide past his feet, then two puncture dots appear on his forearm for each, then his face reacts.
  - The rattlesnake gets the full beat: body glide, a visible blurred dart onto the forearm, two dots, a wince of about 0.5 s, then a grin.
- No-person rule (director, round after 4fa707a5): no stretch without the man or the researcher lasts longer than 40 frames (0.67 s).
  - The blood-vessel story is told in five cuts of 32 frames each: three in the room, two in the yard. His face is shown between them (reacting, watching his arm, grinning).
  - Each cut sits inside a 9-frame flash, with at most 3 frames of full white.
  - The lab flashes straight into the map two-shot; there is no person-free map card.
  - He is in frame from frame 1, behind the open-mouthed cobra.
- Slow, held camera moves (each at least 25 frames). The per-frame camera keys are now linear, so motion blur no longer ghosts.
- His right hand rests on his hip with the elbow out. The tee reads as tucked into the jeans with a belt (no leotard look when seated).
- The counter reaches 700 after the third dose, with him whole in frame beside it.
- The opening cobra holds its mouth open for 0.5 s before it strikes the jar.
- Every injection shot frames his face, the forearm and the whole logo.
- The lab shows the microscope. The map entry starts over southern Africa, and the film ends on a two-shot of both of them looking up.

Director check: the full moving preview (`review/preview.mp4`, every 5th frame, with the VO and SFX) was watched start to finish. Independent harsh reviews passed it (`review/selfqc_v002_r3.md` for the content, `review/selfqc_v002_r5.md` for the no-person rule); the earlier review rounds are in `review/`.

## Render check: PASS
Run on the exact delivered file in factory-startup Blender 5.2.2 (`scripts/render_check.py`):
- 0 linked libraries, 0 unpacked images, the VO sound packed, the VO strip at frame 1, 0 drivers, no text blocks
- one camera `CAM_Film`, no camera markers
- 1080 × 1920 at 100 %, 60 fps, frames 1–2300, PNG to `//render/VenomMan_v003_####.png`
- Cycles, 14 adaptive samples, OIDN, AgX Punchy, persistent data on
- render budget: the blood-vessel materials have no SSS or clearcoat, and the blood cuts (and their flashes) are keyed to 10 samples (14 elsewhere; no visible difference at full resolution)
- test frames at full resolution on a 4-core CPU (`review/render_check_frames.jpg`), every frame <= 120 s:
  - 1 (his hand on the table): 54 s
  - 120 (hand on the table): 53 s
  - 1800 (blood, 10 samples): 76 s
  - 1965 (her hands on the bench): 52 s
  - 2060 (both at the map rim): 55 s
  - 2290 (ending): 59 s
- md5 of `VenomMan_v003_60fps.blend`: `4db75f1d346f82f2192e28f7a5272882`

Render:
- Frames **1–2300** at 60 fps (38.3 s). Join the frames into a video at **60 fps** and add the VO mp3 at frame 1.
- Settings: `SETTINGS.md`. Credits: `CREDITS.md`.

Known polish, not blocking:
- The cobra's open mouth reads grey.
- The yard tilts sit near the 25-frame minimum.
- The ending leaves bare wall above the two of them.
