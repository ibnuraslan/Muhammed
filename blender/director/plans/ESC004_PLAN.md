# ESC-004 "Fill a Moon Pit With Every Cigarette Filter": Production Plan (FAST)
Sheet title "Line Up Every Cigarette Made in One Year" does NOT match the script. **This plan follows the SCRIPT text** (Moon pit + discarded filters). Flag in STATUS.md.
No VO yet. Timing = 2.7 words/s + 0.4 s per sentence break (one sentence per script paragraph, 16 sentences, 289 words).
VO ends 113.04 s. Logo tail to **114.80 s**. Frames 1–6889 @60 fps (frame = 1+round(s×60)). Retime with `blender/pipeline/retime_to_vo.py` when `blender/director/vo/ESC-004_VO.mp3` arrives.
Folder `blender/ESC-004_v201`, branch `claude/esc-004-v201`. Status: **AUDITED (pass 2)**.

## Phase A: research and fact check (the script's numbers hold up)
- Pit volume: 1 km² × 5 ft (1.524 m) = 1.52 million m³. A filter is about 0.8 cm diameter × 2.0–2.5 cm, roughly 1 cm³ packed. 1.52e6 m³ / 1e-6 m³ ≈ **1.5 trillion filters** ✓.
- 300 trillion filters × ~0.17 g ≈ **51 million t** ✓ ("around 50 million tonnes").
- 50 Mt at 20 t/day = 2.5 M days ≈ **6,850 years** ✓ ("almost 7,000").
- 1,000 ships × 1,700 t = 1.7 Mt/day × 30 days = 51 Mt ✓.
- About 4.5 trillion butts are littered per year (WHO, Truth Initiative), /12 ≈ **375 billion a month** ✓.
- The remaining ~3e8 m³ over 1 km² ≈ **300 m** of pile ✓ ("hundreds of meters"), which justifies the "several hundred metres" iron wall.
- "300 trillion ever thrown away" is the script's figure. Show it as written, with no extra claims.
Sources: WHO "Tobacco: poisoning our planet" (2022); Truth Initiative "Cigarettes are the most littered item"; Ocean Conservancy ICC reports. Moon gravity and vacuum are not mentioned; the film stays stylised (no sound-physics lecture).
**Display rules:** "5 FT" captions carry a small "(1.5 m)". Counters land exactly on the VO numbers. Earth and Moon are not to scale in the shuttle shots (an accepted stylisation; no distance number is shown).

## Phase B: approaches (1–5: orig/clarity/ent/retention/feasibility)
| Approach | Idea | O | C | E | R | F |
|---|---|---|---|---|---|---|
| 1 Literal diagram | Top-down maps, counters, schematic orbits | 2 | 5 | 2 | 2 | 5 |
| 2 "MAIN does it all" | MAIN physically digs, orders, shovels filters and dumps them; scale is always measured against his body | 4 | 5 | 4 | 4 | 4 |
| 3 "One shovel" | The same shovel is the only prop from the first bite to the last: lunar soil, then filters, then the new pile on Earth (loop) | 5 | 4 | 4 | 5 | 5 |
**Chosen: 2 + 3.** MAIN is the doer, and his **single shovel** is the only hand grip in the film (the fewest contacts). The final shot repeats the frame-1 shovel bite, this time into the NEW Earth pile, so the film loops.

**MAIN costume decision:** keep his **mustard tee + off-white chinos + grey boots**, and add a **clear glass bubble helmet** (procedural sphere, thin glass, collar ring) plus a slim white backpack. Why this over a suit: the face, moustache and tee read instantly as MAIN at phone size; there is no suit cloth to fit over the rig (no clipping, no retopo); his warm mustard pops against the cool teal-grey Moon (STYLE_BIBLE). On Earth (B05–B07, B11, B16) the helmet is off (visible change of location). The six other diggers are generic white-suit astronauts (Quaternius, faceless visors), so no faces need animating.
**MAIN screen share:** visible in 13 of 16 beats, about **62 %** of runtime (≈71 s). He is absent only in the pure-scale shots B08 (ship loop, shown as a tiny figure on the rim), B09 (fleet) and part of B15.

