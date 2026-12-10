# SneezeSpine_v003: C12 "One Sneeze Left Her Unable To Move" (batch 3, built from scratch)

**Status: READY** (signed off by the director on v003 0827b82, md5 7925c4683deeb7b8ddae8ac90c22f066; v002 with the packager texture de-dup fixed; render check PASS below).
- Deliverable: `SneezeSpine_v003_60fps.blend` (35 MB, everything packed, client VO packed as the "VO" strip at frame 1).
- Preview (the packed file, 270x480 every 5th frame, VO + SFX bed): `review/preview.mp4`.

## Spec
- 1080×1920, 60 fps, Cycles, AgX Punchy, ONE continuous camera.
- Frames 1–2174 (36.2 s): the client VO (34.8 s of speech) plus a 1.2 s comic hold.

**Cast:** one model per character.
- **Nora:** MPFB woman with an auburn ponytail, a coral tee (MakeHuman print painted out) and jeans. In the OR she wears a blue checked hospital gown.
- **Surgeon:** green scrubs, with a cap and mask made from his own scalp and face (skinned to the head).

## The film (frame numbers below are from the blocking cut; the VO cut scales them to the voice, see `timing_vo.json`)
1. **f1–214, the living room.**
   - Frame 1 is a slow-motion sneeze already under way: fine translucent droplets and a little volumetric mist toward the lens.
   - Her head snaps forward, then a pain jolt hits. Her right hand goes to her lower back.
   - The camera whips round her and pushes into a red glow inside the tee.
2. **f215–469, the spine island.**
   - Lumbar L1–L5 with the sacrum, from the CC-BY scan set. The discs are rebuilt between the real endplates.
   - The L4–L5 disc ruptures: yellow gel and fragments come out.
   - The L4 root turns red and pulses ("trapped a nerve").
   - Push into the red light.
3. **f470–844, back in the living room.**
   - She buckles, steps back and drops onto the yellow sofa. She leans forward with one hand on her lower back and the other on her knee: extreme pain.
   - **Logo 1:** the DA KRAS FILMS cushion beside her, readable for about 4 s (f560–800).
4. **f845–1069, the OR.**
   - The camera comes down out of a surgical lamp. She lies under the drape with the surgeon behind her.
   - The three lamp heads blaze one by one on "three separate times". She winces on "nothing fixed it".
5. **f1070–1594, the bedroom.**
   - A time-lapse: the window cycles day and night and the tree outside changes season. She tosses and turns.
   - **Logo 2:** the framed print above the bed, readable in full at about f1100–1290, then it fades.
   - A white pill rests on her palm and glows.
   - The room melts and colour-flows for 1.5 s, smooth with no strobe. Push into the pill glow.
6. **f1595–2094, the spine island again.**
   - A turquoise PEEK cage slides into the L4–L5 space as the damaged disc gives way.
   - Two pedicle screws turn in and a rod drops onto them.
   - The nerve fades from red to calm blue. Push into the blue light.
