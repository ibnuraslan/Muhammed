# ESC-004_v201: build status log

**SHEET MISMATCH FLAG (brief):** the sheet title is "Line Up Every Cigarette Made in One Year", but the script text is about
digging a 1 km² pit on the Moon and filling it with every discarded cigarette filter. This film follows the SCRIPT text as
written (brief instruction). The client should confirm the title, or send the intended script.

## 20:30 UTC, Dec 23 (T+0:25)
- Read CLAUDE.md, LESSONS_LEARNED, PRODUCTION_RULES, STYLE_ANIMATED, FINAL_PACKAGES, the sheet brief and batch3_nl CAST_AND_BRIEF.
- Director plan written and audited (pass 2 PASS): `blender/director/plans/ESC004_PLAN.md` (16 beats, f1–6889, MAIN on screen ~62 %).
- Timing from the script (no VO yet): `TIMING.md`, `words.json`. Speech ends 113.04 s (f6783); the logo tail runs to f6889.
- MAIN rig extracted from the packed C27 file (`scripts/extract_rig.py`); the C32 hair/skin fix is applied at build time.
- Assets: Poly Haven moon scans (CC0), Solar System Scope Earth textures (CC BY 4.0), Sketchfab CC-BY via Objaverse
  (shovel, cargo spaceship, astronaut, moon rover, dump truck).
- Next: sets (Moon pit + iron ring, Earth yard, space diorama), then the film script, test frames, preview.
- Nothing has been sent to the client.

## 21:20 UTC (T+1:15)
- Sets built (`scripts/set.py`, 4 s): the Moon (1 km² pit with sinking floor, soil berm, 10-course iron ring 360 m high
  with a walkway lip, horizon ring, rocks, rover, sky Earth), the Earth yard (filter mountain, 5 conveyors, work heap,
  dial, launch pad + chute, 40×25 fleet field, truck, DA KRAS FILMS sign) and the space diorama (Earth + Moon spheres).
- Film (`scripts/film.py`, ~2 min): MAIN with a clear bubble helmet, collar and backpack on the Moon (helmet off on Earth);
  the shovel is his only grip (right fist on the D-grip, left fist sliding along the shaft to a reachable point; fist
  centres measured on this rig, see `checks/`); 6 rigged astronaut diggers; boundary line, 5 FT pole, berm slumps with
  dust, iron courses dropping, holo order card, ruler, ships/fleet (GN wave launch), Moon mountain, pit fill, rising pile;
  camera-locked HUD counters (GN string, keyed values, no scripts); one camera (PCHIP, constant jumps at 8 whips).
- Test sheets: 2 rounds (46 + 55 frames) fixed HUD string order, float-precision garble on far sets (sets moved closer),
  hook framing, collar over the mouth, edge-on card, mirrored ruler labels, black look-up frame, shadowed berm, B10/B14
  framing, stream "poles", hand close-ups: left hand off the shaft (arm 0.53 m; fixed with a deeper lean + reach search).
- Measured preview cost: ~5.5 s/frame at 540×960, 4 spp + OIDN, 4 threads.
- SFX: 357 visible-source cues (CC0 Freesound) in `scripts/mix_sfx.py`; captions auto-chunked (99 chunks, fixed style).
