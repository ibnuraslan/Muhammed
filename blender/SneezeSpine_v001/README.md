# SneezeSpine_v001: C12 "One Sneeze Left Her Unable To Move" (batch 3, built from scratch)

**Status: IN REVIEW, not ready to render.**
- The film is still timed at 2.4 words per second. It gets retimed to the client VO when the director relays it.
- The .blend is pushed only after the preview is watched start to finish, the self-QC passes, the VO retime is done, and the "Render check: PASS" block below is filled in.

## Spec
- 1080×1920, 60 fps, Cycles, AgX Punchy, ONE continuous camera.
- Blocking timing: frames 1–2654. This gets updated after the VO retime.

**Cast:** one model per character.
- **Nora:** MPFB woman with an auburn ponytail, a coral tee (MakeHuman print painted out) and jeans. In the OR she wears a blue checked hospital gown.
- **Surgeon:** green scrubs, with a cap and mask made from his own scalp and face (skinned to the head).

## The film (blocking frames)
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
- **SFX:** `review/sfx_mix.wav`, built by `scripts/04_sfx.py` from the same beat frames as the animation.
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
- `timing_blocking.json`: the beat and word frames. The VO retime replaces it and re-runs 02 and 04.

## Self-QC (blocking build)
| Check | Result |
|---|---|
| `qa_check` | EMPTY flags are only on the anatomy island (no character, intended) plus short wides. CAMJUMP: exactly the 6 light-wipe scene changes. PROPMOVE: the spray droplets and dandelion seeds (FX, intended). No BACKHEAD. |
| `clip_scan` | One frame (f157); the seated range is reduced and being re-checked. |
| `limb_check` | ARMBODY: 2 pts near the shoulder (the known false positive). PROPHEAD: droplets at the mouth during the sneeze; fixed by starting them further out, re-check pending. |
| `body_prop_cross` | The legs under the OR drape (not visible). Her seat sinks slightly into the sofa cushion. |

Render check: **pending** (it runs on the packed file after the VO retime).
