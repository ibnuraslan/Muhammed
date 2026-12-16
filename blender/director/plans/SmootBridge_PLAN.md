# A College Student Became A Unit Of Measurement (C29): Final Animation Production Plan
VO: none yet. Timed at 2.5 words/s + 0.5 s per sentence break → **61.5 s** (59.5 s narration + 2.0 s logo tail) · Frames 1–3690 @60 fps (frame = round(t×60)+1) · Plan v1 (FAST, 20-min cap) · Status: **AUDITED (pass 2)**
Build folder: `blender/SmootBridge_v101/` · Retime later with `blender/pipeline/retime_to_vo.py` (keep TIMING.md = table below). DCU: **not used (on hold).** No side gags.

## Timing table (sentence → seconds → frames)
| # | Sentence (words) | Start–end s | Frames |
|---|---|---|---|
| S1 | "A group of students … one of their friends." (23) | 0.0–9.2 | 1–553 |
| S2 | "Oliver Smoot lay down … where his feet ended." (15) | 9.7–15.7 | 583–943 |
| S3 | "Then he stood up … all the way across." (20) | 16.2–24.2 | 973–1453 |
| S4 | "Because his last name was Smoot … in Smoots." (14) | 24.7–30.3 | 1483–1819 |
| S5 | "What began as a joke … repaint the markings." (17) | 30.8–37.6 | 1849–2257 |
| S6 | "Eventually, the unit became famous … measurement." (14) | 38.1–43.7 | 2287–2623 |
| S7 | "So if you wanted … journey in Smoots." (11) | 44.2–48.6 | 2653–2917 |
| S8 | "And according to the same scale … Empire State Building." (26, "260" = 3 words) | 49.1–59.5 | 2947–3571 |
| end | Logo tail | 59.5–61.5 | 3571–3690 |

