# C23 Raft133Days v201: production plan (FAST, next-level rebuild)
Build folder `blender/Raft133Days_v201/` · branch `claude/c23-raft133days-v201` · 1080×1920, 60 fps, Cycles · one continuous camera.
VO `blender/briefs/batch3/vo/C23_VO.mp3` (38.69 s). Beat frame = 1 + round(s×60). Last word "rescued." ends at f2297. **frame_end = 2330.**
Reuse the C27 pipeline (claude/c27-fortyfruit-v201): IK grips, Child Of grips, highlight devices, NL-K grade, SFX workflow. MAIN rig from there + hair/skin fix from claude/c32-highway-v201.
Captions: HQ_V2 caption style (Montserrat ExtraBold, lowercase, 2–4 words, text top at y = 0.765H). **The key action stays above y = 0.70H.**
Sky: #2CD3D9 up high → #B8D8E0 at the horizon, no clouds. A Poly Haven clear-sky HDRI does the lighting and reflections, and camera rays see the graded gradient.

## A. Research (accuracy rules)
The VO describes **Poon Lim**, a steward on the British merchant ship SS Benlomond, torpedoed by U-172 on **23 Nov 1942, late morning** (about 11:30). He survived 133 days on a wooden life raft and was picked up by **Brazilian fishermen** off Brazil on 5 Apr 1943.
Sources: en.wikipedia.org/wiki/Poon_Lim · uboat.net/allies/merchants/ship/2462.html · warhistoryonline.com (Poon Lim 133 days) · todayifoundout.com/?p=38039 (all verified for v101).
- **Torpedo in DAYLIGHT.** This is the historical fact, and it also solves the night problem: a bright sky plus an orange fireball. It is never in the first frames (it starts at f1503).
- Raft: a wooden, slatted life raft about 2.4 m square, with no sail. Props: torch, water container (tin), rope, knife.
- The hook comes from the torch spring (as the VO says). The shark is beaten with the water container. No blood and no wound: spray, a dented tin and a tail that goes still.
- Rescue: a small wooden fishing boat, not a ship. No flags and no names except our DA KRAS board.
- The VO never names him, so neither does the film (MAIN is mandated as the lead).

## B. Approach (3 scored, 1–5: originality / clarity / retention / feasibility)
| # | Idea | O | C | R | F |
|---|---|---|---|---|---|
| 1 | Literal beat list (brief direction) | 2 | 5 | 3 | 4 |
| 2 | **"The drying line"**: one rope line, tied between two raft posts, collects every catch (small fish, fish strips, a feather, shark strips). It pays off on "one catch into bait for the next" as a lime glow chain running along the line. | 4 | 5 | 5 | 5 |
| 3 | Underwater food-chain POV | 4 | 3 | 4 | 1 (the camera would cross the water surface) |
**Chosen: 1 + 2.** The literal beats sit on a physical spine that the camera can ride. Everything stays above the water surface.

## C. Architecture
- **Hook f1:** extreme close-up, bright noon. MAIN's fists are mid-pull, and a glinting coiled spring is half out of a chrome torch over teal water seen between the slats.
- **Escalation:** spring → small fish → big fish → bird → shark (threat peak) → torpedo (spectacle peak) → 133 time-lapse → rescue (release).
- **Anticipation:** the bait sinks (does anything bite?) · a gold shape rises · the gull eyes the strips · a fin circles · a boat engine is heard before the bow appears (the bow is in frame when the sound plays).
- **Callback / loop:** the torch, tin, rope and knife from the opening are counted as "almost nothing". The last frame is MAIN's two fists gripping a life ring, which echoes the frame-1 fists on the torch.
- **Look progression (texture overlay only, no cloth sim):** present day (S01–S29) = a sun-faded, dirt-overlay mustard tee, a stubble-darkening mask on the face texture, and a sun-bleached rag headband (a separate mesh, Child Of the head bone, no sim). Flashback (S30–S33) = clean original look, with a cyan edge vignette as the "past" cue. Time-lapse (S36) = the overlays ramp up to the strongest state, which is kept for the rescue.
- **No side gags, no extras, no other cast.** Animals are the only other life, and each one is a narrated beat.

