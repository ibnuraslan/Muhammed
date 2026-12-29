# FIC-002_v205: The Restaurant That Serves Your Final Meal (content sheet Dec 23, fiction)

**Status: IN REVIEW (director).** v205 = v204 + the director's FINAL REVIEW of v204 (FAIL, close; 3 items). Sources `FIC-002_v201`–`v204`
are untouched. Only the affected frames were re-rendered (every frame where MAIN's hair is in view, plus the whole car/crash/wreck/ending
section); the rest are the watched v204 frames. Preview `FIC-002_v205_preview.mp4`, 2K `FIC-002_v205_2K.mp4`. Not sent to the client.

## v205 changes (director final review of v204)
| # | Note | Fix |
|---|---|---|
| 1 | the officer's hoodie + soft cap don't read as police | a real uniform from the wreck on: the hood is cut away (crew-neck navy uniform jumper with a navy high neck), gold badge + POLICE on the chest, large POLICE on the back, black duty belt with buckle, pouches and holster, navy trousers, black boots, black gloves, peaked cap with a black-and-white chequered band and a gold cap badge. A police car (white, blue band, POLICE on both sides) stands at the scene with a flashing red/blue roof bar |
| 2 | MAIN's hair brown, then grey-silver after the time jump | near-black all film (the hair colour darkened 72% toward #120E0C); "years later" is only a little grey at the temples |
| 3 | crash damage not visible (36.25–38 s) | the crumple lattices were 8× too big (lattice coordinates from the data API run ±(n−1)/2, not ±0.5), so the dents barely showed. Fixed: at the impact his driver door caves in and the red car's nose crushes back with a buckled bonnet, a burst of bright glass flies, and a new held high shot over the two cars shows the damage before the airbag. The wreck front is now crushed hard |

## v204 changes (director full audit, items 1–9, and the Dec 28 rules)
| # | Audit note | Fix |
|---|---|---|
| 1 | "DA KRAS FILMS" on the menu cover and the receipt | both carry a fictional restaurant name, THE LAST COURSE (`scripts/make_tex.py`) |
| 2 | driving: hands float | the rim was mis-measured; refitted to the wheel mesh (centre, radius 0.233, tilt). Both hands grip it at ten-to-two through the drive and the stop, with small steering moves |
| 2b | "while the car moves" | the car really drives 14 m and brakes to the light (2583–2690); MAIN, his IK targets and the passenger camera ride in it; the drive camera keeps the wheel and both hands in frame |
| 3 | flat white/grey cabin | every near-grey cabin face re-materialised by region: woven fabric seats, vinyl door cards, plastic dash, fabric headliner, carpet; exterior trim chrome |
| 4 | crash shows only the airbag | the crash from OUTSIDE: behind the Volvo as it enters frame ("another car"), then a side-on shot of its nose ramming his driver door; then inside on the airbag |
| 5 | wreck undamaged, no search | the car crumples AT the impact (lattice: driver door stove in ~0.3 m, front-left driven back and sagging, hood buckled), the Volvo rebounds so the door shows, glass shards on the road/seats, steam from the hood; the officer (gloves, torch) searches along the passenger side |
| 6a | cake top-down ~2.5 s | ~0.5 s top-down, then a cut to MAIN's reaction (into the laugh) |
| 6b | receipt held ~5 s | the receipt alone ~2 s (torch beam finds it on the seat), then the officer's GLOVED hand picks it up |
| 7 | a fist pushes into the cake | he pinches the fork at the handle, presses the tines into the cake's edge, cuts a small piece and lifts it (camera across the table) |
| 8 | end card / blurred credits | no card of any kind: the film ends on the officer reading the receipt (his POV on the receipt in his gloved hand for "printed at the bottom, final meal confirmed", then pushing in on his face); ONE small CC-BY line over the last 2 s |
| 9 | audio | peak −6.0 dB; SFX re-cued to the new timing |
| Dec 28 | highlights | the subject's own silhouette edge glows (no rings), only while the VO names it (word start → word end from the VO transcript), 0.3 s fades; the un-named fork highlight was removed |
| Dec 28 | story order | nobody before the VO introduces them: the soup woman from "until the woman", the chef from "and the chef" (the camera holds on MAIN through "you sit down"), the daughter from "his daughter" (beat anchor moved), the red car from "another car" |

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
No studio logo anywhere in the film (v204): the menu cover and the receipt carry the fictional restaurant name THE LAST COURSE. No other brands: the cars carry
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
