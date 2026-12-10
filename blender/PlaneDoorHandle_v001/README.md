# PlaneDoorHandle_v001 (batch 3, C07): "What happens if you try to open a plane door mid-flight?"

**Status: REVIEW BUILD. Not a delivery package.** `review/preview.mp4` is the moving preview of this exact build (every 5th frame,
270×480, with the SFX bed, no VO yet). The .blend is pushed only after a PASS and after the retime to the client VO.

1080×1920, 60 fps, Cycles, ONE continuous camera. Blocked at 2.4 words/s from 0.3 s: frames 1–2861 (47.7 s).
The beats are in `beats.json` and `scripts/beats.py`. Every beat is keyed in its own block from that table, so a VO retime is:
```
/opt/venv/whisper/bin/python -I blender/pipeline/transcribe.py C07_VO.mp3      # -> C07_VO.words.json
python3 scripts/vo_beats.py C07_VO.words.json vo_beats.json                     # beat starts from the VO words
blender -b set.blend --python scripts/02_animate.py -- anim.blend C07_VO.mp3 vo_beats.json
python3 scripts/sfx.py beats_used.json review/sfx_mix.wav C07_VO.mp3           # SFX re-synced and ducked under the voice
```
Character motion is never time-stretched; longer beats get longer idles.

## The film
| Beat | Frames | Picture |
|---|---|---|
| B1 | 1–268 | **The myth, frame 1 already moving.** A 3/4 close-up of his straining face as he yanks the red lever up, his other palm braced on the door, the door lamp flashing. Hot "imagination" grade. The seal bursts into fog, the door blasts out into the sunset, debris and yellow masks rip toward the hole, and he catches the grab bar. |
| B2 | 269–643 | The passengers' faces with the gaping hole behind them. On "sucked outside", a medium shot: he is spread across the doorway, a hand on each jamb, legs sucked out into the slipstream, screaming. Then a ~1 s cyan **rewind** back to reality. |
| B3 | 644–1318 | **Reality.** He heaves, and the lever only creaks. The camera rises through the (hidden) ceiling into a top-down "roofless" cutaway with a coral cut cap. Glowing orange arrows of cabin pressure push every wall outward and big red-hot arrows hammer the door into its frame; thin blue outside-air arrows push weakly back. A high orbit from outside shows his face over the wall, then the camera comes back down to him. |
| B4 | 1319–1518 | One more yank. The door lamp and mood strips flash red, and the row-5/6 passengers turn to stare. |
| B5 | 1519–1768 | The flight attendant (firm, calm) walks up from the galley, takes his forearm and lowers it off the lever, her other palm up. He turns to her. The camera flies up over her to the DA KRAS FILMS panel and the logo cart (≈1.6 s). |
| B6 | 1769–2218 | Through the cockpit doorway: the captain radios on his headset, rolls the yoke into the diversion, and the FO turns to him. The camera flies **out through the windscreen** to the teal/white airliner banking at dusk. |
| B7 | 2219–2568 | Alongside the **closed door from outside** (its seam), then the speed-ramp descent to the runway lights. |
| B8 | 2569–2861 | Low and tight on the main gear: it touches down in a burst of tyre smoke on "back down", and the jet rolls past. |

## Logo
DA KRAS FILMS appears on the purple bulkhead panel and on the galley cart, both reading in full at about frames 1715–1815.
It is also on both sides of the airliner's tail (the only marking on the fictional teal/white livery).

## SFX (client rule)
`review/sfx_mix.wav`: SFX only, full length, aligned to frame 1, 48 kHz. It is **synthesised in `scripts/sfx.py` (numpy), with no
samples**, so there is nothing to license (our own, CC0-equivalent). The bed:
- a soft cabin hum
- the seal hiss and the decompression bang with roaring wind and debris rattles
- the rewind whoosh
- lever strain clunks
- the rising pressure tone in the cutaway
- the door alarm chime and the FA's footsteps
- radio squelch and crackle
- the windscreen wind rush and the jet roar
- tyre chirps and the gear thump

It peaks at -15 dBFS without a VO. With the VO it is ducked under speech and its peaks sit 12 dB under the voice. No music.

## Build
`scripts/`:
- `01_set.py`: built from our NoPilotPlane v012 package. It adds the door, the cutaway split, the debris, the arrows, the dusk sky, the runway, the exterior airliner and the grade.
- `02_animate.py`: all the acting and the one camera.
- `sfx.py`
- `vo_beats.py`
- `03_package.py`

Attribution is in `CREDITS.md`.
