# WTF-015 "The Voices That Found Her Brain Tumor": Production Plan (FAST)
**AUDIT VERDICT: PASS (pass 2).** Pass 1 had 6 FAILs, all fixed below. Buildable in 6 sets with 3 rigs. Open risks are at the end.
VO: `blender/director/vo/WTF-015_VO.mp3`, 44.51 s. **Timings come from `blender/WTF-015_v201/timing/WTF-015_VO.words.json`**
(VO speech runs 0.00–44.20 s). The words.json has **no entry for "Goodbye."**: it falls in the 41.64–43.14 gap, estimated at
~41.9–42.6 s, so check by ear. Film = **0–46.5 s, frames 1–2790 @60 fps**, with the end card from 44.4 s.
Folder `blender/WTF-015_v201`, branch `claude/wtf-015-v201`.

## Phase A: research and comprehension
- **Source case:** I. O. Azuonye, "A difficult case: Diagnosis made by hallucinatory voices", *BMJ* 1997;315:1685
  ([BMJ](https://www.bmj.com/content/315/7123/1685)); coverage by [Live Science](https://www.livescience.com/health/diagnostic-dilemma-a-woman-heard-voices-telling-her-she-had-a-brain-tumor-and-scans-confirmed-she-did)
  and [Irish Times](https://www.irishtimes.com/news/voices-told-woman-she-had-brain-tumour-1.138853).
  - A London woman heard a voice while reading. It reassured her ("don't be frightened"). She was diagnosed with functional
    hallucinatory psychosis, given **thioridazine** plus counselling, and the voices stopped after about 2 weeks.
  - She was on holiday abroad when **two** voices returned and told her to go home. They gave an address, which turned out
    to be a hospital's brain-scanning (CT) department.
  - The scan found a **parafalcine meningioma** (benign, sitting between the two hemispheres near the midline). After it was
    removed she heard "We are pleased to have helped you. Goodbye." and never heard the voices again.
  - **Accuracy rules:** the script says "reportedly", so the film presents the story as told, with no supernatural look.
    Place the tumour as a **midline** glossy amber shape between the hemispheres. Pill bottle: plain white with a green cap, no
    label text. Holiday location: a generic sunny seaside abroad (the source does not name a country, so add no flags or
    landmarks). "England" is shown only as an abstract homeward arrow and a plane, with no map text.
- **The film needs:** WOMAN (lead), MAIN (husband, about 30% of screen time), OLDER (psychiatrist only); a reading corner, a
  psychiatrist's office, a hotel balcony, a road and car, a hospital entrance, an MRI room with a control-room screen, a
  recovery room, and the "voices" device.
- **Tone:** mysterious and warm, not horror. Bright throughout. The ending is gentle relief.

## Phase B: creative exploration
| Approach | Idea | Orig | Clarity | Ret | Feas | Notes |
|---|---|---|---|---|---|---|
| 1 Literal sets + orbs | Six bright sets linked by motivated moves; the voices are 1, then 2, small glowing orbs with sine ribbons | 3 | 5 | 4 | 5 | Clean, buildable, and the orbs give the eye a constant moving thread |
| 2 Inside-the-head | Camera lives inside a stylised glass head; the world plays on its "windows" | 5 | 3 | 4 | 2 | Too costly; weak husband role |
| 3 Radio-dial voices | Voices as a vintage radio waveform hovering by her ear | 4 | 4 | 3 | 4 | Reads as a gadget, not voices |
**Chosen: 1, borrowing 2's single idea of the hologram brain** (orbs project it in S5, and it is reused on the scan screen in S6).
Voice device spec: **soft emissive orbs (Ø 6 cm)**, orb A cyan-white and orb B warm gold, each with a thin sine ribbon that pulses
in amplitude with the VO. They float about 25 cm off her temple. No faces, no ghosts, no dark vignette. A bloom of 0.3 at most.

## Phase C: narrative architecture
- **Hook (0–2 s):** a bright sunlit window. WOMAN reads, the book cover reads **DA KRAS FILMS**, and a cyan orb pops into being
  beside her ear while her head snaps toward it. The camera is already pushing in.
- **Primary line:** voice arrives → pills make it vanish → two voices return → husband drives to the address → scan confirms → goodbye.
- **Secondary line:** none (client: no side stories). MAIN's arc *is* the narrated story: he moves from sceptical to believing.
- **Escalation:** 1 orb → 0 orbs → 2 orbs → orbs draw an arrow and a pin → orbs project a brain → the real scan matches the hologram.
- **Open question:** "Are the voices real?" It is answered at 31 s when the real scan matches the orbs' hologram.
- **Callbacks:** the amber dot in the hologram (S5) matches the amber dot on the scan (S6). The orbs leave through a window in
  S8, echoing the window in S1. The **loop:** the end pull-out shows a sunlit window like frame 1.

## Phase D: shot plan (one continuous camera; angle or framing change about every 1 s)
Compact fields per beat: VO in/out · set · cast · action and performance · camera · transition out · named-word outline ·
SFX (visible sources only, frame-synced at build) · caption and logo · risk and fallback. Captions sit in the mid-lower band, so
keep faces and key props in the upper 60% of frame.

**B1 · 0.0–5.78 s (f1–347) · S1 "She was reading a book … not to be frightened."**
- Set 1: reading corner by a big bright window, with a bookshelf, plants and a teal wall. Aqua sky with no clouds outside.
  WOMAN **stands** at the window (no chair, so the seating risk is gone).
- Action: the open book rests on her flat left palm (support, no finger wrap). Book cover: "DA KRAS FILMS" in gold, readable
  0.0–2.2 s. At 1.5 s ("suddenly") the cyan orb A pops in by her right ear and she startles (head turn, shoulders up). On "not to be
  frightened" the orb's ribbon softens and slows, and she lowers her shoulders, wary.
- Camera: frame 1 starts as an MCU 3/4 push-in. At 1.6 s a quick arc to her ear side holds orb and face in a two-shot. At 3.0 s
  a slow orbit to the window side. At 4.5 s a CU of her eyes tracking the orb.
- Outlines: "book" (0.8 s) and "voice" (orb ring, 2.9 s).
- SFX: page flutter as the book settles (0.2 s), cloth rustle on the startle (1.6 s), book creak as her hand tightens (1.7 s).
  The orb gets no SFX.
- Risk: book clipping the palm. Fallback: the book lies on the window sill, she bends at the hips to read, and the logo goes on
  the sill-side cover.

**B2 · 6.56–11.22 s (f394–674) · S2 "Terrified, she visited a psychiatrist … disappeared."**
- Transition: a whip pan off the orb, matched to a whip into Set 2.
- Set 2: psychiatrist's office with a desk, bookshelf, diplomas (blank frames), a plant and a teal wall. OLDER **stands**
  behind the desk and WOMAN stands opposite. Nobody sits.
- Action: a pill bottle stands on the desk. OLDER points at it, then slides it 20 cm toward her with a **flat palm push**
  (palm contact only, no grip). She nods. On "disappeared" orb A shrinks to a spark and winks out (scale-down 0.4 s) and she
  exhales, smiling.
- Camera: 6.6 s wide-ish two-shot over the desk. 8.6 s CU of the bottle sliding (hand edge in frame). 9.6 s rise to her face.
  10.5 s CU of the orb vanishing by her ear.
- Outlines: "psychiatrist" (OLDER rim, 8.06 s), "medication" (bottle, 9.32 s).
- SFX: footsteps as she enters (6.7 s), bottle slide on wood (8.7 s), pills rattle as the bottle stops (9.1 s), cloth on her
  exhale (10.9 s).

**B3 · 11.88–18.1 s (f713–1086) · S3 "But while she was on vacation, two voices … return to England immediately."**
- Transition: a push through the office window, a light bloom, and a pull-out onto the balcony.
- Set 3: hotel balcony with a white rail, a sea view, a palm, bougainvillea and an aqua sky with no clouds. WOMAN and MAIN stand
  at the rail. MAIN rests his forearms on it (a forearm contact, which is easy to check).
- Action: on "two voices" orbs A (cyan) and B (gold) pop in on both sides of her head. She freezes, then turns to MAIN, who
  raises an eyebrow (sceptical). On "return to England" both ribbons stretch into one glowing arrow pointing away over the sea,
  and a small airliner crosses the sky in the same direction.
- Camera: 11.4 s high, wide reveal of the balcony. 12.6 s dolly to an MCU of both. 13.7 s arc around her to frame the two orbs.
  15.0 s over her shoulder onto MAIN's face. 16.4 s tilt up along the arrow to the plane.
- Outlines: "two voices" (both orbs, 13.72 s), "England" (the arrow tip, 17.2 s).
- SFX: wave wash below the balcony (11.5 s, low), MAIN's forearms on the rail (11.9 s), her cloth turn (15.0 s), jet pass
  (16.5–18.3 s).

**B4 · 18.86–24.68 s (f1132–1481) · S4 "They gave her an address … brain scanning department of a hospital."**
- Action, part 1: the orbs' ribbon draws a glowing **map-pin icon** (no text) in front of her (18.5–19.8 s). The pin flies off,
  the camera chases it in a whip down to the road, and the pin "lands" on the car's windscreen as a sticker-glow.
- Set 4a: a green English lane, hedges, a stone wall, trees and an aqua sky. The car (free Sketchfab or Poly Haven sedan, teal
  paint) drives past. The camera tracks alongside the **side windows**: MAIN at the wheel (hands below the window line), WOMAN
  in the passenger seat nearest camera, upper bodies only, with the doors hiding the seats. "DA KRAS FILMS" is on the driver
  door as a second logo read (20.2–21.8 s).
- Set 4b, 22.0 s: the car passes close to camera and its body wipes the lens. On the other side WOMAN and MAIN are already
  **walking** toward the hospital entrance (car parked behind them, so no exit animation is needed). The entrance sign shows an
  abstract **brain icon** (no text) and glass doors.
- Camera: 18.5 s CU of the pin forming. 19.8 s whip down. 20.2 s side track. 21.2 s push to the window and her worried face.
  22.0 s car wipe. 22.9 s low tracking shot behind them walking (on "brain scanning"). 23.9 s tilt up to the brain-icon sign.
- Outlines: "address" (pin, 19.48 s), "husband" (MAIN rim, 20.5 s), "brain scanning" (sign icon, 22.9 s), "hospital" (entrance, 24.28 s).
- SFX: car pass engine plus tyres (20.2–22.1 s), car whoosh past the lens (22.0 s), footsteps on paving (22.6 s onward), glass
  doors sliding (24.8 s).

**B5 · 25.14–27.4 s, held to 28.0 (f1509–1680) · S5 "The voices told her she had a brain tumor."**
- Set 4c: a bright hospital lobby just inside the doors, teal and white. The orbs circle her head once, then project a
  translucent **cyan hologram brain** between WOMAN and MAIN, with a small glossy **amber sphere at the midline**. MAIN leans
  back (his first moment of belief) and WOMAN touches nothing, hands at her chest.
- Camera: 25.0 s MCU of both. 26.0 s push into the hologram. 27.0 s orbit around it to find the amber dot.
- Outlines: "brain tumor" (amber sphere ring, 26.76 s).
- SFX: footsteps stopping (25.1 s), cloth as MAIN leans back (26.1 s). The hologram gets no SFX.

**B6 · 28.04–33.44 s, held to 34.0 (f1683–2040) · S6 "And despite showing no obvious physical symptoms … they actually found one."**
- Transition: a push through the hologram's amber dot, which grows to fill frame, then a pull-out into Set 5.
- Set 5: MRI room with a white glossy scanner, cyan accent lights and a control-room window. WOMAN is **already lying** on the
  patient table (pre-posed and checked, arms along her body) and gives a relaxed smile, which shows "no
  symptoms": she is calm and healthy-looking. The table slides into the bore.
- 30.9 s ("when doctors scanned"): camera rises and pushes through the control-room glass. MAIN stands at the screen. A greyscale scan turns cyan and the
  **same amber midline shape** lights up with an outline ring. MAIN's jaw drops, then he turns to the glass toward her.
- Camera: 28.1 s high 3/4 of the table. 29.3 s CU of her calm face ("no obvious physical symptoms"). 30.9 s rise to the glass. 31.9 s screen CU. 33.0 s reverse
  angle onto MAIN.
- Outlines: "scanned her brain" (scanner ring, 31.24 s), "found one" (amber shape, 32.88 s).
- SFX: table motor whir (29.0–30.4 s), scanner hum (30.4 s on, low), MAIN's footstep forward (33.1 s).
- Risk: the lying pose crossing the table. Run body_prop_cross. Fallback: a frame where the table is mostly in the bore, so only
  head and shoulders show.

**B7 · 34.08–39.66 s (f2045–2380) · S7 "After surgeons removed the tumor, she regained consciousness … one final time."**
- Transition: the screen fills the frame. The amber shape **lifts out of the scan as a clean glossy sphere, sparkles and
  dissolves** (stylised graphic, no surgery shown). The camera pulls back through the screen glow into Set 6.
- Set 6: recovery room with a bed, white sheets, a plant, a big window with an aqua sky and a teal wall. WOMAN lies under the
  blanket (head on pillow; the blanket hides any contact). MAIN **stands** at the bedside. Her eyes open (lid shape key, or a
  slow head turn if lids are unavailable), she smiles, MAIN leans in, relieved. On "one final time" orbs A and B fade in softly
  above the bed.
- Camera: 34.0 s screen pull-back. 35.3 s top-down drift over the bed. 36.2 s CU of her face as she wakes ("consciousness"). 37.2 s MCU of MAIN
  leaning in. 38.2 s tilt up to the orbs.
- Outlines: "surgeons removed the tumor" (the lifting sphere, 34.66 s), "voices" (orbs, 38.18 s).
- SFX: blanket rustle as she stirs (36.3 s), MAIN's cloth lean (37.3 s).

**B8 · 40.38–~42.6 s (f2423–2556; "Goodbye" not in the words.json, so check by ear) · S8 "We are pleased to have helped you. Goodbye."**
- Action: the orb ribbons write the quoted line as **in-scene glowing text** in the upper third above the bed:
  *We are pleased to have helped you. Goodbye.* It appears word by word on the VO and is real geometry or emission text in
  the scene, never mirrored. The VO caption band is **suppressed** for this sentence so the line is not shown twice. On
  "Goodbye" the orbs bob once and drift out through the open window.
- Camera: 39.7 s low 3/4 from the bed foot (WOMAN, MAIN and the text all in frame). 40.8 s slow orbit as the text completes.
  42.0 s follow the orbs to the window.
- Outlines: none (the text itself is the highlight).
- SFX: window curtain flutter as the orbs pass (42.6 s). Nothing else.

**B9 · 43.14–44.2 s plus END CARD to 46.5 s (f2589–2790) · S9 "She never heard them again." plus END CARD**
- Action: the text dissolves upward. WOMAN watches the empty window, smiles, and **waves** (free arm, no contact). MAIN puts
  one hand on the bed rail (rail contact only).
- Camera: 42.8 s over her shoulder to the window. 43.6 s pull-out through the window into the aqua sky, keeping the hospital
  facade, trees and the lit window in frame (not near-empty). The camera keeps drifting while the end card fades in at 44.4 s.
- End card (44.4–46.5 s): DA KRAS FILMS logo plus credits **only here**, over the moving shot, which she keeps waving into.
- SFX: blanket rustle on the wave (43.2 s), window frame whoosh on the pull-out (43.6 s).

**Logo reads:** book cover 0.0–2.2 s (2.2 s), car door 20.2–21.8 s (1.6 s), end card 44.4–46.5 s.
**Screen share:** MAIN is visible in about 14 s of 46.5 (B3, B4, B5, B6 screen, B7–B9), about 30%.

## Build notes (4-hour budget, 4 CPUs)
- **Assets:** characters are the existing cast_nl rigs only, with no Tripo spend. Everything else is free:
  - car: Sketchfab CC0 or CC-BY sedan, recoloured teal;
  - furniture, plants, rail and bed: Poly Haven or Kenney;
  - MRI scanner: procedural (torus bore plus box table, glossy white);
  - orbs, ribbons, hologram and pin: emission shaders with a sine-displaced curve;
  - sky: flat aqua gradient world, no HDRI clouds.
- **Sets** are shallow vignettes (back wall plus 2–3 dressing props) built only to the visible frustum. Sets 4a and 4b share
  one lane strip.
- **Render:** preview 540×960 30 fps at 48 to 64 samples with denoise. The orb emission is cheap. Target ≤40 s/frame at preview
  size. Split into 4 ranges per SPLIT RENDERING.
- **Checks:** style_check, clip_scan, limb_check, body_prop_cross (B2 palm push, B3 forearms, B6 table, B7 bed, B9 rail), and a
  full-res still from front, side and 3/4 for the lying poses.

## Phase E: audit
**Pass 1 (draft v0):**
| Test | Result | Reason |
|---|---|---|
| MUTE | PASS | The orb count (1 → 0 → 2) tells the story without sound |
| CLARITY | PASS | One subject per beat |
| PREDICTABILITY | PASS | The hologram-to-scan match is the turn |
| CONTINUITY | **FAIL** | OLDER was psychiatrist AND MRI doctor, so one face played two roles |
| PERFORMANCE | PASS | Reaction on every beat |
| PAYOFF | PASS | "Are they real?" resolved at 31 s; orbs exit |
| REWATCH | PASS | Amber dot already visible in S5 hologram; pin glow on windscreen; airliner direction matches arrow |
| PRODUCTION | **FAIL** | Psychiatrist seated at desk; car exit animation; surgery beat implied OR scene |
| Fault: seating | **FAIL** | desk chair (see above) |
| Fault: gore | **FAIL** | the OR beat risked surgical imagery |
| Fault: near-empty frame | **FAIL** | the end pull-out went to pure sky |
| Caption band | **FAIL** | the quote text collided with the VO caption band |
| NEG | PASS | no camera hold over 1 s; outlines planned on named words; no particle clutter |
| ORIGINALITY | PASS | the orb device is our own; no DCU (client rule) |

**Fixes:**
- OLDER plays the psychiatrist only; MAIN watches the MRI screen.
- Everyone stands in Set 2.
- A car lens wipe replaces getting out of the car.
- The OR is replaced by a graphic lift-out on the scan.
- The end pull-out keeps the facade, trees and window in frame.
- The quote goes in the upper third with the VO caption suppressed for that sentence.

**Pass 2 (this plan):** all tests and fault gates PASS.
- Hands: only a palm support, a palm push, forearms on a rail, a bed rail and a free wave.
- No kneeling; the only lying poses are pre-posed.
- No holds over 2 s; no static ending (she waves into the end card); credits only on the end card.
- No side gags. Every SFX has a visible source.
- The sky is aqua with no clouds. Outlines appear only on named words.
- Facts match the BMJ report: meningioma at the midline, pills, two voices, the address, the quote.

## Open risks
1. **"Goodbye" is missing from the words.json** (gap 41.64–43.14 s). Confirm its frame by ear before keying the last word of the B8 text and the orb exit.
2. Tripo face rig: the B7 eye-open needs eyelid shape keys. Fallback: a slow head turn and smile.
3. The B6 lying pose and B7 bed must pass body_prop_cross; otherwise use the table-in-bore fallback.
4. Car glass: use simple transparent glass with no refraction depth, or the interior goes dark. Keep the car interior lit by an
   area light.
5. Orb bloom must not push style_check highlights over the limit; cap the emission strength.
