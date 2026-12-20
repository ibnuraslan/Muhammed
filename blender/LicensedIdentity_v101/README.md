# LicensedIdentity v101 — "He licensed his face"

Vertical explainer film, 1080×1920, 60 fps, Cycles, one continuous camera, timed to the client VO (101.88 s, frames 1–6113).
Direction: `blender/director/plans/LicensedIdentity_v2_PLAN.md` (audited). Built with the Batch 3 method (HQ_V2_BRIEF):
MakeHuman/MPFB2 cast, free CC0 assets, the studio pipeline (`anim_lib`, `hand_poses`), moving preview watched start to end.

**Status: FINAL = full_cut_v2 (director: "package full_cut_v2 as the FINAL"). Delivery goes through the director.**

## Files
| File | What |
|---|---|
| `LicensedIdentity_v101_60fps.blend` | the packed render package (see SETTINGS.md) |
| `LicensedIdentity_v101_VO.mp3` | client voiceover (also packed in the .blend as the VO strip) |
| `LicensedIdentity_v101_preview_540x960.mp4` | the final watched cut (= `review/full_cut_v2.mp4`), 540×960, 30 fps, VO + captions in the fixed style |
| `LicensedIdentity_v101_2K_1440x2560.mp4` | 2K upscale of the preview (lanczos + unsharp, captions drawn after scaling) |
| `beats.json` | VO line → first frame (confirmed by whisper word timestamps + silencedetect) |
| `captions.json` | caption chunks (seconds) used for the preview |
| `SETTINGS.md`, `CREDITS.md` | render settings / asset credits (all CC0, nothing to credit on screen) |
| `scripts/` | full rebuild: `s00_cast.py` → `s01_portraits.py` + `s01b_idfaces.py` → `ui_gen.py` → `s02_film.py` (+ `f_sets.py`, `f_shots_a.py`, `f_shots_b.py`) → post passes on the saved film: `s03_desk_clamp.py`, `s08_card_fit.py`, `s04_step_fix.py`, `s07_clip_fix.py`, `s06_focus_follow.py` → `s05_package.py` (+ `slim_tex.py`) |
| `review/` | turnarounds, contact pages, check outputs |

## VO timing (corrected)
The plan's markers are right through line 19; from line 20 on they were ~2 s early (line 19 actually runs 54.32–58.49 s;
line 20 starts 59.02 s). Speech ends at 101.65 s, so there is no silent logo tail: the DA KRAS FILMS logo reads on the booth
floor-ring panel during line 39 (f 5964–6113) and in S1. The film is built to the corrected markers (`scripts/li.py` LINE_S).

## Cast (MPFB2, CC0; recolour only, no new garment shapes, no cloth sim)
- **LEAD** (Theo Marlow): mustard tee, grey trousers, grey shoes, short dark hair (MPFB's only curly hair, afro01, rendered as a
  blocky helmet — a listed client reject — so short02 is used).
- **DBL**: same phenotype and face as LEAD, charcoal suit, slick short01 hair.
- **EMP** (employee): navy suit. **G1/G2** (guards): navy uniform shirts. **STRANGER** (loop shot): teal tee.
- G2 doubles as the out-of-focus/back-to-camera street man in S7 (director rule: extras out of focus or out of frame).

## Shots (VO line → film frames)
S1 booth 1–328 · S2 the deal 329–712 · S3 billboard 713–890 · S4 arcade 891–1031 · S5 friend's phone 1032–1265 ·
S6 the money 1266–1398 · S7 "thief" 1399–1655 · S8 night search 1656–1809 · S9 bank CCTV + rally video 1810–2161 ·
S10 WANTED 2162–2509 · S11 rushing back 2510–2759 · S12 contract 2760–3259 · S13 "the original" 3260–3541 ·
S14 face scan NOT RECOGNIZED 3542–3916 · S15 FINGERPRINT INVALID 3917–4143 · S16 app/license/passport 4144–4668 ·
S17 the double 4669–4948 · S18 same voice/prints/name → VERIFIED 4949–5348 · S19 dragged away 5349–5642 ·
S20 he signs 5643–5963 · S21 loop to the stranger 5964–6113.

## Checks (final build = full_cut_v2)
| Check | Result |
|---|---|
| Watched start to end | every frame of the assembled 540 cut on contact pages, with captions, before each push (v1, v2) |
| `style/style_check.py` | PASS 5/5 (sat 0.42, vivid 0.41, contrast 0.199, highlights 0.12, cool sky/teal in 77 % of frames) |
| `film_checks.py` DOUBLE | 0 frames with LEAD and DBL closer than 0.4 m (closest 0.889 m); never more than one of each |
| `film_checks.py` ESCORT | 0 guard-hand vertices inside LEAD (S19) |
| `film_checks.py` JUMP / SLIDE | 0 root jumps; foot slide only single-frame step landings ≤ 13 mm |
| `pipeline/body_prop_cross.py` | 0 visible crossings on every seated range (stool, chairs, desk, sofa, table, laptop); S16 hands vs phone/license/passport/cover: 1 frame (4614, left forearm touching the open passport cover) |
| `pipeline/clip_scan.py` | 2 single sampled frames left (1123, 2497), down from 14 spans |
| `pipeline/limb_check.py` | ARMBACK 6 frames left (from 196) |
| Packed file | opens with `--factory-startup`, 0 unpacked images, VO packed; full-res test frames render (see SETTINGS) |

## Known issues (accepted by the director: "finished as it is")
- 0:05 the S1→S2 transition passes a near-empty face-mesh screen for ~1 s.
- S2 ~0:11–0:12: the tablet UI reads upside down; one close-up shows mostly arm and knee.
- S4 LEAD enters cut off at the left edge; S5/S6 a torso and a back fill the frame for ~1 s.
- S12: LEAD bends over the desk (the employee opening the contract is not clearly seen); S13/S10/S7 ends briefly frame empty walls.
- S14 the scan line passes close to his mouth; S16 exit (≈4612–4640) the camera grazes his head; S17/S18 brief over-the-shoulder blocks.
- S18 LEAD's reaching arm reads stiff; S20 the contract close-up text runs sideways; S21 ~2 frames of dome strut in the lens.
- The packed .blend renders depth of field following the camera target on every frame; the 540 preview was rendered from several
  intermediate builds of the same scenes, so framing and motion match but a few close-ups are slightly sharper in the .blend.
