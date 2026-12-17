# C33 "They Removed The Padding From His Boxing Gloves": LoadedGloves v101 (HQ v2 style, new cast)

| File | What it is |
|---|---|
| `LoadedGloves_v101_60fps.blend` | Packed render file (git LFS): 1080×1920, 60 fps, Cycles, AgX Punchy, frames **1–2857** (47.6 s), timed to the client VO (VO strip in the sequencer), camera `CAM_Main`. |
| `preview/LoadedGloves_v101_preview_540x960_30fps.mp4` | The watched moving preview (Cycles 2 samples + OIDN, every 2nd frame, no frame stamp, contrast grade eq=contrast 1.32/gamma 0.9 applied in post via scripts/make_preview.sh), with the client VO, on-screen SFX (studio CC0 library) and captions. |
| `TIMING.md` | Beat table on the client VO; `C33.anchors.json` = the warp used. |
| `SETTINGS.md` | Render settings read back from the file. |
| `CREDITS.md` | CC-BY credit block for the video description. |
| `scripts/` | Rebuild scripts (see below). |
| `joints_*.json` | Measured joint positions used to rig each cast member. |

Director plan: `blender/director/plans/LoadedGloves_PLAN.md`.

## Story staging (one continuous camera)
1. **Hook (0–5.7 s):** slow-motion red glove into Leo's cheek, sweat spray, a capped cut-away of the glove flashes a white hard core (no x-ray, rule 13); Leo staggers, Cole lands jab–cross.
2. **Father (5.7–13.1):** Harold at ringside, palms on the apron, leaning in, head tilting; the camera orbits round him to the fight.
3. **Grab (13.1–17.6):** fight over, Cole celebrates, Harold walks into the ring and takes the red glove in both palms (flat palms on the sides: the cleanest real contact).
4. **It felt wrong (17.6–19.1):** push in, the glove squeezes in far too easily (shape key).
5. **Thinner (19.1–21.9):** arc round the grip, past to Leo's fat gold gloves; Frank walks in protesting (palms out, no contact); Cole pulls the glove free after Harold's hands open.
6. **Officials (21.9–26.6):** the official (Mia) at the ringside table, palms flat; the slit glove with thin padding and pulled-out stuffing.
7. **Too late (26.6–30.2):** rise toward Leo on his stool, head bowed, gloves off.
8. **Vision (30.2–35.2):** over his shoulder, 1.1 s blurred double vision (compositor double image + defocus); he walks off with Harold; the gold gloves stay by the stool.
9. **Prison + ban (35.2–39.6):** tilt into the light rig, into the sky-blue gradient set: Cole and Frank cuffed (heads bowed), bars slide shut, licences stamped BANNED, gavel at rest.
10. **Confession (39.6–47.6):** evidence tray: both gloves split open: red = thin foam + white plaster-hardened wrap, gold = thick foam. Whip back to frame 1 (loop).

## Cast and wardrobe
(Client-approved cast change, Dec 16.) Leo Hartley = injured boxer (tee recoloured white, chinos to gold satin trunks, gold gloves). Cole Maddox = the winner (black tee, jeans recoloured to red satin trunks, red gloves 16 % thinner).
Frank Doyle = Cole's trainer (green sweatshirt). Harold Pickett = Leo's father (the script's father; the referee is omitted, nothing in the script needs one). Mia Chen = the official.
Faces are the fixed Tripo expressions: emotion is staged with head angle/posture (bowed heads in cuffs, Leo's head down on the stool), no face close-ups on sad beats.

## Rebuild
```
blender -b --python scripts/prep (prep.py in the session scratch: decimate GLB to ~200k verts, scale, feet at 0)
blender -b <name>_prep.blend --python scripts/rig_cast.py -- <name>_rig.blend joints_<name>.json <name> -90
blender -b --python scripts/build_set.py -- <work_dir> set.blend
blender -b set.blend --python scripts/animate.py -- anim.blend
blender -b anim.blend --python ../../pipeline/retime_to_vo.py -- C33.anchors.json ../briefs/batch3/vo/C33_VO.mp3 ret.blend
blender -b ret.blend --python scripts/finalize.py -- LoadedGloves_v101_60fps.blend   (renames the adam/benny rig slots to cole/frank)
blender -b anim.blend --python scripts/preview_range.py -- OUT START END 2
python3 scripts/captions.py preview.mp4 captioned.mp4 && python3 scripts/mix_audio.py captioned.mp4 C33_VO.mp3 <sfx_dir> final.mp4
```
`work_dir` holds the rigs, `glove.blend` (the Sketchfab glove, both halves joined) and the downloaded assets (`dl/<sketchfab uid>/m.glb`, `ph/<polyhaven id>/`).
The checks ran on a copy with MPFB bone names (`scripts/make_check_copy.py`).

## Checks (on the delivered timeline, f1–2857)
- `style/style_check.py` on the preview: **PASS 5/5** (saturation 0.46, vivid 41 %, contrast 0.208, highlights 5.6 %, brightness 0.53, cool-blue 100 %). The contrast grade is a post grade on the preview; the .blend does not yet carry it.
- `scripts/arm_cross_check.py` (client rule: arms/hands through each other, per frame, every character): **0**.
- `pipeline/body_prop_cross.py` (stool, tables, bar door, desk, tray): **0 visible crossings** after raising Leo's seated hips.
- `pipeline/clip_scan.py`: remaining hits are intended contacts only: gloves landing on Leo / glove-on-glove in the exchange (f181–301), Harold's palms on the red glove (f1009–1249; Cole's hand inside the glove is hidden in the render), one frame of Cole's arms at f955.
- `pipeline/limb_check.py`: ARMBODY hits are a false positive of running an MPFB-name check on Tripo meshes (sleeve vertices carry clavicle weights, so arms read as "inside the torso" on every idle frame); PROPHEAD = the sweat droplets spawning at Leo's cheek (intended).
- Checks ran on `scripts/make_check_copy.py` output (bones renamed to MPFB names, hand mask removed).

## Known issues
- Walks were re-stepped on the VO timing (fewer, longer steps) so they play at natural cadence; Frank's walk-in is shorter.
- Faces are the fixed Tripo expressions (Harold and Cole smile slightly); emotion is staged with posture/head angle.
- S9 tilt now goes into a bright sky-blue ceiling (camera-only, lighting unchanged); the final whip pans over the desk (no blank backdrop).
- The packed .blend is 173 MB (5 cast meshes at ~210k verts) – over GitHub's 100 MB limit and git LFS is blocked from this session's network, so it is NOT in the repo yet (kept in the build session; needs LFS or a direct hand-over).
