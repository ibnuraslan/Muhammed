# LicensedIdentity v101 — "He licensed his face"

Vertical explainer film, 1080×1920, 60 fps, Cycles, one continuous camera, timed to the client VO (101.88 s, frames 1–6113).
Direction: `blender/director/plans/LicensedIdentity_v2_PLAN.md` (audited). Built with the Batch 3 method (HQ_V2_BRIEF):
MakeHuman/MPFB2 cast, free CC0 assets, the studio pipeline (`anim_lib`, `hand_poses`), moving preview watched start to end.

**Status: FOR DIRECTOR REVIEW — not sent to the client.**

## Files
| File | What |
|---|---|
| `LicensedIdentity_v101_60fps.blend` | the packed render package (see SETTINGS.md) |
| `LicensedIdentity_v101_VO.mp3` | client voiceover (also packed in the .blend as the VO strip) |
| `LicensedIdentity_v101_preview_540x960.mp4` | the watched moving preview, 30 fps, VO + captions in the fixed style |
| `LicensedIdentity_v101_2K_1440x2560.mp4` | 2K upscale of the preview (lanczos + unsharp, captions drawn after scaling) |
| `beats.json` | VO line → first frame (confirmed by whisper word timestamps + silencedetect) |
| `captions.json` | caption chunks (seconds) used for the preview |
| `SETTINGS.md`, `CREDITS.md` | render settings / asset credits (all CC0, nothing to credit on screen) |
| `scripts/` | full rebuild: `s00_cast.py` → `s01_portraits.py` → `ui_gen.py` → `s02_film.py` (+ `f_sets.py`, `f_shots_a.py`, `f_shots_b.py`) → `s05_package.py` |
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

## Checks
(filled in at the end of the build)

## Known issues
(filled in at the end of the build)
