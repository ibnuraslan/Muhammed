# SurpriseExecution_v201 (C24): build status log

## 12:50 UTC, Dec 23 (T+0:20)
- Read CLAUDE.md, LESSONS_LEARNED, CAST_AND_BRIEF (batch3_nl), HQ_V2_BRIEF (captions/sky), the C24 brief + VO (54.06 s, 150 words),
  COMPETITOR_DEEP_ANALYSIS (NL-*, F1–F13), negative README.
- Director plan written and audited (AUDIT: PASS): `blender/director/plans/SurpriseExecution_v201_PLAN.md`
  (75 set-ups, f1–3270, MAIN ≈77% on screen, ≈62% close-ups).
- Blender 5.2.2 installed (missing in this container). C27 pipeline scripts + the C32 hair/skin fix fetched; MAIN rig (Grafter)
  available from the packed C27 file.
- Cast: OLDER (judge) and SECOND (guards) rigs are NOT on `claude/cast-nl-rigs` yet (branch does not exist). Their existing
  GLB exports were downloaded (no credits spent) as a fallback. Sets + MAIN shots are built first.
- No render timing measured yet.

## 13:25 UTC (T+0:55)
- Sets built (`scripts/set.py`): courtroom (oak wainscot + judge panelling, raised bench with brass rail, nameplate, seal, two
  banners, gavel + sound block, books, jug, mic, files, defendant table/chair, bar rail, public benches, windows), cell (two-tone
  teal walls, barred front with a hinged door, Sketchfab metal cot + mattress/pillow/blanket, steel toilet/sink, shelf with tray/cup/
  spoon/books, high barred window, tally marks, pipes, vent, lamp) with the CALENDAR board (DA KRAS FILMS header, MON–FRI cards),
  and a 26 m corridor (brick, neighbouring cells, fluorescent strips, notice board, extinguisher, camera, numbers).
- Cast: `claude/cast-nl-rigs` still does not exist, so OLDER and SECOND were rigged here (`scripts/rig_support.py`: MAIN's Mixamo
  skeleton fitted to the Tripo GLB, bone heat on a voxel proxy, 0 unweighted verts; pose sheet checked). Judge costume
  (`judge_fix.py`): baked flat cap recoloured black (a removal attempt read as a helmet, so it was dropped), black robe shell skinned
  to the rig with a V opening that shows his scarf. Guards: hoodie recoloured navy/slate + brass badge.
- Film script complete (`film.py` → `perf.py` → `cam.py`, rebuilds in ~30 s): judge's gavel slams (Child Of his fist), MAIN's
  court/cot/board/lying/escort performance with ~150 face beats, guards' entrance + sleeve grips, calendar devices (ignite, lime/red,
  moon bands, FRI shatter, THU/WED/TUE/MON burns with embers, WED re-form, SURPRISE stamp), 71 camera set-ups with whips.
- First test sheet rendering now (one frame per set-up, 270×480: ~8 s/frame per 2-thread worker).
