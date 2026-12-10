# CaveWrongTurn_v001: C03 "He Thought He Knew Where the Tunnel Went" (batch 3)

**Status: IN REVIEW. Do not render yet.** This is the fix round 3 package, which the director approved after round 2.
The full moving preview of this exact file (`review/preview.mp4`, 270×480, every 5th frame, with the VO and SFX) is
being watched and reviewed now. This line will change only after that watch.

One continuous camera, built to the client VO (`CaveWrongTurn_v001_VO.mp3`, 36.1 s): frames **1–2173** at 60 fps.
Beats are in `beats.json`. Settings are in `SETTINGS.md` and credits are in `CREDITS.md`.

Rebuild:
1. `scripts/00_assets.py`
2. `01_build.py`
3. `02_animate.py -- anim.blend ../beats.json`
4. `03_package.py`
5. `05_sfx.py` (the SFX bed)

`04_checks.py` is a rock and body overlap check.

## The film
- **B1–B2 (tunnel):** a claustrophobic crawl, with his face lit by his headlamp and hands planted on the rock.
- **B3:** the front rock slides away on "he had read about it". The camera pulls back through the cut into a cross-section "map": the white route he believed leads to a glowing chamber ring ("open up").
- **B4–B5:** a red ring on the fork ("wrong turn"), then the red real route down the uncharted branch to him.
- **B6:** the squeeze tightens and his lamp flickers.
- **B7:** he slides head-first into the crack and is stuck upside down, face toward us.
- **B8:** two rescuers haul a rope over a ceiling pulley, with the DA KRAS FILMS case in shot.
- **B9:** the bolt rips out, the rescuers fall back and his boots slip deeper.
- **B10:** death, non-graphic. His eyes close and his lamp flickers out. The camera pulls back to the whole cave, then up to the surface, where a mixer pours concrete into the shaft. A generic memorial plaque, with no name, no face and no text.
- **B11:** the whole sealed cave, with him still inside.

## Render check: PASS (re-check on this file's md5 in progress)
The current file is md5 `642fb2bd2fa1919b684f1ea237a18faa`. The only change from the checked file is the death-beat animation (eyelids and lamp keys); render settings are unchanged. The results below are from the previous md5 `813037c9…` and are being re-run on this file now.
This was run with `blender --factory-startup -b` (Blender 5.2.2, no add-ons):
- It opens with no errors. It has 0 linked libraries, 0 unpacked images, 0 drivers and 0 text blocks. The VO sound is packed as strip `VO` at frame 1.
- Camera `CAM_Film` is the only camera, with no camera markers. 1080×1920 at 100 %, 60 fps, frames 1–2173. Output is `//render/CaveWrongTurn_v001_####.png` (PNG).
- Cycles at 16 samples, adaptive threshold 0.08, OpenImageDenoise. AgX Punchy, Persistent Data on.
- Full-resolution test frames on a 4-core CPU with no GPU. All are under the 120 s limit, and none is black, empty or pink:

| Frame | Shot | Render time |
|---|---|---|
| 1 | the opening face in the tunnel | 118 s (includes the first scene sync) |
| 760 | the cross-section map | 29 s |
| 1640 | rescuers hauling, logo case | 51 s |
| 2173 | the final wide | 22 s |

## Sound
`review/sfx_mix.wav` is SFX only, full length and aligned to frame 1. It is synthesised in `scripts/05_sfx.py`, with no samples and no third-party sources. The cues:
- crawl scrapes, breathing (it stops at the death) and drips
- the rock grind as the front slides away, and a whoosh on the pull-back
- the slide and the wedge thud, then boot scuffs
- rope creak, the bolt snap, the pulley clatter and the rescuers' fall
- the concrete pour

The SFX peaks at -18 dBFS against a VO peak of -3.9 dBFS, and is ducked 6 dB under speech. There is no music.

## Known limits
- The tunnel close-ups use a light depth of field and motion blur (shutter 0.3), at the client's quality-bar request.
- The memorial plaque is deliberately generic.
