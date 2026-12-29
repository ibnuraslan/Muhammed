# WTF-015_v204: the woman who heard a stranger's voice in her head
Vertical 1080x1920, 60 fps, Cycles, built to the client VO (`WTF-015_v204_VO.mp3`, 44.5 s) from the audited director plan
`blender/director/plans/WTF-015_PLAN.md`. **Status: v204 = director full audit + client rule of Dec 28 (no logo/end card; one-line credit), re-staged across the film. ON HOLD pending director re-review. Nothing has been sent to the client.**

| File | What |
|---|---|
| `WTF-015_v204_60fps.blend` | RenderStreet package (everything packed, 95.1 MB, factory startup OK), frames 1-2791 |
| `WTF-015_v204_VO.mp3` / `WTF-015_v204_mix.wav` | client VO / final mix (VO + SFX, peak -7 dBFS) |
| `WTF-015_v204_preview.mp4` | 540x960 30 fps preview with VO, SFX, captions and the one-line credit (no end card) |
| `WTF-015_v204_2K.mp4` | 1440x2560 upscale of the preview |
| `SETTINGS.md`, `CREDITS.md`, `STATUS.md`, `RENDER_READY.md` | render settings, credits, build log, split-render notes |
| `checks/` | limb checks (3 rigs, 0 hits), clip_scan (0 hits into clothes/other characters), body_prop_cross (crossings in the recovery bed f2101-2785, see STATUS) |
| `scripts/` | rebuild: `make_tex.py` -> `set.py` -> `film.py` -> review patches -> `package.py`; post: `captions.py`, `mix_sfx.py`, `assemble_segments.sh` |

Story staging (v204): the voice is a soft neon glow pulsing on her ear/temple (cyan voice A, gold voice B) plus her own glowing
outline while the VO names it; no orbs, rings, arrows, pins or HUD. Sets: armchair reading corner (open book) -> psychiatrist office
(seated across the desk, pills handed over) -> seaside balcony (two voices; suitcases, they hurry out; the address written on a
notepad) -> the husband driving her (seen through the passenger window) -> hospital entrance (walking in, her hand on his arm) ->
corridor with the BRAIN SCANNING / MRI door sign (voices, a short thought brain) -> MRI (doctor points at the tumour on the wall
scan, MAIN beside him) -> recovery room (under the blanket; MAIN comes to the bedside and holds her hand; the quote beside her face)
-> ends on the couple, slow push-in, one small credit line over the last 2 s. No logo, no end card.
Cast: WOMAN = lead, MAIN = husband, OLDER = psychiatrist, SECOND = doctor (teal scrubs).

Checks at delivery: full preview watched frame by frame; style gate 9/12 sampled frames PASS; audio peak -7.0 dB; factory-startup
open with no missing files. Full-resolution 96 spp test render from the packed file: **not done** (out of time); see STATUS.md.
