# C28 "The Real Bear Behind Winnie The Pooh" — RealWinnie_v101 (Batch 3 HQ v2)
Status: **PREVIEW, timed to the client VO (C28_VO.mp3). Not yet client-approved.**

| File | What |
|---|---|
| `RealWinnie_v101_60fps.blend` | the film, packed (1080x1920, 60 fps, Cycles, f1-2762, VO in sequencer) |
| `TIMING.md`, `TIMING.anchors.json` | beat table (sentence -> frames) for the later VO retime |
| `captions.srt` | script captions (preview only) |
| `CREDITS.md` | Sketchfab CC-BY + Poly Haven CC0 credits |
| `scripts/` | full rebuild: `prep_char.py` + `rig_char.py` (cast rigs), `build.py` + `shots.py` + `lib.py` (scene), `make_sketch.py` (ink page), `dedupe_pack.py` (pack <95 MB), `preview_hq.py`, `arm_check.py` |

Plan: `blender/director/plans/RealWinnie_PLAN.md` (audited).

Rebuild: `prep_char.py` + `rig_char.py` for Leo and Benny (landmarks in this README's history / build log), then
`blender -b --factory-startup --python scripts/build.py -- out.blend`, then `blender -b out.blend --python scripts/warp_vo.py -- TIMING.anchors.json C28_VO.mp3 vo.blend` and `blender -b vo.blend --python scripts/dedupe_pack.py -- RealWinnie_v101_60fps.blend`.

Cast: soldier = Leo Hartley (navy tee recoloured khaki, Brodie helmet prop). Hunter / zoo keeper / father / visitors = Benny Walsh (suit)
recoloured brown / green / navy; hunter, keeper and visitors are staged from behind. Child = free CC-BY Sketchfab asset (cartoon style face,
never shown face-on; FLAGGED for the client). Bear = free CC-BY animated bear recoloured black (mother, cub, Winnie at 3 sizes).

Rig landmarks (front view, x = character's left, z up; passed to rig_char.py as JSON):
- Leo (H 1.88, decimate 0.07): `{"sh":[0.17,1.47],"el":[0.235,1.12],"wr":[0.265,0.90],"tip":[0.27,0.76],"hip":[0.09,0.95],"kn":[0.105,0.52],"an":[0.145,0.09],"neck":[0,1.56],"head":[0,1.64],"hips":[0,1.0]}`
- Benny suit (H 1.75, decimate 0.08): `{"sh":[0.20,1.36],"el":[0.29,1.06],"wr":[0.32,0.82],"tip":[0.33,0.70],"hip":[0.11,0.82],"kn":[0.135,0.45],"an":[0.15,0.08],"neck":[0,1.45],"head":[0,1.51],"hips":[0,0.88]}`
Downloaded source assets (assets/dl, assets/ph) are not committed (they are packed in the .blend); `assets/credits.json` lists every Sketchfab uid.
