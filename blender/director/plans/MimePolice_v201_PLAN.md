# C31 "A City Replaced Traffic Police With Mimes": v201 next-level rebuild plan (FAST)
VO `blender/briefs/batch3/vo/C31_VO.mp3` (44.43 s), words `C31_VO.words.json`. Frame = 1 + round(t×60), 60 fps, 1080×1920, Cycles.
Last word "half." f2619–2640. **frame_end = 2700** (1.0 s tail: the bow, still in motion to the last frame, F13).
Output `blender/MimePolice_v201/` on `claude/mimepolice-v201`. Status: **AUDITED, pass 2 = PASS** (see §G). Supersedes `MimePolice_PLAN.md` (v101, timed to a guessed VO and an old cast). Only its research and accuracy rules are reused.
Governing rules: COMPETITOR_DEEP_ANALYSIS §10 (NL-C/K/E/G/H/S, F1–F13), reference/negative/README.md, LESSONS_LEARNED (MAIN CHARACTER rule, no side gags, SFX from visible sources only, never open dark), batch3_nl/CAST_AND_BRIEF.md.
**No side gags, no secondary story, no DCU characters.** Every frame shows the narrated fact.

## A. Research and accuracy rules
- The real case is Bogotá under Mayor Antanas Mockus (1995–97). The transit police were notoriously bribable, so he disbanded them (about 1,800–2,000 officers, one source says 3,200), hired mimes (anywhere from 20 to about 420, depending on the source) to mock bad drivers and jaywalkers, and handed out about 350,000 citizen cards with a thumbs-up and a thumbs-down side. Traffic deaths fell by more than half over roughly a decade, and other policies also played a part. Sources: [Harvard Gazette 2004](https://news.harvard.edu/gazette/story/2004/03/academic-turns-city-into-a-social-experiment/), [Atlas Obscura](https://assets.atlasobscura.com/articles/traffic-mimes-of-colombia), [ODI](https://www.odi.org/features/securing-safe-roads/road-safety-bogota), [Wikipedia: Antanas Mockus](https://en.wikipedia.org/wiki/Antanas_Mockus), [Beautiful Trouble](https://beautifultrouble.org/toolbox/tool/replacing-cops-with-mimes).
- **Build rules.**
  - The D6 counter reads "≈2,000" (the VO says "almost 2,000", which matches the Gazette figure).
  - The chart says only "TRAFFIC DEATHS". It has no years, no city name, a bar that drops to under 50%, and a small "reportedly" tag (the VO's own hedge).
  - The cards show the thumbs-down side only, because that is the side the VO names.
  - OLDER plays a generic mayor with no Mockus likeness and no name. The signs use generic Spanish shop names, and no sign names the city.
  - The mimes never touch the public. Tone: PG comic satire, no violence.

## B. Approaches (1–5: originality / clarity / retention / feasibility)
| # | Approach | O | C | R | F | Verdict |
|---|---|---|---|---|---|---|
| 1 | **"The street mime who becomes the law"**: MAIN is already a street mime on the corner. He witnesses the bribe (the narrated beat, seen through the lead's eyes), is picked by the mayor, and polices the same crosswalk. Literal VO beats, macro hands and props | 4 | 5 | 5 | 4 | **Chosen spine** |
| 2 | "Same taxi": the yellow taxi that pays the bribe (S1) is the reckless car the cards shame (S12). It is the main story's own payoff, not a side line | 4 | 5 | 4 | 5 | **Merged into 1** |
| 3 | Zebra-to-chart: the crosswalk stripes rise into the death-rate bars at the end. The place he polices *becomes* the result | 5 | 4 | 4 | 4 | **Merged as the ending** |
| 4 | Cold-open flash-forward of the mime bowing, then rewind to the bribe | 3 | 3 | 3 | 4 | Rejected: delays the brief's cash hook and breaks VO literalness at f1 |
Result: 1 + 2 + 3. MAIN is honestly present from 5 s, as the street performer who witnesses the corruption that the VO describes. He is not a gag: every MAIN beat before f1021 is a reaction to the narrated bribe or firing.

## C. Architecture
- **Hook (f1):** a bright sunlit macro. A hand in a cream sleeve (YOUNG, the taxi driver) slides a green banknote out of the yellow taxi window, already half out at f1. The DA KRAS FILMS taxi-door decal is in focus beneath it. A palm (SECOND, the cop) rises into frame by f30. Open question: who takes the money?
- **Primary line:** bribe → it's everywhere → mayor fed up → mass firing (sea of hats) → mayor's idea → hires the mime → mime replaces tickets → mirrors the driver and the jaywalker → public embarrassment → cards → the same taxi shamed → deaths halve → bow.
- **MAIN's line inside the primary line:** he witnesses the bribe (S3/S4), gets caught in the hat rain (S5), is picked (S6/S7), polices the crosswalk (S8–S13), and bows (S13).
- **Callbacks:**
  - The taxi pays the bribe in S1, honks and is mirrored in S9, and is shamed by the cards in S12.
  - The cop's hat toss (S5) is answered by MAIN's invisible-hat tip in the bow (S13).
  - The crosswalk where the bribe happens is where the jaywalker is shamed, and it is what rises into the chart.
- **Escalation:** one bribe → a city of red pins → 2,000 hats → a somersault → public mirror → a wall of cards → the chart drop.
- **Loop:** MAIN's bow ends with an open palm sweeping right to left across the lower-middle frame, the same screen position and direction as the f1 banknote slide, so the last frame flows into the first.
- **Background (beat-reinforcing only):** traffic density follows the beat (stopped at the bribe, honking in S9, orderly in S13). 4–6 low-detail bystanders appear only in S11 ("everyone nearby") and S12 ("ordinary people"). Nothing else moves for its own sake.

## D. Set, cast, assets (4-core CPU, few hours)
**One set:** a Latin-American colonial intersection. Two-storey façades in terracotta, teal, yellow and cobalt, wrought-iron balconies, striped awnings (red/white, teal/white), potted plants, shop signs ("PANADERÍA", "FARMACIA", "CAFÉ"), a zebra crossing, a traffic light on a pole, kerbs, bollards, string bunting, and a city-hall façade with a balcony on the north side. Sky: HDRI graded #2CD3D9 → #B8D8E0 near the horizon, with scattered clouds so it is never flat. Every frame shows a façade, an awning or a prop: no empty wall or sky. Sun at 40°, warm key, cool fill, AgX Punchy at 50%.
**Cast (rigged, max 3 per close or medium shot):**
| Key | Role | Look change (overlay or recolour only) | Shots |
|---|---|---|---|
| **MAIN** | **the mime (lead)** | white face texture with black eye/lip accents (moustache kept, painted black), black/white striped long-sleeve overlay on the tee, black braces, white gloves (hand recolour), black beret prop parented to the head bone | S3, S4, S5, S6–S13 |
| SECOND | corrupt traffic cop | navy shirt recolour over the hoodie, white police cap (prop, head-bone child), aviators pushed up on the cap, hi-vis belt | S1–S5 |
| OLDER | mayor | dark suit-jacket recolour over the cardigan, cap off, glasses kept, red-yellow-blue sash | S4, S5, S6, S7, S12 |
| YOUNG | taxi driver (briber, then the reckless driver) | as cast (cream varsity jacket), seen through the taxi window | S1, S3, S9, S11, S12 |
| WOMAN | jaywalker, then a resident with a card | as cast (red/cream rugby shirt) | S9–S13 |
Extras: 4–6 Quaternius CC0 low-poly townsfolk, recoloured warm, kept at f/2 defocus and never in focus (S11 and S12 only). Optional: 2 distant mime silhouettes (a MAIN duplicate with a hidden face, ≥25 m away and defocused) in S7 for the plural "Mimes". Drop them if they read as clones.
**MAIN screen share: ≈1,360 / 2,700 frames ≈ 50%** (f299–440, f870–918, then most of f1021–2700). In 0–18 s he has 3 honest appearances: witness CU, OTS witness, caught in the hat rain.
**Hand contacts (each one justified; everything else is a gesture with the hands apart or at a distance):**
1. The cash note: a YOUNG pinch hand-over into the SECOND palm, f1–150. Camera on the hand side; the fist closes round the note.
2. The cop's cap: SECOND's right fist on the brim, flung up at f760–790.
3. The thumbs-down card: WOMAN lifts one from an open crate (fist round a stick handle) at f2085. The 3 extras' cards are pre-posed fists, low detail.
4. MAIN has **zero contacts**: every mime act uses invisible props (wheel, box, hat). That is the genre, and it is the safest choice.

**The mayor never hands anything over.** He points, gestures, and opens his arms to the crate.
| Asset | Source (free first; Tripo: none, cast only) |
|---|---|
| Façades, balconies, awnings | Sketchfab CC0/CC-BY "colonial building" / "spanish house" kits, or procedural boxes with bevels + Poly Haven plaster, brick and wood textures; awnings = cloth-shaped meshes (no sim) |
| Yellow taxi (hero, door and window separate) + 1 blue hatchback | Quaternius Cars (CC0) restyled glossy; procedural DA KRAS FILMS door decal + a roof "TAXI" sign |
| Traffic light, bollards, street lamp, bunting, planters | Poly Haven / Kenney CC0, emission on the lamps |
| Police caps ×2,000 | one procedural cap mesh (≈1.5k tris), Geometry Nodes instance-on-points with baked falling transforms (no rigid-body sim) |
| Banknote, ticket pad, cards + crate, beret | procedural (green note texture with no real currency design, a thumbs-down pictogram) |
| Chart | procedural: the 6 zebra stripes extruded as bars + an emissive frame and "TRAFFIC DEATHS" text |
| Extras | Quaternius Ultimate Modular Characters (CC0) |
| HDRI | Poly Haven CC0 clear-day HDRI, graded to the sky hex targets |
**Logo:** the DA KRAS FILMS taxi-door decal is in focus f1–110 (1.8 s) and again as the taxi speeds through S12, f2200–2300 (1.7 s).
**Caption band:** y 55–72%. Faces and hands stay in the top 55%, or sit low under the band in macros. The crosswalk/chart bars fill the band area in S13, with the bar tops above it.

## E. Shot table (VO-locked; ★ = close-up frames of hand, prop or face)
Each framing is 0.5–1.2 s; whips are 8–10 f with motion blur. Face keys by name. "Peak" = 1.3× for 12–22 f. Blink every 2–4 s, carrying changes. Eyes lead head turns by 6–8 f.
| # | Frames · VO | Framings (lens · move) | Action + face | Chars | Props | Device | SFX (visible source @frame) | ★ |
|---|---|---|---|---|---|---|---|---|
| S1 | 1–119 · "Drivers in the city had learned" | f1–60 macro 50 mm f/2, slow push along the taxi door: the note sliding out of the window, logo decal below. f60–119 arc up and out to a 35 mm 3/4 medium: the taxi stopped at the zebra, the cop leaning at the window, awnings and the traffic light behind | YOUNG's pinch slides the note; SECOND's open palm rises in (f30). SECOND: sly smile_L, brows_up (f90), blink f105 | YOUNG, SECOND | note, taxi | D2 lime rim on the note f1–40 | note paper slide f1; idle engine bed f1 (taxi visible); palm cloth rustle f30; camera whoosh f60 | 60 |
| S2 | 120–246 · "that if they handed a traffic officer some money," | f120–158 macro 85 mm: the note enters the palm and the fist closes (f140). f158–205 whip up (8 f) to SECOND's face CU (cap + aviators fully in frame), slow arc. f205–246 macro: the fist tucks the note into his shirt pocket, push in | Face: smile → greedy peak f165 (smile 1.3×, brows_up) → glance left-right (eyes lead) f185 → blink f200 | YOUNG, SECOND | note, cap | **D3 lime glow on the note f205–240 ("money")**; D2 cyan rim on his cap f158–175 ("officer") | paper crinkle f140; whoosh f150; pocket flap f225 | 126 |
| S3 | 247–373 · "they could often avoid punishment." | f247–299 50 mm through the taxi window: YOUNG's face MCU, smug. f299–330 whip (10 f) across the street to **MAIN on the opposite corner**, white face CU (full head + beret). f330–373 slow push on MAIN | YOUNG: smirk + wink f270, blink f290. SECOND's hand waves the taxi on (in BG of f247–299, out of focus). MAIN: eyes_wide + vis_O **shock peak f305–325** ("punishment") → brows_down + frown f340 → "tsk" finger wag (right index, hand at shoulder height, apart from the body) f345–373 | YOUNG, SECOND (BG), MAIN | ticket pad on SECOND's belt | D2 red rim on the unused ticket pad f290–320 ("punishment") | handbrake release f280; taxi pulls off f292; whoosh f299; glove creak on the wag f346 | 126 |
| S4 | 374–692 · "The corruption became so widespread that the mayor decided normal enforcement wasn't working." | f374–440 OTS behind MAIN's striped shoulder (FG, f/2 blur), 35 mm: across the street a second taxi window, another note into SECOND's palm. f440–506 crane up and pull back over the awnings to a high 3/4 view of the rooftop grid (no empty sky: domes, tiles, cables). f506–552 whip down to the city-hall balcony: OLDER mayor MCU. f552–609 macro: a ticket pad lying on a taxi bonnet, untouched, a note tucked in its cover. f609–692 mayor face CU, push | **Red pins pop over every intersection** f445–500 ("widespread" f440). Mayor: brows_down (f520) → head shake f560 (eyes lead) → blink f600 → **disgust peak f640–660** ("working", frown 1.3× + brows_angry) → "no" thumbs-down gesture to the lens f650–692 (one hand, stroke 8 f, hold with drift) | MAIN (OTS), SECOND, OLDER | note, ticket pad | **D7 red pins + red pulse rings over the city f445–500**; D8 lime ring on the mayor f506–520 ("mayor"); D2 red rim on the pad f560–600 ("enforcement") | paper slip f400; pin pops f445–500 (on-screen pins, soft ticks); whoosh f440, f506; balcony rail creak f515; jacket rustle f650 | 220 |
| S5 | 693–918 · "So he fired almost 2,000 traffic officers." | f693–727 50 mm low angle on the mayor: a point-off-right stroke at "fired" (f727). f727–790 whip (8 f) to SECOND MCU on the zebra: shock, then he rips off the cap and flings it up. f790–870 the camera tilts up after the cap, and **the sky fills with caps** raining down; wide 24 mm with the façades framing, D6 counter. f870–918 tilt down to MAIN's face CU, caps tumbling past (FG blur); he looks up | SECOND: eyes_wide peak f735–755, jaw drop vis_O, then angry frown f765, cap fling f760–790 (fist on the brim). Caps (GN instances, baked) fall in waves, piling up on the crosswalk. MAIN: brows_up + mouth O (f880), eyes track the caps, blink f905 | OLDER, SECOND, MAIN | cap, 2,000 caps | **D6 lime counter "0 → ≈2,000" f768–830 ("2,000"), held to f870**; D3 lime glow staggered on the pile f843–870 ("officers") | arm whoosh on the point f720; cloth flap f765; cap whoosh f785; cap patter on cobbles f800–918 (layered, ducked under the VO); counter ticks f768–830; camera whoosh f727, f870 | 160 |
| S6 | 919–1092 · "Then he tried something completely different." | f919–968 50 mm mayor MCU in a slow arc, caps settling on the balcony rail. f968–1021 macro of the mayor's face: the idea. f1021–1092 whip down (10 f) along his eyeline to MAIN on the corner doing the invisible-box routine, 35 mm medium, then an arc | Mayor: frown → eyes dart (f940) → blink f960 carries it to brows_up + smile → **idea peak f981–1000** ("completely"), index finger up (gesture, f985) → points down at the street f1021. MAIN: palms flat on an invisible wall (hands apart, 5 cm "air" planes), slides along it, beret tilt f1060 | OLDER, MAIN | — | D8 lime ring snaps round MAIN f1021–1040 ("different") | mayor's hand tap on the balcony rail f930; whoosh f1021; glove squeak on the invisible wall f1040, f1070 (MAIN's hands visible); shoe scuff f1080 | 150 |
| S7 | 1093–1195 · "He hired Mimes." | f1093–1116 OTS behind the mayor on the balcony, 35 mm: he points at MAIN below. f1116–1160 MAIN cartwheels/somersaults into the intersection: 24 mm low wide **tracking with him**, motion blur. f1160–1195 push to MAIN, landing pose, arms wide | Mayor: point stroke f1093–1101. MAIN: eyes_wide → **delight peak f1105–1120** (smile 1.3× + brows_up), then the mocap front handspring / cartwheel (Mixamo "Cartwheel" / "Front Flip"), landing "ta-da", wink f1180 | OLDER, MAIN (+ optional 2 far mime silhouettes) | caps on the ground (kicked aside by the landing) | **D2 lime outline on MAIN f1116–1150 ("Mimes")** | landing thump f1160; glove slap on the cobbles f1135 (hands planted, visible); caps scattered f1162; whoosh f1116 | 102 |
| S8 | 1196–1380 · "Instead of giving tickets, the performers would stand in the street" | f1196–1247 macro 50 mm: a cop's ticket pad lies in the cap pile; a red X draws over it. f1247–1316 arc 35 mm on MAIN MCU → medium: he bows to the street, then takes a statue pose. f1316–1380 low 24 mm wide from kerb height: MAIN stands on the zebra under the traffic light, a palm up "stop"; the taxi brakes to a halt in front of him (f1352 "street") | MAIN: smile → proud brows_up f1285 ("performers") → blink f1300 → stern "stop" face f1330 (brows_down, lips pressed), palm-to-lens "stop" stroke f1320–1328 held with drift | MAIN, YOUNG (in the taxi, BG) | ticket pad, caps, taxi, traffic light | **D7 red X over the ticket pad f1225–1247 ("tickets")**; D2 cyan rim on the traffic light f1340–1370 (it turns red) | pad settles in the caps f1200; whoosh f1247; shoe squeak f1300; tyre squeal + brake f1345 (taxi visible); traffic-light relay click f1340 (light visible) | 140 |
| S9 | 1381–1561 · "and publicly imitate dangerous drivers and jaywalkers." | f1381–1445 50 mm through the windscreen: YOUNG leaning on the horn, road-rage face, MAIN blurred beyond. f1445–1500 rack focus to MAIN: he mirrors him exactly, with an invisible wheel and an invisible horn. f1500–1561 whip right (8 f) to the kerb: WOMAN steps off mid-block, head down, ignoring the zebra; MAIN tiptoes behind her, copying her stride (35 mm tracking, both full body) | YOUNG: angry frown + vis_A shout peak f1400–1420, honk palm. MAIN: **identical angry face, 1.4× caricature f1450–1470** ("imitate" f1406 → "dangerous" f1445), bounces in his seat-pose, blink f1490. WOMAN: neutral, unaware (blink f1530). MAIN: sly smile f1530 | YOUNG, MAIN, WOMAN | taxi | D8 lime ring on YOUNG's horn hand f1406–1430 ("imitate"); **D7 red dotted path of her line outside the zebra f1520–1561 ("jaywalkers")** | horn f1395, f1412 (YOUNG's palm on the horn, visible); MAIN's slapping "horn" = silent (invisible prop, no SFX); whoosh f1500; footsteps (hers + his tiptoes) f1505–1561 | 120 |
| S10 | 1562–1681 · "If someone behaved badly, the Mimes" | f1562–1623 35 mm 3/4 medium: WOMAN weaves out in front of the blue hatchback, which brakes; she waves it off without looking. f1623–1681 whip (8 f) to MAIN face CU: narrowed eyes, wicked grin, push in | WOMAN: careless smirk f1600, flick-off hand (no contact) f1610. MAIN: brows_down + smile_L **"plan" peak f1640–1660** ("badly" f1623), blink f1665, cracks his gloved knuckles (hands apart, finger curl) f1670 | WOMAN, MAIN, (hatchback driver hidden by the windscreen glare) | hatchback | D2 red rim on WOMAN f1597–1625 ("someone behaved badly") | brakes + short tyre chirp f1580 (car visible); her sneaker steps f1565–1620; whoosh f1623; glove creak f1670 | 60 |
| S11 | 1682–2015 · "would exaggerate the exact thing they had done and embarrass them in front of everyone nearby." | f1682–1751 24 mm tracking side-on, both full body: MAIN exaggerates her walk ×2 (huge strides, nose up, wave-off arm). f1751–1802 locked framing (slow drift) with her in FG left and him behind matching pose (the "exact" match). f1802–1854 whip to WOMAN face CU: she turns and sees him. f1854–1896 macro of her face: blush. f1896–2015 pull back to a 35 mm medium-wide: 4–6 defocused bystanders on the pavement laughing, YOUNG laughing in the taxi; she walks back to the zebra; MAIN gestures "this way" and gives a polite bow | MAIN: **exaggerate peak f1709–1730** (brows_up 1.4×, chin up, pursed lips). Pose match f1759–1790 (same arm/leg phase). WOMAN: eyes_wide peak f1812–1830 → **embarrassed peak f1856–1876** (brows_sad + smile_L cringe + red-cheek material ramp), hand stops 3 cm before her mouth (hand-to-mouth gesture, no contact) f1860–1890 → sheepish smile f1930. MAIN: blink f1800, f1960; presenting palm f1960–1990 | MAIN, WOMAN, YOUNG (BG), 4–6 extras (BG) | zebra | **D7 cyan "ghost trail" ribbons linking the matching hands/feet f1759–1790 ("exact")**; D2 lime rim on the zebra f1990–2015 (where she goes) | exaggerated stomp footsteps f1690–1750 (his, synced to each footfall); her steps f1690–1750; whoosh f1802; laughter from the visible bystanders f1917–1990 (low, ducked); taxi window hand slap f1930 (YOUNG's palm on the door) | 100 |
| S12 | 2016–2376 · "The mayor also gave residents thumbs down signs, so ordinary people could shame reckless drivers themselves." | f2016–2066 35 mm arc: the mayor at a folding table on the plaza beside an open crate, with an open-arms "take one" gesture. f2066–2130 macro: the crate full of thumbs-down cards; WOMAN's hand lifts one out (f2085). f2130–2198 pull back to a medium: WOMAN + 3 extras on the kerb, cards lowered, MAIN at the end of the line. f2198–2258 whip (8 f) down the street: the **same yellow taxi** speeding at them, low 24 mm, motion streaks, logo decal readable. f2258–2376 reverse 35 mm from behind the taxi's rear quarter: all cards snap up together (f2299 "themselves"), MAIN gives a thumbs-down with his bare glove; push into YOUNG's face CU in the window: shame, he slows | Mayor: warm smile, brows_up f2025, open arms f2040–2066 (hands apart). WOMAN: determined grin f2150. YOUNG: grin → **mortified peak f2310–2330** (brows_sad + frown + eyes_wide), sinks in the seat f2340, blink f2350 | OLDER, WOMAN, 3 extras, MAIN, YOUNG | crate + cards, taxi | **D3 lime glow staggered on the cards f2085–2130 ("thumbs down signs")**; **D2 red rim on the taxi f2258–2290 ("reckless")** | crate lid creak f2030 (lid already open, settling); card slide out of the crate f2088; cloth rustles as cards rise f2299–2306 (several, staggered 2 f); taxi engine roar + doppler f2198–2258; braking f2340; whoosh f2198 | 180 |
| S13 | 2377–2700 · "And after the campaign began, traffic deaths reportedly dropped by more than half." + tail | f2377–2470 crane up and pull back, 24 mm: the plaza in order (the taxi stopped at the zebra, WOMAN crossing on the stripes, MAIN directing with big mime arms, the traffic light green → red). f2470–2546 the camera dips to the zebra: **the 6 white stripes rise into 3D bars** with an emissive frame and "TRAFFIC DEATHS". f2546–2640 macro 35 mm on the bars: the tallest bar sinks to under half as MAIN mimes pressing it down (gloves 5 cm above the top, never touching). D6 readout. f2640–2700 push to MAIN MCU: a deep bow to the lens with an invisible-hat tip, then the palm sweeps right→left across the lower-middle frame (loop to f1) | MAIN: proud → effort face pressing f2560–2600 (brows_down, lips pressed, vis_M) → **triumph peak f2619–2639** ("half": smile 1.4× + brows_up) → bow f2645–2680 → wink + blink f2690. WOMAN crossing in BG, smiling. Never static: camera push + MAIN motion to f2700 | MAIN, WOMAN (BG), YOUNG (in the taxi, BG) | zebra-bars chart, taxi, traffic light | **D6 "TRAFFIC DEATHS" bar chart f2481–2640 ("traffic deaths" f2481), lime "−50%+" readout f2600–2700 ("more than half")**, tiny "reportedly" tag f2517–2700 | traffic light click f2420; stripe-bar rise (stone grind, the bars visible) f2481–2520; bar sink hydraulic hum f2546–2619; readout tick f2600; glove "air" squeak on the press f2560; cloth rustle on the bow f2645; whoosh f2470, f2640 | 130 |
**★ total ≈ 1,674 / 2,700 = 62% close-ups** (target ≥45%). Framings: 51 over 45 s → mean 0.88 s. Longest framing: S5 hat-rain wide f790–870 = 80 f (1.33 s, in motion).

### Build order (rigs may arrive late)
1. **Set, sky, grade, taxi + logo, caps GN, crate, chart** (no rigs).
2. **MAIN-only shots first:** S6b, S7b/c, S8, S10b, S13 (with WOMAN/YOUNG BG added later), S5d, S3b.
3. SECOND (S1–S5), then OLDER (S4–S7, S12), then YOUNG (S1, S3, S9, S12), then WOMAN (S9–S13).
4. Hand macros (S1/S2 note, S12 card) last, with bone-by-bone finger posing and a per-frame contact check.

## F. Build notes
- **Hands:** contacts only at the note, the cap and the card (§D). MAIN's mime work uses invisible props with the hands apart and visible (never crossed). The hand-vs-hand and hand-vs-torso checks must give 0 hits. No crossed arms anywhere (S6's "invisible wall" uses palms forward, apart).
- **Caps:** one GN system with baked fall paths (a noise-driven drop plus a spin, landing frames pre-solved on a ground plane). About 2,000 instances, but only about 300 visible per frame; the pile is a static instance set revealed with hide_render keyframes on falling-wave groups. No rigid-body sim.
- **Mime somersault:** Mixamo "Cartwheel" / "Front Flip" retargeted to the MAIN rig, foot-locked on landing; the beret stays a head-bone child (no physics).
- **Chart:** the stripes are 6 separate meshes. At f2470 their scale_z rises from 0.01 to the bar heights; the tallest bar animates down to 45% by f2619. Emissive frame, text in Spanish-neutral English "TRAFFIC DEATHS", no numbers or years.
- **Render:** 64 spp + denoise, motion blur 0.5, DOF on ≥75% of frames, Fog Glow on emissive devices only; target ≤90 s/frame on the 4-core box. Measure on f1, f830 (cap rain), f2300 and f2700 first.
- **Gates:** style_check PASS, NL-K numbers, clip_scan, limb_check, body_prop_cross = 0, frustum near-object check (taxi window S3/S9), F1–F13, preview watched start to finish.

## G. Audit
### Pass 1 (draft)
| Test | Result | Note |
|---|---|---|
| MUTE | PASS | Note, hats, somersault, mirror, cards and chart read without sound |
| CLARITY | FAIL | Draft S4 had a 1.8 s rooftop drone with nothing to read ("widespread"), an F12 risk |
| CONTINUITY | FAIL | In the draft the jaywalker in S9 and the card-holder in S12 were different women (two faces for one person); the taxi colour differed between S1 and S12 |
| PERFORMANCE | FAIL | Draft S8 held MAIN in a 2.3 s statue pose (an F2/F10 hold); draft S4 mayor had one key for 1.2 s |
| PAYOFF / REWATCH | PASS / PASS | The taxi is bribe → mirror → shamed; the zebra is the crime scene → the stage → the chart; the cap toss → the hat tip |
| PRODUCTION | FAIL | Draft S5 used rigid-body sim for 2,000 caps (render budget); draft S12 had the mayor hand a card to each resident (4 hand-overs) |
| MAIN rule | FAIL | Draft had MAIN first on screen at f1021 (23% of the way in), share ~38% |
| Side gags | FAIL | Draft S11 had a dog copying MAIN (a competing gag) |
| Studio gates | FAIL | Draft S6 used a finger-snap SFX with no snap shown; logo only on a background sign, out of focus |
| F1 / F2 / F3 / F4 | PASS / FAIL / PASS / PASS | F2: S8 statue hold |
| F5–F9 (grade) | RISK | White mime face and white caps can clip highlights (>0.6%) |
| F10 / F11 / F12 / F13 | FAIL / PASS / FAIL / PASS | S4 mayor hold; S4 empty drone |
### Revisions
1. S4: the rooftop view gets **red D7 pins popping on every intersection** (a subject in every frame); the rise is 66 f, not 108.
2. WOMAN plays both the jaywalker and the card-holder: the shamed jaywalker who later shames the reckless driver, a single honest arc inside the narrated beat. The same yellow taxi (and decal) is used in S1, S3, S8, S9 and S12.
3. S8: the statue becomes bow → statue (0.5 s) → "stop" palm stroke + taxi brakes. S4: the mayor gets shake → blink → disgust peak → thumbs-down.
4. Caps: a baked GN instance system (§F). S12: the cards sit in an open crate, residents take their own (1 hero grip), and the mayor gestures with open arms.
5. MAIN enters at f299 as the street mime witnessing the bribe (S3b), returns as the OTS witness (S4a) and in the hat rain (S5d): share ≈ 50%.
6. Dog cut. The S11 background is only bystanders reacting with laughter ("everyone nearby").
7. Finger snap removed; the logo moved to the in-focus taxi door decal (f1–110, f2200–2300).
8. Grade: mime face texture albedo ≤0.80, caps albedo 0.75 (off-white), highlight compression via AgX; check clipping on f880 and f1170.
### Pass 2 (revised plan above)
| Test | Result | Note |
|---|---|---|
| MUTE / CLARITY / PREDICTABILITY | PASS / PASS / PASS | One hero subject per framing; each beat changes subject or scale |
| CONTINUITY | PASS | One face per role (WOMAN's arc is continuous); taxi, caps and pile tracked per frame |
| PERFORMANCE | PASS | Faces in ~65% of frames, ≥2 key changes/s, 13 caricature peaks (f165, 305, 640, 735, 981, 1105, 1450, 1640, 1709, 1856, 2310, 2619 + 1400), blinks every 2–4 s |
| PAYOFF / REWATCH / ORIGINALITY | PASS / PASS / PASS | Zebra-to-chart and taxi arc are ours; no reference shots copied |
| PRODUCTION | PASS (risks below) | One set, 5 rigs (max 3 in any close or medium shot), 3 hero grips, no sims, no Tripo spend |
| MAIN rule | PASS | MAIN = the mime (lead), ≈50% screen share, honestly present from 5 s |
| Side gags | PASS | None. Extras appear only on "everyone nearby" and "ordinary people" |
| Client faults (LESSONS_LEARNED) | PASS | Bright f1 (sunlit macro, hand mid-action); hands staged on the camera side; no crossed arms; no camera in meshes (taxi window clearance ≥20 cm); no floating props (caps land on the ground plane, the crate sits on the table); full heads in CUs; no mirrored text (decal and chart text checked in-camera); visible-source SFX only (no snap, no siren, no whistle); bright active ending; logo ≥1.5 s ×2; facts match the sources |
| NEG | PASS | No framing >1.35 s; caps read as a named object (caps), not clutter; devices on every named noun; ending in motion |
| F1 mean 0.88 s · F2 max 1.33 s · F3/F4 | PASS | Pushes in S2, S4, S10, S12, S13 |
| F5–F9 | PASS (verify on renders) | AgX Punchy 50%, luma 90–120, white-face clipping check |
| F10 · F11 · F12 · F13 | PASS | Devices: D2/D3/D6/D7/D8 on note, cap, pad, mayor, pins, MAIN, X, horn, path, WOMAN, trail, cards, taxi, chart; last 1 s is a bow + palm sweep |
| NL-H | PASS | Longest device gap: f1150→1225 = 1.25 s; one device at a time |
| NL-S | PARTIAL (deliberate) | ≥3 depth layers everywhere, dense façades, but only 4–6 defocused extras in S11/S12 (the brief caps crowds on a 4-core CPU) |
**Result: PASS. Ready for build.**

## H. Risks and simplest fallback
| Risk | Shot | Fallback |
|---|---|---|
| Note hand-over fingers clip | S1/S2 | Macro from the palm side; the fist closes over the note with the note's far end visible. If it still clips, cut at f140 to the closed fist (note corner sticking out) |
| Cap fling grip/arm through the cap | S5b | Frame chest-up from his right side; the cap leaves the frame top on f775 and the instanced rain takes over |
| 2,000 caps too slow to render | S5c | Drop to about 400 instances in the visible frustum + 2 alpha-card layers of distant caps; the counter carries "2,000" |
| Somersault retarget breaks (feet slide, beret clips) | S7b | Use a Mixamo "Jump + spin" with foot lock, or whip-blur through the mid-air frames (8 f) and land on "ta-da" |
| Rigs late (SECOND/OLDER/YOUNG/WOMAN) | all | Build MAIN shots first (build order above); if a rig misses the deadline, stage the late character from behind or in OTS (silhouette + costume), never as a frozen T-pose |
| Exact pose match fails | S11b | Offset MAIN 3 f behind WOMAN (a "delayed echo" still reads as a copy); the D7 ribbons sell the match |
| Card-raise hands intersect bodies | S12e | Cards raised on straight arms at shoulder width, the 3 extras pre-posed and fixed; per-frame check |
| White face / caps clip | S5–S13 | Albedo cap 0.80, AgX; re-measure p98 ≤220 |
| Chart reads as a fake statistic | S13 | No numbers or years; "reportedly" tag kept on screen to the end |
| MAIN–taxi window camera proximity | S3a, S9a | The camera stays outside the glass plane (≥20 cm), the glass is removed, the frame edge acts as the occluder |
