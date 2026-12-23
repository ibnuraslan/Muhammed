# WTF-004 "A Seed Actually Sprouted Inside His Eye": Final Animation Production Plan
Director plan, Dec 23 2026. FAST track: the build and render must fit inside about 4 h, so every choice below favours reused assets and simple rigs.
VO: `blender/director/vo/WTF-004_VO.mp3`, 32.7 s, so 1962 frames at 60 fps (frame = round(t*60)+1).
Status: **PASSED audit (pass 2)**. Build sessions follow this plan; LESSONS_LEARNED checks still apply.

## VO timing (measured)
faster-whisper is not installed in this container (`/opt/venv/whisper` is missing), so the phrase boundaries come from
ffmpeg `silencedetect` (−35 dB, 0.18 s). Words inside a phrase are interpolated by syllable count.
**Retime ±0.15 s against the waveform during the build.**

| Phrase | Start–end (s) | Key word estimates (s) |
|---|---|---|
| "A tree branch struck his eye while he was fishing," | 0.00–2.33 | branch 0.35, struck 0.65, eye 1.05, fishing 1.85 |
| "so he rinsed it with water," | 2.74–4.22 | rinsed 3.05, water 3.85 |
| "removed a small piece of bark," | 4.47–5.90 | bark 5.55 |
| "and thought nothing more of it." | 6.10–7.29 | nothing 6.55 |
| "But over the next four months, he started waking up with severe headaches, and his vision eventually deteriorated to the point where he was seeing everything twice." | 7.92–16.41 | four months 8.9–9.6, waking 10.3, headaches 11.5, vision 12.4, deteriorated 13.4, twice 16.1 |
| "When a doctor finally examined his eye," | 16.94–18.95 | doctor 17.4, eye 18.7 |
| "she discovered a tiny seed lodged beneath his eyelid." | 19.19–22.29 | seed 20.4, eyelid 21.8 |
| "The moisture inside his eye had allowed the seed to germinate," | 22.84–25.77 | moisture 23.2, seed 24.7, germinate 25.3 |
| "and when the doctor removed it with a needle," | 26.01–28.03 | removed 26.9, needle 27.6 |
| "it had already grown a three-millimeter root into the tissue covering his eyeball." | 28.21–32.46 | three-millimeter 29.2–30.0, root 30.2, tissue 31.0, eyeball 32.1 |