## Phase C: architecture
- **Hook (frame 1):** an extreme close, low angle: the shovel blade is already biting into bright grey regolith, a dust spray is mid-air, MAIN's moustached face strains behind the bubble visor, and a big blue Earth fills the upper third. Caption "7 PEOPLE" pops in at 0.3 s. Open question: why dig on the Moon?
- **Primary line:** dig → wall fails → iron wall → collect on Earth → the slow shuttle (impossible) → fleet → arrival → Earth already refilling → fill the pit → pile towers → Earth's next pile.
- **Secondary line / side gags / background characters: NONE** (client rule). Background life only reinforces the beat (the other six diggers, ships, counters).
- **Escalation of scale:** shovel (1 m) → pit 1 km² → wall several hundred m → filter mountain on Earth → one ship (failure, 7,000 yrs) → 1,000 ships → pit full to MAIN's shoulder → pile 300 m above the wall line → Earth starts again.
- **Reveals:** 3.5 s pull-up reveals the 1 km² outline; 29 s crane up the iron wall; 41 s pull-back from the filter heap to the mountain; 65 s fleet reveal; 98–106 s crane up the rising pile.
- **Anticipation threads:** the soil wall wobbling (from 16 s) → collapse 20.5 s. The ship counter racing (year digits) → "≈7,000 YEARS" freeze-tick. The "5 FT" marker pole planted at 9 s → filled to the mark at 91 s.
- **Callbacks:** the 5 FT pole (B02 → B13); the Earth collection yard (B05 → B11 → B16); the shovel bite (frame 1 → final frame).
- **Loop ending:** a camera whip from the Moon to the Earth yard, a fresh small pile, MAIN (helmet off) with the same shovel biting into it in the frame-1 composition, and the logo.
- **Camera route:** close shovel → crane up (pit outline) → orbit the diggers → rim (wall build, collapse) → crane the iron wall → tilt up to Earth → push-through clouds into the Earth yard → pull back to the mountain → follow a launching ship → **whip** through space → ship loop wide (Earth+Moon) → fleet pull-out → arrival at the pit rim → **whip** to Earth (375 B) → **whip** back to the pit → fill → crane up the pile → **whip** to Earth → shovel-bite close (loop).
- Camera angle changes are planned **every ~1 s** (listed per beat as move chains). Whips last ≤12 frames with motion blur, and Earth or the Moon limb stays in frame (never an empty black frame).

## Phase D: beat table
Captions sit at mid-lower frame (y ≈ 62–72 %). Key action stays above y 58 %. Every noun named in the VO gets a 6-frame outline highlight on its word (NEG test).

