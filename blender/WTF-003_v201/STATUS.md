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

## 02:25 UTC (T+3:00): watched frames, fixes, render queue
- Watched every rendered frame range by range as contact pages (frame numbers burned in). Fixed and re-queued:
  - f1–215 (hook/SECOND): claw-shaped grips → thread pull with a loose cup grip, the hand then rests flat on the drape; camera goes to
    SECOND's masked face, not his hands; eye tape is skin-tone (white read as blank eyes); the car card turns to the camera.
  - f597–683 (kitchen): MAIN held the mug at a locked straight arm → held close to the chest, elbow bent.
  - f967–1145 (scanner + monitor): the boom monitor's back panel blocked the lens and the camera passed through the gantry ring and the
    monitor (black/grey/white frames) → re-staged: scanner seen from the foot of the table, a whip, then the monitor from the front-left
    with OLDER in profile while the radiograph builds; the gantry stays parked over the table until the camera has left (ray check: 0
    blockers). Limb check after OLDER's surgery fix: MAIN 0, SECOND 0, OLDER 0.
- Known, accepted for this preview (time): the racing wall clock in S10 is out of frame (the "three hours" line rides on the VO and the
  surgery); 2–3 short whip frames land on plain walls (≤0.1 s each); MAIN's kitchen expression reads stern more than happy.
- The three helper sessions never started (platform session limit) and were archived. Everything renders here: range 2 at 3 spp,
  range 3 at 2 spp, the rest at 1 spp (OIDN; the 6/3/1 spp test frames look the same in this bright look).

## 03:15 UTC (T+3:50): preview assembled and watched; NOT client-ready until the grade is in the .blend
- All four segments rendered here and pushed (`segments/seg_*.mkv`, LFS); `WTF-003_v201_preview.mp4` = 540×960, 930 frames, 31.0 s,
  VO + 57 visible-source SFX + captions (CC-BY line 21–26 s). `WTF-003_v201_2K.mp4` (1440×2560 upscale, 43 MB).
- Watched every frame (contact pages per range, then the assembled film at 10 fps with captions). Fixes made during the render are listed
  above; the re-rendered ranges were checked after they landed.
- **Style gate:** the raw render failed (2/5: saturation 0.22, vivid 0.04, contrast 0.15). The preview and the 2K carry a post grade
  (ffmpeg `eq=saturation=1.6:contrast=1.22:brightness=-0.03`) → **PASS 4/5** (`checks/style_check.txt`). **The packed .blend does not yet
  contain a matching grade**: before any farm render, the grade must be put into the file (material saturation / compositor) and
  verified on test frames against this preview. Until then this package is ON HOLD.
- Remaining known issues (honest list for the director): racing wall clock out of frame in S10; OLDER is only at the frame edge while
  the X-ray builds; SECOND's cupped hand still reads slightly hooked for ~0.5 s at medium distance (f69–71, f1679–1690); 3–4 whip frames
  land on plain walls (≤0.1 s each); MAIN's kitchen face reads stern rather than happy; the ward bed scan is cluttered in the S11 move.
- Preview samples: range 2 at 3 spp, range 3 at 2 spp, the rest at 1 spp (OIDN), with persistent data.
- Nothing has been sent to the client. No paid renders.

## 03:23 UTC: director rules (02:38 / 02:51 messages) applied by re-assembly (no re-render)
- Credit line: removed from mid-film; now only on a **2 s end card** (`scripts/end_card.py`; preview and 2K are 33.0 s = 31.0 s film + card).
- Audio: peak **−6.6 dBFS** (was −5.5), the constant hum/motor beds removed (possible hiss), mug/clink/tick/roll lowered so every SFX sits
  well under the VO (mean −27 dB). Captions unchanged. Style gate still PASS 4/5 (`checks/style_check.txt`).
- Sky: the only sky is the kitchen window: flat aqua emission, no clouds. ✔
- Outlines: the only outlines are the plan's named highlight on the clamp (yellow on "clamp"/"sitting beside", red on "broken apart"),
  plus ring pops on the clamp, crack and pain point. No outlines on people.
- Hook rule: frames 1–120 are a 3D macro of the surgeon's gloved hands pulling the last stitch, camera moving, then up to his face and
  across to MAIN asleep. No screen or graphic in the opening. The push-in is gentle rather than dramatic: flagged for the director.
