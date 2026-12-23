# HighwayHouse_v201 (C32, from-scratch rebuild): build status log

## 09:00 UTC, Dec 23 (T+0:10)
- Read CLAUDE.md, LESSONS_LEARNED, HQ_V2_BRIEF, the C32 brief + VO (42.37 s), COMPETITOR_DEEP_ANALYSIS (NL-*, F1–F13), negative README.
- Director plan written and audited (pass 2 = PASS): `blender/director/plans/HighwayHouse_v201_PLAN.md` (14 shots / 52 framings, f1–2543, ~57% close-ups).
- C27 pipeline fetched (scripts, compositor devices, grade, render/caption/SFX scripts). The Grafter rig extracted from the packed
  C27 file (animation cleared, IK constraints stripped, recentred on the hips). Hair fix prototyped: strand bump + roughness/colour
  variation on Main_Hair and on the moustache/brow pixels of Main_Skin, plus skin SSS (C27 director fault 3).
- Assets downloaded: Sketchfab CC-BY (Hyundai excavator, wheel loader, road roller, lorry, BMW E30, Volvo 240 pair, VAZ-2103,
  10-car pack, station wagon, rural house) + Poly Haven CC0 (asphalt, concrete, plaster, floor, grass textures; dusk + day HDRIs;
  28 interior/road props).
- Next: sets (EXT highway ring + house, pipe tunnel, kitchen), then the film script. No render timing measured yet.

## 10:16 UTC (T+1:26)
- Sets built (`scripts/set.py`): elevated 6-lane highway lens (two 3-lane carriageways on embankments, concrete retaining walls,
  lane paint, W-beam rails, sodium lamps) around the house on its island; 22.6 m concrete pipe tunnel under the south carriageway
  (bevelled collars, warm strip lights, headwalls); service lane; brick terrace + porch ledge; kitchen interior (teal plaster,
  worn floor, 30+ Poly Haven props, dish rack with 6 plates, the framed photo of the house in fields).
- Film (`scripts/film.py` → `props_fx.py` → `shots.py` → `devices.py` → `camera.py`, rebuilds in ~50 s): blue-hour hook with
  light-streak lanes + logo truck, day survey stage, construction time-lapse (embankment rises, asphalt revealed behind the
  roller, loader buries the torn cheque), 42 traffic cars that flood in at "traffic started", day→blue-hour blend, kitchen truck
  with the DA KRAS FILMS trailer, dish rattle, the photo falls, packing, the drive away with the cyan ghost cheque.
- Devices: house/pipe/home/photo/road-ring outlines (compositor by object index), lime $ counter ($1,000→$200,000+), red survey
  dashes, red ring on the first car, cyan vibration rings (dishes + table), ghost cheque (D1/D5, rejoins + dissolves upward).
- 3 test-sheet rounds (56, 42, 128 frames) fixed: blank whip frames, camera inside his shoulder (OTS shots), unreachable hands
  (developer, rail pat, pipe rim), pipe visible before it was built, car seat in the back row, hands left behind during walks
  (arm stretched out while carrying the box), legs/IK keys drifting across shots, visible area lights, mirrored counter text.
- Grade (43 test frames at 216×384, above the caption band): luma ~93, p2 16, p98 205, SD 47–48, colourfulness 45–49, S 0.34.
- **Preview render started 10:10**: 540×960, every 2nd frame (30 fps), 6 spp + OIDN, motion blur, 2 workers × 2 threads.
  Measured 29 s/frame per worker → 14.5 s/frame overall; 1272 frames → **ETA ≈ 15:20 UTC**. Captions (fixed style, 40 chunks)
  and the SFX mix (99 CC0 Freesound cues on visible actions + traffic bed) are ready.
