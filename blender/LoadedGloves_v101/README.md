# C33 "They Removed The Padding From His Boxing Gloves": LoadedGloves v101 (HQ v2 style, new cast)

| File | What it is |
|---|---|
| `LoadedGloves_v101_60fps.blend` | Packed render file (git LFS): 1080×1920, 60 fps, Cycles, AgX Punchy, frames **1–3780** (63.0 s), camera `CAM_Main`. |
| `preview/LoadedGloves_v101_preview_540x960_30fps.mp4` | The watched moving preview (Cycles 4 samples + OIDN, every 2nd frame), with the script as captions (no VO yet). |
| `TIMING.md` | Beat table: sentence → start/end frame (2.5 words/s + 0.5 s per break). Use it to retime to the client VO. |
| `SETTINGS.md` | Render settings read back from the file. |
| `CREDITS.md` | CC-BY credit block for the video description. |
| `scripts/` | Rebuild scripts (see below). |
| `joints_*.json` | Measured joint positions used to rig each cast member. |

Director plan: `blender/director/plans/LoadedGloves_PLAN.md`.

## Story staging (one continuous camera)
1. **Hook (0–6 s):** slow-motion red glove into Leo's cheek, sweat spray, a capped cut-away of the glove flashes a white hard core (no x-ray, rule 13); Leo staggers, Adam lands jab–cross.
2. **Father (6.5–14.5):** Harold at ringside, palms on the apron, leaning in, head tilting; the camera orbits round him to the fight.
3. **Grab (15–21):** fight over, Adam celebrates, Harold walks into the ring and takes the red glove in both palms (flat palms on the sides: the cleanest real contact).
4. **It felt wrong (21.5–22.7):** push in, the glove squeezes in far too easily (shape key).
5. **Thinner (23.2–27.2):** arc round the grip, past to Leo's fat gold gloves; Benny walks in protesting (palms out, no contact); Adam pulls the glove free after Harold's hands open.
6. **Officials (27.7–32.9):** the official (Mia) at the ringside table, palms flat; the slit glove with thin padding and pulled-out stuffing.
7. **Too late (33.4–38.2):** rise toward Leo on his stool, head bowed, gloves off.
8. **Vision (38.7–44.7):** over his shoulder, 1.1 s blurred double vision (compositor double image + defocus); he walks off with Harold; the gold gloves stay by the stool.
9. **Prison + ban (45.2–50.8):** tilt into the light rig, into the sky-blue gradient set: Adam and Benny cuffed (heads bowed), bars slide shut, licences stamped BANNED, gavel at rest.
10. **Confession (51.3–61.8):** evidence tray: both gloves split open: red = thin foam + white plaster-hardened wrap, gold = thick foam. Whip back to frame 1 (loop).

## Cast and wardrobe
Leo Hartley = injured boxer (tee recoloured white, chinos recoloured to gold satin trunks, gold gloves). Adam Shah = winner (tee black, jeans red satin, red gloves 16 % thinner).
Benny Walsh = Adam's trainer (maroon tee). Harold Pickett = Leo's father (the script's father; the referee is omitted, nothing in the script needs one). Mia Chen = the official.
Faces are the fixed Tripo expressions: emotion is staged with head angle/posture (bowed heads in cuffs, Leo's head down on the stool), no face close-ups on sad beats.

## Rebuild
```
blender -b --python scripts/prep (prep.py in the session scratch: decimate GLB to ~200k verts, scale, feet at 0)
blender -b <name>_prep.blend --python scripts/rig_cast.py -- <name>_rig.blend joints_<name>.json <name> -90
blender -b --python scripts/build_set.py -- <work_dir> set.blend
blender -b set.blend --python scripts/animate.py -- anim.blend
blender -b anim.blend --python scripts/preview_range.py -- OUT START END 2
python3 scripts/captions.py preview.mp4 preview_captioned.mp4
```
`work_dir` holds the rigs, `glove.blend` (the Sketchfab glove, both halves joined) and the downloaded assets (`dl/<sketchfab uid>/m.glb`, `ph/<polyhaven id>/`).
The checks ran on a copy with MPFB bone names (`scripts/make_check_copy.py`).

## Known issues
See the bottom of this file (updated after the watch).