## Phase A: research & comprehension
- **Case:** Maxim Sleptsov, 42, Yakutsk (Sakha/Yakutia, Siberia), reported 2018. A branch hit his **left** eye on a
  fishing and berry trip (Abyysky district). He had headaches and worsening sight for about 4 months. Ophthalmologist
  **Elizaveta Karpova** (female, which matches the VO's "she") found a germinated seed in the conjunctiva and removed it
  with an injection needle under local anaesthetic. The root of about 3 mm had grown into the conjunctiva, the clear
  membrane covering the white of the eye and lining the eyelid. Sources:
  [IBTimes UK 1](https://www.ibtimes.co.uk/germinating-seed-removed-siberian-mans-eye-1829259),
  [IBTimes UK 2](https://www.ibtimes.co.uk/man-suffers-months-severe-migraines-vision-loss-before-finding-out-plant-grew-his-eye-1829260).
- **Accuracy rules for the build:**
  - The **left** eye is struck and treated throughout.
  - The seed sits on the inner surface of the upper lid and the conjunctiva, **not inside the eyeball**, so the root
    grows into the thin clear "tissue covering", never into the iris or cornea.
  - The press does not confirm "double vision". The VO says it, so we show it, but only as a stylised POV effect.
  - Show a local anaesthetic drop before the needle. It is one dropper beat and adds no caption.
- **Assets:**
  - Reuse the C25 CantBlink v201 clinic set, slit lamp, eye chart and procedural hero eye macro (everting lid rig).
  - MAIN and WOMAN rigs, with a white coat overlay on WOMAN.
  - Riverbank: grass with Poly Haven ground textures, a water plane with a procedural ripple normal, a wooden jetty
    (Kenney or procedural planks), a leafy branch (Poly Haven tree branch or a procedural leaf card), a fishing rod
    (procedural cylinder taper, line and bobber) and a clear plastic water bottle (procedural).
  - Bedroom: bed, duvet, pillow, bedside lamp and a tear-off calendar, all procedural.
  - Seed: a procedural lens/teardrop with a brown-ochre noise texture, a white root curve, a green cotyledon tip.
  - Needle and syringe (procedural), a steel tray, a translucent mm ruler (emission ticks).
  - **No Tripo** needed.

## Phase B: creative exploration
| # | Approach | Hook | Buildability (4 h) | Score /10 |
|---|---|---|---|---|
| 1 | Literal chronology: river, bed, clinic, macro | Branch whip to the face | High (reused sets) | 7 |
| 2 | "Follow the seed": the camera keeps finding the same tiny seed from branch to eyelid to needle | The seed is planted on frame 1, so the payoff reads as "I saw it!" | High with a light layer on top of #1 | 8 |
| 3 | Anatomy cutaway explainer (layered eye diagram) | Weak, opens on a diagram (fails VI-136) | Medium | 5 |

**Pick: #1 carried by #2.** The chronology stays exactly on the VO. The seed is the visual thread: it shakes loose from
the branch in S1, is glimpsed slipping under the lid in S3 and is paid off in S10 to S13. The thread adds no side story; it is the narrated object itself.

## Phase C: visual narrative architecture
- **Hook (0–1.1 s):** frame 1 is MAIN's face, bright, mid back-cast on a sunlit jetty. The rod tip snags a leafy branch
  that whips back across his left eye on "struck". A tiny seed pops off the branch and spins toward the lens.
- **Primary line:** injury → shrug-off → 4 months of headaches and failing sight → exam → seed → germination → needle
  extraction → 3 mm root.
- **Secondary line:** none (client rule). The "seed thread" belongs to the primary story.
- **Background events:** only environmental life: water ripples, leaves swaying, the duvet settling, the slit-lamp
  beam. No extras.
- **Escalation:** small annoyance → pain → broken sight → something *alive* in his eye → it has *roots*.
- **Reveals:** S10 lid eversion uncovers the seed; S11 the seed sprouts; S13 the root lifts out and is measured.
- **Anticipation:** the seed glints in S1 and S3 ask "what was that?", answered in S10.
- **Callbacks:** the green cotyledon in S11 rhymes with the leaves on frame 1. The S13 ruler echoes the S8 eye-chart lines.
- **Payoff / loop:** S13 ends on the sprouted seed resting on the tray beside the healed, blinking eye. Its tiny leaf
  pair fills the frame in green, which matches frame 1's green leaf-filled foreground for a seamless loop.

## Global build spec
- **Style (STYLE_BIBLE):**
  - River: teal/cyan water and sky, warm MAIN.
  - Bedroom: pale teal walls, warm morning window light (never dark).
  - Clinic: cool cyan-white with warm skin.
  - Grade mid-key (VI-128).
  - `style_check.py` must PASS on test frames and on the preview.
- **Camera:**
  - One continuous camera feel, with hard cuts allowed only at the listed points (S4→S5, S6→S7, S8→S9).
  - New framing every 0.6–0.9 s; the camera is never still for more than 0.5 s (VI-129).
  - No camera inside meshes. The S10 push stops 2 cm from the cornea; it never enters the slit lamp.
- **Captions:** mid-lower band (y 62–76 % of frame height). Put all key action, especially the eye macro subjects, in the
  band at y 25–58 %.
- **Highlights (VI-131 / NEG):** a neon rim outline, 12 frames in and out, on each named object at its word:
  - branch (cyan), fishing rod (cyan), water bottle (cyan), bark (orange)
  - calendar (lime), eye chart letters (cyan), slit lamp (cyan), seed (lime, glowing ring, VI-134)
  - tear film "moisture" (cyan shimmer), sprout (lime), needle (pink), root (lime), conjunctiva "tissue" (translucent cyan fresnel)
- **Logo:** DA KRAS FILMS, readable from 30.9 to 32.7 s (1.8 s), upper-third safe zone, over continuing camera motion.
  Also a small corner bug for the full film if that is the house standard.
- **Hands:** MAIN's grips are rod (both fists, S1), bottle (right fist, S2) and occluder paddle (right fist, S7–S8).
  WOMAN touches only the slit-lamp joystick (S9). The needle appears only in macro as a needle plus syringe tip, with no
  fingers in frame. Only these hand contacts appear.
- **No gore:**
  - Lid eversion is a clean, rubbery, stylised rig. The conjunctiva is soft pink, with no blood and no wet red.
  - The root lifts out clean.
- **MAIN screen share:**
  - MAIN body on screen: S1 to S4, S6, S7 and S9, about 14.7 s (45 %).
  - MAIN's eye in macro: S3 and S10 to S13, about 12.9 s.
  - Total MAIN-centred: about 85 %.
  - WOMAN on screen: about 2.2 s (S9), plus her silhouette in the S7 background.

## Phase D: shot plan
Fields: 1 shot, 2 time and frames, 3 VO, 4 primary action, 5 performance, 6 secondary (none, by client rule),
7 background characters (none), 8 environment, 9 framing, 10 movement, 11 focus, 12 retention,
13 transition, 14 SFX (frame), 15 assets, 16 animation and hands, 17 continuity.
Fields 6 and 7 read "none" for every shot, by client rule.

### S1 · 0.00–2.40 s (f1–144) · "A tree branch struck his eye while he was fishing,"
- **4. Primary action:**
  - On frame 1 MAIN is already mid back-cast on a sunny wooden jetty, rod raised in both fists.
  - At 0.35 s the rod tip snags an overhanging leafy branch.
  - The branch bends and springs back, and its leaves flick across his left eye at 0.70 s.
  - At 0.9 s a seed pops off the branch.
  - From 1.4 s the camera pulls back to reveal the river, the line and the bobber.
- **5. Performance:** focused squint on the cast, then a sharp flinch on impact (shoulders up, head turned away, left eye
  shut, right hand stays on the rod). At 1.6 s he blinks and rubs his left eye with the back of his left wrist; the hand
  never touches the eyeball.
- **8. Environment:** water sparkle ripples, grass sway, leaves still trembling after the whip.
- **9. Framing:** opens as a MCU from his left-front, face at y 35 %, leaves as a soft foreground layer. Ends on a
  medium-wide with the jetty, river and rod arc.
- **10. Movement:**
  - 0–0.6 s: slight push.
  - 0.6–0.9 s: whip-shake follow of the branch.
  - 0.9–1.4 s: quick track with the seed spin.
  - 1.4–2.4 s: pull-back and rise.
- **11. Focus:** the leaves lead the eye to his face, then the seed glint, then the whole fishing picture.
- **12. Retention:** impact in under a second, plus the "what was that seed?" question.
- **13. Transition:** the pull-back continues into an orbit to his left side as he lowers the rod (into S2).
- **14. SFX:**
  - f20 rod whoosh
  - f22 leaf rustle snag
  - f43 branch whip and leaf slap
  - f46 his grunt-flinch breath (visible mouth)
  - f55 tiny "tik" of the seed pop
  - f96 reel click as he lowers the rod
  - from f1, a soft bed of water lapping (visible water)
- **15. Assets:** jetty, water plane, grass, leafy branch on a bend rig (2-bone, spring keys), rod with line and bobber,
  procedural seed, MAIN.
- **16. Animation and hands:**
  - Both fists closed round the rod cork; the camera is on the left (hand) side.
  - Branch: spring overshoot of 3 bounces in 30 f.
  - Highlights: "branch" at f21, rod at f111.
- **17. Continuity:** the left eye is the hurt eye from here to the end. Mid-morning sun, from the right.

### S2 · 2.40–4.35 s (f144–261) · "so he rinsed it with water,"
- **4. Primary action:** standing, MAIN sets the rod in a holder, lifts a clear water bottle in his right fist, tilts his
  head and pours a thin stream over his left eye (2.9–3.9 s).
- **5. Performance:** head tilted, left eye squeezed then fluttering open, mouth grimace-to-relief.
- **8. Environment:** water droplets fly off his cheek (5–8 large stylised drops, no particle clutter), river ripples.
- **9. Framing:** MCU from his right-front at three-quarters, bottle and eye in the upper half.
- **10. Movement:** orbit continuing from S1, then a slow push to the eye as the water runs (new framing at 3.2 s).
- **11. Focus:** the bright water stream onto the eye.
- **12. Retention:** tactile action and a glittering water stream.
- **13. Transition:** a push-in on the eye carries straight into the ECU of S3 (match-move, no cut).
- **14. SFX:**
  - f160 bottle cap twist
  - f176 water pour trickle (to f236)
  - f222 drip splats on the jetty boards
  - f240 exhale
- **15. Assets:** water bottle (procedural, clear with a cyan label), rod holder.
- **16. Animation and hands:**
  - Right fist fully round the bottle body.
  - The water stream is a curve mesh with a scrolling texture, not a fluid simulation.
  - Highlight "water" on the bottle at f231.
- **17. Continuity:** the bottle stays on the jetty afterward (visible in S4).

### S3 · 4.35–6.05 s (f261–363) · "removed a small piece of bark,"
- **4. Primary action:**
  - ECU of the left eye, wet lashes.
  - A small bark sliver sits on the lower lid margin.
  - His right fingertip enters from below, the sliver sticks to the fingertip pad (5.4 s), and the finger withdraws.
  - Meanwhile, in the background of the macro, a tiny seed slips under the upper lid edge (4.6–5.0 s) with a single glint.
- **5. Performance:** the eye blinks twice, waters and relaxes.
- **8. Environment:** sky reflections in the cornea (teal), tear shimmer.
- **9. Framing:** eye ECU at y 40 %, fingertip lower-left, above the caption band.
- **10. Movement:** slow lateral slide (left to right), then a micro push on the fingertip pickup at 5.4 s.
- **11. Focus:** the fingertip and bark sliver (bark highlighted). The seed slip is subtle, a rewatch detail.
- **12. Retention:** extreme texture macro, plus a hidden plant for rewatch.
- **13. Transition:** follow the fingertip down and out, which pulls back to the medium of S4.
- **14. SFX:**
  - f275 soft wet blink
  - f330 tiny "tick" of the bark lifting
  - f300 faint micro-squelch as the seed slips (very low)
- **15. Assets:** hero eye macro (CantBlink v201), bark sliver (procedural), MAIN's hand (finger close-up).
- **16. Animation and hands:**
  - The fingertip stops 1 mm from the lid skin. The sliver parents to the fingertip on f327.
  - The finger never touches the cornea.
  - Bark highlight at f333.
- **17. Continuity:** the seed is the same model as in S1, at about 1/3 of the iris width.

### S4 · 6.05–7.90 s (f363–474) · "and thought nothing more of it."
- **4. Primary action:** MAIN flicks the sliver away, shrugs, smiles, picks the rod back up and recasts. The line arcs
  out and the bobber plops.
- **5. Performance:** a big carefree shrug with eyebrows up on "nothing" (6.55 s), then an easy grin.
- **8. Environment:** the bobber ripple ring, leaves swaying, the bottle on the jetty.
- **9. Framing:** medium from the front-left, then the camera rises over him as the line flies.
- **10. Movement:** pull-back (6.05–6.6 s), then a crane up and tilt along the cast line to the bobber (6.9–7.9 s).
- **11. Focus:** the shrug, then the arc of the cast line.
- **12. Retention:** motion arc and comic contrast (dramatic irony: we saw the seed).
- **13. Transition:** **hard cut** on the bobber plop to the S5 calendar (allowed). Alternative: whip-pan up to the sun
  and match the flare to the bedroom window.
- **14. SFX:**
  - f376 flick
  - f400 cloth shrug rustle
  - f430 rod whoosh
  - f445 reel zing
  - f468 bobber plop
- **15. Assets:** as S1.
- **16. Animation and hands:** a clean regrip on the rod (both fists). The flick is a finger snap pose with no contact.
- **17. Continuity:** same sun and wardrobe.

### S5 · 7.90–9.90 s (f474–594) · "But over the next four months,"
- **4. Primary action:** a tear-off wall calendar beside a bright bedroom window. Pages flip off one by one, each a
  different month with a little sun or leaf icon. The counter "1, 2, 3, 4 MONTHS" pops on each flip (VI-134). The
  4th flip lands on "4 months" at 9.6 s.
- **5. Performance:** none (prop beat). MAIN is asleep and out of focus in the bed below, so the beat establishes the bed.
- **8. Environment:** window light shifts warmer to cooler and back with each page (seasons), curtains drift.
- **9. Framing:** the calendar fills the upper 50 %, the bed soft in the lower background.
- **10. Movement:** drift down the wall on each flip (4 steps of 0.5 s), ending as a tilt down to the bed.
- **11. Focus:** the page counter.
- **12. Retention:** a count rhythm locked to the VO.
- **13. Transition:** the tilt down lands on MAIN in the bed (S6), no cut.
- **14. SFX:**
  - paper tear and flutter on each page: f500, f530, f560, f590
  - soft counter pop with each number
- **15. Assets:** calendar (procedural planes, 4 page textures), bedroom set.
- **16. Animation and hands:** page cloth via a shape-key curl (no simulation). Calendar highlight lime at f535.
- **17. Continuity:** bedroom is daylit morning in every season.

### S6 · 9.90–12.10 s (f594–726) · "he started waking up with severe headaches,"
- **4. Primary action:** MAIN in bed under the duvet, head on the pillow. He wakes (eyes snap open at 10.3 s), sits up
  with the duvet sliding to his waist, and presses his right palm to his forehead (11.3 s). Stylised orange "throb" rings
  pulse from his temple on "headaches" (11.5 s), 3 pulses.
- **5. Performance:** a wince with brows knitted and eyes squeezed, head dipping into the hand. A slow rock. His left eye
  is slightly red-rimmed and puffy (clean, stylised).
- **8. Environment:** duvet folds, morning light beams, bedside lamp.
- **9. Framing:** starts on a high three-quarter of the bed (head, pillow, duvet, headboard readable as a bed), then a MCU
  of him sitting up.
- **10. Movement:** a descending arc push from the bed's foot-left to a MCU (new framing at 10.4 and 11.2 s).
- **11. Focus:** the hand-to-forehead pose and the throb rings.
- **12. Retention:** physical pain acting and pulse graphics.
- **13. Transition:** push into the left eye to an ECU (11.8–12.1 s), then a **hard cut** match on the eye to the S7 clinic.
  Option: match-cut on the eye shape to the eye chart's letter "O".
- **14. SFX:**
  - f618 eyes-open breath
  - f630 duvet rustle and bed creak (sitting up)
  - f680 palm on the forehead, soft pat
  - f690 groan (mouth visible)
  - no heartbeat or ring sounds
- **15. Assets:** bed (headboard, mattress, pillow, duvet with a clear fold), lamp, MAIN.
- **16. Animation and hands:**
  - Palm flat on the forehead, fingers spread on the skin surface. Test for penetration on a contact sheet.
  - Duvet is a shape-key slide, not cloth simulation.
- **17. Continuity:** MAIN wears the mustard tee to bed (wardrobe consistency). The left eye stays puffy until S13.

### S7 · 12.10–14.40 s (f726–864) · "and his vision eventually deteriorated"
- **4. Primary action:** in the C25 clinic exam room, MAIN sits upright in the exam chair, holding a black occluder paddle
  over his right eye with his right fist. He squints at the wall eye chart. WOMAN, in a white coat, is soft in the
  background by the chart, gesturing at a line.
- **5. Performance:** leaning forward and squinting harder each line, mouth working the letters, frustrated head shake
  at 13.8 s.
- **8. Environment:** the eye chart's light box glows, the slit lamp sits on the desk (setup for S9).
- **9. Framing:** OTS from behind MAIN's left shoulder toward the chart, then a slide to a profile MCU of his straining face.
- **10. Movement:** dolly from the OTS to a side profile around his head (new framing at 12.8 and 13.6 s), ending lined
  up behind his left eye looking at the chart.
- **11. Focus:** the chart, then his struggle.
- **12. Retention:** an empathy squint, building into the POV.
- **13. Transition:** push forward past his left eye (stopping outside the head mesh) into the POV of S8, no cut.
- **14. SFX:**
  - f740 chair creak
  - f800 paddle tap against his cheek-rim
  - f840 sigh
- **15. Assets:** C25 clinic, eye chart, exam chair, occluder paddle, WOMAN with a coat overlay.
- **16. Animation and hands:**
  - Fist round the paddle handle, with the paddle 1 cm off his face (no intersection).
  - WOMAN's point is in the air, with no contact.
  - Chart highlight cyan at f745 ("vision").
- **17. Continuity:** the left eye is under test (right eye covered).

### S8 · 14.40–16.95 s (f864–1018) · "to the point where he was seeing everything twice."
- **4. Primary action:**
  - A **POV** of the eye chart: a soft dark vignette, the blurred edge of the occluder paddle at the frame's right
    edge, and his blurred nose bridge bottom-left. These establish POV.
  - The letters split into two ghosted copies that slide apart horizontally (offset 0 to 40 px from 15.0 to 16.1 s).
  - WOMAN, the lamp and the chair also double.
  - On "twice" (16.1 s) the doubling snaps to its widest offset.
- **5. Performance:** WOMAN, out of focus, tilts her head (doubled).
- **8. Environment:** the chart glow, a slight focus breathing.
- **9. Framing:** POV, chart centred at y 35 %.
- **10. Movement:** a POV sway and micro-drift (handheld feel), a slow push toward the chart.
- **11. Focus:** the double letters.
- **12. Retention:** the effect puts the viewer inside his problem.
- **13. Transition:** at 16.6 s the POV blinks (eyelid wipe from the top, a quick 8-frame lid wipe, not a black frame:
  the lid inner surface is warm pink), and a **hard cut** on the open to S9.
- **14. SFX:**
  - f1010 soft blink (visible lid wipe)
  - no whoosh on the doubling (no visible source)
- **15. Assets:** clinic and chart. Compositor: a duplicated render layer offset with a 50 % opacity ghost, or a
  camera-split in the comp.
- **16. Animation and hands:** none beyond the paddle edge. The ghost copy is cyan-tinted at 50 % opacity.
- **17. Continuity:** same room and light as S7.

### S9 · 16.95–19.15 s (f1018–1150) · "When a doctor finally examined his eye,"
- **4. Primary action:** at the slit lamp, MAIN's chin is on the chin rest and his forehead against the band. WOMAN
  (doctor, white coat) is seated opposite, eye at the eyepieces, her right hand on the joystick. The slit beam (warm thin
  light bar) sweeps onto his left eye.
- **5. Performance:** WOMAN leans in and focuses; her brows rise at 18.7 s ("eye") as she spots something. MAIN blinks
  nervously.
- **8. Environment:** the slit beam light, clinic screens glowing cyan.
- **9. Framing:** a side two-shot across the slit lamp (MAIN left, WOMAN right), at the height of the eye level.
- **10. Movement:** a slow orbit from the side toward MAIN's face side (new framing at 17.6 and 18.3 s), finishing on
  his left eye in the beam.
- **11. Focus:** the beam leads from WOMAN to the eye.
- **12. Retention:** "she sees something" is a reaction cue.
- **13. Transition:** a continuous push to his left eye into the macro of S10 (stops 2 cm off the cornea), no cut.
- **14. SFX:**
  - f1030 slit-lamp switch click and soft hum (visible lamp)
  - f1060 joystick glide
  - f1120 chair roll
- **15. Assets:** C25 slit lamp, WOMAN plus coat, MAIN.
- **16. Animation and hands:**
  - WOMAN's right fist round the joystick knob; the camera is on her hand side at the start.
  - MAIN's hands rest on his knees (no contacts).
  - Slit-lamp highlight cyan at f1045 ("doctor").
- **17. Continuity:** the left eye is examined, and the beam enters from his left.

### S10 · 19.15–22.55 s (f1150–1354) · "she discovered a tiny seed lodged beneath his eyelid."
- **4. Primary action:**
  - Hero eye macro in the slit beam.
  - At 19.6 s the upper eyelid everts (folds back, rig) with a cotton swab tip pressing the lid crease (swab only, no
    fingers in frame).
  - On "seed" (20.4 s) a seed sits on the pink inner lid surface: a glowing lime ring, a highlight outline and a
    callout pop (VI-134).
  - The camera drifts around it.
  - At 21.8 s ("eyelid") a cyan outline traces the lid margin.
- **5. Performance:** the eye looks down (a correct exam pose for lid eversion), with a twitchy iris.
- **8. Environment:** tear shimmer, beam glints.
- **9. Framing:** ECU of the eye at y 38 %. Push to the seed (fills about 20 % of the width) by 20.6 s.
- **10. Movement:** a push in, then an arc 20° around the seed (21.0–22.5 s).
- **11. Focus:** the seed.
- **12. Retention:** the reveal and payoff of the S1 and S3 glints.
- **13. Transition:** a continuous push closer to the seed, into S11.
- **14. SFX:**
  - f1180 soft swab press, wet lid fold
  - f1225 highlight "ping" (graphic). House rule: the outline pop uses a soft UI tick tied to the visible ring.
  - f1280 lid fold settle
- **15. Assets:** hero eye macro with everting lid (CantBlink v201), cotton swab (procedural), seed.
- **16. Animation and hands:** lid eversion over 24 f with an ease. The swab tip rests on the lid skin surface with no
  intersection.
- **17. Continuity:** the seed matches S1 and S3 (shape, colour, size).

### S11 · 22.55–25.90 s (f1354–1555) · "The moisture inside his eye had allowed the seed to germinate,"
- **4. Primary action:**
  - Macro on the seed in the conjunctiva fold.
  - On "moisture" (23.2 s) a bright tear-film wave rolls over the seed (cyan shimmer outline), and droplets bead on its
    coat.
  - The seed swells (scale 1.0 to 1.15).
  - The coat cracks (24.8 s), then a white root tip pushes out and curls into the pink tissue.
  - On "germinate" (25.3 s) a tiny green cotyledon pair unfolds.
- **5. Performance:** none (macro).
- **8. Environment:** a moisture sheen moving, soft caustics.
- **9. Framing:** the seed fills 35 % of the width at y 40 %.
- **10. Movement:** a slow orbit 40°, plus a micro push on the crack (new framing every 0.8 s).
- **11. Focus:** the crack and the emerging sprout.
- **12. Retention:** a time-lapse transformation ("it's alive").
- **13. Transition:** a slight pull-back to fit the needle entering for S12.
- **14. SFX:**
  - f1390 a liquid shimmer wash (visible tear wave)
  - f1490 a tiny shell crack
  - f1520 a soft unfurl rustle
- **15. Assets:** a seed with a crack shape key, a root curve (hook-animated bevel growth), cotyledon leaves (shape key).
- **16. Animation and hands:** the root grows via a curve bevel factor end of 0 to 1. Leaf unfurl 18 f. Highlights:
  moisture f1390, seed f1480, sprout f1520.
- **17. Continuity:** the root goes **into** the conjunctiva surface (pink), never the cornea.

### S12 · 25.90–28.15 s (f1555–1690) · "and when the doctor removed it with a needle,"
- **4. Primary action:**
  - One anaesthetic drop falls from a dropper tip at the top edge (26.0–26.4 s; tip only).
  - A fine needle with a syringe hub enters from frame right (26.6 s, no fingers) and its bevel slides under the seed.
  - On "needle" (27.6 s) it is outlined in pink and lifts the seed 1 mm.
- **5. Performance:** the eye holds still (anaesthetised), with a slight blink-twitch before the drop.
- **8. Environment:** the drop splash ripple on the tear film.
- **9. Framing:** the needle on a diagonal from the right edge to the seed, at y 40 %.
- **10. Movement:** track with the needle tip (push 26.6–27.4 s), then a tiny tilt up with the lift.
- **11. Focus:** the needle tip meets the seed.
- **12. Retention:** tension (sharp object close to the eye), kept clean and non-graphic.
- **13. Transition:** the lift continues upward into S13, no cut.
- **14. SFX:**
  - f1565 drop plip
  - f1600 a faint metallic glint "tink" as the needle enters
  - f1660 a soft pull
- **15. Assets:** dropper tip, needle and syringe (procedural, no hand), seed with root.
- **16. Animation and hands:** the needle bevel passes **under** the seed. The seed parents to the needle at f1655. The
  needle never touches the cornea.
- **17. Continuity:** the needle enters from the doctor's side (frame right).

### S13 · 28.15–32.70 s (f1690–1962) · "it had already grown a three-millimeter root into the tissue covering his eyeball."
- **4. Primary action:**
  - 28.2–29.0 s: the needle lifts the seed up and away, and the white root slides out of the pink conjunctiva (no blood),
    dangling.
  - 29.0–30.2 s: a translucent mm ruler slides in behind (VI-134). A lime bracket marks 0–3 mm along the root, with
    "3 mm" popping on "three-millimeter". Lime highlight on the root at 30.2 s.
  - 30.6–31.8 s: the camera tilts back down to the eye. A translucent cyan fresnel layer outlines the conjunctiva, the
    clear "tissue covering his eyeball", on "tissue" (31.0 s), showing the small spot where the root was.
  - 31.8–32.7 s: pull-back. The lid is back in place, and the eye opens and blinks clear (relief). In the foreground the
    sprouted seed on the needle tip drifts across the lens, so its leaf pair fills frame-left in green, matching frame 1
    for the loop.
- **5. Performance:** the final eye blink looks relieved; the iris re-centres.
- **8. Environment:** clinic cyan bokeh, the slit beam.
- **9. Framing:** seed and root at y 35 % with the ruler behind; then the eye ECU; then the eye plus the seed foreground.
- **10. Movement:** tilt up with the lift, then a slow lateral slide along the ruler, then a tilt down, then a pull-back
  with the seed foreground pass (VI-129 cadence).
- **11. Focus:** the root length, then the tissue, then the healed eye.
- **12. Retention:** the measurement payoff, plus a loop frame.
- **13. Transition:** the loop to frame 1 (green leaf foreground and an eye in frame on both ends).
- **14. SFX:**
  - f1700 a soft tissue slide
  - f1745 ruler slide whoosh (visible ruler)
  - f1770 tick on the bracket pop
  - f1920 soft blink
- **15. Assets:** ruler (plane with emission ticks at the correct 3 mm scale relative to the seed, about 2.5 mm long),
  needle, seed and root, eye macro, logo.
- **16. Animation and hands:**
  - Root curve with soft-body-free shape keys (a dangle swing of 2 cycles).
  - Ruler scale: 3 mm = the root length exactly.
  - Logo 30.9–32.7 s, upper third, clear of the subject.
- **17. Continuity:** the left eye. Lid returned. Puffy redness reduced.

## SFX master list (frame, source)
| Frame | Sound | Source on screen |
|---|---|---|
| f1 to f474 | gentle water lapping bed (low) | river visible |
| f20 | rod whoosh | rod |
| f22 | leaf snag rustle | branch |
| f43 | branch whip, leaf slap | branch on face |
| f46 | flinch breath | MAIN's mouth |
| f55 | seed pop tick | seed |
| f96 | reel click | reel |
| f160 | bottle cap twist | bottle |
| f176–236 | water pour trickle | stream |
| f222 | drip splats | boards |
| f240 | exhale | MAIN |
| f275 | wet blink | eye |
| f300 | micro-squelch (very low) | seed slipping under the lid |
| f330 | bark tick | bark |
| f376 | flick | fingers |
| f400 | shrug cloth rustle | tee |
| f430 / f445 / f468 | cast whoosh, reel zing, bobber plop | rod, reel, bobber |
| f500 / 530 / 560 / 590 | page tear and flutter | calendar |
| f618 | waking breath | MAIN |
| f630 | duvet rustle, bed creak | bed |
| f680 / f690 | palm pat, groan | hand, mouth |
| f740 / f800 / f840 | chair creak, paddle tap, sigh | chair, paddle, MAIN |
| f1010 | blink | POV lid wipe |
| f1030 | slit-lamp click and hum | lamp |
| f1060 / f1120 | joystick glide, chair roll | lamp, WOMAN's chair |
| f1180 / f1280 | swab press, lid fold settle | swab, lid |
| f1225 | soft UI tick | glowing ring on the seed |
| f1390 | liquid shimmer | tear wave |
| f1490 / f1520 | shell crack, unfurl rustle | seed, leaves |
| f1565 / f1600 / f1660 | drop plip, needle tink, soft pull | dropper, needle |
| f1700 / f1745 / f1770 / f1920 | tissue slide, ruler slide, bracket tick, blink | root, ruler, bracket, eye |

There are no bells, heartbeats, clocks, phones or illustrative gasps. Mix the SFX under the VO, at −18 to −24 dB
relative to it.

## Captions note
- Mid-lower band (y 62–76 %), 1–4 words per caption (VI-135), with action leading the word by 6–12 f.
- Keyword colouring matches the highlight colours: branch, water, bark, four months, headaches, twice, seed, germinate,
  needle, three-millimeter root.
- Each caption must clear: the eye macros (kept at y 35–45 %), the calendar (upper half) and the POV chart (y 35 %).
- The logo sits in the upper third (30.9–32.7 s). It must not collide with the last caption ("covering his eyeball"),
  which stays mid-lower.

## Phase E: audit

### Pass 1 (draft, before revisions)
| Test | Result | Note |
|---|---|---|
| MUTE | PASS | strike, rinse, shrug, calendar, headache, double POV, seed, sprout, needle, ruler all read silently |
| CLARITY | PASS | one subject per shot |
| PREDICTABILITY | WEAK | the draft S5 was a 2 s static calendar, and S8 was a static POV |
| CONTINUITY | WEAK | the draft did not fix which eye; the draft S6 had MAIN in pyjamas |
| PERFORMANCE | PASS | flinch, shrug, wince, squint, doctor's brow raise |
| PAYOFF | WEAK | the seed appeared from nowhere in S10 |
| REWATCH | FAIL | no rewatch details |
| PRODUCTION | WEAK | the draft S2 had MAIN kneeling to cup river water (forbidden; it is also a hands-in-water contact). The draft S12 showed gloved fingers on the syringe near the eye |
| ORIGINALITY | PASS | |
| NEG | FAIL | the draft S5 and S8 had near-static framing over 1 s; there were no outlines on "water" or "needle" |
| Fault gates | WEAK | the draft S13 ended on a static texture close-up of the seed |

### Revisions
- S5 became 4 stepped drifts, plus a counter and a tilt to the bed.
- S8 gained a POV sway and push, plus a lid-wipe exit.
- The **left eye** is locked everywhere. MAIN keeps the mustard tee in bed.
- The seed was planted in S1 (pop off the branch) and S3 (slip under the lid). That pays off in S10.
- S2 changed to a standing bottle pour. S12 needle is a needle-only macro with a dropper tip.
- Every VO noun gets an outline.
- S13 ends on a pull-back with the healed blink and a foreground leaf pass for the loop.

### Pass 2 (final)
| Test | Result | Note |
|---|---|---|
| MUTE | PASS | |
| CLARITY | PASS | the seed thread is the narrated object, not a side story |
| PREDICTABILITY | PASS | the transformations (whip, double vision, sprout, measurement) refresh every beat |
| CONTINUITY | PASS | left eye, mustard tee, morning daylight in every location, the seed model is shared |
| PERFORMANCE | PASS | |
| PAYOFF | PASS | the seed glints in S1 and S3 resolve in S10. The loop frame closes |
| REWATCH | PASS | (1) the seed pops off the branch at f55; (2) the seed slips under the lid in S3; (3) the S13 ruler echoes the S8 chart lines |
| PRODUCTION | PASS | reused C25 set and eye rig, no simulations (shape keys, curve bevels), no kneeling. Hand contacts are rod, bottle, paddle, forehead palm and joystick only. Expect about 60–90 s/frame (macros with DOF, so watch the volumetric beam: use an emission card, not a volume) |
| ORIGINALITY | PASS | |
| NEG | PASS | the camera moves throughout, there is no particle clutter, every VO noun is outlined, and it ends on a moving pull-back |
| Fault gates | PASS | logo 1.8 s, SFX all visible, no gore (clean pink conjunctiva, no blood), facts checked |

## Open risks
1. **VO timing is estimated** (no whisper here): retime the key words against the waveform during the build.
2. **"Double vision" is not in the press sources.** We keep it because the VO says it, and show it only as POV.
3. **S6 palm on forehead:** the most likely hand fault. Check it on a contact sheet.
4. **S3 fingertip near the eye:** the fingertip must stay visibly off the cornea.
5. **Lid eversion rig:** confirm the CantBlink v201 rig everts cleanly. Fallback: a swab-rolled lid shape key.
6. **Time budget:** 1962 frames. If renders run long, use 50 % resolution for the preview first, then render the final
   with the denoiser and low samples (macro DOF scenes are the heaviest).

## Production notes for the build session
- Build order:
  1. River (S1–S4) in one scene.
  2. Bedroom (S5–S6).
  3. Clinic (S7–S9) from C25 v201.
  4. Macro (S10–S13) from the C25 eye macro.
- Hard cuts only at S4→S5, S6→S7 and S8→S9.
- Run `style_check.py` on one test frame per scene, then the moving preview start to finish before any client link.
