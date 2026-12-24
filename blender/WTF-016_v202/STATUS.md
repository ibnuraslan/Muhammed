# WTF-016_v201 "Their Own Photo Was Hanging in the Vacation Rental": build status log
Branch `claude/wtf-016-v201`. Nothing has been sent to the client. No paid renders.

## 09:45 UTC Dec 24 (T+0:55)
- Read CLAUDE.md, LESSONS_LEARNED, PRODUCTION_RULES, STYLE_ANIMATED, the sheet brief + batch3_nl cast brief (split rendering protocol).
- VO `blender/director/vo/WTF-016_VO.mp3` transcribed (faster-whisper small.en): 104 words, 0.00–34.62 s, **matches the script word for word**
  (`timing/WTF-016_VO.words.json`).
- Director plan written and audited (pass 1 = PASS with 4 fixes): `blender/director/plans/WTF-016_PLAN.md` ("photo portal": the camera
  pushes into the print, becomes the drone that took it a decade earlier, and pulls back out into the same room).
- Build deviations from the plan (simpler = safer): no walk-in (MAIN already stands on the doormat, the camera rises up his body); WOMAN
  (adult daughter) is revealed standing, no steps; the phone is held flat on the palm (speakerphone, lit call screen with icons only, no
  text) instead of at the ear; the beach-house model was dropped (it read as an odd structure), S7 banks along the shoreline instead.
  The 10-years-younger daughters in the print are scaled WOMAN copies (the kids cast are both boys); the brother = CHILD_TEE (decimated).
- Built (`scripts/build.py` + `film.py`, `sets.py`, `camera.py`; rebuild ≈ 90 s): bright aqua rental living room (Poly Haven CC0 sofa,
  tables, plants, lamp, suitcase, plaster/laminate textures; door open to a porch, palms and an aqua sky; DA KRAS FILMS on the coir doormat
  and on a welcome plaque under the print), the beach set (stylised sand, turquoise sea with foam and wave lines, umbrellas, towels, palms),
  the photograph = a 4096×2560 top-down render of the beach set (+ a 4× inset over the family for the macro pushes), colour-calibrated so the
  print matches the live 3D beach at both push-through cuts, Sketchfab CC-BY drone with prop discs, yellow highlight rings, viewfinder brackets.
- Captions (39 chunks, 1 line each) + translucent 2 s end card (logo + CC-BY line over the still-moving last shot); SFX mix (visible sources
  only), peak −6.6 dBFS.
- Now: motion proxy (270×480, every 8th frame) being watched; then fixes → package → split render.

## 10:20 UTC (T+1:30)
- Motion proxy (270×480, every 8th frame, all 2220 frames) **watched start to finish** and fixed: S1 door leaf blocked the lens (door now
  swung outward), logo cropped/squashed (re-framed, correct aspect), the beach copies had taken the room cast's names (the room grabbed the
  young-MAIN rig with a raised arm; an unanimated copy stood at the origin) → copies renamed; S2 whip passed a blank wall for 0.27 s → faster
  whip onto the print; S3 point (finger now ~25 cm clear of the print, starts after the camera reveals him, no hand from the frame edge);
  S6 phone held flat on the palm with a lit call screen (icons only); MAIN's head no longer cut before the S6 push; S7 bank along the shore
  (house model dropped); S8 centred on the family; S9 ends pushing in to MAIN's disbelieving look (was a 5 s small wide); print colour
  calibrated to the live beach at both push-through cuts (measured water RGB within ~5 %).
- Checks on the packed file: limb check (arms/hands vs torso/legs/other arm, hands vs print + phone; every 6th frame, in frustum)
  **0 hits for MAIN and 0 for WOMAN** (`checks/limb_*.json`); no seats, no kneeling; no side gags; SFX visible sources only; audio peak −6.6 dBFS.
- Style gate: raw proxy 2/5 → with the assembly grade (`eq=contrast=1.3:saturation=1.6:gamma=0.85`) **PASS 4/5** (contrast 0.16 low).
- Package pushed (5e235c5; md5 b98bfc50…; 92.6 MB after de-duplicating shared prop meshes/textures). Split render: range 1 rendering here
  (~14.6 s/frame → ETA 11:15). Three helper sessions for ranges 2–4 were created but **refused to start (account session limit)**;
  retrying them later, otherwise this session renders ranges 2–4 after range 1 (single-machine ETA ≈ 14:20 UTC).

## 12:30 UTC (T+3:40): preview done
- All four lossless segments in `segments/`: 1–555 (this session), 557–1111 and 1113–1667 (helper sessions, on md5 d4b373ad…),
  1669–2220 (this session; its helper never got a start slot and was archived). Full 540×960 30 fps preview assembled
  (`WTF-016_v201_preview_540.mp4`, 37.0 s, 1110 frames, VO + SFX + captions + translucent 2 s end card) and the 2K
  (`WTF-016_v201_preview_2K.mp4`, 1440×2560, 52.8 MB).
- **Watched every frame**: contact pages of every preview frame of all four segments (22 pages) + full-size zooms (doormat logo, plaque,
  faces, the point, the phone hand) + the assembled file at every caption change and the end card.
- Fixed during the render: the welcome plaque board sat behind the wall (logo read as floating text) → package fixed (md5 d4b373ad716fa4d6931fc84b30a0b9f9),
  range 1 re-rendered from f187, helpers restarted on the fixed file before rendering their ranges.
- Style gate on the final preview: **PASS 4/5** (saturation 0.43, vivid 33 %, highlights 19 %, brightness 0.68, teal 89 %; contrast 0.16 low).
  Audio peak −6.6 dBFS. Limb check 0/0. Credits only on the end card; the last shot keeps moving under it; aqua sky, no clouds.
- **Open items for the director's review** (watch these in the preview):
  1. S6 phone hand (f1080–1296): fingers wrap round the far edge of the phone (a one-hand hold); they read slightly chunky in the
     close-up. A flat-palm variant clipped the thumb through the phone, so the original was kept.
  2. S9 wide two-shot (f1905–1990, ~1.4 s of film, 2.5 s incl. the run-up) is a slow drift with head turns: the slowest stretch of the film.
  3. S4 two-shot (f659–735) is a similar slow push before the move into the print.
- MAIN screen share: S1–S3, S6, S9 + the young MAIN in the print/flashback ≈ 70 % of the film.
- Nothing sent to the client. No paid renders. Package unchanged since md5 d4b373ad716fa4d6931fc84b30a0b9f9.
