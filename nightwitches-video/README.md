# The Night Witches: Women Who Bombed the Nazis in Wooden Biplanes (documentary)

`nightwitches.mp4` is the finished 9:52 cel-shaded documentary (720p, bm_fable narration, en-gb) about the 588th Night Bomber Regiment (later the 46th Guards Night Bomber Aviation Regiment), Marina Raskova, the Polikarpov U-2 / Po-2 and Nadezhda Popova. `thumbnail.jpg` is the 1280x720 thumbnail and `title.txt` holds three title options plus the description.

## Source
- `src/nw1.js`-`nw5.js`: the five section modules (cues 0-34, 35-65, 66-95, 96-112, 113-129).
- `src/nw.js`: the Po-2 biplane (two wings, interplane/cabane struts, fixed gear, M-11 radial, bomb racks, bullet holes), aircrew/ground-crew/German/officer characters, searchlights, 20 mm flak, tracers, lorries, bombs and other props.
- `src/nwsets.js`: the sets (night airfield, night sky, German target area, flying club, farmland, Raskova's office, HQ, quartermaster depot, winter training base at Engels, postwar home, German dugout, day sky) and shot helpers.
- `src/nwmaps.js`: animated maps (1938 record flight, June 1941 invasion, Engels, Eastern Front, the regiment's road west), the October 1941 order, technical sheet, diagrams, captions and stat cards.
- `src/lib3.js`, `engine.js`, `engine2.js`, `face.js`, `props.js`, `maps.js`, `film3.js`, `film3.html`: the shared toolkit renderer.
- `src/cap3.js`, `tfr.js`, `serve.js`: frame capture and test frames (files are served to the headless browser by request interception, no local port), `revsheet.py`: review contact sheets.
- `src/tl_nw.json`: narration timeline (130 cues, 592.2 s).
- `src/audio/script.txt`, `build_vo.py`: narration script and Kokoro TTS build; `audio_nw.py`: procedural score, effects and mix; `thumbnail.py`: thumbnail.

Render a section: copy `src/` over `toolkit/three/` (it needs the `ph/` assets and `countries-50m.json`), then
`node cap3.js <section> out 4 all` (defaults `TL=tl_nw.json PRE=nw`), and encode with ffmpeg at 24 fps.
