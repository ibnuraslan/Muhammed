# ESC-004_v207: "Fill a Moon pit with every cigarette filter" (sheet title: "Line Up Every Cigarette Made in One Year")

**Status: v207 = v206 + the director full audit and the Dec 28 client rules (story order, highlights, no titles/logos), fully re-rendered. v206 = v205 with the ending re-composited for the client rule of Dec 28 (no end card; one small credit line over the final shot). v205 = v204 + the fourth director review (FAIL on grey hair + lifeless standing → fixes below). v204 = v203 + the third director review (FAIL → fixes below). v203 = v202 + the second director review of Dec 24 (FAIL → fixes below). v202 = v201 + the first review. Preview assembled from the v201 renders plus
v202 patch renders, watched by this session. NOT client-approved. Nothing has been sent to the client.**

## v207 changes (director full audit + client rules, Dec 28)
1. Story order: nothing appears before the VO says it. "Take seven people to the Moon": MAIN stands and looks round
   (Earth, the crew), open hand towards them, camera pushing in. "Give each of them a shovel": the seven shovels pop in.
   "Mark out an area": he holds his shovel planted and points at the boundary. "Now start digging": the dig starts.
2. No flat titles: every camera-locked label and counter is gone (the VO carries them). Numbers in the scene: the
   5 FT pole on the pit wall, the height ticks on the iron wall, and the yard board beside the pile (now a counter:
   "N TRILLION", later "+N BILLION").
3. No logos: the DA KRAS FILMS board logo and the ship logos are removed (the board is the counter). No end card
   (v206): one small CC-BY line over the last 2 s of the final shot.
4. On the Moon: black sky with stars and Earth; the wall top he stands on is lunar regolith (crater scan), not a flat
   grey slab; MAIN wears a white spacesuit (suit shell on his own rig, grey gloves and boots, chest pack, backpack,
   bubble helmet, face visible). Tee and chinos on Earth.
5. Reframed: the slump (over his shoulder, MAIN large), the wall rising (wide cut to ~1.4 s, then close on MAIN and his
   face), the pad beats under the Moon (more camera travel, finger count, look back with a shrug), the wall top
   "300 trillion left" (closer, two beats), 1:31 (push-in, points down at the fill, head shake).
6. Highlights: the film has no ring/circle highlights (the round shapes are his helmet bubble and collar).
7. SFX: shovel cues start at "now start digging"; a pop when the shovels appear; ticks only for the board counter.
8. 1:08.4: the whip pan up to Earth passed through ~0.4 s of empty black sky; now a hard cut from MAIN to MAIN + Earth.

## v206 changes (client rule, Dec 28: no logo card, no end card, ever)
1. The 2 s DA KRAS FILMS end card is gone. The film ends on the final action shot (MAIN shovelling at the next pile,
   camera moving) at 100.62 s; the audio fades out over the last 0.6 s.
2. The CC-BY credit is ONE small line over the last 2 s of that shot only (98.62–100.62 s): Inter SemiBold at
   0.008×H (15 px at 1080×1920), white at 55% opacity, soft shadow, bottom ~60 px above the frame edge
   (`scripts/credit.py`, overlay `ESC-004_v207_credit_1080.png`). CC0 assets are not listed (no attribution required).
3. No new 3D render: the picture is the v205 assembly (v201–v205 segments); only the composite changed. The packed
   .blend is the v205 scene, repackaged under the v206 name.
4. Not changed: the in-world DA KRAS FILMS yard sign and ship livery (set dressing from the plan, not a title card).

## v205 changes (fourth director review, of the v204 preview)
1. Grey hair in the helmet shots against the red wall (B13, ~1:19–1:24): the hair's own specular sheen read silver,
   not the helmet glass (checked with the helmet hidden). For script frames 5330–5639 only, the hair is matte and low
   in specular (Specular IOR Level 0.08, roughness 0.75–0.95, darker base) and the visor veil is thinner. Reads dark
   brown; every other shot keeps the approved hair.
