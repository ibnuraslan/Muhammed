# He Survived 133 Days At Sea By Turning Everything Into Bait: Production Plan (FAST mode)
Film C23 · build folder `blender/Raft133Days_v101/` · 1080×1920, 60 fps, Cycles · one continuous camera
No VO yet. Timing = 2.5 words/s + 0.5 s per sentence break (+0.5 s for the "..." pause). Frame = round(t×60)+1.
Runtime **57.5 s = frames 1–3450** (VO 0.0–55.9 s, 1.6 s end tail for logo + loop). Status: **AUDITED (pass 2), GO.**
Lead: **Leo Hartley** (`leo_hartley.glb`, unrigged Tripo, fixed smile, simple hand-built armature). Shirt recoloured to faded
orange-red (warm subject on teal sea). No DCU characters, no side gags, no background stories (client rule).

## Phase A: research (fast) and needs
The VO does not name him, but this is **Poon Lim**, steward on the British merchant ship **SS Benlomond**, torpedoed by U-172 on
**23 Nov 1942**, adrift on a wooden life raft (~8 ft square) until **Brazilian fishermen** found him near Brazil on 133 days (early April 1943).
Sources: [Wikipedia: Poon Lim](https://en.wikipedia.org/wiki/Poon_Lim), [Wikipedia: SS Benlomond](https://www.wikiwand.com/en/articles/SS_Benlomond_(1922)),
[uboat.net](https://uboat.net/allies/merchants/ship/2462.html), [War History Online](https://www.warhistoryonline.com/world-war-ii/poon-lim-survived-133-days-lost-at-sea.html),
[Papers Past 1943](https://paperspast.natlib.govt.nz/newspapers/EG19431217.2.19), [Today I Found Out](https://www.todayifoundout.com/?p=38039).
**Accuracy rules for the build**
- **Torpedo happened about 11:30 a.m.** (not at night). The plan stages it **in daylight**. That's more accurate, it keeps the
  approved bright look, and it avoids a dark beat. (If the director overrules this, the night fallback is in B8. Keep it ≤3 s, under a teal moonlit sky ≥ #2A6F9A, with the fireball as the key light.)
- Raft: plain **wooden** life raft with slatted deck, no sail; on board: a water tin/jug, biscuit tins, a torch, rope. Rope line from unravelled rope.
- Hook: follow the VO (the torch spring). Some 1943 accounts also mention a nail; we show only the spring.
- Shark: subdued with the **water jug/tin** (VO "water container"). No blood, no wound. The impact shows through spray and stillness.
- Day count: he kept count by **tying knots in a rope**. That's the in-world counter (plus a clean "DAY n" caption counter).
- Rescue: a **small Brazilian wooden fishing boat**, not a ship. No flags or text that names the country is needed.
- Fish: the big catch is a **dorado/mahi-mahi** (gold-green). It's warm on teal and plausible for the tropical Atlantic.
**Needed:** Leo (rigged), small fish, dorado, gull, shark (all free and rigged or simply rigged), raft, torch, spring (procedural curve), rope,
knife, water tin, biscuit tin, cargo ship, torpedo wake/fireball (procedural), fishing boat + one fisherman's forearm and hand.
**Emotional beats:** ingenuity → momentum (chain reaction) → threat (shark) → grit → context (torpedo, loss) → endurance → relief.

## Phase B: approaches (1–5: originality / clarity / retention / feasibility)
| # | Idea | O | C | R | F |
|---|---|---|---|---|---|
| 1 Literal (direction list) | ECU hook, chain oner, shark, night torpedo, counter, rescue | 2 | 5 | 3 | 4 |
| 2 **"The bait line"** | One physical **rope line** runs through the whole film: hook line → it carries each catch → it becomes the drying line → the gull lands on it → the shark is hauled on it → it gets the day-knots → the rescuer grabs his hand above it. The camera rides along the line like a guide rail. | 4 | 5 | 5 | 4 |
| 3 Underwater POV food-chain | The camera stays under the raft and watches each catch rise | 4 | 3 | 4 | 2 (water refraction cost, camera crossing the surface) |
**Chosen: 2, with 1's beat list.** The line is the visual "everything becomes the next thing" and it gives the camera a motivated path. Everything stays above water (no camera through the surface).

## Phase C: architecture
- **Hook (frame 1):** bright noon. From above and behind his right shoulder: a chrome torch in a fist, the cap off, a glinting coiled spring being drawn out over sunlit teal water seen between the raft slats. Question: what is he making?
- **Primary line:** spring → hook → small fish → bait → dorado → strips → gull → shark → tin → (why he's here: torpedo) → knots to 133 → rescue.
- **Spine prop:** the rope line (above). It's the only "secondary" element, and it always carries the current narrated beat.
- **Secondary / background:** none, by client rule. The sea, the sun glints and the line are the only life around him.
- **Escalation:** tiny (spring) → small fish → big fish → bird → shark (peak threat) → ship explosion (peak spectacle) → 133-day time-lapse → rescue (release).
- **Reveals:** 9.3 s the dorado rising under the bait; 25.1 s the shark fin; 39.7 s the ship on the horizon; 45.8 s the top-down crane shows how tiny the raft is; 53.9 s the boat's bow looming.
- **Anticipation:** the bait sinking (does something bite?); the gull eyeing the strips; the fin circling while he baits; the knots multiplying.
- **Callbacks:** the torch, tin and rope from the opening reappear in "with almost nothing" (B8 overhead), the exact items he turned into bait.
  The hand reaching down (B9) mirrors his hand reaching up from the water in B8.
- **Loop ending:** the camera lowers onto the torch, left on the empty raft planks with a sun glint, which is the frame-1 composition minus his hands.

## Phase D: beat table and shot plan
Caption band = y 55–72 % of frame. Key action stays in the top 55 % (camera mostly high and looking down, or low with the subject against the sky).
| Beat | VO text | Start–end s | Frames |
|---|---|---|---|
| B1 | "He pulled the spring out of his flashlight, bent it into a fishing hook," | 0.00–5.60 | 1–337 |
| B2 | "and used it to catch a small fish." | 5.60–8.80 (+break to 9.30) | 337–559 |
| B3 | "Then he used that fish as bait to catch a larger one," | 9.30–14.10 | 559–847 |
| B4 | "cut the bigger fish into strips, and dried the meat in the sun." | 14.10–19.30 (+break to 19.80) | 847–1189 |
| B5 | "The smell attracted a bird, which gave him another source of food." | 19.80–24.60 (+break to 25.10) | 1189–1507 |
| B6 | "He even used bait to catch a shark, but when he dragged it onto the raft, the shark attacked him." | 25.10–33.10 (+break to 33.60) | 1507–2017 |
| B7 | "So he grabbed his water container, beat it to death, and ate that too." | 33.60–39.20 (+break to 39.70) | 2017–2383 |
| B8 | "His ship had been torpedoed, leaving him alone on a raft with almost nothing." | 39.70–45.30 (+break to 45.80) | 2383–2749 |
| B9 | "But by repeatedly turning one catch into bait for the next... he managed to survive 133 days at sea before he was finally rescued." + end tail | 45.80–55.90, tail to 57.50 | 2749–3450 |
Sub-cues: "fishing hook" ends 5.6 s (f337) · "larger one" 14.1 (f847) · "strips" 16.5 (f991) · "attracted a bird" 21.8 (f1309) · "a shark" 28.3 (f1699) · "onto the raft" 31.5 (f1891) · "water container" 36.0 (f2161) · "to death" 37.6 (f2257) · "torpedoed" 41.7 (f2503) · "...the next" 50.2 (f3013, then a 0.5 s pause) · "133 days at sea" 53.9 (f3235) · "rescued" 55.9 (f3355).

### B1 · 0.00–5.60 · HOOK: spring to hook (ECU)
- **Camera:** 35 mm, 0.45 m above his right hand, looking down over his right shoulder (no face). Slow push-in 0–3.2 s, then a 15° tilt to follow the wire as he bends it. DOF f/2.8 on the spring.
- **Action:** the left fist is closed round the torch barrel (full grip, thumb on top). Right thumb and index finger pinch the spring end, so the pose is fixed and only the wrist and arm move. The spring stretches out (curve with a Screw modifier, coil count keyed down) and straightens into wire. From 3.2–5.6 s the wire's curve shape-keys into a J-hook as the right wrist rotates while the left hand holds the torch still as a vice. Finger contact is checked at 3 crops (f60, f200, f330).
- **Frame 1:** fully lit noon sun from screen-left, chrome glint on the torch (bright highlights), teal water visible between the slats, warm orange sleeve and skin. Never dark.
- **Transition:** he threads the rope line onto the hook. The camera follows the hook as he lifts it, rising off the hands (match-move on the prop).
- **SFX:** f1 small metal click (cap off), f20–190 spring scrape/twang, f200–330 wire creak ×2, f320 tiny tick of the line knot.

### B2 · 5.60–9.30 · cast, small fish
- **Camera:** continues the rise to a high 3/4 over the shoulder (2.2 m up, 40° down), with Leo kneeling at the raft edge in back-3/4 view.
- **Action:** an underarm toss (arm and torso only, no finger change). The hook plops in, and a small silver fish (sprat-size) takes it visibly through clear water at 7.4 s. He pulls the line hand over hand (fists stay closed, line passes through), and the fish flips up and dangles in the upper-centre of frame at 8.8 s.
- **Transition:** the dangling fish is the motivated focus. The camera drifts in toward it as he lowers it back (now as bait).
- **SFX:** f350 cloth swish, f400 line whir, f445 small plop, f445–520 water ripple, f480 fish splash, f520 flapping drip.

### B3 · 9.30–14.10 · bait → dorado
- **Camera:** follows the bait fish down to the waterline, ending 0.6 m above the surface looking straight down (stays ABOVE the water mesh). The raft edge frames the top of the image.
- **Action:** the bait drifts at 1 m depth. At 11.0 s a gold-green dorado rises from the deep teal, a clear reveal through the water with caustics off for render cost (fake with a light texture) and takes it at 11.8 s. Leo's leaning silhouette and arms haul it (whole-body pull, back to camera), and it lands on the slats at 13.8 s.
- **SFX:** f600 bait plink, f720 deep water swirl, f770 strike splash, f800–840 rope strain + hauling grunts-free cloth/rope, f830 wet slap on wood.

### B4 · 14.10–19.80 · strips, drying in the sun
- **Camera:** the camera rises from the dorado and orbits 120° around the raft at chest height (orbit radius 1.8 m), ending LOW (0.3 m above the deck) looking up at the drying line against the sky gradient, with the sun just above the line (glints).
- **Action:** a knife (right fist grip, blade away from camera) slices the side of the fish in clean cuts, and the strips appear as clean salmon-pink flat meshes (no blood, no gore). He drapes 5 strips over the rope line, which is tied between the two raft corner posts. From 17–19.3 s a sun time-push (the sun slides 20°, the strips' sheen dries from glossy to matte-warm, slight curl shape key).
- **SFX:** f870, f900, f930 soft knife slices (clean, not wet), f990–1150 strip drapes ×5 (soft cloth-slap), f1100 rope creak.

### B5 · 19.80–25.10 · the gull
- **Camera:** held low under the line (a slight 5° drift keeps it alive). A gull glides in from the upper right of the sky, lands ON the line at 21.8 s ("attracted a bird") and pecks a strip.
- **Action:** at 22.6 s Leo's two hands enter from top-left and close round the gull's body from behind (the camera is on the hand side and the wings are free and flapping, so the fists are visible round the body with no finger-through). He lifts it out of frame up and left at 24.0 s. The bird is treated as food, which is accurate and isn't shown further.
- **Transition:** whip-pan right 70° with motion blur at 24.8–25.3 s to the open sea.
- **SFX:** f1200 gull wing flaps, f1309 line twang as it lands, f1340 peck taps ×2, f1360 hands grab (soft feather rustle + flap burst), f1490 whoosh (camera whip).

### B6 · 25.10–33.60 · shark: baited, hauled, attacks
- **Camera:** after the whip, a 3/4 high angle behind Leo's left shoulder (face never toward camera). A dorsal fin circles 6 m out. At 28.3 s ("a shark") the bait drops and the fin turns in. 28.3–31.5 s: the camera tracks low and left as he hauls the line (back view, legs braced, line through closed fists). A 1.6 m shark slides up over the raft edge, thrashing.
- **Attack (31.5–33.1 s):** the camera drops to deck level BEHIND the shark's tail looking toward Leo. The shark's jaws snap toward his leg, and he jerks back onto his elbows and his face is hidden behind the shark's head/body in the frame. Posture sells the fear, the smile is never readable. Spray on each thrash (particle sprites).
- **SFX:** f1520 sea swell, f1700 bait splash, f1750 fin cut through water (soft hiss), f1800–1880 heavy rope strain, f1891 big wet slide onto wood, f1900–1980 tail slaps ×4, f1960 jaw snap, f1965 body thud on planks.

### B7 · 33.60–39.70 · water tin
- **Camera:** side profile at deck height, 2.5 m away (wide 28 mm), with Leo in back-3/4. Motion blur ON (shutter 0.5).
- **Action:** he grabs the dented metal water tin by its handle (fist round the handle, the camera on that side) at 34.6 s, and swings it overhead three times at 35.9, 36.6 and 37.3 s. The camera is framed so impacts land just below the raft edge line / behind the shark's head, with spray bursts and the tin dent. The shark's tail goes still at 37.6 s. No wound, no blood.
- **"ate that too" (37.6–39.2):** the camera rises over him to the drying line, now with darker shark strips beside the fish strips. He sits and chews a strip (side or back view, head bob).
- **Transition:** the camera keeps rising and tilts up to the bright sky gradient (39.2–39.7 s). Then it settles back down to the horizon.
- **SFX:** f2077 tin grab (metal handle clank + slosh), f2150, f2190, f2233 swing whooshes + hollow metal thumps + splash, f2257 tail's last slap, f2280 strip hang, f2330 chew (very soft).

### B8 · 39.70–45.80 · flashback: torpedo (day) → alone with almost nothing
- **Camera:** the tilt down from the sky lands on the horizon. A grey-hull cargo ship (Benlomond) sits mid-frame 400 m out, with the raft still in the foreground (the raft is EMPTY, to mark it as the past). A flashback cue is a 0.3 s warm lens-flare sweep. The look stays vivid with no desaturation (style gate).
- **Action:** a torpedo wake streaks in from frame-left (white foam trail, procedural), and at 41.7 s ("torpedoed") a bright orange fireball (emissive noise sphere + 2 billboard smoke cards, no smoke sim) erupts amidships and the ship lists and sinks fast (keyed rotation + translate), which matches the record that it sank in about 2 minutes. The camera pushes toward the wreck point and down: a small Leo swims toward the empty raft and climbs on (wide, back view, no face).
- **"alone on a raft with almost nothing" (42.5–45.3):** the camera cranes straight up to top-down 12 m. The raft is a small warm square in a huge teal sea, with only the torch, water tin, biscuit tin and rope coil on it (a callback to every tool he used). Leo sits hugging his knees (pose only).
- **Night fallback (only if overruled):** same staging, but with a moonlit teal-blue sky ≥ #2A6F9A and a fireball as key light, max 3 s, then a sunrise wipe to day.
- **SFX:** f2390 whoosh (tilt), f2440 torpedo wake hiss, f2503 explosion boom (clean, not too loud), f2520–2600 metal groan, f2620 large splash, f2650 swimming splashes, f2680 climb onto wood, f2740 wind whoosh (crane).

### B9 · 45.80–57.50 · 133 days, rescue, loop
- **Camera:** holds top-down while rotating 90° (slow, continuous, so it never stays static).
- **Time-lapse (45.8–53.9):** the sun's shadow sweeps across the raft again and again (sun rotation keyed, 1 sweep per 0.35 s, sky stays bright, with no dark nights so there's no strobe). Leo's poses cycle (sitting, fishing, hanging strips, sleeping), each one held for 0.35 s with no in-between needed. The strip line fills and empties. A knotted rope in his lap gains knots each cycle (each knot = a separate object appearing). Counter caption **"DAY 1 → DAY 133"** in the upper third, landing on "133 days at sea" at 53.9 s (f3235). His tee fades slightly paler (texture mix), but it stays clean and warm.
- **Rescue (53.9–55.9):** the camera drops in one continuous descent (12 m → 1.0 m) behind Leo's back. The wooden fishing boat's bow (teal and white paint, name-board **"DA KRAS"** in clean letters = logo #1, readable 54.4–56.4 s = 2.0 s) slides in and looms over the raft from top-right. A fisherman's forearm in a rolled sleeve reaches down and Leo's hand reaches up, the hands clasp wrist-to-wrist (forearm grip, camera on the side so both fists are visible against the sky) on "rescued" (55.9 s).
- **Loop tail (55.9–57.5):** the camera tilts down past the clasped hands onto the raft planks and settles on the torch, left behind with a sun glint, which is the frame-1 composition. "DA KRAS FILMS" end title in the upper third (≥1.5 s, plus the bow board above).
- **SFX:** f2760–3230 time-lapse wave-lap loop + soft tick per knot (quiet, under the VO), f3240 boat engine putter fades in, f3280 hull bump on raft, f3330 hands clasp, f3380 wood creak, f3420 tiny metal clink (torch rolls).

## Set, props, assets (free first)
| Item | Source (suggested) | Note |
|---|---|---|
| Leo Hartley | cast `leo_hartley.glb` (Tripo, existing) | decimate ~180k, hand-built armature, recolour tee orange-red, poses + arm IK |
| Sea | procedural Ocean modifier (low res, no foam sim) + teal glossy water shader | caustics faked with a light-texture gobo |
| Sky | world gradient #5CCFF5 horizon → #0E8FCF top, no clouds; sun lamp strength for ~1 % clipped glints | |
| Wooden raft | Poly Haven wood planks textures (`wood_planks`, `weathered_planks`) on modelled slats + 2 corner posts | slatted mesh, not a box |
| Torch | Sketchfab CC0/CC-BY "vintage flashlight" (or Poly Haven if available) | chrome/brass, cap removable |
| Spring/hook | procedural curve + Screw modifier, shape-keyed to wire → J-hook | hero prop |
| Rope line/knots | procedural curve with rope bevel + Poly Haven rope texture | the spine prop |
| Knife | Sketchfab CC0 "knife"/"fishing knife" | |
| Water tin + biscuit tin | Sketchfab CC0 "jerry can"/"water can", "metal tin box"; Poly Haven metal textures | dented metal, warm-red paint |
| Small fish, dorado | Sketchfab CC-BY "sardine", "mahi mahi / dorado" | simple 3-bone tail rig |
| Gull | Sketchfab CC-BY "seagull" (rigged, with a flight anim if possible) | |
| Shark | Sketchfab CC-BY "shark" rigged (blue/grey, stylised) | jaw + 4-bone spine |
| Cargo ship | Sketchfab CC-BY "WWII cargo ship / Liberty-style freighter" | distant, low detail ok |
| Fireball / torpedo wake | procedural (emission noise sphere, billboard smoke cards, foam trail curve) | no smoke sim |
| Fishing boat | Sketchfab CC-BY "wooden fishing boat" | add "DA KRAS" bow board |
| Fisherman arm | Sketchfab CC0/CC-BY rigged hand/arm, or cropped Adam Shah arm with a recoloured sleeve | only the forearm and hand are seen |
All credits go to `blender/Raft133Days_v101/CREDITS.md`. No Tripo generation needed (Leo is an existing cast model).

## Retention notes
- Every beat ends by passing the eye to the next catch along the line, which makes it a visual "and then", so there's no dead hold. The longest near-static moment is B5 (≈1.5 s with drift).
- The open questions run in sequence: what is he making (B1) → will something bite (B2–B3) → will the gull take it (B5) → the shark's fin (B6) → why is he here (B8) → how long (B9 counter) → will he be saved (bow).
- Peaks at 33 s (shark attack) and 41.7 s (fireball) break up the mid-film. The counter in B9 gives a ticking goal to the end.
- Rewatch details: the torch in frame 1 is the last thing seen. The overhead "almost nothing" shows the exact tools used in B1–B7. The knots on the rope equal the counter.

## Phase E: audit
**Pass 1 (draft: night torpedo opening the flashback, face 3/4 during the attack, gull grab with fingers in the wings, a time-lapse with day/night)**
| Test | Result | Reason |
|---|---|---|
| Accuracy | FAIL | the torpedo was at ~11:30 a.m. (sources), but the draft had night |
| Never dark / style | FAIL | the night flashback and night strobes in the time-lapse would drop brightness and saturation below style_check |
| Performance / smile | FAIL | the 3/4 face during the shark attack shows the fixed smile |
| Hands | FAIL | fingers inside the gull's wings would intersect |
| Mute, Clarity, Predictability, Payoff, Rewatch | PASS | the chain reads without sound |
**Revisions:** the torpedo is in daylight (night only as a documented fallback). The time-lapse is sun-sweeps only, with a bright sky. The attack is framed from behind the shark with his face occluded. The gull is grabbed round the body from behind with the wings free.

**Pass 2**
| Test | Result | Note |
|---|---|---|
| MUTE | PASS | the line-guided chain, the counter and the bow reach tell it without the VO |
| CLARITY | PASS | one subject per beat, no side action |
| PREDICTABILITY | PASS | each beat has a turn (the reveal rising from below, the bird landing on the line, the shark snapping, the flashback) |
| CONTINUITY | PASS | the same noon key light, the line holds what it held before, the props return in B8 and B9, and the tee fades gradually |
| PERFORMANCE | PASS (watch) | emotion is carried by posture and back views. No face close-ups during the threat beats. |
| PAYOFF | PASS | every open question resolves, and the loop lands on the torch |
| REWATCH | PASS | the torch loop, the "almost nothing" props callback, and the knots match the counter |
| PRODUCTION | PASS w/ risks | there's one camera path, no camera inside meshes (above water throughout), and no sims |
| ORIGINALITY | PASS | the rope-line spine is our own device |
| Hands gate | PASS (watch) | B1 uses a static pinch pose plus a wrist move, and the other grips are fists on the handle, line or body |
| Logo ≥1.5 s | PASS | the bow board for 2.0 s + the end title for 1.6 s |
| SFX visible-only | PASS | every sound comes from something on screen. No heartbeats, no stingers. |
| No gore | PASS | clean strips, impacts hidden/sprayed, no blood |
| Caption band | PASS | the action is in the upper 55 % or against the sky |
| Static >2 s | PASS | drift or orbit runs through every beat |

## Open risks and fallbacks
1. **Casting vs history:** Poon Lim was a ~24-year-old Chinese steward, and Leo is a mid-40s American. The VO never names him, so the film doesn't either (no name, no ship name on screen). The client should be told about this.
2. **Torpedo time:** the direction asked for night. The plan uses day for accuracy and the look. The night fallback is specified in B8.
3. **Render cost:** 3450 frames. The preview at 540×960 30 fps (1725 frames) needs ≤6 s/frame to fit the ~6 h budget, so use low samples + denoise and a low-res ocean, and fake caustics. Final 1080×1920 is for the client's RenderStreet.
4. **B1 ECU hands:** the highest-risk shot. Fallback: frame tighter on the torch + spring with only the knuckles and thumb visible.
5. **Shark haul:** if the rig fails, slide the shark as a rigid mesh with 2 keyed tail bones, and hide it with spray at the transitions.
6. **Rescue clasp:** fallback is Leo gripping the boat's rail (one fist on a rail = easy contact) while the fisherman's arm only reaches.