## D. Shot table
Columns: **CU** = close-up of hands, props or face (Y/N) · **M** = MAIN visible (Y, or h = hands/arm only, or N). Grips are always Child Of the hand bone. "RH" = right hand, "LH" = left hand.
Lens: 50–85 mm for close-ups at **f/8 or narrower** (no blurry macros), 35 mm for mediums, 24 mm for wides/top-downs. Motion blur on (shutter 0.5). Every set-up keeps a moving camera, never still for more than 0.5 s.

| ID | VO words | Frames | Framing / lens / move | MAIN action + expression beats | Props (hand) | Device | SFX (frame) | CU | M |
|---|---|---|---|---|---|---|---|---|---|
| S01 | he pulled the spring | 1–47 | ECU top-down over the RH shoulder, 85 mm f/8, slow push-in | the spring is already half out at f1. RH pinch-fist draws the spring out (wrist and elbow move only). Face off-frame | torch (LH fist round the barrel), spring end (RH) | D2 lime outline on spring f30–60 | f1 metal scrape · f24 spring twang | Y | h |
| S02 | out of his flashlight | 47–86 | the camera follows the spring up as it pops free, slight arc, 85 mm | the spring springs free and coils bounce (shape key). RH lifts it toward the face | torch (LH), spring (RH) | (D2 hold, out f80) | f52 spring pop + rattle | Y | h |
| S03 | (pause) | 86–127 | 8-frame whip up to a face MCU, 50 mm, slight orbit | squint at the spring → tongue-in-cheek concentration → brows up idea (3 changes) | spring (RH, below the chin) | none | f90 soft whoosh (whip) | Y | Y |
| S04 | bent it into a fishing | 127–181 | macro side view of the hands, 85 mm f/8, push-in | RH fist bends the wire tip round the torch barrel (wrist rotation). The wire curls via a shape key. Fingers never change | wire (RH), torch (LH) | none | f135 wire creak · f165 creak | Y | h |
| S05 | hook, | 181–225 | pull-back to a CU with the hook presented to the lens, face behind at f/8 | NL-G "present the object". Proud grin → raised brow | hook (RH) | D2 lime outline on hook f178–215 | f190 tiny metal tick | Y | Y |
| S06 | and used it to catch | 225–275 | whip 10 f to a medium side view, 35 mm, track with the arm | underarm toss (arm and torso only). Eyes follow the hook. Lips pursed → hopeful | line (RH fist, line slides through) | none | f228 whoosh · f240 cloth swish · f262 hook plop | N | Y |
| S07 | a small fish | 275–309 | low over-water angle, 0.3 m above the surface, 50 mm, push-in | his RH fist and forearm hold the line at the top of frame. A silver fish darts in and takes the hook | line (RH) | D2 lime outline on small fish f282–310 | f285 small splash · f300 line tick | Y | h |
| S08 | (pause) | 309–348 | tilt up following the fish as it flips out to face MCU, 50 mm | the fish dangles on the line. Bug-eyed joy → grin → laugh (caricature peak f320–340) | line (RH) | none | f312 water burst · f325 fish flap ×3 | Y | Y |
| S09 | then he used that fish | 348–410 | ECU of the bait fish on the hook, slow orbit 40°, 85 mm f/8 | the fish is already hooked through (the hooking happened off-camera in the time it takes to reframe). RH fist holds the line above it. Face out of frame | line (RH) | none | f360 drip ticks · f395 fish flap | Y | h |
| S10 | as bait | 410–452 | the camera follows the drop down to 0.4 m above the water, 35 mm | RH lowers the line and the bait splashes in | line (RH) | D2 lime outline on bait f430–455 | f442 plop · f445 ripple | Y | h |
| S11 | to catch a larger one | 452–499 | top-down 0.8 m above the water, 24 mm, slow rotate. The raft edge and MAIN's leaning head and shoulder frame the top edge | a gold-green dorado rises from deep teal (caustics faked with a light texture) and strikes at f490. Eyes widen | line (RH) | D2 lime outline on big fish f482–520 | f470 deep swirl · f490 strike splash | N | Y |
| S12 | one, | 499–536 | whip back 8 f to a medium low angle, 35 mm, camera leans back with him | haul with both fists on the line, braced on his knees. Strain: teeth gritted → cheeks puffed | line (both fists) | none | f500 whoosh · f505 rope strain · f530 wet slap of the fish on wood | N | Y |
| S13 | cut the bigger fish | 536–589 | top-down CU of the fish on a plank, 50 mm f/8, slow push | RH knife slices with 3 strokes. LH rests on his thigh (no fish contact). The blade passes above the fish; the strip mesh separates along the cut (shape key), no gore | knife (RH) | none | f540, f558, f576 clean knife slices | Y | h |
| S14 | into strips, | 589–643 | rise and tilt to a 3/4 CU, 50 mm | 5 salmon-pink strips lie fanned out. A quick look up from MAIN: satisfied nod | knife (RH, lowered) | D3 lime fill on strips, staggered 3 f, f595–630 | f601 knife set down on wood | Y | Y |
| S15 | and dried the meat | 643–705 | low angle under the drying line, 35 mm, slow arc | RH drapes one strip over the line (grip then release). Then a **time-lapse burst** (sun sweeps, MAIN's poses jump-cycle at 0.3 s) fills the line with all 5 strips | strip (RH, then released onto the line) | none | f660 strip flap on the rope · f675 rope creak | Y | Y |
| S16 | in the sun. | 705–751 | push toward the strips against the sun disc, 85 mm f/8, flare | the strips curl and darken from glossy to matte (shape key + texture mix). MAIN in the background squints up, wipes his brow (LH back of wrist) | none | D11 time-passage (sheen fade) f705–745 | f720 rope creak (wind sway) | Y | Y |
| S17 | the smell attracted | 751–811 | tilt up along faint warm scent wisps rising from the strips, 35 mm | MAIN sniffs (nose wrinkle) in the foreground bottom-left, eyes follow up | none | warm wisp ribbons (emissive curves, low alpha) | f760 rope creak only | N | Y |
| S18 | a bird, | 811–866 | the gull glides in and the camera arcs with it, 50 mm | the gull lands on the corner post (not on the line) beside the strips. MAIN at frame edge: freeze, eyes slide to it | none | D2 lime outline on bird f823–860 | f815 wing flaps · f845 feet tap on wood | N | Y |
| S19 | which gave him another | 866–901 | face MCU, slow push, 50 mm | sly grin → lip lick → narrowed eyes (anticipation) | none | none | f880 cloth rustle (lean) | Y | Y |
| S20 | source of | 901–933 | whip 8 f to a medium from the hand side, 35 mm | both hands close round the gull's body from behind, fists visible, wings flapping free | gull (both fists) | none | f905 whoosh · f912 grab + feather burst · f915–930 wing flaps | Y | Y |
| S21 | food. | 933–977 | push-in to CU, 50 mm | holds the gull up at chest level (calm, wings folded). Triumphant grin → eyebrow wiggle | gull (both fists) | none | f940 soft feather rustle | Y | Y |
| S22 | he even used bait | 977–1019 | whip 10 f to the sea, 35 mm. MAIN's shoulder in the foreground | a strip on the hook (RH) drops into the sea | line (RH) | none | f980 whoosh · f1010 plop | N | Y |
| S23 | to catch a | 1019–1065 | slow arc, 24 mm. A dorsal fin cuts a curve 5 m out | MAIN freezes, jaw drops (caricature peak f1040–1060) | line (RH) | none | f1025 fin water hiss | N | Y |
| S24 | shark, | 1065–1106 | top-down above the water, 35 mm, slight drop | a grey shark rises under the bait and takes it | line (RH, top of frame) | D2 RED outline on shark f1060–1100 | f1078 heavy strike splash | N | h |
| S25 | but when he dragged it onto | 1106–1176 | low behind-shoulder track, 35 mm, camera leans back with him | hand-over-hand haul with both fists on the line, legs braced. Veins and teeth: strain → fear glance → strain | line (both fists) | none | f1110–1170 rope strain ×3 · f1150 water churn | N | Y |
| S26 | the raft, | 1176–1215 | deck-level 3/4, 24 mm, quick push | the shark slides up over the raft edge onto the planks | none (line drops) | none | f1188 big wet slide on wood · f1200 plank thud | N | Y |
| S27 | the shark attacked | 1215–1247 | handheld-shake arc, 35 mm, deck height | the shark thrashes and its jaws snap 10 cm short of his shin (no contact). Spray sprites | none | none | f1222 tail slap · f1232 jaw snap · f1240 tail slap | N | Y |
| S28 | him, | 1247–1292 | whip 8 f to a face CU, 50 mm | he falls back onto both palms planted on the planks. Terror peak (bug eyes, mouth open, f1250–1270) → fury (brows down) | none | none | f1250 body thud on wood · f1255 whoosh | Y | Y |
| S29 | so he grabbed his water | 1292–1347 | ECU, 85 mm f/8, the camera on the RH side | RH fist closes round the container handle (IK reach ~90° elbow) | water container (RH) | D2 lime outline on water container f1330–1365 | f1310 metal handle clank + slosh | Y | h |
| S30 | container, | 1347–1399 | low angle looking up, 24 mm, rising | swings it overhead with the RH (LH steadies the base). Fierce face, sun glint on the tin | container (RH + LH) | (D2 out f1365) | f1360 slosh · f1385 swing whoosh | N | Y |
| S31 | beat it to death, | 1399–1452 | side medium at deck height, 35 mm, a small jolt on each hit | two downswings (f1405, f1430). The impacts land behind the raised raft edge, with spray bursts. The tin dents (shape key). The tail goes still at f1450 | container (RH + LH) | none | f1405, f1430 hollow metal thump + splash · f1448 last tail slap | N | Y |
| S32 | and ate that too. | 1452–1503 | slow arc to a face CU, 50 mm. Darker shark strips hang on the line behind | chewing (jaw cycle), cheeks full, holding a bitten strip 10 cm from his mouth (RH). Disgust → shrug → satisfied nod | shark strip (RH) | none | f1465 soft chew · f1490 rope creak | Y | Y |
| S33 | his ship had | 1503–1561 | MAIN looks to the horizon. The camera passes **beside** his head (never through it) and pushes over the sea; a warm flare sweep + cyan edge vignette = past. It lands on the ship deck set: MAIN (clean look) at the rail, MCU, 35 mm | at the rail, idle, then the eyes catch something in the water (brows knit) | rail (LH fist on rail) | cyan edge vignette (past cue) | f1510 whoosh · f1540 hull creak | Y | Y |
| S34 | ship been | 1561–1595 | whip down 8 f to the water by the hull, 24 mm | a white torpedo wake streaks toward the grey hull. MAIN at the top of frame leaning over the rail | rail (LH) | D2 RED outline on ship hull f1555–1595 | f1565 whoosh · f1570 wake hiss | N | Y |
| S35 | torpedoed, | 1595–1646 | pull-back to a medium-wide, 24 mm, explosion shake | a bright orange fireball amidships lights the deck orange (daylight + fireball key). MAIN ducks with one forearm up as a shield (no crossed arms) | none | (fireball is the device) | f1597 explosion boom (clean) · f1615 metal groan · f1635 debris splashes | N | Y |
| S36 | leaving him alone on a | 1646–1706 | crane up to top-down 12 m, 24 mm, slow rotate | the ship slides under (keyed). MAIN sits on the raft, small among planks and bubbles | none | none | f1660 large splash · f1690 wave lap | N | Y |
| S37 | raft with almost | 1706–1753 | crane down to the deck, 35 mm | MAIN on the raft looks around: lost (brows up, swallow) | none | D8 cyan ring round the raft f1700–1730 | f1720 raft creak | N | Y |
| S38 | nothing. (pause) | 1753–1826 | CU sweep over 4 items on the planks: torch, tin, rope coil, knife, 50 mm f/8. Ends on a face CU | the items are on the deck untouched. Face: despair → swallow → jaw set, determined (3 changes) | none | D3 lime fill, staggered on the 4 items f1753–1790 | f1760 wave lap on the raft (quiet) | Y | Y |
| S39 | but by repeatedly turning | 1826–1893 | the flare sweep returns to the present (vignette off). Tracking along the drying line, 50 mm | the line holds the catches in order: a small fish, a fish strip, a feather tuft, a shark strip. MAIN out of focus behind, re-tying the line (RH fist on the rope) | rope (RH) | none | f1840 rope creak | Y | Y |
| S40 | one catch into | 1893–1951 | track continues, slight push | items glow in order, left to right; MAIN out of focus behind, eyes tracking the glow | — | D3 lime chain: small fish f1893, strip f1914 | f1914 soft rope twang (line sway) | Y | Y |
| S41 | bait for the next, | 1951–2019 | track ends on MAIN's face, 50 mm | the glow passes to the feather f1951 and the shark strip f1983. Face: knowing smile → nod | — | D3 lime chain continues | f1990 rope creak | Y | Y |
| S42 | he managed to survive | 2019–2078 | rise to top-down 6 m and orbit fast, 24 mm | **time-lapse:** sun sweeps (each sweep 0.35 s, always day, no night strobe); poses jump-cycle (fish, sleep, hang strips). The look overlays ramp up: tee fades, stubble darkens, headband bleaches | per pose: line (RH) | D11 time-passage | f2020–2075 wave-lap loop (quiet) | N | Y |
| S43 | 133 | 2078–2126 | push down toward the raft, 35 mm | a floating counter above the raft counts DAY 1 → 133 and locks on "133" at f2090 with a lime pop. MAIN looks up at it | none | D6 counter "133 DAYS" f2025–2126 (lock f2090) | f2090 soft tick | N | Y |
| S44 | days at sea | 2126–2189 | low 3/4 face MCU, 50 mm, slow arc | weathered castaway face: squint at the horizon → eyes widen (the bow enters out of focus behind him at f2170) | none | none | f2175 boat engine putter (the bow is in frame) | Y | Y |
| S45 | before he | 2189–2244 | whip 8 f + pull-back to a low wide, 24 mm | the wooden fishing boat's bow looms over the raft. Its name board reads **DA KRAS FILMS** (logo, readable f2195–2330 = 2.25 s). A red-and-white life ring hangs on a rope from the bow rail, swinging with the boat | — | D2 lime outline on life ring f2235–2260 | f2190 whoosh · f2215 hull bump on the raft · f2230 wood creak | N | Y |
| S46 | was finally | 2244–2275 | push-in to the hands, 50 mm f/8 | MAIN stands and grabs the ring with both fists (Child Of), reaching up with ~95° elbows | life ring (both fists) | (D2 out f2260) | f2250 rope creak + grab | Y | Y |
| S47 | rescued. + tail | 2275–2330 | rise and pull-back past his grinning face, 35 mm, bright | the rope tightens and he is drawn toward the bow. Tears of joy → laugh → laughs up at the sky (f2290–2330, action to the last frame). The last frame keeps both fists on the ring (an echo of frame 1) | life ring (both fists) | none | f2285 water swish · f2310 wood creak | Y | Y |

## E. Numbers
- **Set-ups:** 47 over 2330 f, a mean of 49.6 f = **0.83 s** (NL-C1 range 0.6–0.9). Longest set-up is S38 at 73 f = 1.22 s, and the camera moves through it.
- **MAIN screen share: 100%** of frames show MAIN (body or face 82%, hands/arm only 18%). No frame without him. He is the only person in the film.
- **Close-up share: 58%** of frames (CU = Y rows). The target is ≥45%.
- **Highlight devices:** spring, hook, small fish, bait, big fish, strips, bird, shark, water container, ship, raft, the "almost nothing" items, the catch chain, the 133 counter and the life ring. Each one lands on its word ±6 f (the counter locks on 133 at f2090, 12 f after the word starts, as the digits finish rolling).
- **Grips:** torch, spring/hook, line, knife, strip, gull, container, rail, life ring: all Child Of the hand bone, with fists only (no finger animation except S01's static pinch).

## F. Assets (free first; no Tripo)
| Asset | Source | Note |
|---|---|---|
| MAIN | existing rig (C27 v201 + C32 hair fix) | look overlays: tee fade/dirt texture mix, stubble mask, headband mesh (Child Of the head bone) |
| Ocean | Blender Ocean modifier, turquoise shader, foam from the modifier's foam layer | low-res for the wide shots; one bake, reused |
| Raft | modelled slats + 2 posts, Poly Haven `weathered_planks` / `wood_planks` | bevelled edges |
| Torch | Sketchfab CC0/CC-BY "vintage flashlight" | cap removed |
| Spring → hook | procedural curve (Screw) with shape keys | |
| Rope line, coil | procedural curve with bevel + Poly Haven rope texture | |
| Knife | Sketchfab CC0 "fishing knife" | |
| Water container | Sketchfab CC0 "metal water can / jerry can" + dent shape key | warm red paint |
| Small fish | Quaternius CC0 fish pack (verify) or Sketchfab CC-BY "sardine" | 3-bone tail |
| Big fish (dorado) | Sketchfab CC-BY "mahi mahi / dorado" | 3-bone tail |
| Gull | Sketchfab CC-BY rigged "seagull" with a flight cycle | |
| Shark | Sketchfab CC-BY rigged "shark" (or Quaternius CC0 if present) | jaw + 4-bone spine |
| Cargo ship (deck rail set + hull) | Sketchfab CC-BY "WWII Liberty / cargo ship" + modelled rail section | |
| Fireball / wake | procedural: emissive noise sphere + 2 smoke cards, a foam strip | no sim |
| Fishing boat | Sketchfab CC-BY "wooden fishing boat" + name board "DA KRAS FILMS" | |
| Life ring | procedural torus, red/white, rope to a bow cleat | |
| Sky HDRI | Poly Haven clear-sky HDRI (lighting only) | camera sees the #2CD3D9→#B8D8E0 gradient |
Credits: list every CC-BY asset in CREDITS.md and in the credit line, following the Dec 2026 credit-line timing rule.

## G. Risks → simplest safe staging
1. **S01/S04 finger work on the spring (highest risk).** Use a static pinch pose plus wrist and elbow motion only, and frame from above so the knuckles and thumb cover the contact. The wire bend is a shape key. Fallback: frame just the torch and the spring tip with one fist edge.
2. **The gull grab (S20–S21).** Both fists round the body from behind, camera on the hand side, wings free. Fallback: he pins the gull with one flat palm on its back on the plank (one contact), and the camera tilts to his face.
3. **The shark (S24–S31).** If the rig is poor, use a rigid shark with keyed tail and jaw bones. Hide the impacts behind the raft edge with spray, and keep the jaws 10 cm short of his shin.
4. **Offscreen hooking (S09) and draping (S15).** Covered by the reframe and the time-lapse burst. A prop never moves on screen without a hand.
5. **Flashback continuity (clean tee).** The flare sweep plus the cyan vignette frames S33–S38 as the past, and it reverts at S39. No unexplained colour change.
6. **Camera near MAIN's head in the S33 transition.** The path passes 0.4 m beside the head; check it with clip_scan.
7. **Rescue hand.** There is no stranger's hand at all: a ring on a rope from the bow rail, gripped by MAIN.
8. **Render cost (4-core CPU).** One raft set reused for S01–S32 and S39–S47, plus a deck-rail mini set and a boat. Preview at 540×960 30 fps (1165 frames): 16 samples + OIDN, ocean at res 8 for the wides, faked caustics. Final 1080×1920 ≤120 s/frame.
9. **Casting vs history.** Poon Lim was a young Chinese steward. MAIN is mandated and the VO never names anyone, so this is noted for the client.
10. **Face rig.** If MAIN's Tripo rig lacks rich shape keys, reuse the C27 face controls (brows, jaw, lid, mouth corners) and push the peaks 1.3× (NL-E).

## H. Audit (Phase E): pass 1
| Test | Result | Note / fix |
|---|---|---|
| MUTE | PASS | every beat is a physical action with a visible result (spring, fish, strips, bird, shark, fireball, counter, ring) |
| CLARITY | PASS | one hero subject per set-up, and devices sit on exactly the named object |
| PREDICTABILITY | PASS | a turn every 1–2 s (the bite, the gold rise, the gull landing, the fin, the snap, the explosion, the counter lock) |
| CONTINUITY | FAIL → fixed | v1 hung 5 strips with one drape (props appearing by themselves). Fix: S15 time-lapse burst. The clean tee in the flashback is framed by the cue in S33 and reverts in S39 |
| PERFORMANCE | FAIL → fixed | v1 S09–S11, S22–S27 had no face for about 3 s. Fix: MAIN's head/shoulder framed into S11, face reactions S23 and S28, ≥3 expression beats per face set-up |
| PAYOFF / REWATCH | PASS | catch chain on the line (S39–S41) pays off every catch. Rewatch: the "almost nothing" items are the tools of the opening; the last frame's fists echo frame 1 |
| PRODUCTION | PASS w/ risks | one raft set + deck-rail mini set + boat; no sims; the camera stays above water; risks G1–G8 have fallbacks |
| ORIGINALITY | PASS | the drying-line spine is ours; no reference shot copied |
| NEG test | PASS | longest set-up 1.22 s with the camera moving; no particle clutter; the ending is an action (a laugh, being pulled); every named object has an outline |
| Hands gate | PASS (watch) | fists only + Child Of; no hand without an arm; no stranger's hand; no crossed arms (S35 one forearm up) |
| Logo ≥1.5 s | PASS | the bow board reads f2195–2330 = 2.25 s |
| SFX visible-only | PASS | every SFX is tied to a visible source and frame; engine only once the bow is in frame; no stingers or heartbeats |
| No gore / accuracy | PASS | no blood; the strips are clean; torpedo in daylight (historical); fishing boat rescue (historical) |
| Caption band | PASS | the action is above y 0.70H; low angles put the subjects against the sky |
| F1–F13 | PASS (plan) | F1 mean 0.83 s · F2 max 1.22 s · F10 ≥3 changes/s on face set-ups · F11 devices on all named objects · F13 last 2 s = grab + laugh. F3–F9 to be measured on the preview |
| Dark opening | PASS | frame 1 = bright noon ECU of hands and spring; the flashback is daylight + fireball |

## Audit: pass 2 (after the fixes)
All tests PASS. The open items are build-time checks (style_check / NL-K grade numbers, clip_scan on S33, body_prop_cross on every grip, full-res crops of S01/S04/S20/S46).
**RESULT: PASS. GO for build.**