2. Acting in the standing holds (IK gestures faded in/out over 10 f, same shots and cameras):
   - 0:16.75–0:19 "loose and dusty, keeps collapsing": shrug, points at the pit floor, "whoa" spread.
   - 0:21–0:25 wall rising (behind view): points up the wall, head shake, both hands up.
   - 0:45–0:50 at the pad: shrug at the trip count, "whoa" at the years.
   - 1:22–1:27: fist pump at FULL (elbow down), points into the pit, points at the mountain, shrug, head shake.
   - 1:28–1:31: points down at the rising fill, head shake, shrug, "whoa" as it climbs.

## v204 changes (third director review, of the v203 preview)
1. MAIN large and reacting where he was tiny/absent: the finished ring (B04 end, no aerial), MAIN + Earth closer (B05),
   straight into the Earth yard on MAIN (no empty descent), B16 opens on MAIN at the next pile.
2. B06/B07 object shots (mountain, dial, chute) cut to ~1.1–1.3 s each with MAIN cut-ins between.
3. B08 at the pad: every shot moves (push-ins, an orbit, a dolly) and he points up at the Moon (right arm).
4. Closer on MAIN: end of the fleet launch, the Moon-mountain start, B11 (now alternating his face and the heap),
   B13 at the pole, B14 on the wall top, B15 over-the-shoulder shots.
   After the first full watch of v204, three more were tightened: B13 at the pole (over his shoulder down at the 5 FT
   mark, then a push on his face as it fills), the following pit wide (close over his shoulder, MAIN centred), and the
   B16 opening (medium on MAIN at the next pile, drifting).
5. The review's "blank sky at 0:40.75" is MAIN watching the launch in v203 (checked frame by frame); its "1:40–1:41.75
   empty ground" fell in the old end card (100.6–102.6 s), which v206 removes.

## v203 changes (second director review, of the v202 preview)
1. MAIN in the remaining near-empty shots: the 1 km² reveal (over his shoulder), the Earth-in-sky moments (B05 in the pit,
   B11 on the wall top: long lens, Earth large behind him), the end of the launch (his face following it), the Moon
   mountain start (over his shoulder on the wall top), B12 into the pit, B13 → B15 transition (hold on him, then cut).
2. The order is a tablet in MAIN's right hand (IK grip on its edge) with a 1 s close insert of the screen; no full-screen
   card, no black frame.
3. One orbit-diagram piece only (~1.5 s, 41–42.5 s). The rest of B08 is MAIN at the launch pad under a Moon in the Earth
   sky (new `SkyMoon`), reacting (looks up, counts, head shake) while the counters run. The B10 space bit is gone: MAIN
   watches the fleet lift and the swarm head for the Moon from the fleet field.
4. B09 ship field: MAIN in the foreground of every shot (hull, rows, launch).
5. B02/B03 and B15: the camera cuts between his face and over-the-shoulder views (no long back-view stretches).
6. Camera solver fix: the Euler solution is chosen closest to the previous frame (one frame, f4869, had blended through
   an equivalent-rotation flip after the VO retime); a spike scan of the packaged camera now finds none.
7. Automatic framing check (`scripts/framecheck.py`): MAIN's chest projected into the camera every 3rd frame of every
   re-staged range; 3 single marginal frames remain.

## v202 changes (director review of the v201 preview)
1. Audio: SFX a further 6 dB down (12 dB under the VO); sample peak -7.5 dBFS so the AAC encode stays <= -6 dBFS. The 4 kHz
   band flagged in the review is the client VO's own sibilance (same level in the raw VO); the VO is untouched.
