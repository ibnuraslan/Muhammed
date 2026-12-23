# ESC-003 · "Pour One Year of Human Urine Over Manhattan": PRODUCTION PLAN (FAST)
Director plan, Dec 23 2026. Vertical 1080×1920 · 60 fps · Cycles CPU ≤120 s/frame · one continuous camera · bright stylised-real CGI.
Script: `blender/briefs/sheet_dec23/SCRIPTS.md` §ESC-003 (247 words, verbatim). Build folder `blender/ESC-003_v201`, branch `claude/esc-003-v201`.
Provisional timing at 2.7 words/s + 0.4 s per sentence break, VO starting at 0.30 s. **Runtime 98.6 s = f1–f5916.** Retime with
`blender/pipeline/retime_to_vo.py` when `blender/director/vo/ESC-003_VO.mp3` lands. Every keyframe below hangs off a sentence start, so it scales cleanly.

## Phase A: research and fact check (from DB/known figures, no new web research)
| Claim | Check | Source |
|---|---|---|
| 20 cm after 24 h | 8.2 bn people × ~1.4 L/day ≈ 11.5 M m³/day ÷ Manhattan land 58.8 km² ≈ **0.195 m/day** ✓ | UN WPP 2024 (8.2 bn); MedlinePlus/NHS urine 0.8–2 L/day; US Census, Manhattan land 22.7 sq mi |
| ~1.5 m after a week / >6 m after a month | 1.37 m / 5.9–6.2 m (depends on L/day) ✓ (roughly) | same |
| ~75 m after a year | 71 m ✓ ("roughly") | same |
| 500 m wall taller than ESB | ESB roof 381 m, tip 443 m ✓ | ESB official facts |
| 2.5 min trip | 75 m down + 75 m up at 1 m/s = 150 s ✓ | arithmetic |
| 20 M L in 2.5 min ≈ 8 Olympic pools | 11.5 bn L/day × 150/86 400 ≈ 20 M L; pool = 2 500 m³ → 8 ✓ | World Aquatics pool spec (50×25×2 m) |
| 5 years reaches the ESB top | ~355–380 m ≈ roof (381 m) ✓ | same |
**Accuracy rules for the build:** (1) the level is ONE float `level_m`, keyed linearly per beat so the day counter and gauge always agree;
(2) the S11–S12 extra 20 M L raises Manhattan by only **0.3 mm**, so it is NOT shown as a visible rise; it is shown as 8 pools; (3) ESB "roof" = 381 m
(the flat roof at the mast base; the spire sticks out above the surface at the end, which is correct); (4) building displacement and evaporation are
ignored, as the script does, and nothing on screen contradicts that.
**Taste rules:** no people urinating, no toilets, no bodies, no extras at all (the city is empty). The liquid is "the yellow sea": a clean, glossy,
pale-amber, slightly translucent surface. MAIN never touches or enters it (no swimming shown live; the dive is a diagram, see S11).

## Phase B: approaches (scored 1–5: hook / clarity / MAIN share / feasibility / originality)
| Approach | Idea | Score |
|---|---|---|
| A. Tabletop diorama | MAIN as a giant over a Manhattan model, pouring from a jug | 3/4/5/5/2 = 19. Pouring reads as "urinating", the scale jumps to cars break, and it feels cheap |
| B. Street ride only | Stay at human scale; the level rises around MAIN on a stoop and then a boat | 4/5/5/4/3 = 21. The wall and drains beats need aerials |
| **C. Rewind hook + rising-tide ride (chosen, B + aerials)** | Open on the END (MAIN on the ESB roof in the yellow sea), rewind down the facade to a dry street, then ride the rising surface up with him: stoop → boat → ESB roof | **5/5/4/4/4 = 22** |
Chosen: C. The ESB stays in the background of the street shots from S01, giving a visible countdown/finish line (VI-002) that pays off at S14 (bookend VI-113).

## Phase C: narrative architecture
- **Hook (f1):** close medium on MAIN's face, grimace mid-action, lifting one grey slide away from an amber ripple lapping at the ESB roof edge. Art Deco
  mast behind, a horizon-wide glossy yellow sea, teal sky. Counter pill reads "YEAR 5 · 381 m". Bright and strange: the viewer wants to know how.
