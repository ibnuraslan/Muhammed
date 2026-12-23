# ESC-002 "Turn One Year of Steel Into a 1 cm Wire": Final Animation Production Plan
VO: not recorded yet. Timed from the script at 2.7 words/s + 0.4 s per sentence break (BRIEF rule), with a 0.3 s lead-in and a 1.5 s tail.
**Total 52.0 s · frames 1–3120 @60 fps** · 1080×1920 · Cycles · one continuous camera · Plan v1 · **Status: AUDITED (pass 2), pending the VO**
Retime every key with `blender/pipeline/retime_to_vo.py` when `blender/director/vo/ESC-002_VO.mp3` lands.
Folder `blender/ESC-002_v201`, branch `claude/esc-002-v201`.

## Script (verbatim, do not change). 127 words
1. Take all the steel produced around the world in one year, melt it down, and stretch it into a wire only one centimeter thick.
2. You'd end up with roughly 3 billion kilometers of wire.
3. But instead of making one giant line, cut it into equal pieces and give one piece to every person on Earth.
4. Each person would get around 360 meters of steel wire.
5. That's enough for every single person on the planet to take their own piece and wrap it around an entire football field.
6. Now take just one centimeter from every person's wire and connect those tiny pieces together.
7. That alone would stretch for more than 80,000 kilometers—
8. enough to circle Earth twice.
9. And everyone would still have almost their entire 360-meter piece left.

