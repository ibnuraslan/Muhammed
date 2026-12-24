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

## 10:31 UTC (T+1:40)
- No helper sessions arrived (messaging the director session is blocked from this cloud session), so every range renders here:
  two workers on a 40-frame chunk queue (`scripts/worker.sh`), 4 spp + OIDN, no motion blur (measured 2× faster, same look).
- Watched the rendered frames so far (f1–319, f1327–1613) on contact pages of every preview frame. Fixed and re-staged:
  S1 hook (the "point" read as a hanging arm, then as a fist toward the lens: now the left arm points forward-left in profile,
  finger visible, face to camera, no grin; camera reframed); S4 f1463–1615 near-empty frames (camera lost the dolphin, trevally far away):
  the camera now tracks the dolphin, the full-bellied trevally passes 1.6 m from the lens, the dolphin shadows it, the new school behind.
- Seagrass sway removed (2 cm, invisible; saves a per-frame rebuild of 450 objects).
- Style gate: raw frames fail (milky); the per-set grade in `scripts/assemble.sh` passes 4/5 on both sets (reef: sat 0.36, vivid 20 %,
  highlights 15 %; boat: 4/5). Audio: mix peak −6.4 dBFS (director rule ≤ −6 dB).
- Final package md5 f3b14294fa252ced8c2f363f90a5e3c1. ETA all frames ≈ 12:00 UTC, then assemble, watch every frame, 2K, push.
