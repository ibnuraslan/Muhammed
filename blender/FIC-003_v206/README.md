# FIC-003_v206: "The Astronaut Who Found a Suburb Floating in Space" (content sheet, Dec 23 2026)

**v206 = v205 + the director's full audit (Dec 28), all eleven points** (`scripts/patch_audit_v206.py`):
dark hair; MAIN intercut in the floating-houses stretch (never > 2 s without him); MAIN floating down to his house past
the mailbox; TV close-up cut to 1 s then MAIN watching; MISSING newspaper clippings tucked into the photo frames (the
floating red tags are gone); the 'who died years ago' insert as a 60 mm medium close-up; 'something worse' reframed over
his shoulder onto the photo; MAIN's helmet and shoulder in the foreground at the window while the station dissolves; the
house builds with a patchy dust reveal and sparkles (no glowing ring) with MAIN watching intercut; the film ends on MAIN
and his mother at her door with the camera moving; no logo, one small credit line over the last 2 s; audio peak -7 dBFS.

**v205 = v204 + the client's Dec 28 story-order and highlight rules**: the mother is no longer revealed before the VO
names her (the door now uncovers her on 'and his mother', 44.4 s), and the 'MISSING' tags pop on 'reported missing'
(24.2 s), not before. Highlight rule: the film has no rings, circles or outline highlights (all removed in v13), so
there is nothing to replace. No logo / end card (v204).

**v204 = v203 with the client's Dec 28 credit rule**: no logo card, no end card, no title. The film ends on the
final moving pull-out; the CC-BY credit is one small line (0.0072 x H, white 55%, soft shadow, ~60 px from the bottom)
over its last 2 s (50.4-52.4 s) only. Re-composite only: every rendered frame is identical to v203.

**v203 = v202 + a re-staged grief insert (45.4–46.2 s)**: 3/4 view from slightly above on an 85 mm lens and a softer
expression, after the director's v202 review still read the dead-frontal insert as cartoonish.

**v202 = v201 build v14 + the director's close-up fix** (MAIN's helmet close-ups at 25.3–27.7 s and 45.4–46.2 s
re-shot with a portrait lens from further back, so his face reads with natural proportions). See STATUS.md, 'v202'.

**Status: build finished; the full moving preview was watched start to finish by the build session (see STATUS.md).
NOT client-approved. Director review first. Built to the client VO (speech 0.00-49.22 s, film 52.40 s).**
Nothing has been sent to the client. No paid render was submitted. No Tripo credits were spent.

## Files
- `FIC-003_v206_60fps.blend`: packed RenderStreet file (1080x1920, 60 fps, frames 1-3144, Cycles CPU, 96 spp). See `SETTINGS.md`.
- `FIC-003_v206_preview.mp4`: 540x960 30 fps preview rendered **from the packed file** (build v14), with captions, the
  client VO + SFX, and the one-line CC-BY credit over the last 2 s of the final shot (50.4-52.4 s). No logo, no end card.
- `FIC-003_v206_2K.mp4`: the same film at 1440x2560 (73.2 MB, upscaled from the 540 px preview render).
- `FIC-003_v206_VO.mp3`: the final audio mix (client VO + SFX, true peak -7 dBFS).
- `render_range.sh` + `RENDER_READY.md`: split-render helper (render segments are kept on disk, not in git).
- `CREDITS.md`: every asset, creator, licence, URL. `STATUS.md`: build log. `checks/`: check outputs. `review/`: test sheets.
- `scripts/`: everything that rebuilds the film: `set.py` (sets) -> `film.py` (+ `suit.py`, `char.py`, `cam.py`) ->
  `package_fic.py`; `portraits.py` + `photo_post.py` (photo/TV textures), `words_from_beats.py` + `captions.py`,
  `credit_line.py`, `mix_fic.py`, `assemble_preview.sh`, `range_render.py`, `testframes.py`, `sheet.py`,
  `furniture_check.py`, `rig_limb_check.py`. Plan: `blender/director/plans/AstronautSuburb_PLAN.md`.

## Cast
- **MAIN = the astronaut (lead, on screen in ~75% of the film)**, in an EVA suit overlay built on his own rig (inflated copies of
  his clothes and arm skin bound to his armature, clear bubble helmet so his face reads on every beat).
- **WOMAN = his mother** (rose cardigan recolour, grey-streaked hair), at the childhood-home door (~13%).
- YOUNG / OLDER / SECOND appear only as framed photos (missing people; YOUNG is also MAIN's son in the family photo).

## Checks (build v14)
| Check | Result |
|---|---|
| VO vs script | faster-whisper transcript = the script word for word |
| style_check (preview) | **PASS 5/5** (saturation 0.394, vivid 0.395, contrast 0.232, highlights 0.032, brightness 0.465, cool-blue 27%) |
| grade_metrics (preview) | luma 116, p2 9, p98 220, SD 55, clip 0.00%; colourfulness 37.2 (band 38-70, just under) |
| Prop-cross / furniture (every 4th frame, incl. both doors) | hits only where hidden or natural (doorway frame, table edge, window wall); 0 in the mother/door beat. `checks/furniture_v14.json` |
| Limb check (every 6th frame) | 1207-1237, 2017 = deliberately crossed arms. `checks/limb_v14.json` |
| Hook (first 2 s) | MAIN on screen, arm motion, camera push-in; no info screen > 1 s |
| Outlines | none (director rule: no stray glowing/coloured outlines) |
| Audio | true peak -7.0 dBFS after AAC (rule <= -6 dB); SFX ~6 dB under the VO; room tone only on interiors |
| Package | 92.8 MB, opens with --factory-startup, 1080x1920 60 fps, frames 1-3144, no unpacked files |
| Watch | every rendered frame on contact pages (4 ranges + patches) and the assembled preview start to finish |

## Known limits
- Preview/2K are rendered at 540 px, 8 spp + denoise (the RenderStreet file renders at 1080x1920, 96 spp).
- Aqua no-cloud sky rule: not applicable (the film is set in orbit; black space sky).
- Delivered later than the director's 4-hour window.
