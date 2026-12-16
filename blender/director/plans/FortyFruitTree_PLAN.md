# He Grew 40 Different Fruits On One Tree (C27): Final Animation Production Plan
VO: none yet. Timing is estimated at 2.5 words/s plus 0.5 s per sentence break (and 0.5 s for the "..." pause), so the estimate is **49.2 s of VO plus a 2.3 s logo tail = 51.5 s**. That is frames 1–3090 @60 fps (frame = round(t×60)+1).
Plan v1 (FAST, compact) · Status: **AUDITED (pass 2)**. **Retime to the real VO** with `pipeline/transcribe.py` and run `fix_scene_time.py` when the VO arrives. Every word cue below is an estimate.
DCU: **none** (client: no side gags, secondary stories or recurring background characters). Layers 4–5 are skipped.

## Phase A: research & comprehension
**Facts (the real case: Sam Van Aken's "Tree of 40 Fruit"; the film never names him, Leo Hartley plays "he").**
- Van Aken, an art professor at Syracuse University, grafted about 40 varieties of stone fruit (genus *Prunus*: peach, plum, apricot, nectarine, cherry, almond) onto single trees. Each tree takes years to build (the first took about 5 years). [Wikipedia: Tree of 40 Fruit](https://en.wikipedia.org/wiki/Tree_of_40_Fruit), [samvanaken.com](https://www.samvanaken.com/the-tree-of-40-fruit)
- The method is **chip grafting / budding**. A small cut is made in a branch of the host tree, a bud chip from another variety is fitted in so the **cambium layers line up**, and the joint is **wrapped with grafting tape**. The tissues callus and knit into one vascular system, and the bud later grows out as a branch. Only closely related species take (here, all *Prunus*). [Wikipedia: Grafting](https://en.wikipedia.org/wiki/Grafting) (chip budding section)
- The trees are famous for **spring blossom in pink, white and crimson** at once. The fruits ripen in sequence from about July to October. [samvanaken.com](https://www.samvanaken.com/the-tree-of-40-fruit)
- **Accuracy rules for the build:**
  - Every branch shows a *Prunus* fruit: peach, nectarine, plum (red/purple/yellow), apricot, cherry (red/dark), and almond (a green velvety hull, **not** a brown shelled nut).
  - No apples, citrus or grapes.
  - The inner fusion is the **cambium ring** (a thin green layer under the bark), stylised as a glow. It is not "veins in the wood core".
  - The ending shows the tree "able to produce" 40 fruits. We render it fully loaded (artistic compression of one season; the VO does not claim they all ripen on the same day). Sentence 7 ("growing varieties at the same time") is literally true.
  - The roots are one shared root system with no extra trees.

**Needed.**
- **Character:** Leo Hartley (Tripo GLB, unrigged, fixed smile). He appears only small/wide, three-quarter back or profile.
- **Hand:** an **MPFB hand + forearm** in Leo's skin tone for the macros (the arm leaves the frame edge; no sleeve, since Leo wears a short-sleeve navy tee).
- **Props:**
  - grafting/folding knife (Sketchfab CC0, search "pruning knife" / "grafting knife")
  - peach twig with bud chip (cut from the tree model's twig plus a sculpted bud)
  - grafting tape (procedural spiral ribbon on a curve, glossy white-green)
  - fruits: Sketchfab CC0/CC-BY scanned peach, plum, cherry, apricot, almond-in-hull (5–6 models, with hue/scale variants for 40 varieties)
  - blossom: a modelled 5-petal flower instanced by Geometry Nodes
- **Environment:**
  - one real fruit-tree model (Sketchfab CC-BY/CC0 "plum tree"/"cherry tree"/"fruit tree", ≤300k tris, **with separable branch meshes**; Poly Haven nature models as fallback)
  - Poly Haven grass/ground textures and a soil-section material
  - gradient sky #5CCFF5 → #0E8FCF, no clouds
  - a sunny orchard lawn, open and bright

**Emotional beats:** curiosity (why cut a tree?) → tension (will the bud live?) → wonder (it fuses) → momentum (bursting branches) → awe (hidden roots feed all) → payoff (the 40-fruit tree at golden hour).
**Visually hard:**
- macro hand contact
- the inside of the branch without putting the camera in a mesh
- branch growth on a downloaded model
- going "underground" in one camera
- an unrigged hero

**Tone:** light, wondrous, factual. No comedy is needed.

## Phase B: creative exploration (1–5)
| Approach | Idea | Orig. | Clar. | Ent. | Ret. | Emo. | Feas. | 2nd |
|---|---|---|---|---|---|---|---|---|
| 1 Literal (brief) | macro graft → X-ray fusion → time-lapse bursts → root dive → sunset orbit | 3 | 5 | 4 | 4 | 3 | 4 | n/a |
| 2 "One graft, one pulse" | each new branch is announced by a glowing pulse that travels from the roots, up the trunk and out into the new limb; the root network is shown at the end as the explanation | 4 | 4 | 4 | 5 | 4 | 3 | n/a |
| 3 Seasons wheel | the camera orbits once per season while the grafts accumulate | 4 | 3 | 3 | 3 | 4 | 2 | n/a |

**Chosen: 1 as the backbone, plus 2's colour-coded pulse.**
- Every graft and every branch carries **its own colour tag**: the blossom/fruit colour. The root dive shows pulses in *all those colours* climbing the one trunk (a callback that makes "same trunk, same roots" visual).
- Approach 3 is dropped: day and season changes cost build time and add haze/dark risk.

## Phase C: visual narrative architecture
- **Opening hook (0–1.5 s):**
  - Bright extreme macro, frame 1 already in motion: a steel blade glints and is mid-slice into glossy plum bark against cyan sky bokeh.
  - A bead of sap swells and catches a specular highlight.
  - The question: why is someone cutting a healthy tree?
- **Primary storyline:** cut → bud inserted → wrapped → fusion (X-ray) → it grows into a branch → repeat ×N in bursts → shared trunk/roots → dozens of varieties → the 40-fruit tree.
- **Spine:** the **first graft union** (the peach on the plum, tape still on). It is seen at 0 s, 14 s, 21 s, 37 s and in the final orbit, where the peach branch hangs heaviest. The camera ends on it (loop).
- **Secondary storyline / background:** none, by client rule. Environmental life is grass sway, leaf flutter and falling petals. All of it is narrated content (the tree itself).
- **Escalation:** 1 bud (micro) → 1 branch → 4 rapid bursts → a dozen bursts → the hidden root network → a whole tree in 40 colours.
- **Major reveals:**
  - 13.8–17 s: the X-ray fusion
  - 20.2–22.7 s: pull-out from macro to the whole tree with Leo
  - 29.3–34 s: the soil cutaway with glowing roots
  - 47.2–48.8 s: every fruit ripens to colour on "40 different fruits"
- **Anticipation threads:**
  - Will the bud live? Opened 6 s, paid 13–17 s.
  - Coloured buds wrapped on bare branches (S5): each is a promise, paid when it bursts.
  - The coloured pulses in the roots (S6) are paid by the fruit colour at S8.
- **Callbacks:** the colour of each burst blossom = the colour of its root pulse = the colour of its fruit. The ending pushes into the first tape wrap from frame 1.
- **Loop ending:** the 360° orbit ends with a push into the first graft union (same plum branch, same angle as frame 1, now a fat peach hanging from it). Frame 1 is the knife at that same spot.
- **Camera route:** macro on the branch → X-ray rack → time-lapse growth pull-back → crane orbit up around the crown (bursts) → dive down the trunk past the soil cutaway face → ride the pulses back up the trunk → pull-out to a wide 360° orbit at golden hour → push into the first graft.

## Beat table (sentence → seconds → frames)
| # | VO sentence (est.) | Start–end s | Frames | Key word cues (s) |
|---|---|---|---|---|
| 1 | "He cut a small opening … a bud taken from a peach tree." (21 w) | 0.0–8.9 | 1–534 | cut 0.4 · opening 1.6 · inserted 5.2 · bud 6.0 · peach 7.6 |
| 2 | "Because the trees were closely related, the peach bud didn't die." (11 w) | 8.9–13.8 | 535–828 | related 10.9 · didn't die 12.5–13.3 |
| 3 | "Instead, it fused … as one of its own branches." (16 w) | 13.8–20.7 | 829–1242 | fused 14.6 · growing 17.4 · branches 19.8 |
| 4 | "So he repeated the process." (5 w) | 20.7–23.2 | 1243–1392 | repeated 21.5 |
| 5 | "He added buds and branches from cherries, almonds, peaches, plums, and other related fruits." (14 w) | 23.2–29.3 | 1393–1758 | cherries 25.6 · almonds 26.0 · peaches 26.4 · plums 26.8 · other 27.6 |
| 6 | "Every new branch … root system underneath the ground." (16 w) | 29.3–36.2 | 1759–2172 | trunk 32.1 · root 33.7 · underneath 34.5 |
| 7 | "Eventually, one tree was growing dozens … at the same time." (14 w) | 36.2–42.3 | 2173–2538 | dozens 38.2 · different 39.4 |
| 8 | "And after years of grafting... a single tree … around 40 different fruits." (16 w) | 42.3–49.2 (+tail to 51.5) | 2539–3090 | grafting 43.9 · single 45.2 · 40 48.0 · fruits 48.8 |

## Phase D: shot plan (one continuous camera; 8 beats)
Caption band = mid-lower frame. All key action sits in the **upper-middle 45–55% of the frame height** unless stated. Sky gradient only; key = warm sun (orange), fill = cool teal sky. Saturated, glossy, per STYLE_BIBLE.

### Beat 1 · 0.0–8.9 s (f1–534): the cut and the insert
1. **Shot:** 1
2. **Timestamps:** 0.0–8.9 s
3. **VO:** S1
4. **Primary action:**
   - The knife is already mid-stroke at frame 1 and slices a shallow chip from the plum branch (0.4–2.4 s). The chip falls away and sap beads glisten.
   - 3.0 s: the hand enters from frame-right holding a small peach bud chip between thumb and index (pinch preset), with the pink-tinged peach twig visible.
   - 5.2 s ("inserted"): the thumb pad presses the chip into the cut. Real contact: the thumb visibly flattens it, and the chip seats flush.
   - 6.6–8.9 s: the same hand brings the tape end and makes **one visible pass** around the branch, holding the tape end against the far side.
5. **Expressions/gestures:** no face. The hand is careful and precise, with a small settle after the press.
6. **Secondary:** none (rule).
7. **Background characters:** none.
8. **Environment:** cyan sky bokeh, out-of-focus green leaves fluttering, sun glint travelling on the blade.
9. **Framing:** extreme macro, branch diagonal lower-left → upper-right through the frame's upper half. The hand side faces the camera.
10. **Camera:** slow lateral slide following the blade (0–2.4 s), a 10% push-in on the cut (3–6 s), then a slight arc to the hand side for the wrap.
11. **Focus:** the blade edge, rack to the sap bead (2.0 s), rack to the thumb/chip (5.0 s).
12. **Retention:** an in-motion open, sap specular, and a tactile press (ASMR-like). Question: will it take?
13. **Transition:** the camera keeps arcing round the branch while the bark turns X-ray (motivated by the push-in).
14. **SFX:** blade draw on bark f25–145 · chip drop tick f150 · sap micro-glisten (subtle wet tick) f160 · twig rustle as the hand enters f181 · soft press squeak f313 · tape peel f397 · tape stretch f420–520.
15. **Required:** plum branch (from the tree model, hi-res bark), knife, MPFB hand+forearm, peach twig, bud chip, tape.
16. **Animation:**
    - The knife is Child Of the hand bone (wrap_grip, no offset gap). The knife hand is the same hand, entering from frame-left in 0–2.4 s with the forearm off the frame edge.
    - Then the knife hand exits left, and the bud hand enters right (a second arm, also off the frame edge).
    - The chip is parented to the pinch fingers, then switches to the branch at f313 (keyed Child Of influence).
    - Fingertip ≤1–2 cm from the chip. Check `body_prop_cross` on the hand vs. the branch/chip/tape.
17. **Continuity:** the cut position and the chip orientation (bud tip pointing up the branch) are fixed for the whole film. The tape colour is fixed.

### Beat 2 · 8.9–13.8 s (f535–828): it didn't die
1. **Shot:** 2
2. **Timestamps:** 8.9–13.8 s
3. **VO:** S2
4. **Primary action:**
   - The hands are gone; the wrap is complete (it finished during the arc, with the hand leaving frame-right at 8.9 s as the camera passes; no self-moving tape on screen).
   - Sun-shadows sweep across the bark (a days-passing time-lapse, light only).
   - The bud stays vivid green and **swells**. On "didn't die" (12.5 s) a tiny leaf tip pushes out from the tape.
5. **Expressions:** none.
6–7. **Secondary / background:** none.
8. **Environment:** a quick shadow sweep (a key-light rotation ≤40°, which stays bright) and leaf flutter.
9. **Framing:** macro, with the bud centred in the upper-middle.
10. **Camera:** a slow continuous 30° orbit around the branch.
11. **Focus:** the bud.
12. **Retention:** visual suspense, then a small reward (the leaf tip).
13. **Transition:** the orbit continues and the bark/tape fade to X-ray (rack focus into the layers).
14. **SFX:** soft leaf-flutter bed (visible leaves) · tiny creak as the bud swells f700 · a soft "tick" as the leaf tip unfurls f785.
15. **Required:** same as Beat 1, plus the leaf-tip mesh.
16. **Animation:**
    - The bud swells by shape key (+15%). The leaf tip grows by scale from its base.
    - Light: rotate the sun only (no exposure drop; style_check on f535, f680 and f828).
17. **Continuity:** the tape wrap is identical to the end of B1.

### Beat 3 · 13.8–20.7 s (f829–1242): fusion → its own branch
1. **Shot:** 3
2. **Timestamps:** 13.8–20.7 s
3. **VO:** S3
4. **Primary action:**
   - 13.8–17 s: **X-ray cutaway.** The bark and tape go 85% transparent (shader mix, the camera stays outside). Inside, two thin glowing rings line up: the plum cambium (teal-green) and the bud cambium (warm peach-orange).
   - On "fused" (14.6 s) the glowing filaments bridge and the two colours blend into one ring.
   - 17–20.7 s: the X-ray fades back. Time-lapse: the bud shoots out into a slim branch with leaves and **pink peach blossoms**, and the plum wood above is trimmed away (the real practice, shown by the branch section simply being absent once the camera pulls back; no self-moving cut).
5–7. **Expressions / secondary / background:** none.
8. **Environment:** blossom petals start drifting.
9. **Framing:** macro → close. The new branch grows upward, into the clean upper frame.
10. **Camera:** a push toward the rings (13.8–16 s), then a pull back and tilt up following the growing branch.
11. **Focus:** the rings, then the branch tip.
12. **Retention:** the colour-mix reveal (the most beautiful image), then growth momentum.
13. **Transition:** the pull-back continues into Beat 4 (a macro-to-wide pull-out).
14. **SFX:** soft crystalline shimmer as the rings glow f877 · gentle "knit" whoosh at the fusion f925 · organic creak-stretch of the growing branch f1045–1200 · leaf-unfurl ticks f1100, f1150 · blossom pop f1200.
15. **Required:** X-ray shader for bark/tape, ring meshes (thin tori + filament curves), growth branch.
16. **Animation:**
    - The filaments use a keyed trim factor (not Scene Time).
    - Branch growth: a separable branch sub-mesh with a growth-mask shader (alpha clip along a generated length gradient, keyed), plus leaf/blossom instances scaled by the same keyed value.
17. **Continuity:** the peach branch keeps this exact shape and blossom colour for the whole film (it is the spine).

### Beat 4 · 20.7–23.2 s (f1243–1392): reveal and repeat
1. **Shot:** 4
2. **Timestamps:** 20.7–23.2 s
3. **VO:** S4
4. **Primary action:**
   - The pull-out reveals the whole sunny plum tree with its one pink peach branch.
   - Leo stands at the trunk, three-quarter back, one arm raised to a lower branch where a **second graft** is already taped (a cherry-red tag on the tape). His hand is held behind the branch from the camera's view (no contact needed in frame).
   - On "repeated" (21.5 s) two more taped grafts catch a sun glint on other branches.
5. **Expressions/gestures:** Leo is small in frame (≤20% height), face away or in profile. The pose is held and life comes from the camera move plus a slight head tilt (bone or object rotation).
6–7. **Secondary / background:** none.
8. **Environment:** lawn sway, petals falling.
9. **Framing:** wide 9:16, the tree fills the upper 75%, Leo at lower third-left (above the caption band, or with the captions over the lawn only).
10. **Camera:** a fast eased pull-out from macro (with a camera whoosh) settling into a slow rising crane.
11. **Focus:** deep. The eye goes graft → tree → Leo.
12. **Retention:** scale surprise (macro → whole tree).
13. **Transition:** the crane keeps rising and starts orbiting into the crown for the bursts.
14. **SFX:** pull-out whoosh f1243–1300 · tape glint "ting"-free (no SFX for light) · Leo's cloth rustle as his arm settles f1320 · leaf rustle where his hand is f1330.
15. **Required:** Leo GLB, full tree, lawn, taped graft markers (tape mesh duplicates).
16. **Animation:**
    - Leo: quick auto-weight armature (a Rigify basic human or a simple 10-bone chain) for **one** raised-arm pose plus a head tilt and breathing. If that fails, keep his arms down, stand him 1 m from the trunk looking up, and show no grafting gesture.
    - No hand contact in frame.
17. **Continuity:** the sun direction for B4–B7 is fixed (afternoon, warm key from frame-left). Leo's position is fixed for B4 and B8.

### Beat 5 · 23.2–29.3 s (f1393–1758): the bursts
1. **Shot:** 5
2. **Timestamps:** 23.2–29.3 s
3. **VO:** S5
4. **Primary action:** a time-lapse. Taped grafts burst into branches **on the named word**, each with its own colour:
   - cherry (white blossom, red-tagged) 25.6 s
   - almond (pale pink) 26.0 s
   - peach (deep pink) 26.4 s
   - plum (white with a green eye) 26.8 s
   - then 6–8 more at 27.2–28.8 s (crimson, blush, cream) in a rippling cascade around the crown
5. **Expressions:** none (Leo is out of frame, below).
6–7. **Secondary / background:** none.
8. **Environment:** a petal flurry, bright sun flares through the blossom (no haze).
9. **Framing:** medium on the crown. Each burst lands upper-middle as the orbit brings it round.
10. **Camera:** a 120° orbit around the crown at branch height, timed so each named burst is screen-centre on its word.
11. **Focus:** each burst in turn (a quick rack per burst).
12. **Retention:** a rhythmic payoff every 0.4 s, colour escalation and a "how many?" count.
13. **Transition:** the orbit ends looking down at the trunk, and the camera tips down into the dive.
14. **SFX:** soft woody "pop + blossom flutter" per burst f1537, f1561, f1585, f1609, then a lighter cascade at f1633–1729 (gain −3 dB each, never stacked louder than the VO) · orbit whoosh f1400.
15. **Required:** 10–12 separable branch sub-meshes (from the tree model, or the same branch duplicated and re-posed), blossom instances in 6 colours.
16. **Animation:**
    - Same growth-mask method as B3, with keyed values per branch (not Scene Time).
    - Overshoot 5% then settle (squash/stretch on the blossom scale).
17. **Continuity:** each branch's blossom colour → its root-pulse colour (B6) → its fruit (B7–8). Log a colour table in the build README.

### Beat 6 · 29.3–36.2 s (f1759–2172): one trunk, one root system
1. **Shot:** 6
2. **Timestamps:** 29.3–36.2 s
3. **VO:** S6
4. **Primary action:**
   - The camera dives down the trunk ("trunk" 32.1 s).
   - At ground level the earth is a **clean cutaway section**, like a glass-walled diorama: a lit soil face, the camera outside it.
   - Below sits a glowing root network ("root" 33.7 s). Pulses in **every blossom colour** stream up the roots, converge into the single trunk and shoot up.
5–7. **Expressions / secondary / background:** none.
8. **Environment:**
   - Soil is a warm brown with highlight specks. Roots are glossy, with emission veins in cyan, teal and the branch colours.
   - The above-ground lawn stays visible at the top of the frame, so the frame never goes dark. Fill light keeps the exposure bright.
9. **Framing:** a vertical frame suits a trunk-to-roots composition. The cut line between lawn and soil sits at about 30% frame height.
10. **Camera:** a downward crane/dive (whoosh), easing to a slow drift across the cut face, **never entering the soil mesh** (the camera stays ≥10 cm in front of the section plane).
11. **Focus:** the pulses converging.
12. **Retention:** a hidden-world reveal (the strongest wonder beat), with colour callbacks.
13. **Transition:** the camera **rides the pulses back up** the trunk (a motivated match-move).
14. **SFX:** dive whoosh f1759–1830 · soft soil-crumble as the section is revealed f1920 · low gentle flow-hum per visible pulse train f2000–2172 (no heartbeat-like rhythm).
15. **Required:** procedural root curves (curve → mesh, tapered) or a Sketchfab CC tree-roots model, a soil section block (Poly Haven soil texture), pulse emission (a moving gradient along the curve, keyed offset).
16. **Animation:** the pulse offset is keyed (not Scene Time), with a section-plane boolean or a modelled section face.
17. **Continuity:** the root spread matches the trunk position. The colours match the B5 table.

### Beat 7 · 36.2–42.3 s (f2173–2538): dozens of varieties at once
1. **Shot:** 7
2. **Timestamps:** 36.2–42.3 s
3. **VO:** S7
4. **Primary action:**
   - The pulses race up the trunk and into the crown. As each pulse arrives, its branch leafs out fully and sets **small green fruitlets** (dozens of branches, all different).
   - On "different" (39.4 s) the fruitlets swell and begin to colour.
5–7. **Expressions / secondary / background:** none.
8. **Environment:** the sun starts to lower and warm up (key colour temperature 5500 K → 3800 K; brightness held).
9. **Framing:** close → medium. Climbing the trunk, then a fan-out through the crown.
10. **Camera:** a vertical rise along the trunk (pulse-following), then a spiral out through the branches, never through leaves/branch meshes (path checked against the BVH).
11. **Focus:** the pulse heads, then the fruit clusters.
12. **Retention:** speed, the colour arrival and "dozens" made countable.
13. **Transition:** the spiral widens into the B8 orbit.
14. **SFX:** rising whoosh with the pulses f2173–2290 · leaf-rustle swells as the branches fill f2300 · tiny soft fruit "plinks" as the fruitlets swell f2337–2450 (sparse, 4–5 only).
15. **Required:** fruit instancer (Geometry Nodes on the branch tips, a variety ID per branch).
16. **Animation:** fruit scale/colour is driven by one keyed "ripeness" value per branch group.
17. **Continuity:** the peach branch (spine) is visible at 37 s with its tape still on.

### Beat 8 · 42.3–51.5 s (f2539–3090): 40 fruits, golden hour, loop
1. **Shot:** 8
2. **Timestamps:** 42.3–51.5 s
3. **VO:** S8 (ends 49.2 s), then the tail.
4. **Primary action:**
   - A wide **360° orbit** of the tree, completed 42.3 → 50.0 s.
   - Leo stands under it, looking up (same spot as B4).
   - On "40" (48.0 s) every fruit finishes ripening in a cascade: about 200 fruits in 40 hue/shape variants.
   - 49.5–51.5 s: the orbit eases into a push toward the first peach-on-plum graft (tape visible, a fat peach hanging). This is the loop to frame 1.
5. **Expressions:** Leo's smile is fine at this distance (≤20% frame height). He never gets a face close-up. Optional slow head tilt.
6–7. **Secondary / background:** none.
8. **Environment:**
   - Golden hour = a **low warm sun (orange key) and long shadows**. The sky stays on the mandated gradient (no sunset sky change, no haze).
   - Teal fill keeps the orange/teal contrast. Petals are gone and the leaves sway.
9. **Framing:** wide 9:16. The tree fills the frame and Leo sits lower-centre, above the caption band (or the captions sit over the lawn).
10. **Camera:** a constant-speed orbit (about 47°/s, smooth, no jerk) with a slight rise. Final push-in 49.5–51.5 s.
11. **Focus:** deep, then a rack to the graft at the end.
12. **Retention:** a colour explosion on the number, the orbit reveals new fruit every second, and the loop rewards a rewatch.
13. **Transition:** the loop to frame 1 (same branch, same angle).
14. **SFX:** orbit whoosh (soft) f2539 · leaf rustle bed · cascade of soft fruit "plinks" timed to visible ripening f2857–2930 · Leo's cloth rustle on the head tilt f2700 · final gentle branch creak as the camera arrives at the graft f3000.
15. **Required:** the full tree, Leo, lawn, fruit set, logo.
16. **Animation:**
    - **Logo: DA KRAS FILMS from f2970 to f3090 (2.0 s)** in the clean upper sky (top 20% of the frame), away from the captions. Use `DaKrasFilms_logo_dark.png` on the light sky (check the contrast; use white if the deep #0E8FCF top reads better).
17. **Continuity:** fruit colours by branch = the B5/B6 colour table. Leo is at the B4 position. The sun direction is the same as B4–B7.

## Phase E: audit
**Pass 1 (as a viewer).**
- MUTE: pass. Every sentence has its own visual event.
- CLARITY: pass.
- PREDICTABILITY: **weak at B2.** A 5 s bud-only orbit risks being "obvious after 1 s".
- CONTINUITY: **fail risk.** Wrap completion was off-screen with no hand (the tape would look self-wrapping).
- PERFORMANCE: **fail risk.** An unrigged Leo in B4 reads as a mannequin.
- PAYOFF: pass.
- REWATCH: pass. The colour-coded pulses, and the first graft's tape still visible in the final orbit.
- PRODUCTION:
  - **risk** at B6: the camera passing the ground plane.
  - **risk** at B5: 0.4 s word spacing for 4 bursts on an orbit.
- ORIGINALITY: pass.
- Fault gates: **hand gate fail risk** (two hands in B1 with the knife and the chip).

**Fixes.**
- B2: added the days-passing shadow sweep, the bud swell and the leaf-tip reward on "didn't die".
- B1/B2: the hand makes a visible tape pass and leaves frame during the arc. The wrap finishes while the camera passes behind the branch, so no tape moves by itself on screen.
- B4: one auto-weighted raised-arm pose plus head tilt and breathing. The fallback is arms down, looking up, no gesture. Leo is held small.
- B6: a modelled soil section face with a camera clearance of ≥10 cm and the lawn visible at the top.
- B5: the orbit is pre-timed so each named burst is centred on its word, and the extra bursts cascade.
- B1: knife and chip are sequential, one hand at a time, each arm off a frame edge. No two-hand contact.

**Pass 2.**
- MUTE, CLARITY, PREDICTABILITY, CONTINUITY, PERFORMANCE (with fallback), PAYOFF, REWATCH (2+ details), PRODUCTION (fallbacks below), ORIGINALITY: **PASS**.
- Gates: hands staged one at a time with the arm to the frame edge; no camera in meshes; no hold >2 s (every beat has a camera move); logo 2.0 s; SFX only from visible sources (no bells, clocks or heartbeats); bright frame 1; facts checked. **PASS.**

## 3 biggest risks (with fallbacks)
1. **Macro finger contact (B1).** Use a separate MPFB hand+forearm (pinch / wrap_grip presets, Child Of, no gap), checked by `body_prop_cross` at the first, middle and last frames. Fallback: the thumb only, pressing the chip with the rest of the hand out of frame-right. The tape pass is shown as the tape end held against the branch while the camera arcs away.
2. **Branch growth on a downloaded tree (B3, B5, B7).** It needs separable branches. Use a growth-mask shader with keyed values (not scale-inflation). Fallback: duplicate one clean branch sub-mesh, re-pose it 10–12×, and grow it with a Build-style length mask. The fruit/blossom instancers read the same keyed value.
3. **Unrigged Leo plus the underground dive (B4/B8, B6).** Keep Leo ≤20% of the frame height, with no face close-up and no walking; quick auto-weight for one pose, or the static "looking up" fallback. The dive uses a modelled section face (camera never inside the soil) and must pass style_check for brightness on f1900–2100.

## Production notes for the build session
- **Assets:**
  - Tripo: none new (reuse the Leo GLB 01a28009…).
  - Free: Sketchfab CC fruit tree (credit it if CC-BY), Sketchfab CC0 knife, scanned fruits (5–6), Poly Haven grass/soil/bark textures.
  - MPFB hand.
  - Procedural: tape, cambium rings, roots, blossom, sky gradient.
- **Render:** macro DOF and emission are cheap. The B8 wide has about 200 instanced fruits and leaves, so cap the samples (adaptive, denoise) to stay ≤120 s/frame. Test f1, f1000, f1950, f2900 and f3060 with `style_check.py`.
- Drive every event from keyed values (retime-safe). Keep the colour table (branch → blossom → pulse → fruit) in the build README.