## Phase A: research & comprehension
**Fact check.** The numbers hold. Keep the script as written. Two small notes are flagged below.
| Claim | Check | Verdict |
|---|---|---|
| World steel in one year | 1.89 Gt crude steel in 2023, 1.88 Gt in 2024 (worldsteel, *World Steel in Figures 2025*, https://worldsteel.org/data/world-steel-in-figures/) | OK |
| 1 cm wire, about 3 billion km | Density 7,850 kg/m³ (https://www.engineeringtoolbox.com/metal-alloys-densities-d_50.html) gives V = 1.88e12 / 7850 = 2.4e8 m³. The wire's cross-section is π·0.005² = 7.85e-5 m², so L = 3.0–3.06e12 m = **3.0–3.06 billion km** | OK |
| About 360 m per person | 3.06e12 m / 8.1e9 = 378 m, and 3.0e12 / 8.2e9 = 366 m (UN WPP 2024: about 8.2 bn in 2025, https://population.un.org/wpp/) | **FLAG (minor):** the true figure is 365–378 m, so "around 360" is slightly low but defensible. Keep the label "360 m", as the VO says. |
| Enough to wrap a football field | The FIFA/IFAB recommended pitch is 105×68 m, so the perimeter is **346 m**, under 360 (IFAB Law 1, https://www.theifab.com/laws/latest/the-field-of-play/) | OK. **FLAG (minor):** the largest legal pitch (120×90 m, 420 m perimeter) would not fit. Show a standard 105×68 pitch. |
| 1 cm × 8.1 bn, over 80,000 km | 8.1e9 × 0.01 m = 81,000 km (82,000 at 8.2 bn) | OK |
| Circles Earth twice | Equatorial circumference 40,075 km (NASA Earth fact sheet, https://nssdc.gsfc.nasa.gov/planetary/factsheet/earthfactsheet.html), and 81,000 / 40,075 = 2.02 | OK. Show exactly 2 loops, no more. |
| Almost the whole 360 m left | 360 m minus 1 cm = 359.99 m | OK. The counter shows "359.99 m". |
On-screen labels use **only the VO's numbers**: 1 cm, 3 BILLION KM, 360 m, 80,000 KM, ×2 and 359.99 m. The only added labels are "346 m" (the pitch perimeter, the proof the VO implies) and "÷ 8.1 BILLION" (the world population the VO implies with "every person on Earth"). Both are accurate.

- **Needed:** MAIN (only character, the presenter-doer). Bright steel-mill bay with a ladle and a molten pour, a wire-drawing die on a stand, a capstan, Earth from orbit with a wire ring, a stadium pitch with a corner flag, MAIN's 360 m spool with the DA KRAS FILMS logo on its flange, a small line-marker cart with a rear rack that holds the spool and a bench cutter, and distant instanced silhouettes in the stands.
- **Emotional beats:** awe at the scale (3 billion km) → it becomes personal (his own coil) → a playful lap of the field → the surprise (a tiny 1 cm reaches around Earth twice) → a satisfied payoff (he barely lost anything).
- **Visually hard:** the scale jumps from mill to orbit to pitch and back on one camera, and a 346 m lap in about 4 s.
- **Tone:** light, wonder-driven, no jeopardy. Playful acting is allowed. NO side gags (client rule).
- **Beyond the VO:** MAIN's spool is the **scale anchor**. The camera returns to it after every planet-scale beat, so the viewer always has a human-sized reference.

## Phase B: creative exploration
| # | Approach | Orig. | Clarity | Ent. | Ret. | Emotion | Feasib. | Notes |
|---|---|---|---|---|---|---|---|---|
| 1 | Literal epic: realistic mill, orbit, real-scale stadium crowds | 3 | 4 | 4 | 4 | 3 | 2 | Crowds close up and a heavy mill are risky on 4 cores |
| 2 | Tabletop diorama: MAIN at a teal desk with a miniature ladle, globe and pitch, then camera push-ins | 3 | 4 | 3 | 3 | 2 | 5 | Cheap, but it reads as "toys", and the scale awe is lost |
| 3 | **Personal-anchor scale ladder:** MAIN does every step at human scale (pour, draw, catch his coil, lap the pitch, snip 1 cm). The camera rises to planet scale on each number and dives back to his spool | 4 | 5 | 4 | 5 | 4 | 4 | One character, props on stands, few contacts |
**Chosen: 3**, with approach 2's prop-on-stand staging (no hand-held small props except one carabiner ring).

## Phase C: visual narrative architecture
- **Hook (0–1.5 s):** frame 1 is a CLOSE shot of MAIN's fist on a red ladle-tilt lever knob. A brilliant orange molten stream is already pouring past his face in a sunlit, teal-painted mill. The camera is mid-move.
- **Primary line:** pour → draw the wire → orbit (3 billion km) → the line snaps straight, laser ticks cut it, the pieces rain onto Earth → one lands on MAIN's cart (360 m) → stands and fields full of silhouettes with glowing coils (every person) → the lap of the pitch (346 m < 360 m) → snip 1 cm → glowing copies from everyone stream up → orbit, 80,000 km, ×2 → dive back to MAIN's nearly full spool (359.99 m).
- **Secondary line / background events / DCU:** NONE (client rule: no side gags, no recurring background characters). Background action only reinforces the beat: the stand crowds hold up coils on "every single person", and the field outlines light up across the town.
- **Escalation:** human scale (mill) → planet (3 bn km) → human (coil) → town (everyone) → human (1 cm) → planet ×2 → human. Each planet beat is bigger and stranger than the last.
- **Anticipation threads:** "how long is 3 billion km?" (opened 9.6 s, answered by the ring band at 12.5 s) · "is 360 m enough to go round?" (opened 30 s by the 346 m outline, paid off at 33.8 s when the cart closes the loop with wire to spare) · "what can 1 cm do?" (opened 35 s, paid off at 46 s with ×2).
- **Callbacks:** the spool label "360 m" (22 s) comes back as "359.99 m" (49 s). The warm molten glow of frame 1 comes back on the wire tip glint in the last frame.
- **Loop ending:** the last frame is a close on the spool flange logo with the cut wire tip glowing warm orange, the same colour and screen position as the frame-1 pour, so it loops into the opening.
- **Camera route (one camera, no cuts):** mill close → rise along the drawn wire, out through the mill's skylight → straight up through cloud cards → orbit → follow a falling piece down through clouds → stadium corner flag → crane to an overhead aerial (lap) → descend to the corner flag and cart → rise again along the 1 cm stream → orbit → dive through clouds back to the cart → push into the spool logo.

## Beat table (VO timing, camera per ~1 s, MAIN's action, labels, SFX)
Captions sit in the mid-lower band (y 58–72% of frame height). Key action and number labels stay in the **upper 55%**, so labels sit at top-third height.
| s | VO phrase | Camera / framing (9:16) | MAIN does | Highlight / label | SFX (visible source, frame) |
|---|---|---|---|---|---|
| 0.0–1.0 | (lead-in) "Take all the steel" | CU, MAIN's fist on the lever knob in the lower-left, the pour stream right, his face upper-left; slow push + 5° arc | pulls the lever down 15°, eyes on the stream | cyan neon rim on the stream at "steel" | lever clunk f6, pour roar-sizzle starts f10 |
| 1.0–2.0 | "produced around the world" | arc right, rising to a MCU of the ladle lip (tilting) | holds the lever, squints at the glow | – | ladle chain creak f75 |
| 2.0–3.0 | "in one year," | fast pull-back to a MED-WIDE: the giant ladle, MAIN small at its base, the bright skylight bay | releases the lever, steps back 1 step, looks up | top label "1 YEAR OF STEEL" (pop 6 f) | 1 footstep f150 |
| 3.0–4.4 | (cont.) | tilt down into the molten pool trough, which fills | gestures an open palm at the pool | – | pool bubble pops f190, f230 |
| 4.4–5.5 | "melt it down," | CU of the bubbling pool surface (warm) against the teal wall | – (off-frame) | orange glow pulse | bubble/glug f270 |
| 5.5–6.6 | "and stretch it" | track along the trough to the die block on a stand: a glowing rod enters, a thin wire exits | stands by the die, palm flat on the safety rail | neon rim on the die | die rollers whirr f330 |
| 6.6–7.7 | "into a wire" | the camera races alongside the exiting wire, orange cooling to silver, which winds onto the capstan | turns his head following the wire | – | wire hiss f400, capstan whirr f430 |
| 7.7–9.2 | "only one centimeter thick." | MACRO of the wire end cross-section, then a slight orbit; MAIN's face soft behind it | 1 cm thumb–finger gap gesture beside the wire (no contact) | caliper line + "1 cm" | caliper click f470 |
| 9.2–10.5 | "You'd end up with" | rise along the wire up through the open skylight (bright sky), MAIN shrinking below | looks up, smiles | – | whoosh (camera rise) f555 |
| 10.5–11.5 | "roughly 3 billion" | through 2 cloud cards to orbit: Earth fills 70% of the frame (sunlit day side) | – | – | cloud whoosh f630 |
| 11.5–13.3 | "kilometers of wire." | orbit: the wire winds the equator into a thick silver band, slow arc | – | counter rolls to "3,000,000,000 KM", then lands "3 BILLION KM" | wire whirr (winding) f690–790 |
| 13.3–14.7 | "But instead of making" | the band snaps free into ONE straight line that shoots off into space; the camera whips along it | – | – | snap twang f805, whip whoosh f815 |
| 14.7–16.3 | "one giant line," | side tracking along the straight line, Earth's limb below | – | line outline glow | – |
| 16.3–18.1 | "cut it into equal pieces" | laser ticks run down the line at equal spacing; the pieces separate | – | tick marks + "÷ 8.1 BILLION" | ticks: soft snip ×6 at f980–1080 |
| 18.1–19.5 | "and give one piece" | the pieces fall toward Earth as warm sparks spreading over the continents; the camera follows one | – | spark trails | soft whoosh f1090 |
| 19.5–21.5 | "to every person on Earth." | dive through clouds to the stadium; the coil descends on its spark trail onto the cart's rear rack; MAIN beside it | looks up, steps aside, eyes track the coil, it settles, he grins | ring pulse on landing | cloud whoosh f1170, metal thud f1278, rack rattle f1284 |
| 21.5–22.8 | (break) "Each person would get" | MCU push-in: MAIN + spool on the rack, logo flange facing camera | flat-palm pat on top of the spool | – | palm pat f1340 |
| 22.8–24.2 | "around 360 meters" | slow arc around the spool, logo readable (≥1.5 s) | thumbs-up (other hand) | **"360 m"** label above the spool; DA KRAS FILMS logo on the flange | – |
| 24.2–25.8 | "of steel wire." | macro sweep across the coiled wire glints, back to a MED | taps the coil once with a knuckle | neon rim on the coil | knuckle tap on metal f1480 |
| 26.0–27.2 | "That's enough for every single person" | crane up and back: the stands are full of distant silhouettes, each holding up a coil | arms out to the stands | lime glow on each coil (staggered 3 f) | – (distant, no crowd SFX) |
| 27.2–28.3 | "on the planet" | keep rising: beyond the stadium, town fields, each with a silhouette and a coil | – | – | whoosh f1640 |
| 28.3–29.3 | "to take" | descend back to the corner flag, MED | lifts the carabiner ring on the wire end | – | wire jingle f1700 |
| 29.3–30.3 | "their own piece" | CU from the hand side: he hooks the ring onto the corner-flag pole | hook, release | ring outline | ring clink f1770 |
| 30.3–31.3 | "and wrap it around" | MAIN sits on the cart; the camera cranes up to a high overhead aerial | hands on the steering wheel, drives | – | seat creak f1820, motor whirr starts f1840 |
| 31.3–33.0 | "an entire" | aerial: the cart races the touchline (stylised speed, dust puffs); the wire lays a glowing trail | drives (small in frame) | pitch outline label "346 m" | motor whirr, tyre hiss on grass |
| 33.0–34.1 | "football field." | aerial closes the loop at the corner flag; the trail completes; a 14 m spare loop is still on the spool | brakes, fist pump | "360 m > 346 m ✓" | brake squeak f1985 |
| 34.5–35.4 | "Now take just" | descend to a MED at the cart's rear rack | steps off, walks 2 steps to the bench cutter | – | 2 footsteps f2075, f2100 |
| 35.4–36.4 | "one centimeter" | CU on the bench cutter: the flat palm presses the lever, snip, a 1 cm piece drops into the ruler tray | presses the lever, lifts his hand | magnifier circle "1 cm" | snip f2140, tiny tink in tray f2150 |
| 36.4–37.9 | "from every person's wire" | rise: from every stand and field, tiny glowing ghost copies lift (VI-130 style) | looks up, follows them | sparks | – (distant, silent) |
| 37.9–40.1 | "and connect those tiny pieces together." | climb with the stream as the sparks click into one chain heading skyward | small below, pointing up | chain links outlined | soft click ripple f2290–2390 |
| 40.5–41.8 | "That alone would stretch" | through cloud cards to orbit | – | – | cloud whoosh f2440 |
| 41.8–43.8 | "for more than 80,000 kilometers—" | orbit, arc: the chain lays along the equator | – | counter "0 → 80,000 KM" | wire whirr f2520–2620 |
| 44.2–45.2 | "enough to circle Earth" | pull back slightly: the first loop closes, the second begins (offset 2°) | – | "×1" | – |
| 45.2–46.1 | "twice." | the second loop closes; slow roll toward the camera | – | **"×2"** badge pops | loop-close chime of the wire snapping shut f2760 |
| 46.5–47.4 | "And everyone" | dive through clouds back down to the stadium | – | – | cloud whoosh f2800 |
| 47.4–48.3 | "would still have" | the field outlines still glow; descend onto the cart | waves up at the camera | – | – |
| 48.3–49.4 | "almost their entire" | MCU: MAIN beside the spool | flat-palm pat on the spool, proud smile | – | palm pat f2930 |
| 49.4–50.5 | "360-meter piece left." | push in on the spool flange | – | label counter "360 m → 359.99 m" | counter tick f2990 |
| 50.5–52.0 | (tail, logo) | final push to a CU of the logo flange + glowing cut wire tip (matches the frame-1 glow) | hand rests on the spool (soft focus) | DA KRAS FILMS logo, readable 1.5 s | cart motor idle off f3060 |
**MAIN screen share:** about 62% of frames (on screen 0–10 s, 19.5–31 s, 33–40 s, 47–52 s). Close-ups of hand, prop and face make up about 48%.

## Phase D: shot plan (17 fields, one continuous camera)
### Shot 1 · 0.0–5.5 s (f1–330): the pour
1 S1 · 2 0.0–5.5 · 3 "Take all the steel … melt it down," · 4 molten steel pours from the giant ladle into a trough pool · 5 squint at the glare, pull effort on the lever, step back, look up in awe, open-palm present · 6 none · 7 none · 8 the pour stream (emissive with noise), heat shimmer (cheap refraction card), sparks (≤40 instanced emissive, no ball-pit) · 9 CU → MED-WIDE → CU of the pool · 10 push+arc, pull-back, tilt-down · 11 the stream, then the ladle scale, then the pool · 12 frame-1 heat, the scale reveal, labels · 13 track along the trough to the die · 14 lever clunk, pour roar, chain creak, footstep, bubbles · 15 MAIN, the mill bay (teal-painted steel beams, skylights, sunlit), ladle, trough · 16 fist round the lever knob: Child Of the knob target, IK, camera on the right-hand side; hard hat Child Of the head bone with 0 offset; release at f150 with a natural follow-through · 17 skylight sun from the left, kept for the whole mill.

### Shot 2 · 5.5–9.2 s (f330–552): draw the wire, 1 cm
3 "and stretch it into a wire only one centimeter thick." · 4 a glowing rod passes the die and exits as a thin wire that cools orange → silver onto the capstan · 5 head-follow, then the 1 cm pinch-gap gesture with a raised brow · 6–7 none · 8 rollers spinning · 9 tracking MED → MACRO end-on cross-section · 10 lateral race, then a slow orbit · 11 the wire tip, MAIN soft behind · 12 speed plus the colour change; the caliper graphic · 13 rise up the wire to the skylight · 14 die whirr, wire hiss, capstan whirr, caliper click · 15 die block on a stand, capstan, caliper graphic (2D overlay in 3D) · 16 palm flat on the safety rail (rest contact), gesture with no prop contact · 17 the wire diameter is visually 1 cm (sharp silver, roughness 0.25).

### Shot 3 · 9.2–13.3 s (f552–798): to orbit, 3 BILLION KM
3 "You'd end up with roughly 3 billion kilometers of wire." · 4 the wire winds Earth into a thick band · 5 MAIN looks up and smiles (seen shrinking) · 6–7 none · 8 clouds pass, the band thickens · 9 vertical rise → Earth at 70% of the frame · 10 continuous rise, then a slow arc · 11 the band on the equator · 12 counter roll, the scale jump · 13 the band snaps into a line (whip) · 14 whooshes, winding whirr · 15 Earth (NASA Blue Marble, public domain) + atmosphere rim, star field, the band (curve array) · 16 band = a curve with bevel depth growing + count driver; counter driven by the same factor · 17 Earth's day side faces the camera (bright; never a dark orbit).

### Shot 4 · 13.3–18.1 s (f798–1086): one giant line, cut
3 "But instead of making one giant line, cut it into equal pieces" · 4 the band springs into a straight line; laser ticks divide it · 5–7 none · 8 Earth's limb glow · 9 side-track WIDE along the line · 10 whip then track · 11 the tick marks running along · 12 snap surprise, rhythmic ticks · 13 the pieces fall; follow one · 14 twang, whip, 6 soft snips (the ticks are the visible source) · 15 line curve, tick emitters · 16 tick spacing constant; the pieces separate by a 4% gap · 17 line silver with a warm rim.

### Shot 5 · 18.1–21.5 s (f1086–1290): a piece for everyone, it lands
3 "and give one piece to every person on Earth." · 4 sparks rain over the continents; one is followed down and lands as a coil on MAIN's cart rack · 5 looks up, sidesteps, tracks it, grins · 6–7 none (stadium empty at this point, stands blurred) · 8 clouds · 9 orbit → dive → MED at the corner flag · 10 dive through cloud cards (no camera inside meshes: cards are planes, the camera passes between them) · 11 the falling spark · 12 follow-the-object, the landing · 13 push into the spool · 14 whoosh, metal thud, rack rattle · 15 stadium (pitch, Poly Haven grass, stands), cart, spool · 16 the coil decelerates (ease-in) onto the rack pins; no hand catch · 17 the cart and corner flag positions are fixed for the rest of the film.

### Shot 6 · 21.5–25.8 s (f1290–1548): 360 m + LOGO
3 "Each person would get around 360 meters of steel wire." · 4 MAIN presents his spool · 5 pat, thumbs-up, proud eyebrows, knuckle tap · 6–7 none · 8 coil glints · 9 MCU → arc → macro sweep → MED · 10 push-in, 40° arc · 11 logo flange + label · 12 the number label, the logo · 13 crane up to the stands · 14 palm pat, knuckle tap · 15 spool (procedural flanges, cream with a teal rim; the coil is a spiral curve), logo decal `DaKrasFilms_logo_dark.png` · 16 pat = flat palm on top of the flange, wrist bent, camera on that side · 17 **logo readable ≥1.5 s (22.6–25.0 s)**; the decal is not mirrored.

### Shot 7 · 26.0–34.1 s (f1560–2046): every person, the football field lap
3 "That's enough for every single person on the planet to take their own piece and wrap it around an entire football field." · 4 the stands and town fields reveal silhouettes with glowing coils; MAIN hooks the wire end to the corner flag, drives the cart round the pitch, the wire lays a glowing perimeter · 5 arms out (proud), focused hook, a determined grin, fist pump · 6 none · 7 distant silhouettes (≥40 m away, instanced, a 3-frame staggered coil lift; that is the beat itself, not a side gag) · 8 dust puffs, wire trail glow, the field outlines in the town · 9 crane WIDE → MED → CU hook → high overhead aerial · 10 rise, descend, crane up, aerial track · 11 MAIN's coil, then the trail head · 12 the reveal, "will it fit?" (346 m label), loop closure · 13 descend to the rack · 14 wire jingle, ring clink, seat creak, motor, tyre hiss, brake squeak · 15 cart (golf/line-marker cart, CC0), carabiner ring, corner flag, silhouettes · 16 ring: a fist round the ring, Child Of the hand f1700–1775, then Child Of the flag pole; seated pose with hands on the wheel (Child Of the wheel targets); the cart path is a perimeter curve, follow path; the lap is speed-stylised (≈4 s) and read from the aerial, so no walk cycle is needed · 17 the trail stays visible until 41 s; the spare loop stays on the spool.

### Shot 8 · 34.5–40.1 s (f2070–2406): snip 1 cm, everyone's pieces connect
3 "Now take just one centimeter from every person's wire and connect those tiny pieces together." · 4 the bench cutter snips 1 cm into the ruler tray; glowing ghost copies rise from every field and stand and join into a chain · 5 a careful press, a raised brow, gaze up, a point up · 6–7 the silhouettes stay still (distant); ghost sparks lift · 8 the chain forms · 9 MED → CU of the cutter → rising WIDE · 10 descend, push, rise · 11 the 1 cm piece, then the stream · 12 tiny vs huge contrast · 13 climb into orbit · 14 2 footsteps, snip, tink, click ripple · 15 bench cutter on the rack (procedural lever + blade), ruler tray · 16 palm flat on the lever knob, press 20° and release; footsteps from mocap (CMU 02_01 walk, 2 steps, foot-locked); the real piece STAYS in the tray, and only a glowing ghost copy rises (avoids a prop moving by itself) · 17 the cut piece stays in the tray to the end.

### Shot 9 · 40.5–46.1 s (f2430–2766): 80,000 km, ×2
3 "That alone would stretch for more than 80,000 kilometers— enough to circle Earth twice." · 4 the chain wraps the equator exactly twice · 5–7 none · 8 atmosphere glow · 9 orbit WIDE, Earth at 75% (a new angle: the S. Atlantic, not shot 3's view) · 10 rise, arc, slight pull-back, roll · 11 the chain head · 12 counter, loop count · 13 dive into the clouds · 14 cloud whoosh, wire whirr, loop-close snap · 15 Earth, chain curve · 16 2 loops offset 2° so both read; the ×2 badge pops with 6 f of overshoot · 17 the old 3 bn band is gone (this is a different hypothetical).

### Shot 10 · 46.5–52.0 s (f2790–3120): almost all left, loop end
3 "And everyone would still have almost their entire 360-meter piece left." · 4 back at the cart: the spool is nearly full; the counter reads 359.99 m · 5 wave, proud smile, pat · 6–7 none · 8 outlines glowing · 9 dive → MCU → CU of the logo flange · 10 dive, push-in · 11 the label, then the logo · 12 the counter callback, the loop match · 13 the last frame matches the frame-1 glow (loop) · 14 whoosh, palm pat, counter tick, motor off · 15 as before · 16 the hand rests on the spool (contact by flat palm) · 17 **logo readable ≥1.5 s (50.5–52.0 s)**; the final frame is bright with no fade to black.

## Phase E: audit
### Pass 1
| Test | Result | Reason |
|---|---|---|
| MUTE | PASS | Every number has a picture and a label. |
| CLARITY | PASS | One subject per beat. |
| PREDICTABILITY | FAIL | Shot 3 and shot 9 were the same orbit angle and the same counter treatment. |
| CONTINUITY | PASS | The cart, flag and spool are fixed; sun from the left. |
| PERFORMANCE | FAIL | 26–28 s: MAIN was off frame and the stands were static extras. |
| PAYOFF | PASS | 3 threads opened and paid off. |
| REWATCH | PASS | The 14 m spare loop on the spool after the lap; the cut piece still in the tray at 49 s; the loop-match glow. |
| PRODUCTION | FAIL | v0 had MAIN walking the whole 346 m with the wire in hand (8 s of walking + a hand-held wire). |
| ORIGINALITY | PASS | No DCU (on hold); an original scale ladder. |
| NEG | FAIL | 11.5–13.3 s was a near-static orbit hold (about 1.8 s) |
| Fault gates | FAIL | The 1 cm piece flew up out of the tray (a prop moving by itself); the hand catch of the falling coil was risky. |

### Fixes
- Shot 9 gets a different Earth face (S. Atlantic), a roll, and loop counting (×1 → ×2) instead of only a counter.
- 26–28 s: MAIN opens his arms to the stands in a MED inset at the start of the crane. The silhouettes lift their coils in a staggered wave (the beat itself).
- The lap becomes a cart on a follow-path, seen from the aerial (no long walk, no hand-held wire); the hook is a single ring.
- The orbit at 11.5–13.3 s gets a continuous slow arc plus the band growing, with no still frame over 0.5 s.
- The 1 cm piece stays in the tray and a ghost copy rises (VI-130). The coil lands on the rack pins; there is no catch.

### Pass 2
| Test | Result |
|---|---|
| MUTE / CLARITY / PREDICTABILITY / CONTINUITY / PERFORMANCE / PAYOFF / REWATCH / PRODUCTION / ORIGINALITY | **PASS** (all) |
| NEG | PASS: the camera always moves (≥1.2 px/f), with no static texture ending (the end push is live), and every named object has an outline (steel stream, wire, line, pieces, coil, field, 1 cm piece, chain). |
| Fault gates | PASS: 5 contacts, all simple (lever fist, palm pats, ring, wheel, cutter palm), each with the camera on the hand side; no dark frames (mill sunlit, orbit on the day side); logo 2× ≥1.5 s; SFX only from visible sources (no crowd cheer, no heartbeat, no ambient hum); facts checked. |
| Style | Plan-level PASS: cool teal mill walls, cyan sky and atmosphere vs warm molten steel and the mustard tee. Verify with `style_check.py` on the test frames. |
**Status: AUDITED (pass 2).** The build can start.

## Production notes for the build session
**Assets (free first; no Tripo spend needed):**
| Item | Source |
|---|---|
| MAIN | existing rig (claude/c27-fortyfruit-v201 + the hair fix from claude/c32-highway-v201) |
| Mill bay | Poly Haven textures (painted metal, concrete) on teal-painted beams; HDRI for the skylight sun; procedural trough |
| Ladle, die block, capstan, bench cutter | procedural (lathe/bevel, PBR metal, red paint accents) |
| Molten steel | emission + noise, Principled with 2000 K blackbody, ≤40 instanced sparks |
| Spool | procedural flanges + spiral-curve coil; logo decal `blender/assets/brand/DaKrasFilms_logo_dark.png` |
| Cart | Sketchfab CC0/CC-BY golf cart (credit in CREDITS.md); fallback: Kenney Car Kit (CC0), restyled |
| Stadium | Sketchfab CC-BY stadium; fallback: procedural pitch (Poly Haven grass, shader lines 105×68) + instanced seat rows |
| Silhouettes | low-poly decimated MAIN/cast proxies, instanced, ≥40 m from the camera, with 2 pose variants |
| Earth | NASA Blue Marble (public domain) + atmosphere fresnel shell; star field image |
| Clouds | alpha cloud cards (no volumetrics) |
- **Mocap:** CMU 02_01 (walk, 2 steps), plus a seated pose held with IK. Everything else is posed keys at 0.3 s expression changes.
- **Risky shots and fallbacks:** (1) the lap: if the follow-path cart looks wrong, keep the aerial at 120 m so the cart is small, add motion blur, and lay the trail as a bevel-factor curve. (2) The ring hook: fallback is the ring pre-clipped to the flag, with MAIN pointing at it. (3) Orbit transitions: if the cloud push-through stutters, use a whip-pan on the sky to orbit. (4) Silhouettes in the stands: keep them out of the DOF focus; never a close-up.
- **Render budget:** orbit shots are cheap; the mill pour is the heaviest (limit glossy bounces to 4, denoise). Target ≤60 s/frame at 1080×1920.
- **Checks:** style_check, clip_scan, limb_check, body_prop_cross = 0, no mirrored text (logo, labels), watch every frame of the 540×960 preview.
