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

# v202 (director review of v201: FAIL on pacing/opening) — 22:18 UTC Dec 24
v201 left untouched. v202 = the v201 package patched by `scripts/v202_patch.py` (md5 d600addc2b02f363d3a96802e381e4cf); only the changed ranges were re-rendered
(f1–431, f521–657, f1251–1849: 585 preview frames, 4 helper sessions + this session) and spliced into the v201 segments (`segments/`;
originals and patches kept locally in segments/orig, segments/patches).
- **0:00–0:01 opened on legs** → S1 now opens on MAIN's upper body/face in the doorway with a push-in (f1–186).
- **5.25–10.0 s: ~4.75 s of print/swimmers without a character** → print push f238–315 (1.3 s, ends 5.25 s), NEW S2b f316–431 =
  MAIN's reaction close-up (push-in, brows up/stunned), print push + ring 1 f432–520 (**1.5 s**), side-by-side with MAIN + the point from f521.
- **21.25–30.0 s: ~9 s of aerial** → aerial cut to **3.0 s in two moving pieces**: S7 f1297–1405 (1.8 s, rising with the drone) and S8
  f1576–1647 (1.2 s, drone POV rising, brackets close, shutter on "captured"), intercut with the family reacting in the room: S7b f1406–1575
  MAIN on the call looks up at the print (push-in), S8b f1648–1786 the daughter turns to her father and laughs (push-in). The phone stays in
  his hand through these shots (released on the cut to S9). Brackets now only in S8.
- MAIN's teeth sit visibly between his lips in tight frontal close-ups (rig trait, also faintly in v201 S6): hidden only in S2b and S7b;
  expressions there are brow-only (eyes_wide made the eyes look googly). SFX re-timed to the new cuts (waves/drone only while on screen).
- Watched: every frame of the six re-rendered patches (contact pages) + the assembled preview at each new cut. Style gate **PASS 4/5**,
  audio peak −6.6 dBFS, 37.0 s. Previews: `WTF-016_v202_preview_540.mp4`, `WTF-016_v202_preview_2K.mp4`.
- Still open from v201 (not in this review): the S6 phone hand reads slightly chunky; the S9 wide is a slow drift.