2. MAIN in every flagged near-empty stretch: B02/B03 berm (behind MAIN in the trench; berm + pit walls get a linked fill
   light), B04 courses/wall (low behind MAIN), B11 Earth refill (MAIN shovels onto the new heap), B14 (MAIN on the east
   wall top, the Moon mountain behind him), B15 (MAIN at the wall's inner edge, the fill rising below him).
3. B08 orbit diagram cut into 1.5–2 s pieces with three MAIN reaction inserts at the launch pad (looks up, counts, shakes
   his head at the years); the counters keep running over the inserts.
4. (v202 end card; replaced in v206 by the one-line credit over the last 2 s of the final shot, see "v206 changes".)


**Title/script mismatch (brief):** the sheet title says cigarettes made in one year; the script is about a Moon pit and
every discarded cigarette filter. The film follows the script text. The client should confirm the title.

## Files
- `ESC-004_v207_60fps.blend`: packed RenderStreet file (1080×1920, 60 fps, frames 1–6037, VO packed). See `SETTINGS.md`.
- `ESC-004_v207_preview.mp4`: 540×960 30 fps preview with VO, SFX and captions (split render, see below).
- `ESC-004_v207_2K.mp4`: 1440×2560 upscale of the preview.
- `ESC-004_v207_VO.mp3` (client VO), `vo.words.json` (transcript), `ESC-004.anchors.json` (script → VO time warp),
  `TIMING.md` (original script timing), `CREDITS.md`, `STATUS.md` (build log), `RENDER_READY.md`, `render_range.sh`.
- `scripts/`: everything (v206: `credit.py` replaces `endcard.py`) that rebuilds the film: `set.py` → `film.py` → `pipeline/retime_to_vo.py` (anchors) →
  `package.py`; `render_range.py` (preview ranges), `assemble_all.py` (merge + encode), `captions.py`, `mix_sfx.py`,
  `solve_dig.py` (shovel-grip reach solve), `extract_rig.py` (MAIN from the C27 package), `anchors.py`, `timing.py`.

## Story (16 beats, director plan `blender/director/plans/ESC004_PLAN.md`)
MAIN (moustache, mustard tee, bubble helmet on the Moon) digs with six astronauts, the berm keeps slumping, the iron ring
drops in 10 courses (ruler to 360 m), Earth yard filter mountain + dial (300 trillion / 50,000,000 t), launch, one ship
looping Earth↔Moon for "almost 7,000 years", 1,000-ship fleet (stencil "1,700 t", logo), the swarm, the Moon mountain
(day 1→30), Earth already refilling (+375 billion), the pit fills to the 5 FT pole ("FULL"), the pile rises in the ring to
~300 m, and MAIN bites into Earth's next pile (loops to frame 1). MAIN on screen in 16 of 16 beats (v203; B08 keeps one ~1.5 s diagram piece without him).

## Checks
| Check | Result |
|---|---|
| Watched every rendered preview frame (contact pages, film-frame labelled) incl. the helper's R3 segment | done; faults fixed and re-rendered (STATUS.md) |
| Cast-rig limb check (arm vs torso/legs/other arm, every 6th frame) | 0, except one wave transition (fixed) |
| Hand vs shovel | fist centres measured exactly on the shaft axis; probe flags traced to the imported mesh's normals; grips checked in close-ups |
| Seating / posture rules | no seated or kneeling poses |
| Logo | DA KRAS FILMS on the yard sign (B05, B16) and the hero cargo ship (B09, ~2 s) |

## Known limits (honest list for the director)
1. **Preview frame rate:** re-rendered ranges are 30 fps; stretches outside them that are still v201 15 fps renders:
   27.6–39.3 s, 40.9–42.6 s (part), 75.2–77.3 s, 95–100.6 s. The .blend is complete at 60 fps.
2. Still without MAIN, by design: one ~1.5 s orbit-diagram piece (41–42.5 s), the B04 ring aerial (~25–26.5 s), the
   Moon mountain day counter (64–66 s), the B12 rim-level dump wide (75–76 s), ~1 s Earth yard wide (95–96 s).
3. His reactions are head/face performances (arms at his sides), except the tablet grip in B04.
4. The six diggers are posed, only seen at distance. Lunar SFX are stylised; every cue has a visible source.