## Phase A: research & comprehension
- **Oct 1958:** Lambda Chi Alpha fraternity pledges at MIT measured the Harvard Bridge (Massachusetts Ave, Boston–Cambridge, over the Charles River) using pledge **Oliver R. Smoot, 5 ft 7 in (1.70 m)**. Result: **364.4 smoots "± 1 ear"**. [Wikipedia: Smoot](https://en.wikipedia.org/wiki/Smoot), [Atlas Obscura](https://atlasobscura.com/places/harvard-bridge-smoot-measurements), [NPR](https://www.npr.org/sections/krulwich/2011/10/05/141009438/whats-a-smoot)
- Marks are painted **every 10 smoots** with numbers along the sidewalk curb; the fraternity **repaints them about once or twice a year** (sources vary: "every year" per MIT OGE). [MIT OGE](https://oge.mit.edu/the-mysterious-markings-on-the-bridge-to-mit/), [The Register](https://www.theregister.com/2025/07/18/smoot_mit_measurement/)
- **Google Earth (2011)** added the smoot as a distance unit (also in Google's calculator). [Wikipedia](https://en.wikipedia.org/wiki/Smoot), [The Register](https://www.theregister.com/2025/07/18/smoot_mit_measurement/)
- Empire State Building to antenna tip ≈ 443 m ÷ 1.70 m ≈ **260.4 smoots** → "260 plus one leg" is right **only if the smoots stand head-to-feet in a column** (body length is the unit). Smoot later chaired ANSI and presided over ISO ([Wikipedia: Oliver R. Smoot](https://en.wikipedia.org/wiki/Oliver_R._Smoot)): not in the VO, so not shown.
- (Later recalibration talk of 372 smoots exists, per the [MIT Alumni Assoc.](https://alum.mit.edu/slice/mit-recalibrate-smoot). The VO doesn't use it, so the counter ends at **364.4**.)
- **Accuracy rules for the build:** counter ends "364.4 SMOOTS ± 1 EAR"; tick numbers in multiples of 10 (10…360), plus "364.4" at the far end; bridge = low steel railing + lamp posts over a river (generic, not a truss arch overhead); unit dropdown says "smoot" in a generic map app (no Google logo: caption carries the word); **tower = plank-pose Adams stood vertically head-to-feet** (decision below).
- **Decision, time of day:** the real event was at night, but HQ v2 says never open dark and sky = blue gradient. **Stage it as bright late afternoon:** gradient sky #5CCFF5→#0E8FCF with no clouds, a warm low sun key (orange) on the characters, and the lamp posts already lit (a warm practical glow, a quiet nod to evening). Logged as a deliberate deviation.
- **Decision, the tower:** the builder asked for "stacked lying Adam figures". Lying figures piled up would reach only ~65 m (body thickness). To keep the fact true, we reuse **the same rigid "lying plank" pose from the bridge, rotated upright and stacked head-on-feet** (feet on the head below). It reads as "the measuring pose, stacked" and the maths holds.
- **Needed:** Adam Shah (Smoot, grey tee/jeans), Benny Walsh (maroon tee, chalk, then paint brush), Leo Hartley (navy tee, tape measure, roller, phone). Bridge set, river, far banks, 3 car models, paint can, chalk, roller, tape measure, phone, map UI, Art-Deco tower, the counter overlay, year overlay.
- **Emotional beats:** silly idea (laugh) → methodical absurd labour → the name sticks (pride) → tradition (warm) → world recognition (wow) → absurd scale (big laugh: one leg).
- **Visually hard:** the flop–stand cycle ×~36 visible reps (rig); a 620 m set; 260 instanced figures + 443 m camera rise in the render budget.
- **Tone:** light, absurd, affectionate. Comedy comes from the fact itself only.

## Phase B: creative exploration
| Approach | Idea | Orig. | Clarity | Ent. | Ret. | Emo. | Feas. |
|---|---|---|---|---|---|---|---|
| 1 Literal (brief) | Night flop, fast-forward, paint, phone, tower | 2 | 5 | 3 | 3 | 2 | 4 |
| 2 "Human ruler" | Adam IS the ruler: every unit on screen (counter, ticks, map, tower) is built from his plank pose; a single rigid "flop" motion is the film's rhythm and recurs at every scale | 4 | 5 | 4 | 5 | 3 | 5 |
| 3 Blueprint world | All on a giant engineer's drawing; the bridge drawn in lines | 4 | 3 | 3 | 3 | 2 | 3 |
**Chosen: 2 with 1's set pieces.** One repeated motion (the plank flop: a rigid pivot about the toes) is cheap, reads at phone size, and pays off as the tower. **Spine (VI-100): the counter + the plank pose.** The counter is born at S1, climbs in S3, turns into the map distance in S7 and the tower count in S8.

## Phase C: visual narrative architecture
- **Hook (0–1.5 s):** frame 1, low curb-level camera, sunlit: Adam already mid-fall, stiff as a plank, face-down toward the pavement; Benny's chalk hand is waiting at his sneakers; a car streaks past behind. Question: why is a man falling over like a ruler?
- **Primary line:** the tape measure is tossed → body as ruler → repeat across (counter) → name → paint tradition (years) → map unit → tower.
- **Secondary line / background:** none (client). Background is only cars and river motion, purposeful as "a real busy bridge".
- **Escalation:** 1 body → 36 flops at speed → a row of marks receding → 68 years → a whole journey → a skyscraper.
- **Reveals:** S1 the crane-up shows the bridge is huge (620 m); S3 the counter lands on 364.4 ± 1 ear; S6 the dropdown "smoot"; S8 the top piece is just a leg.
- **Anticipation threads:** the counter (opens 1.0 s → 364.4 at 23.6 s); the tower climb (49.1 s → leg at 57.6 s).
- **Callbacks:** the plank fall of frame 1 = every tower piece; the ending leg topples like frame 1 (VI-113 loop).
- **Loop ending:** the final leg tips over in the same plank arc as frame 1, the camera follows its fall down to the DA KRAS FILMS card, and the falling motion matches frame 1's fall.
- **Camera route:** curb-level low → crane up to overhead → overhead dolly along the full bridge (fast-forward) → drop to curb macro → slow curb track (years) → over Leo's shoulder → push into the phone screen → map tilts to 3D and the camera flies to the pin → the pin becomes the tower base on the sky backdrop → ride up the tower → follow the falling leg down → logo.
- **Logo (≥1.5 s):** a "DA KRAS FILMS" label on the paint can (S4–S5, in-world, VI-109) and the end card at 59.5–61.5 s (2.0 s).

## Phase D: shot plan
Caption band = y 55–72 % of frame. Key action sits in the top 55 %; on overheads the lying body runs **vertically** in frame (head at top, feet at ~50 %), which is perfect for 9:16. Lens notes are 35 mm full-frame equivalents. Bridge axis = +Y. Sidewalk at z = 0, curb edge at x = 0.

### Shot 1 · 0.0–9.7 s (f 1–582) · HOOK + "instead of a tape measure"
1. **Shot:** 1 · 2. **Time:** 0.0–9.7 s
3. **VO:** S1 "A group of students wanted to measure an entire bridge, but instead of using a tape measure… they used one of their friends."
4. **Action:** f1 Adam mid-fall at 40° (plank pivot about the toes) → lands f 30 (cartoon bounce 2 cm). 1.5–4.5 s: Leo, standing, pulls out a yellow tape measure 30 cm, looks down the bridge (head turn toward its far end), lets the tape snap back and tosses it over his shoulder (4.6 s). 4.5–9.2 s: Benny, kneeling, presses the chalk to the pavement at Adam's sneaker tips and draws a line (7.4 s, on "friends"). Leo points at Adam, both arms up "yes!" (8.0 s).
5. **Expressions:** Adam is face-down (hides the fixed smile, good). Friends shown at mid-wide size only; cheer through posture (arms up, a bounce).
6–7. **Secondary / background characters:** none.
8. **Environment:** 3 cars pass in the near lane (f 10, 200, 420); river glitter; lamp-post glow; the far bank trees.
9. **Framing:** f1–150, low (cam z 0.35 m, 28 mm), 1.2 m behind Adam's feet looking up the sidewalk; Adam's body runs into depth, friends upper third. f150–582, the crane rises to a high 3/4 (z 9 m, 24 mm), revealing the bridge stretching into the distance (top 40 % of frame).
10. **Movement:** a slow push f1–150; then a crane up and back with ease-in-out (f 150–520); a small drift to the left to keep Leo's toss in frame.
11. **Focus:** the warm key on Adam's grey tee; the tape measure is bright yellow (the brief eye-pull at 4.6 s).
12. **Retention:** the absurd fall at f1 → the toss → the reveal of the bridge's size (changes every ~2 s).
13. **Transition:** the crane continues up to a straight-down overhead (VI-005).
14. **SFX:** body thud f 30; cloth f 25; car pass-bys f 10/200/420; tape whirr f 120, snap-back f 270, clatter f 300; chalk scrape f 430–460; clap/cheer cloth f 480. Bed: bridge traffic + wind + water.
15. **Required:** Adam, Leo, Benny, bridge set, cars, tape measure (free Sketchfab CC0), chalk.
16. **Animation:** Adam = a rigid pivot about the toe line (no rig needed for the fall). Leo: rigged arm, tape in a closed fist, release keyed at f 276 then a parabolic throw. Benny: kneel pose (rigged), chalk parented to the right hand, camera on the hand side.
17. **Continuity:** Adam's head points +Y (along the bridge) in every lying pose; the chalk stays in Benny's right hand to S3.

### Shot 2 · 9.7–16.2 s (f 583–972) · "marked where his feet ended"
3. **VO:** S2 "Oliver Smoot lay down on the bridge while the others marked where his feet ended."
4. **Action:** an overhead view of Adam lying flat; a caption name tag pops on him ("OLIVER SMOOT", a 3D label in the top third, 9.8 s). Benny chalks the line at the soles (12.5–13.6 s); a macro push to the chalk line on "feet ended" (14.0–15.7 s).
5. **Expressions:** Benny's head leans in, eyes on the soles (VI-021).
8. **Environment:** the shadows of a car pass across the frame edge (f 700).
9. **Framing:** top-down (cam z 4.5 m, 35 mm), Adam vertical in frame y 8–50 %; then lowering to a 45° macro at sneaker level (z 0.5 m, 50 mm, f/2.8 DOF on the chalk) (VI-114).
10. **Movement:** a slow overhead rotate of 8° (f 583–820), then a descending push to the soles (f 820–943).
11. **Focus:** a soft white rim-glow on the chalk line as the VO says "marked" (VI-101).
12. **Retention:** the name tag → the hand → the macro.
13. **Transition:** the macro whips up 180° to overhead and the time-lapse begins (fast whip, clearance 0.5 m).
14. **SFX:** name-tag pop (UI, from the visible label) f 590; chalk scrape f 750–815; cloth f 700; whoosh f 945.
15. **Required:** as Shot 1. 16. **Animation:** Benny's chalk tip keyed to the pavement plane (no penetration); keep the hand ≥ 1 cm above the ground except the chalk.
17. **Continuity:** the chalk line stays painted from here on.

### Shot 3 · 16.2–24.7 s (f 973–1482) · fast-forward flop–stand–flop + counter
3. **VO:** S3 "Then he stood up, moved to that mark, lay down again, and they repeated the process all the way across."
4. **Action:** 16.2–19.0 s real-time cycle ×1: Adam pushes up and stands (rig blend lying→kneel→stand, 1.0 s), steps to the line (0.6 s), and falls as a plank (0.4 s); Benny chalks. 19.0–23.6 s the speed ramps 1×→8×: ~34 more cycles, Adam leapfrogging up the bridge, a trail of chalk ticks growing behind him. At 23.6 s he lands at the far end and Leo throws his arms up.
5. **Expressions:** posture only. At high speed the poses are snappy (3 key poses per cycle).
8. **Environment:** cars streak (motion blur); the sun's shadows sweep slightly (time passing, VI-104).
9. **Framing:** overhead (z 6 m → 14 m as speed rises, 30 mm), body vertical in frame; the counter overlay (white, bold, teal shadow) is top-centre, y 10 %.
10. **Movement:** the camera tracks +Y with Adam (the dolly matches his average speed), climbing slightly; it eases to a stop at the far end.
11. **Focus:** Adam is always at frame centre-top; the counter is the second eye point.
12. **Retention:** the counter climbing 1 → 364.4 with ticks (VI-115). The open question "how many?" resolves at 23.6 s: "364.4 SMOOTS ± 1 EAR" (the "± 1 ear" line pops for 1.0 s).
13. **Transition:** the camera tilts down and drops fast (whip) to curb level at the last painted mark.
14. **SFX:** the real-time cycle: cloth f 990, step f 1060/1090, thud f 1130, chalk f 1150; then the sped-up thuds/chalk become a pitched-up rhythmic tick per cycle (from the visible flops), counter ticks; landing thud + cheer cloth f 1390; whoosh f 1450.
15. **Required:** a full 620 m bridge (instanced 12 m modules), 34 chalk ticks (instanced decals).
16. **Animation:** rig: hand-built armature (hips, spine, legs, arms), 3 poses (lying, kneel, stand) + the plank pivot. Fast cycles reuse one 0.5-s action via NLA repeat with a +1.70 m Y offset per cycle. **Fallback:** if the rig stand-up shows lumps, use a rigid end-over-end tumble (feet over head) for the fast section and keep only cycle 1 rigged.
17. **Continuity:** 364.4 × 1.70 m = 620 m, so place the far-end landing exactly at 620 m.

### Shot 4 · 24.7–30.8 s (f 1483–1848) · "recording the bridge's length in Smoots"
3. **VO:** S4 "Because his last name was Smoot, they started recording the bridge's length in Smoots."
4. **Action:** Benny, with a brush, paints a bright marker on the curb: a tick and "SMOOTS" (26.0–28.0 s, brush in fist, stroke keyed). Then the camera pulls back along the curb: painted numbers 360, 350, 340… recede to the vanishing point (28.0–30.3 s).
5. **Expressions:** Benny crouched, head tilted, painting carefully.
8. **Environment:** the paint can with the "DA KRAS FILMS" label sits in the foreground beside the brush (logo #1, readable 25.0–27.0 s = 2.0 s).
9. **Framing:** a low curb macro (z 0.3 m, 40 mm) looking along the curb; the painted text in the top half; then the pull-back to z 1.2 m.
10. **Movement:** a slow lateral arc around the brush (f 1483–1680), then a straight pull back along −Y (f 1680–1819).
11. **Focus:** the orange rim-glow on the word "SMOOTS" when the VO says "Smoots" (VI-101).
12. **Retention:** the word written on-screen as it is said; the receding numbers give depth and scale.
13. **Transition:** the pull-back holds the curb line and the time effect begins (no cut).
14. **SFX:** brush strokes f 1560–1680; can lid set-down f 1500; car passes f 1600, 1780.
15. **Required:** brush, paint can (Sketchfab CC0, a relabelled texture), painted-number decals (procedural text curves on the curb).
16. **Animation:** the paint reveal = a text mask driven to follow the brush tip.
17. **Continuity:** marks are painted at every 10 smoots (17.0 m), matching the ticks.

### Shot 5 · 30.8–38.1 s (f 1849–2286) · tradition, years flicker, fresh paint over old
3. **VO:** S5 "What began as a joke became a tradition, and students returned every year to repaint the markings."
4. **Action:** the camera tracks slowly along the curb past the marks. The year overlay (top third, big) flickers 1958 → 1965 → 1978 → 1991 → 2004 → 2017 → TODAY (one change per 0.9 s). On each change the paint fades/cracks (texture mix) and a fresh coat wipes on as a roller passes: Leo's roller on a pole (both hands visible) at 34.5–37.6 s repaints "200" in bright yellow. The cars' colours change per year (shader colour swap), and the lamp glow pulses lightly with each "year".
5. **Expressions:** Leo walking with a satisfied bounce (posture).
8. **Environment:** the sun's shadows swing per year (time-lapse, VI-104).
9. **Framing:** a 3/4 low (z 0.8 m, 35 mm), the curb running diagonally bottom-left → top-right; the numbers in the top half.
10. **Movement:** a steady track +Y at 1.5 m/s, then easing in to Leo's roller.
11. **Focus:** the fresh paint is the most saturated object (yellow on grey curb).
12. **Retention:** the year flicker every 0.9 s + the paint wipes.
13. **Transition:** Leo lowers the roller, pulls out his phone; the camera rises over his right shoulder.
14. **SFX:** roller squelch f 2070–2250; paint fade (no sound); passing cars per year f 1900/2000/2120; footsteps f 2080–2240.
15. **Required:** roller with pole (Sketchfab CC0), worn/fresh paint textures.
16. **Animation:** Leo's two-hand grip on the pole (fists closed round it, camera on the hand side).
17. **Continuity:** the numbers keep their positions; only their wear changes.

### Shot 6 · 38.1–49.1 s (f 2287–2946) · map app "smoot" + "measure an entire journey"
3. **VO:** S6 "Eventually, the unit became famous enough that Google even recognized it as a measurement." S7 "So if you wanted, you could measure an entire journey in Smoots."
4. **Action:** over Leo's right shoulder, the phone in his right hand (thumb on screen). A generic map-app UI (white cards, teal accent, no logos) shows the bridge with a measure line. The thumb taps the unit dropdown (40.5 s); it opens: metres / feet / miles / **smoot** ✓ (42.0 s, the rim glows). The readout flips to "364.4 smoots". On S7 the camera pushes into the screen (VI-041); the flat map tilts to a 3D map, and a route line draws from the bridge pin south-west to a distant city pin, with the distance counting up "≈ 200,000 smoots" (≈ 215 mi Boston→NYC by road; keep the "≈").
5. **Expressions:** the phone only (no face).
8. **Environment:** inside the map, the river and roads are stylised; the route line is bright orange on teal.
9. **Framing:** the phone fills the frame's top 60 % (cam 0.45 m behind the right shoulder, 50 mm); after the push-through, the camera is above the 3D map, tilted 50°.
10. **Movement:** a slow push to the screen (f 2287–2650), a push-through (f 2650–2700), then a fly along the route (f 2700–2930).
11. **Focus:** the "smoot" row glow; then the route head.
12. **Retention:** the UI tap → the dropdown reveal → the route race with a counter.
13. **Transition:** the camera dives into the destination pin; the pin's base becomes the tower base on the sky-gradient backdrop (VI-041).
14. **SFX:** UI tap f 2437, dropdown f 2440, select click f 2527 (all from the visible UI); push whoosh f 2660; route draw whoosh f 2700–2900; counter ticks.
15. **Required:** a phone (Sketchfab CC0 smartphone), a UI as an image texture (made in PIL/SVG), a 3D map plane (procedural).
16. **Animation:** Leo's fist round the phone edges; the thumb tip is keyed to the screen plane; the screen is emissive (no bloom wash).
17. **Continuity:** the bridge map shape matches the set (a long straight bridge over a river).

### Shot 7 · 49.1–61.5 s (f 2947–3690) · the tower: 260 smoots + one leg, loop
3. **VO:** S8 "And according to the same scale, stacking roughly 260 Oliver Smoots plus one leg would reach about the height of the Empire State Building."
4. **Action:** sky-gradient backdrop (#5CCFF5 centre → #0E8FCF edges, no clouds), a pale ground plane. A generic Art-Deco skyscraper (stepped setbacks, spire) stands on the right. On the left, Adam plank-figures drop in one by one (each falls into place from above, head-to-feet, rigid), then faster: the column rises. The camera rides up alongside; the counter (top-centre) climbs 1 → 260 (49.6–56.8 s). At 57.0 s a single jeans-and-sneaker **leg** drops on top, wobbles and stands; the counter shows "260 + 1 LEG"; the tip is level with the spire tip (58.0 s). 58.6 s: the leg tips over in the plank arc (callback to frame 1) and falls out of frame; the camera tilts down after it into the DA KRAS FILMS card (59.5–61.5 s).
5. **Expressions:** none (no faces: the stacked figures are seen side-on/back at mid distance).
8. **Environment:** the warm sun key on the figures (grey tee/jeans warm), the cool sky; the skyscraper's glass picks up highlights.
9. **Framing:** the tower in the left-centre third, the skyscraper on the right; the counter is top-centre; the caption band falls on the sky between them. 40 mm, the camera 35 m from the stack.
10. **Movement:** the camera rises 0 → 445 m over 8 s with ease-in (accelerating), slight dolly-in near the top; then a quick tilt-down follow of the falling leg.
11. **Focus:** the topmost new figure (light on its sneakers); at 57 s the leg is the only moving object.
12. **Retention:** the race between the counter and the spire; the leg punchline; the loop fall.
13. **Transition:** the fall into the logo card; the leg's arc matches frame 1's Adam fall (loop).
14. **SFX:** soft thud per visible drop (the first 10 individually, then a fast rhythmic patter, ducked); counter ticks; a camera-rise whoosh f 3000–3420; the leg landing "tok" f 3367, wobble f 3380, the fall whoosh f 3463–3540; the logo appear (soft) f 3575.
15. **Required:** Art-Deco skyscraper (Sketchfab CC-BY generic Art-Deco tower or a procedural stepped tower with window textures, **not** boxes: setbacks, piers, spire), Adam plank pose baked as a static mesh (decimated LOD for >30 m distance), a separated leg mesh (bisect the plank mesh at the hip, cap it with a jeans-texture disc).
16. **Animation:** geometry-nodes instances along Z at a 1.70 m pitch (scaled so 260.4 × piece = spire tip); each instance's "drop" = a Z offset keyed by index vs. frame. Only ~25 instances near the camera are full-res.
17. **Continuity:** the same grey tee/jeans as the bridge; same sky gradient. The skyscraper's height = 260.4 × the piece height.

## Phase E: audit
### Pass 1
| Test | Result | Reason |
|---|---|---|
| Nine-layer 1 Primary | PASS | Each sentence has a literal image; overheads keep the body above the caption band. |
| 2 Interpretation | PASS | "Human ruler": one motion at every scale. |
| 3 Performance | **FAIL** | S5 had no character at all (curb only); S6 face-free, so OK. |
| 4–5 Secondary/background | N/A | Skipped per client. Cars/river only. |
| 6 Anticipation | PASS | The counter (S1→S3), the tower vs. spire (S8). |
| 7 Cinematography | PASS | Low curb, crane, overhead, macro, 3/4 track, OTS, map fly, vertical ride: no repeats. |
| 8 Retention (≤2 s static) | **FAIL** | S1 2.0–4.5 s: Leo's tape bit and the crane both slow; S2 overhead risked a 2 s static lie. |
| 9 Callbacks | PASS | The frame-1 fall ↔ the leg fall; the counter is reused 3×. |
| MUTE | PASS | Counter, text, years and UI tell it without audio. |
| CLARITY | PASS | One subject per beat. |
| PREDICTABILITY | **FAIL** | S3 fast-forward is fully predictable after 1 s. |
| CONTINUITY | PASS | Daylight held; head direction fixed; paint persists. |
| PERFORMANCE | **FAIL** | (same as layer 3) + Adam lying idle in S2. |
| PAYOFF | PASS | 364.4 and the leg both resolve. |
| REWATCH | PASS | "± 1 ear"; the cars' colours changing per year; the map route ending at the tower's city. |
| PRODUCTION | PASS w/ risk | Stand-up rig (fallback: tumble); 260 instances (LOD); 620 m set (instanced modules). |
| ORIGINALITY | PASS | Own construction; no reference shots copied. |
| Fault gates | PASS | Hands: chalk, tape, brush, roller, phone are all fist-grips on the camera side; logo 2.0 s ×2; SFX visible only; no gore. |

### Fixes
- **S1:** the crane starts at f 150 (not f 300), and the tape toss lands at 4.6 s mid-crane, so something changes every ≤1.5 s.
- **S2:** Adam does a tiny "stiffen" (heels together, arms snapping to sides, f 600–630) as the name tag pops, so the lie is never static; the overhead rotates throughout.
- **S3:** break the pattern (VI-111): at ~22.5 s (8× speed) a car's shadow crosses and the cycle hiccups (one flop lands crooked, Benny straightens his feet with both hands, a 0.4 s real-time beat), then the speed resumes to the end. It supports the fact (precise measuring), not a side gag.
- **S5:** Leo with the roller now enters at 32.0 s (not 34.5 s) and walks the whole shot; each year flash shows him mid-stroke at a different mark.

### Pass 2
All tests PASS. Layers 3/8 fixed (no static >1.5 s; a character in every beat); PREDICTABILITY fixed by the S3 hiccup. Remaining risks are logged below.

## Production notes for the build session (~4 h scripting)
- **Assets:** Tripo cast only (Adam, Benny, Leo; already exported). Free: cars ×3 (Sketchfab CC0/CC-BY low-poly sedans, recoloured), lamp post (Poly Haven or Sketchfab CC0), trees on the far banks (Poly Haven), tape measure, paint can, brush, roller, phone (Sketchfab CC0), the Art-Deco tower (Sketchfab CC-BY or procedural with setbacks + window texture). Procedural: bridge deck (asphalt Poly Haven texture, granite curb, steel railing from curve arrays, girder fascia), river (a glossy teal water shader with noise normal), paint decals, UI textures (PIL), overlays (text objects parented to the camera, in the top 15 %). Credits → `CREDITS.md`.
- **Rig:** Adam needs a hand-built armature (decimate to ~180k), 3 poses. Benny: kneel + right-arm chalk/brush. Leo: tape toss, roller walk, phone hold. Check zoomed renders for lumps.
- **Risky shots + fallbacks:** S3 stand-up (fallback: a rigid tumble); S7 260 instances + 445 m rise (fallback: the far column below the camera as a single baked low-poly proxy mesh, with only the ~40 pieces nearest the camera at full res); S6 thumb contact (fallback: the thumb hovers and the UI responds to a visible fingertip glow).
- **Gates:** style_check.py PASS, clip_scan, limb_check, body_prop_cross on the preview; watch the full preview with watch_pages.sh.
