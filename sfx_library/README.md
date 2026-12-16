# Da Kras Films SFX library

3,675 clean, tagged, CC0 sound effects for the vertical explainer films (about 312 MB in total).
Built on 16 Dec 2026 to support the reference pace of about 2 synced SFX per second plus a continuous ambience bed
(see `blender/director/GAP_ANALYSIS_vs_REFERENCE.md`, VI-108).

- **Licence:** every clip is CC0 1.0 or in-house synthesized, so it is safe on monetized YouTube, TikTok and Instagram with no
  attribution. Details and sources are in `LICENSES.md`. Each clip's source page is in `INDEX.csv`.
- **Format:** one-shots are mono, 44.1 kHz MP3 VBR, with silence trimmed and peaks at −1 dBFS (±0.4). Ambience beds in
  `ambience/` are stereo, 28–60 s (average 57 s), with 1.5 s fade-in and 2 s fade-out, peaks at −1 dBFS.
- **Naming:** `category/subcategory/subcategory_shortdescription_NNN.mp3`
- **Index:** `INDEX.csv` has the columns path, category, tags, duration, source, licence and attribution_needed.
  Search the tags rather than trusting the folder alone. Some OpenGameArt clips had numeric filenames, and those took
  their pack's theme as their category (roughly 1 in 10 is filed loosely).

## Using it in a film
- Lay one bed from `ambience/` under the whole film (−18 to −24 dB under the VO), then add per-action one-shots on
  the planned frames. Crossfade beds over 2–3 s when the location changes.
- For camera moves and transitions use `whoosh/designed/` (camera-move, passby, swish-quick, swish-soft,
  transition-airy, riser, deep-whoomp) plus the recorded `whoosh/swish/` and `whoosh/air/` clips.
- Heartbeat and breath (`body/`) only when the source is on screen, as PRODUCTION_RULES requires.
- Quick lookup: `grep -i "car" sfx_library/INDEX.csv | grep -i pass`

## Categories (clip counts)

| Folder | Clips | Subcategories |
|---|---|---|
| `ambience/` | 214 | alpine 2, amusement 3, birdsong 8, celebration 4, construction 6, crowd 2, designed 2, drip 1, farm 8, fire 8, forest 8, hospital 1, industrial 7, market 8, misc 6, nature 8, nautical 3, protest 3, public-place 8, rain 8, religious 3, restaurant 7, room-tone 8, rural 8, seaside 8, splash 1, sport 2, suburban 8, swamp 3, thunder 7, traffic 8, transport 8, underground 5, urban 8, walla 8, water 8, wind 8, window 2 |
| `animals/` | 222 | amphibian 1, bat 1, bird 50, cat 10, cat-domestic 25, dog 30, farm 30, frog 7, horse 20, insect 20, misc 14, rodent 1, wild 2, wings 11 |
| `body/` | 66 | breath 20, cough 8, heartbeat 10, kiss 4, misc 18, sneeze 2, snore 4 |
| `cartoon/` | 119 | accent 42, boing 8, horn 22, pop 4, toy 15, twang 11, whistle 17 |
| `construction/` | 94 | heavy 8, machine 16, tools 70 |
| `crowd/` | 65 | cheer 30, gasp 3, laugh 31, walla 1 |
| `doors/` | 184 | appliance 4, cabinet 2, car 12, door 70, doorbell 20, drawer 10, electric 6, gate 6, hardware 8, knock 9, misc 1, plastic 7, swinging 1, window 8, wood 20 |
| `foley/` | 760 | cloth 55, dice 15, equipment 10, game 5, glass 70, grab 61, keys 70, leaves 6, metal 70, money 70, movement 11, object 48, paper 70, plastic 55, rope 17, rubber 7, sports 16, wood 70, writing 17, zipper 17 |
| `footsteps/` | 112 | gravel 1, snow 41, step 70 |
| `impacts/` | 234 | bodyfall 6, break 55, explosion 4, fireworks 8, glass-break 16, punch 48, stone 27, thud 70 |
| `kitchen/` | 228 | cooking 29, drinking 8, eating 26, glassware 39, ice 16, ingredients 4, kitchen 70, misc 1, tableware 35 |
| `magic/` | 68 | bell 40, sparkle 14, tonal 14 |
| `misc/` | 12 | misc 12 |
| `tech/` | 298 | alarm 15, appliance 25, av 10, camera 26, clock 30, computer 5, electric 20, elevator 5, fan 12, machine 30, mechanical 15, phone 45, radio 10, servo 10, typing 40 |
| `ui/` | 233 | alert 7, beep 35, blip 70, click 70, pop 51 |
| `vehicles/` | 304 | aircraft 27, bicycle 5, bike 4, boat 15, brakes 16, car 70, engine 35, horn 30, interior 1, motorbike 12, siren 11, tractor 20, train 35, truck 17, window 6 |
| `water/` | 203 | bubbles 35, drip 19, fizz 5, lap 3, movement 3, pour 3, splash 70, spray 17, tap 24, water 24 |
| `weather/` | 96 | fire 67, rain 3, thunder 12, wind 14 |
| `whoosh/` | 163 | air 9, designed 84, swish 59, whoosh 11 |

## Known gaps
- No dedicated **underwater**, **office** or **hospital** (only 1) beds yet. For an office, use `ambience/room-tone/`
  plus `tech/typing/`. For a hospital, use `ambience/room-tone/` plus `ui/beep/` (medical beeps).
- Sonniss GDC bundles, Kenney.nl, Pixabay and the Freesound API could not be reached from the build container.
  See `LICENSES.md`.