- **Primary line:** an empty Manhattan → drains sealed → wall → the level climbs day / week / month / year → the phone thought experiment → 5 years → the ending
  loops back to frame 1.
- **Secondary line:** NONE (client rule). The only "second track" is in-story: the boat MAIN rides, tied at his own stoop (his home = the phone's home), which carries him up.
- **Spine prop (VI-100):** the **floating counter pill** (time + level), plus one physical gauge per scale: the curb surveyor pole (cm) → the painted gauge on the
  brownstone corner (m) → the 0–500 m scale painted on the wall's inner face (set up in S04, called back in S13).
- **Escalation:** each beat the camera rides higher. Reveals are camera pull-outs (VI-005). Anticipation: the ESB visible in every street and boat shot, and the wall scale.
- **Payoff/loop:** S14–S15 land on the hook frame, then pull out to the full island walled in amber. The rewatch makes frame 1 make sense.

## Global build spec
- **Sets.** (1) HERO STREET: W 34th St one block west of 5th Ave, looking east with the ESB filling the top third: brownstone stoop (MAIN's home, ground-floor window =
  phone window), storm drain grate, manhole, subway entrance (green globe lamps), hydrant, 4 parked cars, 1 bus, 2 traffic lights, shopfronts, awnings.
  Detailed to ~120 m. (2) CITY: Geometry Nodes island from a traced Manhattan outline (21.6 × 3.7 km): block grid, instanced box towers with height by
  noise × district mask (Midtown and Downtown tall), procedural window shader, Central Park as a green rectangle, teal Hudson/East River planes, bridges as simple
  spans. (3) WALL: island coastline curve → extruded ribbon 500 m tall (Solidify 12 m), concrete shader, inner face painted with a 0–500 m scale (big ticks every
  50 m, cyan numerals), a hero 40 m walkway section with a parapet, a DA KRAS FILMS sign plate, and a START mushroom button on a pedestal. (4) ESB hero: procedural
  setbacks + Art Deco crown + mast (lathe), the roof at 381 m with a parapet and a flat deck.
- **The yellow sea:** a closed box bounded by the wall; the top face has 2-octave noise displacement (gentle swell, amplitude 3–8 cm near the camera, LOD far away).
  Surface: Principled, base #F2C14E, IOR 1.33, roughness 0.04, transmission 0.85. Inside: Volume Absorption #D99A1E with density 0.25/m, so cars 1.5 m down read
  tinted and deep things fade to solid amber (fallback if over budget: a ray-length → colour mix on a single plane). Edge foam is a thin white noise band on
  contact (curbs, walls). One driver: `level_m` sets the box top Z; the boat Z = level + bob; the gauge ring Z = level; the counter text = level.
  **The camera stays ≥0.5 m above the surface at all times** (never crosses it).
- **Look (STYLE_BIBLE):** clear late-morning sun, HDRI Poly Haven `kloofendal_48d_partly_cloudy_puresky` (CC0), teal-cyan sky and rivers, warm amber sea and mustard tee.
  To separate the mustard tee from the amber sea, MAIN gets a cyan rim light (area light parented to the camera rig) and the boat hull is white with a teal stripe. NL-K grade.
  `style_check.py` must PASS.
- **Highlight devices:** VI-131 neon rim (inverted hull + fresnel) on every named object at its word, 12 f in/out; lime staggered fill for counts (pools, floors);
  a cyan waterline ring on the active gauge; the counter pill sits in the top third (y 0.12–0.22 H), clear of the caption band (mid-lower, ~0.58–0.72 H).
- **MAIN wardrobe:** as cast (mustard tee + small chest DA KRAS print, chinos, grey slides). From S07 a diving mask sits on his forehead (Child Of the head bone, shrinkwrap 2 mm).
- **Hand contacts (LESSONS §2):** only 4, all flat-palm or rest: palms on the seal mat (S03), a palm slap on START (S05), palms resting on the gunwale/parapet,
  self-pats on his pockets (S10). **No grips anywhere.** The surveyor pole is planted in a curb sleeve, the counting is done on his fingers, the dive is a diagram.

## Phase D: beat table (s / frames · camera & framing · action · devices & callouts · SFX with frame)
| # | VO sentence (abridged) | s · frames | Camera / framing | Action (MAIN unless noted) | Devices / callouts | SFX (visible source @frame) |
|---|---|---|---|---|---|---|
| 0 | (pre-roll) | 0–0.3 · f1–18 | MCU, ESB roof, slow 1.0→1.06 push | HOOK: grimace, lifts left slide from a lapping ripple, arms out for balance | pill "YEAR 5 · 381 m" | ripple lap @f1, slide lift flick @f12 |
| 1 | If every person… almost nothing would happen | 0.30–6.97 · f19–418 | f19–110 hold MCU then pull back past the parapet (≥3 m clear) → f110–330 **rewind dive** down the ESB facade 15 m off the wall, the sea plunging faster than the camera → f330–418 lands at street eye height, 34th St, dry | f19–100 MAIN looks down at the sea, shakes head; f340–418 the street is dry, MAIN on his stoop, shrug at "almost nothing" | pill spins back "YEAR 5 → DAY 0 · 0 m" (f110–330); ESB rim pulse at "Manhattan" (f150) | wind gust @f19, whoosh down @f110, sea drain rush (descending) f150–320, pill tick-roll f110–330, slide scuff on step @f360 |
| 2 | Most of it would disappear into storm drains, sewers, subway tunnels… rivers | 7.37–13.66 · f443–820 | low dolly 0.4 m along the gutter following a thin amber trickle → tilt to the manhole → whip-pan right to the subway entrance → rise to 12 m looking west down 34th St to the Hudson | MAIN (f443–540) crouches by the drain, points at the trickle (point preset) | rim on: drain grate @"storm drains" f520, manhole @"sewers" f575, subway entrance @"subway tunnels" f640, cyan dotted path line runs from each to a glowing Hudson outfall @"rivers" f770 | trickle f443–560, drain gurgle @f520, whoosh whip @f600, path lines silent; river lap @f770 |
| 3 | So first, seal every drain, tunnel, sewer outlet… | 14.06–19.99 · f845–1199 | descend back to a 3/4 MCU of MAIN kneeling at the drain (camera on his right, hands visible) → f1000 big pull-up and away to 1.2 km altitude | f860 kneels, f880 slaps an orange rubber SEAL mat flat on the grate with both palms, presses, stands | the seal pops a lime ring; seals then pop city-wide in a ripple from his drain (instanced orange discs, 3 f stagger by distance); the subway entrance gets a steel hatch @"tunnel" f960; river outfalls get orange plugs @"sewer outlet" f1050 | knees on asphalt @f860, rubber slap @f880, palm press squeak @f895, hatch clang @f960, whoosh rise @f1000, pop ripple (soft, ducked) f1010–1150 |
| 4 | Then build a giant wall around Manhattan, about 500 meters high, taller than the ESB | 20.39–27.06 · f1224–1623 | aerial 1.2→1.6 km, 50° down tilt, slow orbit 25°; f1500–1623 pushes in to the hero wall-top walkway | the wall extrudes up around the coastline f1240–1420 (shape key 0→1, eased); f1560 MAIN is on the walkway, palms on the parapet, looking over the city | dimension line "500 m" on the wall @"500 meters" f1390; rim on the ESB + its own line "443 m" @"Empire State" f1520; DA KRAS FILMS sign plate in frame f1524–1710 (**logo 3.1 s**) | concrete grind rising f1240–1420, whoosh push @f1500, palm pat on the parapet @f1570, wind bed starts |
| 5 | Now start again. | 27.46–28.57 · f1648–1714 | CU of the palm on START, camera on his right side → f1705 tilt to his face | f1655 wind-up, f1668 palm slap on the big START button, determined nod | button glows green; pill resets "DAY 0 · 0 m" | button clunk @f1668, pill click @f1670 |
| 6 | After the first 24 hours… 20 centimeters | 28.97–34.52 · f1739–2071 | **whip-dive** down the wall face (60 m off, ≤60°/frame) → street, f1800 wide-MS of the stoop + the curb pole; push-in to the pole | MAIN on his top stoop step (dry); amber spreads across the street f1760–2040 (`level_m` 0→0.20); the hydrant half-covered; he lifts a foot as it laps the bottom step | pill "DAY 1 · 20 cm"; cyan ring on the surveyor pole at 20 cm @"20 centimeters" f2010 | whoosh dive @f1740, sea spreading lap f1780–2060, slide shuffle @f1900, ripple lap @f2030 |
| 7 | After a week, almost 1.5 m deep… parked cars underwater | 34.92–41.96 · f2096–2518 | drift left off the stoop to a low 3/4 over the parked cars (MAIN off-frame f2100–2250) → swing back to MAIN, now SEATED in his boat tethered to the stoop rail | the cars sink from view f2120–2400 (`level_m` 0.2→1.5); the boat floats up and bumps the stoop; MAIN sits, palms on the gunwale, mask on his forehead | pill "DAY 7 · 1.5 m"; rim on the 4 cars @"parked cars" f2380, fading as they go under; the painted gauge on the brownstone corner rings at 1.5 m | sea rise wash f2100–2400, car-roof lap @f2370, boat hull bump on the stoop @f2300, rope creak @f2310 |
| 8 | After one month… six meters, buses, traffic lights, lower floors | 42.36–49.40 · f2543–2964 | boat-level MS orbiting 40° around MAIN → pans past the bus roof → traffic light → ground floors | MAIN rises with the boat, looks over the side (eyes first), grimace | pill "DAY 30 · 6 m"; rim on the bus @"buses" f2760, on the traffic light (still cycling red) @"traffic lights" f2830, lime fill on the ground-floor windows @"lower floors" f2920 | boat bob creaks f2600/2700, bus roof lap @f2770, signal relay click @f2830, window lap @f2920 |
| 9 | If everyone kept going for a year… 75 meters | 49.80–57.20 · f2989–3432 | **rising-tide ride**: the camera rides with the boat 6→75 m in ~6 s while the facades scroll down past; slow 90° orbit to keep the ESB in the background | MAIN looks up at the passing floors, then down: no street left | pill rolls "DAY 365 · 75 m"; floor counter ticks on the facade (lime band per 10 floors); ring on the brownstone-corner gauge, then a tower gauge @"75 meters" f3380 | continuous rising wash f2990–3400, water against facades, pill tick-roll |
| 10 | Now say you forgot your phone inside your home at street level | 57.60–62.05 · f3457–3723 | push to MCU, then tilt up to a sticker panel above his head | f3470 pats his pockets (self-contact), f3520 jaw drop; f3560 a white-bordered **sticker panel** pops (VI-133): his ground-floor window, the phone on the sill | neon rim on the phone @"phone" f3530; panel label "STREET LEVEL" | pocket pats (cloth) @f3470/3490, panel pop @f3560 |
| 11 | Even if you could swim straight down at 1 m/s… about 2.5 minutes | 62.45–74.67 · f3748–4480 | MCU on MAIN at the gunwale beside a tall **cross-section panel** (sticker style, same border) planted in the sea next to the boat; slow vertical pan of the panel top→bottom→top | f3760 the mask nods down onto his eyes (head bob, no hand); MAIN watches the panel and reacts; his face stays in frame on every beat | panel: boat at top, dotted line 0→75 m, mask-wearing MAIN icon dives (f3800–4100), grabs the phone @"grab it instantly" f4130 (phone rim), ascends (f4150–4420); timer "0:00→2:30" @"two and a half minutes" f4440 | mask snap @f3760, panel icon whoosh down @f3800 and up @f4150, timer tick each 0.5 s (from the panel), timer stop click @f4440 |
| 12 | By then… another 20 M liters… eight Olympic pools | 75.07–83.22 · f4505–4993 | pull back and up to 25 m above the sea; 8 stylised pools (tiles, lane ropes) pop in a row over the sea | MAIN counts the pools on his fingers 1→8 (gestures, no contact), big eyes | counter "+20,000,000 L" spins @f4700; pools fill amber with a lime stagger 4 f apart @"eight Olympic" f4850–4930; note "level +0.3 mm" small under the counter (accuracy) | pool pops ×8 f4850–4930 (soft), fill gurgle, boat creak @f4600 |
| 13 | And if everyone kept going for five years… top of the ESB | 83.62–91.77 · f5018–5506 | big crane ride 75→381 m: the boat drifts east to the ESB while the sea rises; the camera wide-orbits, holding the wall's inner 0–500 m scale (callback) in the background | MAIN in the boat looks up at the ESB crown approaching | pill "YEAR 5 · 381 m"; cyan ring tracking the wall scale; the ESB setbacks submerge with lime bands; rim on the ESB @"Empire State" f5420 | long rise wash f5020–5480, boat creaks, wind rising |
| 14 | Meaning you could stand on its roof… | 92.17–94.76 · f5531–5686 | the camera tilts up the mast (hides the transfer) then tilts down to MAIN **standing** on the roof; **this matches the f1 framing** | MAIN plants his slides, palms on hips, looks around | ring on the roof edge at the waterline | slide steps on the deck @f5600/5620, ripple lap @f5650 |
| 15 | and still be surrounded by urine. | 95.16–97.38 (+tail to 98.6) · f5711–5916 | **final pull-out + 120° orbit** up to 2 km: tiny MAIN, the mast poking out, the amber sea filling the walled island, teal rivers outside | MAIN lifts the slide from the ripple (the hook pose, loop) then a resigned shrug | the wall rim glows cyan once; pill "381 m" | ripple lap @f5715, wind gust @f5760, whoosh pull @f5720 |
**Ambience bed (ducked −18 dB under the VO):** liquid lapping only once the sea exists; wind on the roof and the wall top. Never silence, never city traffic (the city is empty).
**NEG fixes:** the camera never holds still for more than 0.5 s (a 2–4% drift on every hold); every named object gets a rim on its word (checked against the table); no static ending (orbit).

## MAIN's role and screen share
The on-screen presenter/doer: sits on the stoop, seals the drain, stands on the wall, presses START, rides the boat, reacts to every level, counts the pools, ends on the roof.
On-screen estimate: 0–2 / 5.5–7 / 7.4–9 / 14.1–17.5 / 26–28.6 / 30–34.5 / 38–42 / 42.4–49.4 / 50–57 / 57.6–74.7 / 75–83 / 86–91.8 / 92.2–97.4 s
≈ **57 s of 98.6 s = 58%** (target 40%+ ✓). Close-ups of his hands, face or props ≈ 47% (≥45% ✓).

## Asset list (no Tripo)
| Asset | Source |
|---|---|
| MAIN rig | existing: `claude/c27-fortyfruit-v201` + the hair/skin fix from `claude/c32-highway-v201` |
| Sedans ×4 (recoloured, cool tones), NYC-style bus, traffic light, fire hydrant | free: Sketchfab CC0/CC-BY (search "sedan low poly PBR", "city bus", "traffic light", "fire hydrant"), credit in CREDITS.md. Fallback: Kenney Car Kit (CC0) bevelled + PBR re-texture |
| Rowboat (white hull, teal stripe) | Sketchfab CC0/CC-BY "rowboat"; fallback procedural (lofted hull curve + Solidify + bench planks) |
| Asphalt, brick, concrete, painted metal | Poly Haven 2K textures (CC0) |
| HDRI | Poly Haven `kloofendal_48d_partly_cloudy_puresky` (CC0) |
| Brownstone stoop, shopfronts, drain grate, manhole, subway entrance, seal mat, START button, surveyor pole, wall, ESB, city, pools, panels, counter pill | procedural (Geometry Nodes / modelled primitives with bevels) |
| Yellow sea | procedural box + displacement + shader (above) |
| Diving mask | procedural (rounded frame + glass + strap), shrinkwrap to the head |

## Camera path notes
One camera, one PCHIP-interpolated spline (no overshoot) on an `eval_time` driver; a Track-To target empty with world up (horizon level). Waypoints:
f1 roof MCU (2.2 m from MAIN) → f110 pull-back 6 m off the parapet → f330 street at 1.6 m (the descent stays 15 m off the facade) → f520 gutter 0.4 m → f600 whip
(≤60°/frame across open street) → f800 12 m west view → f900 MAIN MCU → f1200 1.2 km aerial → f1500 wall-top approach (stays 5 m off the walkway) → f1668 CU
button → f1740 whip-dive (60 m off the wall face) → f1800 street MS → boat follow with offset Z = `level_m` + 1.4 m (f2096–3432) → f3750 MCU + panel → f4700 25 m
→ f5500 crown orbit (≥8 m off the mast) → f5600 roof MCU (matches f1) → f5916 2 km pull-out. Motion blur 0.3 shutter; DOF f/8+ on CUs. Run the ray-clearance check on
both whips and the rewind dive (VI-042). Clip end 30 km for aerials; LOD-swap the hero street off when above 300 m.

## Phase E: retention audit (pass 1 → fixes → pass 2)
| Test | Pass 1 | Fix | Pass 2 |
|---|---|---|---|
| Hook f1 (bright, face mid-action) | PASS | | PASS |
| MUTE | FAIL: S11 was MAIN alone talking, so muted it read as a static boat | added the cross-section panel with the diving icon + timer | PASS |
| CLARITY (fact readable, out of the caption band) | FAIL: the pill sat mid-frame | moved the pill to the top third, gauges to the upper centre | PASS |
| PREDICTABILITY | FAIL: S06–S09 were four identical "level rises" | varied the camera (whip-dive / low car insert / orbit / rising ride) and the gauge (pole → corner → floor bands → wall) | PASS |
| CONTINUITY | FAIL: MAIN jumps street → wall → street, then boat → roof | the transfers are hidden behind aerials, the car insert and the mast tilt; one home location (34th St) throughout | PASS |
| PERFORMANCE | PASS: a reaction per beat, eyes lead | | PASS |
| PAYOFF / bookend | PASS: S14–15 repeat f1; the wall scale set up in S04 pays off in S13 | | PASS |
| REWATCH (≥2) | PASS: the ESB visible in every street shot; his home window = the phone window (set up S01 f360, paid off S10); the mask on his forehead from S07 | | PASS |
| PRODUCTION (≤120 s/f) | RISK: the volume-absorption sea in the aerials | aerials (f1000–1623, 4700–5916 wide) use the plane shader fallback; volume only near the boat/street | PASS (measure at f2400, f3400, f5900) |
| ORIGINALITY | PASS: rewind hook + rising-tide ride, our own devices | | PASS |
| Hands (fewest contacts, camera on the hand side) | PASS: 4 flat contacts, no grips | | PASS |
| No camera in meshes / no surface crossing | PASS (≥0.5 m above the sea, clearances listed) | | PASS |
| Logo ≥1.5 s | PASS: wall sign 3.1 s + boat hull + tee | | PASS |
| SFX only from visible sources | FAIL: the path lines had a chime | removed; lines are silent | PASS |
| Taste (non-graphic) | PASS: no people urinating, no toilets, liquid stylised | | PASS |
| Facts | PASS: the table in Phase A; the 0.3 mm note keeps S12 honest | | PASS |
| NEG (static >1 s, unlit named objects, static ending) | PASS after the drift rule + rim table + orbit ending | | PASS |
| No side gags / secondary stories / extras | PASS | | PASS |

## Open risks and fallbacks
1. **The tee vs sea colour clash** (mustard on amber): the cyan rim + white boat; if it still merges in `style_check`, shift the sea toward a paler lemon-amber #F5D46A.
2. **The rewind dive / whip-dive render cost:** fast moves through instanced city; fallback is to shorten the descent arc and fade the far LOD with mist.
3. **Mask nod-down without a hand** may read as magic; fallback is to wear the mask on his eyes from S10 onward (no transition shown).
4. **Free vehicle quality:** if no CC0 model reads "close to real", use Kenney with a PBR re-texture; they spend most of their time underwater, so their quality matters less.
5. Timing is provisional (no VO); the long S11 (12.2 s) depends on the panel animation pacing, so retime it first when the VO lands.
