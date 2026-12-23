# ESC-005 "Put One Year's Airline Passenger Journeys in One Line": PRODUCTION PLAN (FAST)

Director: Visual Storytelling & Retention Director. Date: Dec 23 2026. Status: plan, audit PASSED (see end). No Blender work started.
Build folder: `blender/ESC-005_v201`, branch `claude/esc-005-v201` (BRIEF.md). Spec: 1080x1920, 60 fps, Cycles, one continuous camera.
Constraints applied: LESSONS_LEARNED (no side gags, no holds >2 s, bright frame 1, fewest hand contacts, camera only through empty space,
f/8+ on close shots, visible-source SFX only), STYLE_BIBLE (cool teal/cyan set, warm subject: MAIN in his fixed mustard tee), CAST_AND_BRIEF (MAIN = presenter/doer).

---

## 1. Phase A: facts (accuracy check)
| Script claim | Check | On-screen treatment |
|---|---|---|
| More than 5 billion passengers in one year | IATA forecast 5.2 bn for 2025 (Dec 2024 release). Later revision puts 2025 just under 5 bn and 5.2 bn in 2026. "More than 5 billion" holds for the current year. | Counter reads `5,000,000,000+` (never an exact figure) |
| Queue of about 2.5 million km | 2.5e6 km / 5e9 people = 0.5 m per person ("extremely close"). That is about 62 times round the Earth (40,075 km). | Odometer sign `2,500,000 KM`; ribbon coils the globe many times (no lap number shown) |
| One per second, more than 160 years | 5.05e9 s = 160 yr; 5.2e9 s = 165 yr. Consistent with "more than 5 bn". | Drum counter lands on `160+ YEARS` |
| About six generations | 160 yr / ~27 yr per generation is about 6 | Six portrait frames numbered 1 to 6 |
| 100 gates, 24 h a day, about 1.5 years | 5.2e9 / 100 = 5.2e7 s = 1.65 yr | Tail sign `~1.5 YEARS` |
| Walk once, cycle several, sail 10+, fly hundreds | Walk 5 km/h is about 334 days per lap; cycle 20 km/h is about 83 days (about 6 laps); sail at about 30 km/h gives more than 10 laps; fly at 900 km/h is about 45 h (about 300 laps) | Lap badges `1x`, `SEVERAL`, `10+`, `100s` (script wording only) |