| # | Start–End s | Frames | VO (verbatim) | On screen | Camera chain (~1 s steps) | MAIN | Caption / counter | SFX (visible source, frame) |
|---|---|---|---|---|---|---|---|---|
| B01 | 0.00–7.78 | 1–468 | "Take seven people to the Moon, give each of them a shovel, and mark out an area one square kilometer wide." | Frame 1: shovel biting regolith, dust spray, Earth up top. Six white-suit diggers plant shovels in a line around MAIN. A glowing teal boundary line draws itself across the plain into a square with corner flags, then "1 km²". | 0–1 s low close on the blade; 1–2 s rack to MAIN's face; 2–3 s slide left along the line of diggers (shovels stabbing in, a staggered rhythm); 3–5 s crane up fast, the square line racing out; 5–6.5 s high 3/4 overview of the square, diggers tiny at one corner; 6.5–7.8 s drift-orbit 20°. | Digs (shovel grip, both fists closed, camera on the hand side), then looks up at the line. | "7 PEOPLE" (0.3 s), "7 SHOVELS" (2.6 s), "1 km²" (6.0 s) | Shovel crunch f1, f62; dust hiss f6; 6 shovel stabs f150–230 (staggered); line-draw soft sweep f230–360 (visible glowing line); flag plants ×4 f300–380 |
| B02 | 8.18–18.55 | 492–1114 | "Now start digging until it's five feet deep, then take all the lunar soil you removed and start piling it around the edges to build a giant wall." | Time-lapse: the pit floor sinks across the whole square (shape-key ground), the diggers' shovels blur. MAIN plants a striped **5 FT** marker pole at the pit edge (9.0 s; a drop-in, no grip: it falls into a socket). The soil streams to the edges and a grey berm wall grows around the square. | 8.2–9.2 s push down to rim level; 9.2–10.2 s pole lands beside MAIN, a low angle; 10.2–12 s a lateral track along the sinking pit edge (the depth reads against MAIN); 12–14 s crane up to 3/4, the berm rising; 14–16 s orbit 40° along the wall; 16–18.5 s push in to the berm top as it reaches its height (slight wobble). | Digging time-lapse (shovel), stands beside the pole (he is ~1.78 m, the pole 1.52 m = shoulder). | "5 FT DEEP (1.5 m)" counter 0→5 ft (9.5–12 s); "GIANT WALL" (15 s) | Pole thunk f541; shovel scrapes looped soft f600–800; soil pour rush f800–1050 (visible streams) |
| B03 | 18.95–24.50 | 1138–1471 | "But lunar soil is loose and dusty, so a wall that tall would keep collapsing." | The berm grains trickle, then a section slumps and pours back into the pit with a slow dust plume. The wall regrows and slumps again (the "keep collapsing" loop ×2). | 19–20 s close on the crumbling top (grains); 20–21.5 s pull back as the slump runs; 21.5–23 s pan along to a second slump; 23–24.5 s low angle from inside the pit, the dust rolling over the camera's foreground (no camera in the mesh: the plume is a volume-less card set in front). | Steps back from the slump at the rim (a walk cycle, hands free and swinging), shakes his head. | "LOOSE + DUSTY" (19.5 s), "COLLAPSES" (21 s) | Grain trickle f1150; slump rumble f1230 and f1380 (visible slumps); dust whoosh f1250 |
| B04 | 24.90–33.05 | 1495–1984 | "So order 100 million tonnes of iron from Earth and build an iron wall several hundred meters high around the entire pit." | A floating holo order card beside MAIN's helmet (no touch): "IRON 100,000,000 t", and an ORDERED stamp lands on it. Shuttles drop huge steel plates that slam in edge to edge; the wall rises in stacked courses around the whole square. A height ruler on the wall ticks up. | 24.9–26 s medium on MAIN + the card; 26–27 s the stamp lands, push past the card; 27–28.5 s tilt up, the first plate dropping onto the camera axis, then it slams; 28.5–31 s crane up the wall face as the courses stack (the ruler ticking); 31–33 s rise over the top to a high wide: the iron ring around the pit, MAIN a dot at the base. | Nods at the card (hands out of frame below the bottom edge), looks up as the plates land. | "100,000,000 t IRON" (25.5 s); ruler "100 m… 300 m+" (29–32 s); "SEVERAL HUNDRED METERS" (31.5 s) | Stamp thunk f1580; shuttle thruster f1620; plate clanks ×5 f1680–1880 (each visible impact) |
| B05 | 33.45–38.64 | 2008–2319 | "Now go back to Earth and collect every cigarette filter humanity has thrown away." | Tilt up to the blue Earth; the camera pushes into it through bright white clouds and lands at a sunny teal-sky collection yard. Conveyor belts from every direction carry filters (instanced tan-and-white cylinders, neatly ordered rows, NOT loose jitter) onto a growing heap. MAIN (helmet off) shovels filters from a belt end onto the heap. | 33.5–34.5 s tilt up to Earth; 34.5–36 s push-through clouds (cloud cards, bright); 36–37 s descend over the yard; 37–38.6 s a 3/4 medium on MAIN shovelling, a belt in the foreground. | Shovel scoop (the same shovel, the same grip). | "EVERY FILTER" (37.5 s), outline highlight on a filter | Cloud push: no SFX (no visible source); conveyor hum f2200; shovel scoop + filter rustle f2260 |
| B06 | 39.04–44.96 | 2343–2699 | "That would leave you with roughly 300 trillion cigarette filters, weighing somewhere around 50 million tonnes." | Pull back from MAIN's shovel: the heap becomes a mountain that dwarfs the yard. A giant scale platform under the mountain: its dial swings to 50,000,000 t. | 39–40 s a close on the shovel load (filters crisp); 40–42 s a fast pull-back + rise, the mountain revealed; 42–43.5 s orbit to the weighing dial; 43.5–45 s push to the dial needle settling. | Tiny at the summit, plants the shovel (the shovel stays in his fist; no release). | "300 TRILLION FILTERS" counter (40–42.5 s); "≈50,000,000 t" (43 s) | Filter pour f2360; scale platform creak + dial tick f2600–2690 (visible dial) |
| B07 | 45.36–49.81 | 2723–2989 | "Now load them into spacecraft and start sending them to the Moon." | A chute from the mountain feeds a cargo spacecraft at a pad; the hatch closes; it launches. | 45.4–46.5 s medium on the chute pouring into the hatch; 46.5–47.5 s hatch closes (low); 47.5–49 s follow the launch upward; 49–49.8 s **whip** up-and-across into space (Earth limb in frame). | Watches from the pad edge, waves (an open-hand arm wave, no contact). | "LOAD → MOON" (46 s) | Chute pour f2740; hatch clunk f2840; engine ignition + roar f2900 (visible flame); whip whoosh f2950 (camera move) |
| B08 | 50.21–61.69 | 3013–3702 | "Even if you somehow managed 20 trips to the Moon every single day, carrying one tonne of cigarette filters on every trip, moving the entire pile would take almost 7,000 years." | A stylised wide of Earth + Moon (not to scale) with ONE small ship looping on a glowing path; the trip tally ticks 20 per day; a tiny "1 t" crate tag on the ship. A calendar counter races: days → years, decelerating to "6,849 → ≈7,000 YEARS". The Earth mountain barely shrinks (a tiny inset of the heap on Earth's limb as a 3D object near the camera). The Moon pit stays nearly empty. | 50.2–51.5 s settle on the wide; 51.5–53 s chase the ship along its arc; 53–54.5 s swing round to the Moon side; 54.5–56 s push to the "1 t" tag; 56–58 s pull out as the loop blurs into a streak; 58–60 s slow orbit 30° (the counter racing); 60–61.7 s push in on the counter freeze-tick. | Absent (a pure-scale beat); his tiny figure is visible on the iron-wall rim on the Moon at 53–54.5 s. | "20 TRIPS/DAY" (51 s); "1 t PER TRIP" (54.5 s); year counter 0→6,849 (56–60.5 s), lands "≈7,000 YEARS" (60.8 s) | Ship engine loop, soft, tied to the visible ship f3013–3500; counter ticks fading f3360–3640 (visible digits) |
| B09 | 62.09–72.46 | 3726–4349 | "So build 1,000 enormous cargo spacecraft, each capable of carrying around 1,700 tonnes of cigarette filters, and make every spacecraft complete one trip to the Moon every day." | The camera is low beside a giant cargo ship at an Earth pad; it pulls out to reveal rows of identical ships (instanced) on pads to the horizon; they lift together in a wave; one hull shows a "1,700 t" stencil. The fleet streams to the Moon and back in one daily loop. | 62.1–63.5 s low close on one hull (the stencil); 63.5–65 s pull out along the row; 65–67 s rise high: the 1,000-ship grid; 67–68.5 s the wave launch; 68.5–70 s follow the swarm up; 70–72.5 s a wide arc with the swarm streaming to the Moon (Earth + Moon in frame). | MAIN is at the foreground pad rail for the first 2 s (from behind, hands on the rail are out of frame), then absent. | "1,000 SHIPS" counter (64–66.5 s); "1,700 t EACH" (63 s on the stencil); "1 TRIP/DAY" (71 s) | Hull hum f3730; wave of engine ignitions f4040–4130 (visible); swarm roar f4130–4300 |
| B10 | 72.86–77.67 | 4373–4661 | "After just 30 days, the entire pile would finally be on the Moon." | Arrival at the Moon pit: ships descend and drop their loads beside the iron ring, a day counter 1→30; a full filter mountain now stands beside the empty pit. | 72.9–74 s follow the ships down past the iron wall; 74–75.5 s a 3/4 wide as the mountain builds; 75.5–77.7 s orbit to MAIN on the rim, the mountain behind. | On the rim with the helmet on, gives a satisfied nod (hands at sides). | "DAY 1 → 30" (73–75.5 s); "ALL ON THE MOON" (76 s) | Landing thrusters f4400–4500; load dumps ×3 f4480–4600 (visible) |
| B11 | 78.07–84.74 | 4685–5085 | "But during that same month, humans on Earth would have already thrown away another 375 billion cigarette filters." | MAIN looks up at Earth → **whip** to the Earth yard (the B05 set): the yard was empty, and a NEW heap is already forming as the belts pour; counter "+375 BILLION". | 78.1–79 s low on MAIN's helmet looking up, Earth in the visor reflection and the sky; 79–79.3 s **whip** up; 79.3–81 s descend over the yard, the new heap rising; 81–83 s orbit around the heap (the belts converging); 83–84.7 s push to the counter landing. | Helmet-on reaction at the start (eyes widen, brows lift). | "SAME MONTH" (78.5 s); "+375 BILLION" counter (81–83.5 s) | Whip whoosh f4740; conveyor hum + filter patter f4800–5050 |
| B12 | 85.14–88.47 | 5109–5309 | "Now dump the original pile into your one-square-kilometer pit." | **Whip** back to the Moon: ships and a bulldozing ramp push the mountain over the rim; filters cascade into the pit. MAIN tosses a shovelful in too. | 85.1–85.4 s **whip** down; 85.4–86.5 s rim-level wide, the cascade starting; 86.5–87.5 s close on MAIN's shovel toss (hand side); 87.5–88.5 s crane up over the pit, the cascade spreading. | Shovel toss (the grip). | "1 km² PIT" (86 s), the square outline flashes | Whip whoosh f5115; cascade rush f5160–5300 (visible); shovel toss swish f5230 |
| B13 | 88.87–92.95 | 5333–5578 | "The first 1.5 trillion filters would fill the five-foot-deep hole completely." | The fill line rises to the striped **5 FT pole** (callback) next to MAIN, flush with the rim; the pit becomes a flat tan plain. | 88.9–90 s low at the pole, the fill rising; 90–91 s the fill reaches the stripe mark at MAIN's shoulder; 91–92 s push out across the flat filter plain; 92–93 s rise 3/4. | Stands at the pole, looks down as the fill reaches the mark. | "1.5 TRILLION" counter (89–91 s); "FULL" (91.5 s) | Filter patter softening f5340–5500 (visible); a soft settle on the full mark f5460 |
| B14 | 93.35–97.05 | 5602–5824 | "And you would still have almost 300 trillion filters left." | A pull back: the filled pit is a thin layer, and the mountain beside it is hardly dented. | 93.4–94.5 s a sideways track from the pit to the mountain; 94.5–96 s tilt up the mountain face; 96–97 s hold-drift on the summit (moving). | Small at the rim for scale, looks up at the mountain. | "≈300 TRILLION LEFT" (94.5 s) | Small slide of filters on the mountain face f5700 (visible) |
| B15 | 97.45–107.45 | 5848–6448 | "Keep dumping them in, and the pile would rise hundreds of meters above the lunar surface, filling most of the giant iron walls you built around it." | Ships keep dumping; the pile rises inside the iron ring. A height ruler on the wall ticks 0 → ~300 m and the pile fills most of the wall height (not the top). | 97.5–99 s at the base of the wall, the pile rising past; 99–101 s crane up alongside the rising pile surface (the ruler ticking); 101–103 s orbit 60° at mid-height; 103–105 s rise above the wall top: the pile near the top; 105–107.5 s a high wide, Earth in the sky beyond. | Visible at the start on the wall walkway (small, walking), then absent in the high wide. | "HUNDREDS OF METERS" (101 s); ruler "≈300 m" (104 s); "MOST OF THE WALL" (106 s) | Continuous dump rushes per visible ship f5860–6400 (spaced, balanced) |
| B16 | 107.85–113.04 (+ logo tail to 114.80) | 6472–6783 (to 6889) | "but when you go back to earth, humanity had already started the next pile." | **Whip** to Earth: the yard again, a fresh small heap already growing on the belts. MAIN (helmet off, carrying the shovel) walks in, sighs, and drives the shovel into the new heap: **the same composition as frame 1** (the loop). DA KRAS FILMS logo 113.0–114.8 s. | 107.9–108.2 s **whip**; 108.2–109.5 s descend to the yard; 109.5–111 s track with MAIN walking to the heap; 111–112 s go low to the blade; 112–114.8 s a slow push into the shovel bite (it keeps moving, not a held frame), logo top-centre. | A walk with the shovel, then the shovel bite (grip). | "THE NEXT PILE" (110 s); counter "+1, +2…" ticking (111 s on); logo ≥1.8 s | Whip whoosh f6480; footsteps f6560–6680; filter belt patter; the shovel bite crunch f6760 (mirrors f1) |

## Assets (free first; Tripo NOT needed)
| Asset | Source |
|---|---|
| MAIN rig (tee, chinos, moustache) | Existing studio rig (branch claude/c27-fortyfruit-v201, hair/skin fix from claude/c32-highway-v201) |
| Bubble helmet + collar + slim backpack | Procedural (glass sphere, 0.005 m shell, transmission; collar torus parented to neck bone) |
| 6 diggers (astronauts) | Quaternius "Ultimate Space Kit" astronaut (CC0, rigged); reuse one dig action, offset in time |
| Shovel | Procedural (blade + shaft + D-grip), with hand-pose library fists |
| Lunar ground / rocks | Procedural displacement + Poly Haven `aerial_rocks_02` / `rock_ground` textures (CC0), desaturated with a cool teal shadow tint; Quaternius space-kit rocks |
| Earth in the sky, Earth/Moon wides | NASA Blue Marble + NASA CGI Moon Kit textures (public domain) |
| Iron wall plates, ruler | Procedural plates + Poly Haven `metal_plate` (CC0), clean painted steel (no grime) |
| Cargo spacecraft (small + fleet) | Quaternius Ultimate Space Kit ships (CC0), scaled; fleet = geometry-nodes instances |
| Filters | Procedural cylinder (tan cork-pattern wrap + white tip). Close range: ordered GN instances. Distance: a heap mesh with a filter-pattern normal/displacement (no loose jittering spheres) |
| Earth yard, belts, chute, pad, scale dial | Procedural + Poly Haven `concrete_floor_02` (CC0); sky = Nishita, bright, teal-leaning |
| Holo order card, counters, captions | Compositor / text objects |
| Clouds for the push-through | Poly Haven cloud HDRI cards / procedural cloud planes (no volumetrics, for the render budget) |

**Lighting:** Moon = a strong sun (≈5–6 strength, warm-white), a cyan-tinted world fill so the shadows lift to ~15–20 % (never pure black), Earth always in the sky quadrant, AgX Punchy. Earth = a bright midday Nishita. `blender/style/style_check.py` must PASS on f1, f2400, f5500 and f6800.

## Production notes / risks
- **Hands:** the only grip is the shovel (B01, B02, B05, B06, B12, B16), always with fists closed round the shaft, the camera on the hand side and fingers outside the mesh (shrink the shaft radius under the fist by 2 mm). No touches for the order card (it floats), pole (drop-in), rail (hands below frame). No crossed arms.
- **Filters:** never a ball-pit. Close shots = ordered rows/heaps; far = a displaced mesh.
- **Whips (B07, B11, B12, B16):** ≤12 frames, motion blur, Earth or a limb in frame, used to hide the set jumps (Earth yard and Moon pit are separate sets in one scene).
- **Vacuum SFX:** stylised; keep the lunar SFX soft and low (client benchmark wants action SFX). Flag for the client.
- **Render budget:** the glass helmet + 1,000 instanced ships are the cost risks. Ships are low-poly instances with motion blur; the helmet uses a thin-glass shader with transmission bounces capped at 4. Fallback: a helmet with a 0.92-alpha mix shader.
- **Caption band:** counters sit at mid-lower; all key action (blade, pole mark, dial) sits above 58 % of the frame height.

## Phase E: audit (AUDIT_CHECKLIST.md)
**Pass 1 (as a first-time viewer):**
- MUTE: PASS (every number has a visible device).
- CLARITY: PASS.
- PREDICTABILITY: **FAIL** for B08 (11.5 s on one wide ship loop reads as static after 2 s).
- CONTINUITY: PASS (helmet on for the Moon, off for Earth; the 5 FT pole persists).
- PERFORMANCE: **FAIL** for B10 and B14 (MAIN just standing).
- PAYOFF: PASS.
- REWATCH: PASS (the pole callback, MAIN on the rim in B08, the yard refilling).
- PRODUCTION: **FAIL** (B05 originally had MAIN sweeping filters with a broom, a second grip).
- ORIGINALITY: PASS.
- NEG: **FAIL** for B08 (the static wide) and the B14 summit hold.
- Fault gates: the logo was originally 1.2 s → **FAIL**.

**Fixes:**
- B08 now has a 7-step camera chain plus a ship chase and a counter push.
- B10: a satisfied nod. B14: MAIN looks up, and the camera holds-drifts but keeps moving.
- The broom is replaced by the same shovel.
- The logo tail is extended to 1.8 s (113.0–114.8 s).
- Removed a "thruster swell on the cloud push" (no visible source).

**Pass 2:**
| Test | Result |
|---|---|
| Nine-layer (1,2,3,6,7,8,9; layers 4–5 skipped per client rule) | PASS |
| MUTE | PASS |
| CLARITY | PASS |
| PREDICTABILITY | PASS |
| CONTINUITY | PASS |
| PERFORMANCE | PASS |
| PAYOFF | PASS |
| REWATCH | PASS (5 FT pole B02→B13; MAIN tiny on the rim in B08; the yard already refilling in B11/B16; the last bite mirrors frame 1) |
| PRODUCTION | PASS with flags (the helmet glass cost, fleet instancing, whip set-jumps) |
| ORIGINALITY | PASS (no references copied) |
| Hands / contacts | PASS (shovel is the only grip) |
| No camera in mesh / no black / no >2 s hold | PASS (dust is a card in front of the camera, not a volume around it) |
| Logo ≥1.5 s | PASS (1.8 s) |
| SFX visible-source only | PASS |
| No gore / clean style | PASS |
| Facts | PASS (all script numbers verified in Phase A) |
| NEG test | PASS (camera changes ~1 s; ordered filters, no ball-pit; no static texture ending; outline highlights on named nouns) |
| Never open dark | PASS (bright sunlit regolith + blue Earth at f1) |
