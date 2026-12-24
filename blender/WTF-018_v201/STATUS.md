# WTF-018_v201 "The Dolphin That Makes Fish Throw Up": build status log
Branch `claude/wtf-018-v201`. Nothing has been sent to the client. No paid renders.

## 09:29 UTC Dec 24 (T+0:40)
- Read CLAUDE.md, LESSONS_LEARNED, PRODUCTION_RULES, STYLE_ANIMATED, the sheet brief and the batch3_nl cast brief (split rendering).
- VO transcribed (faster-whisper small.en): 82 words, 0.00–29.06 s, matches the script word for word. Film f1–1765.
- Director plan written and audited (PASS): `blender/director/plans/WTF-018_PLAN.md` (boat → reef → boat → reef; MAIN = marine scientist).
- Built (`scripts/build.py`, rebuild ≈ 45 s): research boat on an aqua cloudless sea (Sketchfab CC-BY boat, logo on the hull),
  bright reef (water dome, caustic sand, 230 recoloured CC-BY corals, seagrass), rigged CC-BY bottlenose dolphin (Swim loop),
  160 trevallies (CC-BY sardine mesh, Wave swim), hero fish with emission pulses on "one"/"stressed"/"stomach", belly swell + burst,
  210-bit food cloud (shrimp, fish pieces, crumbs; no spheres) swallowed by the dolphin, gill bubbles, 90 small fish for "dozens",
  gunwale-mounted tablet with 11 tally marks (the 11th orange on "eleven"), bubble wipes at the 3 set changes (plan fallback).
- Reviewed 3 still sheets + a full motion proxy (every 6th frame, 295 frames, 5 contact pages); fixed: corals hanging from the
  ceiling, rock blocking the lens, cameras looking down at sand, MAIN's head cropped before the wipes, face looking down in the hook,
  static 2.4 s hover (now an orbit), sparse "dozens" swarm, empty frames at f1494, ceiling pattern, fill light on MAIN in S3.
- Limb check (arms/hands vs torso/head/legs and vs Boat/Tablet/Pole, every 4th frame, in frustum): 0 hits on f1–81 (S1) so far;
  the full run is repeated on the final package.
- Package: `WTF-018_v201_60fps.blend` md5 782f01be6dd56c1d724664fa630a6fdd, 39 MB, factory-startup OK, all packed, VO strip.
- Split render: `render_range.sh` + `RENDER_READY.md`; measured 14–19 s/frame (540×960, 8 spp). Range 1 rendering here.
  ETA all segments ≈ 1 h after the helpers start; then assemble, watch every frame, 2K.
