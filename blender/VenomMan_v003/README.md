# VenomMan_v003: C13 "He Injected Himself With Snake Venom For 20 Years" (READY TO RENDER)

**Status: READY**: signed off by the director on commit 78da1284 (md5 `eb917ca29c9a05a7d64db27c0c635166`).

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
  - 20 (opening): 54 s, 14 samples
  - 340 (blood): 73 s, 10 samples
  - 500 (blood + flash): 65 s, 10 samples
  - 1636 (strike): 57 s, 14 samples
  - 1692 (flash into blood): 35 s, 10 samples
  - 1700 (blood, the slowest): 78 s, 10 samples
  - 1800 (blood): 79 s, 10 samples
  - 1871 (flash into the lab): 8 s, 14 samples
  - 2290 (ending): 62 s, 14 samples
- md5 of `VenomMan_v003_60fps.blend`: `eb917ca29c9a05a7d64db27c0c635166`

Render:
- Frames **1–2300** at 60 fps (38.3 s). Join the frames into a video at **60 fps** and add the VO mp3 at frame 1.
- Settings: `SETTINGS.md`. Credits: `CREDITS.md`.

Known polish, not blocking:
- The cobra's open mouth reads grey.
- The yard tilts sit near the 25-frame minimum.
- The ending leaves bare wall above the two of them.