Sources: IATA press release, Dec 10 2024 (https://www.iata.org/en/pressroom/2024-releases/2024-12-10-01/); Aviation Week IATA data
(https://aviationweek.com/awin-knowledge-center/data-air-passenger-numbers-exceed-52-billion-2026). The builder must not add any other figures.

## 2. Phase B: approaches (scored, 1 to 5)
| Approach | Hook | Clarity | Buildable on headless CPU | Total |
|---|---|---|---|---|
| A. Airport checkpoint plus scale-zoom to a globe, with MAIN as presenter who opens the gate, walks the line and ends up at the tail | 5 | 5 | 4 | **14 (chosen)** |
| B. Pure infographic (bars and maps, no set) | 2 | 4 | 5 | 11 (no MAIN role, low hook) |
| C. A single real queue following one passenger through 160 years | 4 | 3 | 2 | 9 (ageing and crowds are too heavy) |

Chosen: A, borrowing B's in-scene counters as physical 3D signs.

## 3. Phase C: architecture
- **Hook (frames 1 to 216):** bright terminal; MAIN walks toward camera down a stanchion lane; a jet climbs past the big window; the counter tower starts spinning. Movement and colour from frame 1.
- **Primary line:** one line → its length → one gate → its duration → more gates → still waiting → the round-the-world comparison.
- **Secondary line (narrated only, no side story):** MAIN's own journey. He opens the gate, walks past the generations, is revealed as the person at the very back, walks round the globe, and comes back to see the last passenger reach security.
- **Escalation:** each number is bigger than the one before (5 bn → 2.5 M km → 160 yr → 6 generations → 1.5 yr even with 100 gates → hundreds of flights round the Earth).
- **Reveals:** B07 the queue leaves the building; B08 globe wrapped in the line; B21 MAIN is the tail; B27 globe shell of laps.
- **Callbacks:** big green button (B09 → B19); the globe scale-zoom (B08 → B24); the tail passenger in a green jacket (B22 → B30).
- **Loop ending:** the final frame matches the frame-1 composition (stanchion lane, MAIN, counter tower resetting to 0).
- Layers 4 and 5 (side gags, recurring background characters) are skipped per client rule. DCU: no recurring background characters. MAIN only.

## 4. Timing (no VO yet: 2.7 words/s + 0.4 s per sentence break; frame = 1 + round(s*60))
| # | Sentence (start of text) | Words | Start s | End s | Start f | End f |
|---|---|---|---|---|---|---|
| S1 | If every passenger who boarded ... 5 billion passengers would be waiting. | 31 | 0.00 | 11.48 | 1 | 690 |
| S2 | Even if everyone stood extremely close ... 2.5 million kilometers. | 16 | 11.88 | 17.81 | 714 | 1069 |
| S3 | Now open just one security gate ... without ever stopping. | 16 | 18.21 | 24.13 | 1093 | 1449 |
| S4 | That single gate would have to keep running for more than 160 years. | 13 | 24.53 | 29.35 | 1473 | 1762 |
| S5 | In that time, a pregnant woman could give birth ... six generations. | 29 | 29.75 | 40.49 | 1786 | 2430 |
| S6 | If we opened 100 security gates ... a year and a half. | 32 | 40.89 | 52.74 | 2454 | 3165 |
| S7 | In that time, you could walk around the Earth once ... reaching security. | 47 | 53.14 | 70.55 | 3189 | 4234 |
Total: 184 words. **frame_start 1, frame_end 4270** (0.6 s tail after the last word). Retime with `pipeline/retime_to_vo.py` once `director/vo/ESC-005_VO.mp3` lands. Character walks are extended at 1x speed, never stretched.

## 5. Set, cast and assets
- **Set (one continuous world):** bright daylight terminal hall with teal floor and cyan glass. Checkpoint: metal-detector arch (light ring on top), flap barrier, belt with grey trays resting on it (no hands on trays), stanchions with orange belts. Giant open hangar doors at the back lead onto the apron, then a long straight road and countryside to the horizon. A stylised globe sits on a bright teal-to-white gradient sky (never black space).
- **Scale trick:** the camera rises from the ground to the globe. Cross-dissolve the geometry by **scale-matching**: the ground plane is hidden and the globe shown while the camera is high enough that both read as the same curved horizon. Key `hide_viewport` together with `hide_render`.
- **MAIN:** Mixamo rig, IK arms, face keys. Fixed costume (client cast rule): mustard tee #C9961E with **DA KRAS FILMS** printed on the chest, off-white chinos, grey slides. Free assets: Poly Haven for terminal materials and HDRI; Kenney/Sketchfab CC0 for the low-poly plane, bike, sailboat and suitcase. Arch, stanchions, counters and frames are procedural.
- **Crowd:** instanced low-poly figures (2 to 3 variants, clothes in blue, green, grey and orange, never skin-tone), with idle sway and a shuffle step driven by object transforms. Seen at mid and far distance only, with no hands visible. The **tail passenger** is a variant in a green jacket with a suitcase standing beside them on the floor (no grip).
- **Tripo:** none needed.
- **Logo:** the tee is frontal and legible in B01, B12 to B13 and B29 to B30 (each 1.5 s or more). Back-up: a `DA KRAS FILMS` plaque on the base of the counter tower, visible in B12 to B13.

## 6. Phase D: shot list (one continuous camera; angle or move changes about every 1 s)
Caption band (about 55 to 72% of frame height from the top) stays clear: the key action sits in the upper half, and counters sit at the top third.

| Beat | Time s / frames | VO phrase | Literal visual | MAIN action | Camera | SFX (visible source, frame) |
|---|---|---|---|---|---|---|
| B01 | 0.00-1.80 / 1-108 | "If every passenger who boarded a commercial flight" | Bright terminal; stanchion lane; jet climbing past the big window behind | Walks toward camera down the lane, tee frontal (logo) | Low dolly backward ahead of MAIN, slight rise at about 1 s | Footsteps on each foot contact (f1, f31, f61, f91); jet roar under, low (f1) |
| B02 | 1.80-3.60 / 109-216 | "around the world in a single year" | Counter tower beside checkpoint flips to `1 YEAR`, small globe icon lights | Glances up at the tower mid-stride | Arc 25° to the right to bring the tower into the top third | Flap-counter clatter (f120) |
| B03 | 3.60-6.00 / 217-360 | "had to go through one airport security line" | Single arch; ring light glows; trays resting on the belt | Stops beside the arch and points at it (`point` preset, no contact) | Push-in, then tilt up to the arch light at about 5 s | Footsteps stop (f240); arch power-on hum (f300) |
| B04 | 6.00-8.50 / 361-510 | "more than 5 billion passengers" | Whip to reveal behind MAIN: zig-zag stanchion maze filled with instanced passengers; tower reads `5,000,000,000+` | Turns his head to follow the camera | 180° whip pan through empty space (no more than 60° per frame), then a slow drift | Whoosh on whip (f361); crowd shuffle (f400); counter clatter (f450) |
| B05 | 8.50-11.48 / 511-689 | "would be waiting." | Crane up: the maze pours out through the open hangar doors and continues out of sight | Small in frame, hands on hips at the head of the line | Crane up and tilt down to a top-down view, then a 15° roll-free yaw | Crowd shuffle, low (f520) |
| B06 | 11.48-14.00 / 690-840 | "Even if everyone stood extremely close together" | Side view: floor markers every 0.5 m; passengers shuffle forward in unison to the markers | Stands beside the line and brings his palms close in front of his chest ("tight"), hands apart, no contact | Descend to a mid side profile, lateral track 1 m | Unison shuffle step (f720, f780) |
| B07 | 14.00-15.80 / 841-948 | "the queue would stretch" | Line runs out of the doors, along the apron and a straight road to the horizon | Out of frame (far below) | Fast pull-back out through the open doors (empty space), then a steep rise | Whoosh (f845) |
| B08 | 15.80-17.81 / 949-1069 | "for around 2.5 million kilometers" | Scale-match to the globe on a bright teal sky; glowing orange ribbon coils round the globe many times; odometer sign `2,500,000 KM` | Giant-scale MAIN stands on top of the globe at the ribbon start and looks along it | Orbit 40° round the globe | Odometer ticking (f960 to f1060) |
| B09 | 17.81-19.60 / 1070-1176 | "Now open just one security gate" | Dive back down onto the airport: checkpoint; flap barrier opens | Presses a big green button on a pedestal: one flat-palm press, camera on the hand side | Push down from the globe (scale-match back), land on a 3/4 front of MAIN | Whoosh (f1070); button click (f1130); flaps swing (f1140) |
| B10 | 19.60-21.40 / 1177-1284 | "and let one passenger through every second" | First passenger walks through the arch; the ring light pulses once per passenger (every 60 frames) | Steps aside and watches | Low angle in front of the arch, slow rise | Arch beep each pulse (f1200, f1260); footsteps |
| B11 | 21.40-24.13 / 1285-1448 | "without ever stopping" | Steady stream at 1 per second; the line shuffles forward one step each time | Turns head to follow a passenger | Orbit 60° round the arch | Arch beep every 60 f (f1320, f1380, f1440); footsteps |
| B12 | 24.13-26.40 / 1449-1584 | "That single gate would have to keep running" | Counter tower drums spin up through the years; plaque at the base (logo) | Looks up at the tower and raises his wrist to check his watch (no contact) | Pull back to a wide shot, arcing to frame MAIN and the tower | Drum whirr (f1460); cloth rustle (f1500) |
| B13 | 26.40-29.35 / 1585-1761 | "for more than 160 years" | Drums lock on `160+ YEARS` and the panel lights | Slow head shake, shoulders drop | Low push-in on the counter, then a tilt down to MAIN | Drum lock thunk (f1640); panel light-up click (f1645) |
| B14 | 29.35-31.80 / 1762-1908 | "In that time, a pregnant woman could give birth" | Portrait frame 1 rises on a stand beside the queue: illustrated portrait of a pregnant woman, then it slides to a portrait of the mother holding a baby (portraits only, nothing literal) | Starts walking along the queue | Lateral track alongside MAIN | Frame stand clack (f1800); footsteps |
| B15 | 31.80-34.00 / 1909-2040 | "her child could grow up and have another child" | Frame 2 rises: child → adult (slide swap) → adult holding a baby | Keeps walking and glances at the frame | Track continues, with a 15° arc toward the frames | Clack (f1930); slide swish (f1990) |
| B16 | 34.00-36.40 / 2041-2184 | "then that child could do the same" | Frames 3, 4 and 5 rise in quick sequence; the same queue figures are still standing behind them | Walks faster, glances back at the queue | Track speeds up; camera drifts higher | Clack x3 (f2060, f2110, f2160) |
| B17 | 36.40-38.40 / 2185-2304 | "for roughly six" | Frame 6 rises; numbers 1 to 6 light up | Stops at frame 6 | Pull up and back to reveal the row of six frames next to the barely moved queue | Clack (f2200); footsteps stop (f2230) |
| B18 | 38.40-40.49 / 2305-2429 | "generations." | The row of six frames; the single arch at the far end still beeping | Turns to camera with an open-palm gesture toward the row | Orbit round to MAIN's face | Distant arch beep (f2340, f2400) |
| B19 | 40.49-43.00 / 2430-2580 | "If we opened 100 security gates" | Arches rise from the floor one after another, receding to the horizon; sign `100 GATES` | Presses the green button again (same staging as B09) | Whip right through empty space, then a long-lens view down the row | Whoosh (f2430); button click (f2460); arch rise clunks cascading quieter into the distance (f2470 to f2570) |
| B20 | 43.00-45.40 / 2581-2724 | "and ran them 24 hours a day" | All 100 arches stream passengers; a big ring sign `24 H` fills up segment by segment; the hall stays bright | Watches, out of focus in the foreground at f/8 (still readable) | Low dolly along the row of arches | Layered arch beeps (f2600 on); footsteps |
| B21 | 45.40-47.60 / 2725-2856 | "even then, the person at the very back" | Camera flies back over the line: hall → doors → road → countryside → horizon, the line never ending | Not in frame | Fast fly-back about 6 m above heads (empty space, f/11, no blur) | Whoosh (f2725) |
| B22 | 47.60-50.00 / 2857-3000 | "would still be waiting" | Bright open countryside; the end of the line; the tail passenger (green jacket, suitcase beside them) and **MAIN standing right behind them as the very last person** | Shifts his weight and checks his watch | Settle and arc from the back to a 3/4 front | Footstep shuffle (f2900); cloth rustle (f2950) |
| B23 | 50.00-52.74 / 3001-3164 | "for around a year and a half" | Stanchion sign at the tail flips to `~1.5 YEARS` | Looks up at the sign, puffs his cheeks (face key), shoulders drop | Orbit 45° round MAIN, then a slow push-in | Flap-sign clatter (f3020) |
| B24 | 52.74-55.20 / 3165-3312 | "In that time, you could walk around the Earth once" | Ground curves into the globe (scale-match, callback to B08). MAIN walks on top while the globe turns under him in sync with his stride (no foot slide); a footprint trail completes one loop; badge `1x` | Steps out of line and walks | Pull up and back to the globe, then a slow orbit | Footsteps on contacts (f3180, f3210 ...) |
| B25 | 55.20-57.60 / 3313-3456 | "cycle around it several times" | Bike with a simple low-poly rider circles the globe and leaves a teal ring trail; several rings; badge `SEVERAL` | Walking continues | Orbit continues; the bike passes near the lens (not through it) | Freewheel whir on the pass-by (f3380) |
| B26 | 57.60-60.20 / 3457-3612 | "sail around it more than ten times" | Sailboat on the ocean band, 10+ wake rings; badge `10+` | Walking continues | Tilt down to the ocean band | Water swish on the pass-by (f3520) |
| B27 | 60.20-63.00 / 3613-3780 | "or fly around the planet hundreds of times" | Plane laps fast; contrail rings build a shell round the globe; badge `100s` | Walking continues, small at the top of the globe | Pull out to frame the whole shell | Jet whoosh on each near pass (f3640, f3720) |
| B28 | 63.00-65.80 / 3781-3948 | "and by the time you come back" | MAIN completes his footprint loop; the globe flattens back into the airport ground | Arrives, still walking | Push down onto MAIN (scale-match back) | Whoosh (f3781); footsteps (f3880 on) |
| B29 | 65.80-68.00 / 3949-4080 | "the last passenger would still only just" | Back at the checkpoint: the green-jacket tail passenger walks up to the arch | Stops beside the arch, tee frontal (logo), watches | 3/4 front on MAIN, then a pan to the arriving passenger | Footsteps (f3960 on) |
| B30 | 68.00-70.55 / 4081-4233 | "be reaching security." | Arch light turns green as the passenger steps through; counter tower resets to `0` | Points at the arch (`point` preset), small smile (no teeth) | Push past the arch and pivot to the stanchion lane = frame-1 composition | Arch beep (f4110); counter reset clatter (f4180) |
| B31 | 70.55-71.15 / 4234-4269 | (tail) | Frame-1 lane, MAIN starts walking toward camera again (loop) | Walks | Continues the B01 dolly | Footstep (f4250) |

**MAIN screen share:** visible in 27 of 31 beats (absent only in B07, B21 and partly B08/B27 where he is tiny), about **85%**. He is the doer: he walks the line, opens the gate twice, watches the counter, walks past the generations, is the tail of the queue and walks round the Earth.
**Hand contacts:** two only (the same button press in B09 and B19, a flat palm, camera on the hand side). Everything else uses gestures (point, palms near, wrist raise) with no contact.

## 7. Risks and simplifications
1. **Crowd render cost:** use instances via Geometry Nodes on curves, with low-poly figures and LOD (distant passengers become capsules). Keep under 120 s per frame. The globe ribbon and laps are curves with emission, not simulations.
2. **Scale-match transitions (B07→B08, B09, B24, B28):** risk of empty sky frames or ground and globe popping. Keep the horizon in frame at all times and swap visibility while the camera is high. Nothing empty for more than 0.25 s.
3. **Walking on the turning globe:** foot slide. Drive globe rotation from the stride length (root locked in place); if it slides after one retry, frame MAIN from the waist up during the loop.
4. **Vehicles moving by themselves:** the bike has a simple rider; the boat and plane are self-propelled vehicles; all are clearly stylised orbit tokens.
5. **MAIN appears at the tail in B22** without being seen travelling: hidden by the B21 fly-back, which is acceptable explainer staging. If the reviewer reads it as nonsense, swap to a generic tail passenger with MAIN watching from beside the line.
6. **Generations portraits:** illustrated (flat, painted textures on frames), family-friendly; no birth shown. Generate the portraits procedurally or as simple vector art: no real people and no Tripo.
7. **Counter text:** in-scene 3D text, no brands; keep it inside the top third, clear of the caption band.
8. **Brightness:** the whole film is in daylight. The globe sky is a teal-to-white gradient, never black. Run `style_check.py` on test frames: B01, B08, B13, B18, B27, B30.
9. **Facts:** the on-screen numbers use the script's wording only (5,000,000,000+, 2,500,000 KM, 160+ YEARS, ~1.5 YEARS, 1x / SEVERAL / 10+ / 100s).

## 8. Phase E: retention and quality audit
**Pass 1** (as a viewer)
| Test | Result | Note |
|---|---|---|
| Frame 1 bright, striking, in motion | PASS | Daylight terminal, MAIN walking, jet climbing |
| Hook in the first 2 s gives its own visual question | PASS | Counter tower spinning: "how many?" |
| Every VO phrase has a literal visual | PASS | |
| No static hold over 2 s | FAIL | B05 (2.98 s crane) and B13 (2.95 s) were holds in the draft |
| Angle change about every 1 s | FAIL | B08 orbit-only for 2 s; B23 static in the draft |
| No side gags or background stories | PASS | Only narrated content |
| MAIN in a real, leading role | PASS | About 85% of screen time, doer throughout |
| Fewest hand contacts | PASS | 2 identical presses |
| SFX all from visible sources | PASS | No clocks, bells or heartbeats; watch has no tick |
| Caption band clear, logo 1.5 s or more | PASS | Tee in B01, B29-30; plaque in B12-13 |
| Camera only through empty space | PASS | Doors are open; fly-backs above heads |
| Facts accurate | PASS | Section 1 |
| Escalation and payoff, loop | PASS | Ends on the frame-1 composition |

**Revisions after pass 1:** B05 now adds a yaw at the top plus continuous crowd sway; B13 is split into a counter push-in followed by a tilt to MAIN's head shake; B08 adds odometer digits ticking plus MAIN turning his head halfway through; B23 adds the sign flip plus an orbit and push-in. These are already written into the table above.

**Pass 2:** all 13 tests PASS.

## AUDIT RESULT: PASS (pass 2). Plan cleared for build. Residual risks: section 7, items 2, 3 and 5.