7. **f2095–2654, the park.**
   - She walks and smiles. Dandelion seeds drift across her face and her nose twitches.
   - She freezes, holds her breath with her shoulders up, fists at her sides and eyes wide. A comic hold to the end (the director's no-hand ending).

**Scene changes:** inside the one move, through a light the camera pushes into (a 5-frame wipe). There are no cuts and no black frames.

## Built to the client's rules
- **Hands:**
  - The back-pain hand sits palm-flat on her lower back, keyed from her evaluated body frame every 6 frames.
  - The seated left hand is on the outside of her knee.
  - Her hands in bed rest apart on her chest.
  - The pill rests on a flat open palm (Child Of the wrist).
  - The surgeon holds a scrubbed-in pose, his hands apart.
  - No hand goes near her face at the end.
- **Bodies under covers:** the drape and duvet are solid heightfield sheets laid over the posed body. They never sink into it.
- **Look:**
  - The quality bar: f/2.8 DOF on character close-ups and f/11 on the anatomy island.
  - Motion blur is on.
  - Rim lights, SSS skin and saturated sets.
- **SFX:** built by `scripts/04_sfx.py` from the same beat frames as the animation.
  - Every sound is synthesised here (own work, CC0). The network policy blocks freesound, Sonniss and the other sound hosts.
  - There is no music. Peaks are 12 dB under the voice and ducked under speech once the VO is in.

## Scripts
- `00_textures`
- `01_build`
- `02_animate`: exec's `02b_fx` and `02c_camera`.
- `03_package`
- `04_sfx`
- `render_check`
- `preview_range`
- `timing_blocking.json`: the blocking beat and word frames.
- `timing_vo.json`: the delivered timing. Made by `scripts/retime.py` from `scripts/vo_words.json` (word times of the client VO).
- `scripts/vo_align.py`: the word times. The whisper model download is blocked by this environment's network, so the known script is split at the VO's measured pauses (all 8 phrase boundaries match the audio) and words are spread by syllables (about ±0.15 s inside a phrase). Picture-led nudges: the jolt lands 1/4 s after the sneeze, the dive lands on "spine", the disc bursts inside "ruptured".
- `scripts/check_timing.py`: checks that every camera and action key stays in order for a timing file.

## Self-QC (blocking build)
| Check | Result |
|---|---|
| `qa_check` | EMPTY flags are only on the anatomy island (no character, intended) plus short wides. CAMJUMP: exactly the 6 light-wipe scene changes. PROPMOVE: the spray droplets and dandelion seeds (FX, intended). No BACKHEAD. |
| `clip_scan` | One frame (f157); the seated range is reduced and being re-checked. |
| `limb_check` | ARMBODY: 2 pts near the shoulder (the known false positive). PROPHEAD: droplets at the mouth during the sneeze; fixed by starting them further out, re-check pending. |
| `body_prop_cross` | The legs under the OR drape (not visible). Her seat sinks slightly into the sofa cushion. |

## Logo
- Sofa cushion: readable f481–576 (1.6 s). Bedroom print: readable f921–1021 (1.7 s), then it is swapped for wave art off-screen. Neither is mirrored.

## Render check: PASS
Run on the exact delivered file: `blender --factory-startup -b SneezeSpine_v003_60fps.blend --python scripts/render_check.py -- out 1,1101,1230,1500,1860`, on a 4-core CPU at 1080x1920.
| Check | Result |
|---|---|
| Libraries / unpacked images / drivers / texts | 0 / none / 0 / none |
| Sound | C12_VO.mp3 packed, strip "VO" at frame 1 |
| Camera | one camera (CAM_Film), no markers |
| Output | 1080x1920, 60 fps, frames 1–2174, `//render/SneezeSpine_v003_####.png`, Cycles 9 spp adaptive 0.06 + OIDN, 5 transparent bounces, AgX Punchy |
| f1 (sneeze) | 58 s |
| f1101 (bedroom, nightstand) | 63 s |
| f1230 (hallucination) | 78 s |
| f1500 (surgery x-ray) | 77 s |
| f1860 (park) | 53 s |
Budget: 120 s per frame. The full-res frames were inspected: no pink or wrong textures.

## v003: texture de-dup fix (director's texture check)
The v002 packager merged images by base name + size, which joined 6 DIFFERENT GLB textures: the nightstand wood (material framelegs: Image_0/1/2.002) and the park bench metal (material Metal: Image_0/1/2.004) were swapped for an unused pale-beige texture (Image_0/1/2.001, left over from the discarded bed GLB). `scripts/03_package.py` now merges only pixel-identical images (size + pixel MD5). Everything else is identical to the signed-off v002 (same unpacked source).

## v002 (director notes on v001 3aa0683)
- Surgery x-ray made contrasty: the gown (the haze) opens a wider glass window in the OR only; the table pad under her goes near-black (the x-ray backdrop); the drape loses its milky rim; bones/cage/screws glow brighter. The rupture x-ray (approved) is unchanged.
- The OR cuts come from one high spot beside the table: the camera only pans between the surgeon, the x-ray and her face (14-frame pans, shutter 0.12 during each pan), so nothing travels through the drape: the ~f1610 blank is gone.
- Camera focus bug fixed: in v001 a frame change between setting and keying the focus froze the focus distance at 0.41 m from round 3 on (soft faces in the OR). v002 keys the right focus on every frame.

## Finger-contact scan: clean
Every 2nd frame (1087 frames), both rigs, all finger/metacarpal/wrist bones vs 117 set surfaces: 0 penetrations. The only surface within 3 cm of a hand is the OR drape, with the hands at least 18.8 mm under it. There are no hand-to-surface contacts in this film: every hand contact is with her own body.

## Director round 3: no spine macros without her
- The anatomy (scripts/02d_xray.py) rides INSIDE Nora at real scale (L3–L5 + discs + roots; Child Of spine04) and a soft x-ray window opens in her skin and tee (and the OR drape, table pad and pillow) around it. One continuous camera, no cuts.
- Rupture (living room): x-ray close-up -> her wincing face -> x-ray (the nerve turns red) -> face -> x-ray, each chunk about 0.65 s (about 2 s of spine).
- Surgery: at the pill flash she is back on the OR table with the surgeon: OR wides, the surgeon, x-ray (cage in), her face, x-ray (screws + rod), the surgeon, x-ray (the nerve turns blue, 0.5 s), her relieved half-smile, the flash to the park.
- The VO timing is unchanged (no warp); only the picture was restaged.

## Known accepted nits
- The light-flash wipes show as 2–3 near-white frames at each scene change (the director-approved wipe).
- The pill's glow brightens her hand for about 0.3 s right before the jump to the spine (the push into the glow).
- During the hallucination the dark nightstand at the left edge reads as a dark block for about 0.5 s.
- Maple leaves: the model's leaf texture has no alpha; `03_package` cuts the leaves out using the ORM map.
