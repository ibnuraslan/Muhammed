# MimePolice_v201 (C31): build status log

## 12:50 UTC, Dec 23 (T+0:25)
- Read CLAUDE.md, LESSONS_LEARNED, CAST_AND_BRIEF (batch3_nl), HQ_V2_BRIEF, C31 brief + VO (44.43 s), COMPETITOR_DEEP_ANALYSIS, negative README.
- Director plan written and audited (pass 2 = PASS): `blender/director/plans/MimePolice_v201_PLAN.md` (13 shots / 51 framings, f1–2700, ~62% close-ups, MAIN ≈50% screen share).
- Blender 5.2.2 installed in the container. MAIN rig extracted from the C27 v201 package (`scripts/extract_rig.py`), hair/skin fix from C32 v201 (`scripts/hairfix.py`).
- Mime wardrobe as shader/attribute work (`scripts/mime_look.py`): white greasepaint face, black eye marks, Breton stripes on tee + forearms, white gloves, black trousers/shoes; beret prop (Child Of head).
- Assets: Sketchfab CC-BY (police hat, beret, VW Beetle, Canyon taxi, BMW E30, money set, traffic light, ...) + Poly Haven CC0 textures/props downloading.
- Supporting rigs (YOUNG, SECOND, OLDER, WOMAN) not yet on `claude/cast-nl-rigs` (branch not found at 12:45). Building set + MAIN shots first.
- No render timing measured yet.

## 13:35 UTC (T+1:10)
- Set built (`scripts/set.py`, ~30 s): colonial intersection with 40+ facades (procedural louvred-shutter windows, lit shop fronts,
  striped awnings, Spanish shop signs, iron balconies, bunting, cables), city hall with a stone balcony + banners, zebra (6 bars that
  rise into the chart), traffic lights, lamps, plants, cafe tables, fruit stall, background roof grid + domed church; client sky
  gradient #2CD3D9 -> #B8D8E0 for camera rays, Poly Haven pure-sky HDRI for light. Hero taxi baked from Sketchfab (CC-BY) with
  spinning wheels, open driver window, DA KRAS FILMS door decal, checker band.
- Film script (`film.py` -> `shots.py` -> `devices.py` -> `camera.py`, rebuild ~2 min): all 13 shots of the plan staged to the VO
  (f1-2700), multi-actor framework (`actors.py`), note hand-over baked to the finger bones, cap fling, 560-cap rain with a "≈2000"
  counter, invisible-box routine, leap + somersault, stop palm, horn mirror, tiptoe, strut, cards, the zebra-to-chart ending, 14
  highlight devices (compositor outlines/fills), red pins, red X, dotted path, lime ring, -50%+ readout; captions (fixed client style,
  46 chunks) and a 132-cue visible-source SFX mix (CC0 Freesound) ready.
- Three low-res staging review rounds (every 15th frame) fixed: black frames from cameras inside bodies/buildings/the taxi, the mime
  shader lost to a material-name collision, lamp/traffic-light lens blockers at MAIN's corner (corner moved), balcony iron rail
  blocking the mayor (now a stone parapet), black-speck caps (now white-topped, near-lens rain added), arm crossing the torso at
  the pocket, hand-to-mouth (removed), giant-hand macros (re-framed), a closed card crate (now open).
- **Supporting rigs still missing** (`claude/cast-nl-rigs` not on the remote at 13:23). SECOND/OLDER/YOUNG/WOMAN + 2 extras are
  MAIN-rig placeholders with costume recolours so staging/cameras can be finished; they will be swapped for the real cast rigs
  when READY.md lands. Nothing is rendered for delivery with placeholders.
- No final s/frame measured yet; staging stills render at ~1 s/frame (180x320, 4 spp).
