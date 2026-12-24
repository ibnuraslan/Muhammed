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
