# FIC-002_v203: The Restaurant That Serves Your Final Meal (content sheet Dec 23, fiction)

**Status: IN REVIEW (director).** v203 = v202 with the client's Dec 28 credit rule applied (ending re-composited only).
Sources `FIC-002_v201` and `FIC-002_v202` are untouched. Timed to the client VO.
Preview watched start to finish (`FIC-002_v203_preview.mp4`, 540×960 30 fps, VO + SFX + captions, CC-BY line over the last 2 s);
2K = `FIC-002_v203_2K.mp4`. Not sent to the client.

## v203 changes (client rule Dec 28: no logo card / end card / white box / title, ever)
- The 2 s end card is removed. The film (46.37 s) ends on the final action shot, a push-in on the receipt "FINAL MEAL CONFIRMED".
- The CC-BY credit is ONE small line (`scripts/credit_line.py`), white at 55% opacity with a soft shadow, 60 px (at 1920) above the bottom,
  over the last 2 s of that shot only (44.37–46.37 s). Font size: the rule asks for ≈0.008×H, but the attribution
  (12 Sketchfab authors) is wider than the frame at that size in the house font, so it is capped to fit 94% of the width:
  0.0056×H (10.8 px at 1920). CC0 assets (Poly Haven, SFX) are credited in CREDITS.md only.
- No re-render: the picture frames are the v202 frames; the packed .blend is byte-identical to v202 (it holds no credit or card).

## v202 changes (director review of v201, preview 05:52: FAIL small)
Only the camera (`scripts/f_cam.py`) and the dusk room light changed; acting, sets, cast, audio and captions are as v201.
Only the affected frames were re-rendered (314 of 1391 preview frames; the 33 red-light frames twice), merged over the v201 frames.
| Director note (v201 preview time) | Fix |
|---|---|
| blank white frame at 0:28.25 and other whip transitions | every whip is now a hard reframe (keys ≤8 frames apart, no pass through walls or sky) |
| dark back-of-head blur at 0:20.5–0:20.75 | orbit-wipe radius widened to 0.42–0.44 m; MAIN's head reads as a profile, lit (dusk light 420 W) |
| wall + doorway only at 0:22.25 | the light-switch shot framed wider on the daughter at the switch |
| room corner at 0:24.75 | the camera holds on MAIN instead of drifting to the corner |
| empty street at 0:32.5–0:33.75 | the red light is framed from inside MAIN's car: his shoulder and arm, the dashboard and the red light through the windscreen |

## Story (script verbatim in `blender/briefs/sheet_dec23/SCRIPTS.md`)
A blank menu → the chef serves "your final meal" → the woman beside MAIN gets hospital soup and cries → his plate: a cheap birthday
cake; he laughs → (orbit-wipe, years pass, his temples grey) → his daughter's surprise party: the exact cake (same pink rose and
"$4.99" sticker, same top-down framing) → panic, refusal, laughter, her hurt → one tiny bite → relief → driving home, red light,
the red car hits his door → later: police, the empty driver seat, the receipt on the passenger seat: FINAL MEAL CONFIRMED.
Plan: `blender/director/plans/FinalMeal_PLAN.md` (audited, pass 2).

## Cast (MAIN CHARACTER RULE: MAIN is the lead, ~70%)
| Role | Rig | Look |
|---|---|---|
| Young man → father | MAIN (C27 rig + C32 hair fix) | hair greys after the orbit-wipe (f1340–1400) |
| Soup woman | WOMAN (cast_nl) | lavender knit + grey-streaked hair, restaurant only |
| Grown daughter | WOMAN (cast_nl) | original rugby shirt + party hat, party only |
| Chef | OLDER (cast_nl) | as rigged (flat cap, cardigan) |
| Party guest → police officer | SECOND (cast_nl) | maroon hoodie + party hat → navy + peaked cap, torch |
YOUNG was not ready on claude/cast-nl-rigs, so the plan's party guest is SECOND (he reappears 20 years later only as the capped
officer in torch light). **Flag for the director.**

## Files
- `scripts/` — the whole build: `film.py` (f_setup → f_perf → f_dev → f_cam), `sets.py`, `cast4.py`, `actor.py`, `char.py`,
  `make_tex.py`, `timing.py`, `captions.py`, `mix_sfx.py` (+ `sfx_pick.txt`), `credit_line.py`, `gen_credits.py`,
  `render_preview.sh`, `assemble_preview.sh`, `rig_limb_check.py`, `testsheet.py`, `sheet.py`.
- `TIMING.md` (provisional beats), `SETTINGS.md`, `CREDITS.md`, `STATUS.md` (hourly log).
- Asset caches (Poly Haven, Sketchfab via Objaverse, rigs) are rebuilt by the scripts; see STATUS for paths.

## Devices (compositor outlines by object index)
blank page (gold, f66), cloches (white, f396), soup tray (cyan, f826), cake (lime, f1056 / f1782), "no" flash on the pushed plate
(red, f1244), rose + sticker (pink, f1088 / f1800), banner (lime, f1596), the offered fork (red, f2028), crumb (orange, f2400),
red light (red, f2696), receipt (lime, f3096 / f3296).

## Logo
DA KRAS FILMS gold emblem on the menu cover (f1–95) and black on the receipt header (f3060–3230). No other brands: the cars carry
no readable badges in frame (check in review).

## Checks (on the delivered build)
- Watched frame by frame: all 1391 preview frames on 10 contact pages + the moving MP4 (VO, SFX, captions). Faults found by watching
  and fixed in this version are listed in STATUS.md (lens blockers, rose through the cloche, camera inside the car body, actors
  visible 40 m away, high arm on the menu).
- style_check: PASS 5/5 (`checks/style_check.txt`). Audio: peak −6.0 dBFS, SFX bus 6 dB under the VO, no constant beds.
- Cast limb check (every 10th frame, all 4 rigs) on build 5: WOMAN 0, SECOND 0; MAIN/OLDER contact hits fixed afterwards
  (`checks/limb_*.json`). SEATING rule stills (side, 3/4, front; car passenger + rear): `checks/r_*.jpg h_*.jpg c_*.jpg`.
- Package: factory-startup clean, frames 1–2781, 60 fps, 1080×1920, nothing unpacked, VO packed. Full-res render check: see STATUS.

## Known limits / flags for the director
- YOUNG rig not ready → SECOND plays the party guest and, 20 years later, the capped officer.
- The packed .blend is 172.6 MB (4 cast rigs ≈ 160 MB) → stored as split parts + checksum, not under 95 MB.
- Retime to the VO compressed the film to 0.79× (some beats ≈ 0.5×, e.g. "Everyone laughs").
- Preview rendered at 3 spp + OIDN with preview bounces and no motion blur (speed); the .blend keeps the final settings.
- The soup woman's set-down cloche sits large in the bottom foreground during the cake reveal (f739–795).

## Render check
v202 package: factory-startup clean (1080×1920, 60 fps, frames 1–2781, 64 spp, nothing unpacked); the parts reassemble to the
sha256. The full-res render check below was run on v201; v202 changes only the camera and one light value, so it was not repeated.

### v201 render check: PASS
3 frames rendered at full 1080×1920 with the final settings from the reassembled packed file under `--factory-startup`
(f1, f1400, f2700 → `checks/rc_*.jpg`): none black, empty or pink; text/logo crisp and upright. Measured ≈ 9.5 min/frame on
this 4-thread cloud CPU (64 spp adaptive + motion blur); a farm GPU will be far faster.
