# WTF-003_v201 "The Clamp Was Inside Him for 18 Years": build status log
Branch `claude/wtf-003-v201`. Nothing sent to the client. No paid renders.

## 23:40 UTC, Dec 23 (T+0:15): VO MAPPING IS SHIFTED (director, please read: it affects every WTF film)
Transcribed every `blender/director/vo/WTF-0*_VO.mp3` (faster-whisper small.en). The files do NOT match their IDs:
| File | Actually contains |
|---|---|
| WTF-002_VO.mp3 | WTF-002 cockroaches (OK) |
| WTF-003_VO.mp3 | **WTF-009** tiny robots / blood clots |
| WTF-004_VO.mp3 | WTF-004 seed in eye (OK) |
| WTF-005_VO.mp3 | WTF-005 exploding birth (OK) |
| WTF-006_VO.mp3 | WTF-006 30 keys (OK) |
| WTF-007_VO.mp3 | WTF-007 worm in eye (OK) |
| WTF-008_VO.mp3 | **WTF-003** clamp (this film) |
| WTF-009_VO.mp3 | **WTF-010** muscle robot |
| WTF-010_VO.mp3 | **WTF-011** secret apartment |
| WTF-011_VO.mp3 | **WTF-012** brain cells / video game |
No recording exists for **WTF-008** (sewing needle). This film uses `WTF-008_VO.mp3` (30.67 s, matches the WTF-003 script word
for word), copied as `WTF-003_v201_VO.mp3`; words in `timing/WTF-003_VO.words.json`.

## 00:25 UTC, Dec 24 (T+1:00): plan, build, split render
- Director plan (fast, audited pass 2 = PASS): `blender/director/plans/WTF-003_PLAN.md` (11 shots, f1–1860). MAIN = the man (lead,
  every shot; 36 → 54 via a greying AGE value), SECOND = 1998 surgeon + 2016 assistant, OLDER = 2016 lead surgeon.
- The director's VO correction (4edf328) was checked: the new `WTF-003_VO.mp3` is byte-identical to the recording already used here,
  so no retime. (A reply via send_message to the director session was refused by the platform.)
- Built from the SUR-001 v201 packed file as the set/cast library (`scripts/prep.py` strips its animation and story props), then
  `scripts/film.py` (+ `perf.py`, `devices.py`, `camera.py`, rebuild ~30 s): 1998 OR (stitching, eye tape, empty clamp slot), the abdomen
  cutaway on the sky-blue stage (skin/fat/muscle/peritoneum shell + CC-BY intestines + the CC-BY pean clamp: whole → crack → broken
  in two), the ward, a new kitchen (Poly Haven CC0 props, logo mug), the 2016 OR (gantry scan, X-ray on the boom monitor, surgery,
  racing wall clock, kidney dish), ward at 54 (dish + logo), 1998 loop ending on the frame-1 composition.
- Plan deviations: set changes are whip-pans (no camera through the tee/drape/window: "camera inside a body" fault); the season tree
  is dropped; OLDER's mask only in surgery (it sat below the nose); the plan's sticker card is a 3D card with the CC-BY wrecked car.
- Test sheets (6 rounds) fixed: black frames inside the gantry ring, gantry filling the frame, clamp too big, gown colour not switching
  (group-input keys do not evaluate → Value node), clay-white grey hair → textured salt-and-pepper, dish pieces sunk under the dish
  walls (OR clamp rescaled to a real 15 cm), forearm pushing into the tee, sleeping eyes showing a white sliver → eye tape.
- Packed `WTF-003_v201_60fps.blend` 94.4 MB (factory-startup OK, 0 libraries, VO packed, f1–1860, 1080×1920 60 fps).
- Split render: `render_range.sh` + `RENDER_READY.md`. ~7.5 s/frame (4 threads, persistent data). Range 1 (f1–465) rendering here
  since 00:25 UTC. (Clock times in the first version of this entry were wrong by 30 min; corrected.)

## 00:55 UTC (T+1:30): render
- Three helper sessions were created for ranges 2–4, but the platform refused to start them (session limit). One restart request sent.
- Watching the first frames found two faults, both fixed and repacked (render restarted): SECOND's pinch grip read as a claw in the
  hook macro (restaged: the macro frames the stitches and the taut thread; the hand reads at medium distance with a loose cup grip),
  and SUR's anaesthesia drape arch crossed the abdomen field (hidden).
- 4 single-thread workers ran out of memory and 2×2 threads was slower than one 4-thread process. A profile showed sampling dominates
  (6 spp 15 s, 3 spp 10 s, 1 spp 6 s at the heaviest shot) and OIDN gives the same picture at 3 spp in this bright look, so the
  preview renders at 3 spp. All four ranges are rendering back to back here since 00:51 UTC (est. 6–12 s/frame, ETA ≈ 03:00 for
  all 930 frames); helper segments, if they appear, are used instead.
- Captions (34 chunks, CC-BY line at 21–26 s) and the SFX mix (57 visible-source cues, CC0) are built (`scripts/captions.py`, `scripts/mix_sfx.py`).
