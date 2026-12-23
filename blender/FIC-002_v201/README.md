# FIC-002_v201: The Restaurant That Serves Your Final Meal (content sheet Dec 23, fiction)

**Status: IN REVIEW / ON HOLD for the client VO.** Built to the provisional timing (no client VO yet). Not sent to the client.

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
