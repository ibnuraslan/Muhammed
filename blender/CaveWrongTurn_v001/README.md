# CaveWrongTurn_v001: C03 "He Thought He Knew Where the Tunnel Went" (batch 3)

**Status: READY.** Signed off by the director after fix round 4 and the render-time pass. Render this exact file: `CaveWrongTurn_v001_60fps.blend`, md5 `fc650fd25420597c22ebcaa92dae8e6d`.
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

## Render check: PASS
This was run on the exact file `CaveWrongTurn_v001_60fps.blend` (md5 `fc650fd25420597c22ebcaa92dae8e6d`) with `blender --factory-startup -b` (Blender 5.2.2, no add-ons):
- It opens with no errors. It has 0 linked libraries, 0 unpacked images, 0 drivers and 0 text blocks. The VO sound is packed as strip `VO` at frame 1.
- Camera `CAM_Film` is the only camera, with no camera markers. 1080×1920 at 100 %, 60 fps, frames 1–2173. Output is `//render/CaveWrongTurn_v001_####.png` (PNG).
- Cycles at 16 samples, adaptive threshold 0.08, OpenImageDenoise, light tree off, max bounces 3 (diffuse 2, glossy 1, transmission 3, transparent 4), caustics off, indirect clamp 10. AgX Punchy, Persistent Data on, motion blur on (shutter 0.3).
- Full-resolution test frames on a 4-core CPU with no GPU. All are under the 120 s limit, and none is black, empty or pink:

| Frame | Shot | Render time |
|---|---|---|
| 1 | the opening face in the tunnel | 79 s |
| 300 | tunnel crawl (the slowest stretch) | 77 s |
| 760 | the cross-section map | 24 s |
| 1640 | rescuers hauling, logo case | 50 s |
| 2173 | the final wide | 21 s |

`review/preview.mp4` was rendered in full (every 5th frame, 435 frames) from this exact file, with no splicing. The round-4 changes also moved frames outside the planned ranges (f1201, f1501), so the whole preview was re-rendered.

Render-time headroom (director's final request): the light tree is now off and transparent bounces are 4 (was 6); caustics stay off and indirect clamp stays at 10. Samples, adaptive threshold, bounces otherwise, animation and camera are unchanged. The worst frame went from 115 s to 79 s. Full-res stills before and after differ by an RMSE of 0.25–0.41 %, with no visible change. `review/render_settings_compare.jpg` shows f1, f300 and f1640 before and after, each with a 1:1 crop. The preview was not re-rendered, because only render settings changed.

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
