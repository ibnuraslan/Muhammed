# VenomMan_v002: C13 "He Injected Himself With Snake Venom For 20 Years" (READY TO RENDER)

The last combined pass agreed with the director, built from VenomMan_v001 (kept untouched) and timed to the client voiceover `VenomMan_v002_VO.mp3` (38.0 s).

What changed from v001:
- Built to the VO: the 12 beats start on the VO's pauses (B9, B11 and B12 interpolated by syllable count, within about 0.25 s).
- The yard: no snake head is ever in frame except the rattlesnake's strike.
  - The mamba (olive, scaled) and the cobra (brown, banded) are a montage: their bodies slide past his feet, then two puncture dots appear on his forearm for each, then his face reacts.
  - The rattlesnake gets the full beat: body glide, a visible blurred dart onto the forearm, two dots, a wince of about 0.5 s, then a grin.
- Slow, held camera moves (each at least 25 frames). The per-frame camera keys are now linear, so motion blur no longer ghosts.
- His right hand rests on his hip with the elbow out. The tee reads as tucked into the jeans with a belt (no leotard look when seated).
- The counter reaches 700 after the third dose, with him whole in frame beside it.
- The opening cobra holds its mouth open for 0.5 s before it strikes the jar.
- Every injection shot frames his face, the forearm and the whole logo.
- The lab shows the microscope. The map entry starts over southern Africa, and the film ends on a two-shot of both of them looking up.

Director check: the full moving preview (`review/preview.mp4`, every 5th frame, with the VO and SFX) was watched start to finish. An independent harsh review passed it (`review/selfqc_v002_r3.md`); the earlier review rounds are in `review/`.

## Render check: PASS
Run on the exact delivered file in factory-startup Blender 5.2.2 (`scripts/render_check.py`):
- 0 linked libraries, 0 unpacked images, the VO sound packed, the VO strip at frame 1, 0 drivers, no text blocks
- one camera `CAM_Film`, no camera markers
- 1080 × 1920 at 100 %, 60 fps, frames 1–2300, PNG to `//render/VenomMan_v002_####.png`
- Cycles, 14 adaptive samples, OIDN, AgX Punchy, persistent data on
- test frames 20, 1420, 1636 and 2290 rendered at full resolution in 53–59 s each on a 4-core CPU (`review/render_check_frames.jpg`)

Render:
- Frames **1–2300** at 60 fps (38.3 s). Join the frames into a video at **60 fps** and add the VO mp3 at frame 1.
- Settings: `SETTINGS.md`. Credits: `CREDITS.md`.

Known polish, not blocking:
- The cobra's open mouth reads grey.
- The yard tilts sit near the 25-frame minimum.
- The ending leaves bare wall above the two of them.
