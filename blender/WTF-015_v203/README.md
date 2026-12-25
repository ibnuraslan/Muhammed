# WTF-015_v203: the woman who heard a stranger's voice in her head
Vertical 1080x1920, 60 fps, Cycles, built to the client VO (`WTF-015_v203_VO.mp3`, 44.5 s) from the audited director plan
`blender/director/plans/WTF-015_PLAN.md`. **Status: v203 = director-review fixes of v202 (FAIL Dec 25): the husband drives with the woman beside him in the car shot, no wave/arm clipping in the recovery bed, 2 s end card with a stronger push-in. ON HOLD pending re-review. Nothing has been sent to the client.**

| File | What |
|---|---|
| `WTF-015_v203_60fps.blend` | RenderStreet package (everything packed, 95.1 MB, factory startup OK), frames 1-2791 |
| `WTF-015_v203_VO.mp3` / `WTF-015_v203_mix.wav` | client VO / final mix (VO + SFX, peak -7 dBFS) |
| `WTF-015_v203_preview.mp4` | 540x960 30 fps preview with VO, SFX, captions and end card (every frame watched) |
| `WTF-015_v203_2K.mp4` | 1440x2560 upscale of the preview |
| `SETTINGS.md`, `CREDITS.md`, `STATUS.md`, `RENDER_READY.md` | render settings, credits, build log, split-render notes |
| `checks/` | limb checks (3 rigs, 0 hits), clip_scan (0 hits into clothes/other characters), body_prop_cross (crossings in the recovery bed f2101-2785, see STATUS) |
| `scripts/` | rebuild: `make_tex.py` -> `set.py` -> `film.py` -> review patches -> `package.py`; post: `captions.py`, `mix_sfx.py`, `assemble_segments.sh` |

Story staging: the two voices are small glowing orbs at her head (cyan A, gold B; 1 -> 0 -> 2), the rings pulse while a voice speaks.
Sets: reading corner (logo on the book) -> psychiatrist office -> seaside balcony (arrow + map pin to the address) -> car with the
DA KRAS FILMS door -> hospital with the hologram brain and its amber midline dot -> MRI scan finding the same dot -> recovery room
(the quote as in-scene text, the orbs fly out of the window on "Goodbye", she waves) -> end card.
Cast: WOMAN = lead, MAIN = husband, OLDER = psychiatrist.

Checks at delivery: full preview watched frame by frame; style gate 9/12 sampled frames PASS; audio peak -7.0 dB; factory-startup
open with no missing files. Full-resolution 96 spp test render from the packed file: **not done** (out of time); see STATUS.md.
