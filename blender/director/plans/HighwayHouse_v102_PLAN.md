# C32 "They Built A Highway Around His House": Final Animation Production Plan (v102)
Director plan, Dec 17 2026. Build folder: `blender/HighwayHouse_v102/` (new; v101 stays untouched). Supersedes v101, which the client called "sucks".
VO: `blender/briefs/batch3/vo/C32_VO.mp3` + `C32_VO.words.json`, 42.9 s · frames 1–2574 @60 fps (frame = 1+round(t×60)) · 1080×1920 · Cycles · ONE continuous camera.
Status: **AUDITED, pass 2 = PASS (see Phase E).**

**Why v101 failed, and what v102 changes:**
- v101 used hard cuts, and its flash-forward hook showed a ring that was already built. v102 uses one camera and tells the story step by step (client note 1).
- In v101 nobody acted: there were no close-ups, a still homeowner and 0.65 expression changes per face-second. v102 puts an expression key on every beat, adds close-ups on the emotional beats and stages a clean arm-cross refusal.
- v101's road appeared as a mask wipe. In v102 machines visibly build it and it splits around the house.
- v101 had no tunnel construction. v102 shows it as a side cutaway with a crane and precast boxes.
- v101 never went fully to night. v102 has a real day→night change and a night interior shake.

## Phase A: research and comprehension (reused from v1, condensed)
- **Real case:** the Jinxi "nail house", Jiangxi, China (reported Jan 2025). The owner refused a relocation package of about ¥1.6 M (≈ US$200,000) plus homesteads. An elevated highway was built around the house, with an underpass so he could get in and out. He said he "regrets it a bit" because of noise and dust, and later reports say he moved out. Sources: [SCMP](https://www.scmp.com/news/people-culture/environment/article/3296356/china-most-stubborn-nail-house-owner-regrets-not-selling-highway-was-built-around-home), [The Star](https://www.thestar.com.my/aseanplus/aseanplus-news/2025/01/30/china-most-stubborn-nail-house-owner-regrets-not-selling-before-highway-was-built-around-home), [Carscoops](https://www.carscoops.com/2025/08/mans-stubborn-gamble-leaves-his-house-surrounded-by-massive-highway/), [Oddity Central](https://www.odditycentral.com/?p=84031) (moved out: single, weaker source).
- **Client setting:** American rural edge, our own cast (Harold Pickett, the owner; Benny Walsh, the developer). No country, real names or Chinese signage on screen, which keeps it true to the generic VO.
- **Accuracy decisions:**
  - The cheque reads **"$200,000.00"**, the real ≈ figure, so it is "more than $200,000". The caption at the VO word "$200,000" (f264) reads "MORE THAN $200,000", so "$200,000" is readable at 4.38 s exactly as the client asked. If the client insists on a cheque reading "$200,000", it is a one-texture swap; note it on delivery.
  - The tunnel is precast concrete box culvert sections (the standard method for an underpass beneath a road) lowered by a mobile crane into an open trench, then backfilled and repaved. A real build takes weeks, so it is shown as a time-lapse.
  - Road build order: grader levels the base → asphalt paver lays a mat → steel roller compacts it. Workers in hi-vis stand beside the machines.
- **Needed. Characters (cast only, no new generation):** `characters/cast/06_HAROLD_PICKETT` (70s, skinny, white moustache, light-blue shirt, khaki trousers) and `04_BENNY_WALSH_suit` (navy suit, chubby, glasses). Both must have the shape keys blink_L/R, eyes_wide, brows_up/down/angry/sad, smile, frown, happy, sad, angry, vis_A/E/O/M, a Jaw bone and eye bones. 4–6 tiny background road workers in hi-vis appear in wide shots only (low-poly, ≤6% frame height, never a face).
- **Assets (free first, Sketchfab CC0/CC-BY only; record each in CREDITS.md):**
  - Buildings and machines: the house ("American House", recoloured white clapboard + red door), motor grader, asphalt paver, tandem road roller, mobile crane, dump truck.
  - Traffic: 4 sedans/hatchbacks, 1 semi truck + trailer.
  - Fallbacks: Quaternius CC0 vehicle packs, Kenney Car Kit (CC0).
  - Procedural: terrain, the road (curve→mesh with keyed trim), the box culvert sections, the soil section face (cream/brown strata, not x-ray), kitchen (window, table, 3 cups, a framed picture, a pendant lamp), cheque, cardboard box with the printed DA KRAS FILMS logo, Harold's hatchback (Sketchfab).
  - Tripo: **none.**
- **Emotional beats:** surprise (offer) → stubborn refusal → pride (kept it) → surprise→annoyance (traffic) → exhausted anger (night shake) → sadness (moving out) → regret (look back).
- **Visually hard:** the road splitting round the house as a keyed build; the cross-section tunnel; day→night inside one camera; the clean arm-cross; the interior shake without making the viewer seasick.

## Phase B: approach (short)
1. **Literal chronology, step by step** (the client's outline). Clarity 5, feasibility 4.
2. Flash-forward hook, used in v101. Rejected by the client.
3. A "God's-eye diorama" that tracks only the road front. Strong on the build, but kills the faces (AR-17).

**Chosen: 1.** It gets its retention from a *moving road front* that the viewer watches approach the house (S1 open question: "will it hit the house?"), face close-ups on every emotional turn, and a loop ending that returns to the S1 aerial, now encircled.

## Phase C: visual narrative architecture
- **Hook (f1–90):** bright aerial, sky #5CCFF5→#0E8FCF. A fresh black asphalt strip runs straight at the camera across green open land. A grader, then a paver with a steaming mat, then a roller advance toward the lens, and the little white house with the red door sits dead in their path. The camera pushes toward the house as the road front closes in. Open question: **"is the road going to flatten that house?"**
- **Primary line:** road coming → offer (cheque) → refusal (head shake + arm cross) → machines resume → the road splits round the house → loop closed → tunnel built (cutaway) → he walks home through it → pride → traffic → day→night → night shake → morning, moves out with a box → looks back → regret.
- **Secondary line:** none (client's final word). Background = the build crew and traffic only, each reinforcing the beat narrated at that moment.
- **Escalation:** traffic density 0 (S1–S8) → first 2 cars (S9) → a steady stream (S10) → trucks at night (S11) → endless both ways (S13–S14). The house grows smaller in the frame across the film: hero (S2) → island (S6) → a speck in the ring (S14).
- **Reveals:** the split (S5, f700–788), the closed loop orbit (S6), the tunnel cross-section (S7), the night through the window (S11).
- **Anticipation threads:** the road front approaching (S1→S5, resolved at the split). The cheque held out (S2) is resolved by the refusal (S3), and its empty-hand echo returns in S14. The trench across the road (S7) is resolved when Harold walks through.
- **Callback:** Benny's held-out cheque hand (S2, f300) → Harold's open empty palm on "the money" (S14, f2455), framed in the same screen position (frame-centre-right, y≈900).
- **Loop ending:** the S14 crane-up ends on the S1 aerial composition (same lens, heading and house position, y≈760). The road that was coming at the house in f1 now surrounds it.
- **Camera route (one camera, ~1 angle change per second):**
  1. Aerial push.
  2. Descend to the porch two-shot.
  3. Arc to a close on Harold.
  4. Rise with Benny's arm sweep.
  5. High time-lapse orbit.
  6. Drop along the road edge until the grass lip wipes the lens into the side cross-section.
  7. Track Harold through the tunnel and up into the yard.
  8. Arc round to his face.
  9. Whip with the first car.
  10. Rise to a 3/4 over the porch while day becomes night.
  11. Push through the kitchen window.
  12. Morning: lead Harold out of the door.
  13. A truck crosses the lens as the camera rises over the road, and he is already on the outer side.
  14. Close on his face, then a crane-up into the loop.

## Phase D: shot plan
**Global:**
- **Caption band:** y 1150–1450 px of 1920. Faces, the cheque, the logo and key action stay in y 250–1100.
- **Sky:** day = gradient #5CCFF5 (horizon) → #0E8FCF (top), no clouds. Night = #2E86BF → #0B4F86, with a moon key at 0.35 strength, streetlights along the road and headlights; luma floor 0.25.
- **Look:** STYLE_BIBLE (teal environment, warm subjects, AgX Punchy).
- **Physics:**
  - Every vehicle follows a path curve snapped to the terrain.
  - Wheel rotation is driven by distance / (2πr) (driver on the path offset).
  - Machines' path offset is driven by the same value as the road trim end, so the paver is always AT the front of the fresh asphalt.
  - Nothing floats: tyres touch the ground. Check it in a side render of S1/S5/S10.
- **Walks:** CMU mocap with foot lock. Benny walks confidently at 2.0 steps/s. Harold walks at 1.9 in S7 and sadly at 1.6 in S12.
- **AR-01** applies to every shot: blinks every 2–4 s plus one on every turn. Blink frames are listed per shot.
- **AR-13** applies to every shot: breathing and micro head drift on every visible character, and camera never still >15 f.

### S1 · f1–174 · "His house stood directly in the path of a new road," · HOOK
- **Action:** a straight dirt corridor (staked, graded) runs from the horizon toward the camera. Machines advance toward the lens in convoy, all wheels and rollers turning: grader first, paver 8 m behind laying black asphalt (trim end keyed from 0.30→0.42), roller behind it. Three hi-vis workers walk beside the paver. The house is 60 m ahead of the front, dead centre, in the corridor.
- **Camera:** starts 25 m high behind and above the paver, tilted 35° down. The road leads straight up the frame to the house (y≈760). Push forward and down along the road over the machines (follows their advance, AR-16), passing over the grader at f120 (motion blur). The house grows from 10% to 25% of the frame width by f174. On "path" (f91) a 5° roll-correct locks the road onto the house's centre line.
- **Faces:** none (wide). 0 contacts.
- **SFX:** diesel engine bed (grader + paver, panned to their positions) from f1. Grader blade scrape on gravel at f20. Paver hopper clank at f60. Roller drum vibration hum from f90. Air whoosh as the camera passes over the grader at f118–130. Worker boots on gravel (2 steps) at f140 and f155.
- **AR:** 13, 16.

### S2 · f175–434 · "so developers offered him more than $200,000 to move."
- **Action:** the camera descends to the porch of the white house (the machines are parked and idling, far behind in the background, out of focus).
  - Benny walks up the path toward the porch at 2.0 steps/s, chest out, smiling (f175–250). He stops at the bottom step and does a weight shift.
  - Harold opens the screen door from inside (his hand is on the inner frame, off the camera side) and steps out onto the porch at f205.
  - Benny raises the cheque from his inner jacket (already in his right fist, thumb on the front) to chest height, then extends it toward Harold at f262 (stroke 8 f, landing on "$200" f264). He holds it there with a small presenting wiggle.
  - Camera push-in: the cheque fills ~30% of the frame width at y≈650, "$200,000.00" readable f290–400, Harold's face sharp above it.
- **Expressions:**
  - Benny: smile + brows_up at f186 ("developers"). Wider smile + eyes_wide on "offered" (f204). A head tilt + raised brows sell on "$200,000" (f264). Small nod on "move" (f378).
  - Harold: on the door opening f205, neutral→brows_up (8 f). **Surprise** on "offered" f210: eyes_wide 5 f, brows_up, jaw drops 4 f later (AR-09). On "$200,000" f266, eyes dart to the cheque (saccade 3 f) and back to Benny's face at f300. Suspicious squint (brows_down 50%, lids 30%) on "move" f378.
  - Blinks: Harold f230, f330, f400; Benny f200, f310, f420.
- **Camera:**
  - f175–235: descending crane from the aerial to chest height, arriving behind Benny's right shoulder, so the cheque hand is on the camera side.
  - f235–300: arc 20° right as Benny climbs (follows his step).
  - f300–400: push-in to the cheque + Harold's face.
  - f400–434: drift left, rising over the cheque to Harold's face (lead into S3).
- **Hand contacts:** (1) Benny's right fist round the cheque (cheque parented to the hand bone, fingers closed ≥4 f before he shows it, AR-11).
- **SFX:** footsteps on a concrete path ×4 at f180, 210, 240, 268. Screen-door creak at f200, spring at f215. Porch board creak under Harold at f222. Suit cloth rustle at f255. Paper flick of the cheque at f264. Distant machines idle under it.
- **AR:** 01–04, 07, 08 (surprise 4–6 f), 09, 10 (cheque on "$200"), 11, 12, 13, 14 (suit tail lag after the stop), 16, 17 (face ~70% of shot).

### S3 · f435–521 · "He refused." · REFUSAL (close)
- **Action:**
  - On "refused" (f444), Harold gives a **clear head shake**: 3 swings ±25°, each 10 f, eased, f444–476, brows_down + angry 40%, lips pressed (frown).
  - f470–490: he crosses his arms in a **clean pose**. The left forearm sits over the right at chest height, the forearms 2–3 cm apart (they never touch), the hands tucked flat at the opposite biceps outside the sleeve. Elbows ~12 cm off the torso. Pose ready at f490 with a 10 f settle (AR-14), chin up.
  - Benny's smile drops (8 f, f478–486) to a flat mouth with brows_up_inner, and the cheque lowers 20 cm (lag 4 f).
- **Camera:** close-up on Harold (face ≥30% frame width), slow arc 12° left from f435 to keep the forearms visible and uncrossed in silhouette. At f492 a 6 f mini-push toward his face lands the stubborn chin-up (AR-16). Benny's shoulder + lowered cheque are soft at frame-right edge.
- **Blinks:** Harold blinks at f446, the start of the shake (AR-03), and again at f500. Benny blinks at f480 with the drop.
- **SFX:** shirt cloth swish on each shake at f446, 456, 466. Arm-cross cloth rub at f482. Porch board creak (weight shift) at f505. Cheque paper flutter at f484.
- **Hand contacts:** (2) Harold's arm cross (self-contact; per-frame self-intersection check, 0 hits required, see risks).
- **AR:** 01, 03, 05, 07, 08, 09, 10 (the shake starts on "refused"), 13, 14, 16, 17 (close-up).

### S4 · f522–636 · "So instead of demolishing the house,"
- **Action:**
  - Benny exhales, turns away (eyes lead 6 f, head, shoulders +5 f, hips +5 f, AR-04/06) and walks down the path at 2.0 steps/s.
  - At the property line the grader idles with its blade raised and aimed at the house ("demolishing" f554).
  - On f554 Benny stops, glances back at the house (brows_down, frown, annoyed), then on f590 he makes a big **left-arm sweep** in a curve ("go around") toward the operator. The grader's blade lowers and it turns away on a curve (f600–636), wheels turning.
  - Harold stays on the porch, arms still crossed, then uncrosses at f600 (check), chin up, small satisfied nod at f620.
- **Camera:** pulls back from Harold's close-up (f522–560), then rises and turns to follow Benny's arm sweep (f590, starts within 4 f, AR-16), lifting to 12 m to see the grader curve away.
- **Faces:** Benny medium on the turn-back (f554–600), Harold medium in the foreground.
- **Blinks:** Benny f530 (turn) and f560. Harold f540 and f610.
- **SFX:** Benny's shoes on the path at f530, 560, 590. Sleeve whoosh on the arm sweep at f592. Grader engine revs at f598. Hydraulic hiss of the blade lowering at f604. Gravel crunch under the grader tyres from f610.
- **Hand contacts:** (1, continued) cheque at Benny's right side.
- **AR:** 01, 03, 04, 05, 06, 07, 10 (sweep on "house"/plan), 12, 13, 14, 16.

### S5 · f637–788 · "they built the highway around it." · THE SPLIT (time-lapse)
- **Action:** time-lapse, with a sun shadow sweep (still bright). The straight road front reaches ~25 m before the house. At "built" (f651) the corridor **forks**: two staked dirt branches arc left and right round the plot. Two crews work in parallel, all wheels turning:
  - Branch L: grader cuts the base (f651–700), paver lays asphalt (trim keyed 0→0.6), roller follows.
  - Branch R: dump truck tips gravel at f667, then grader and paver.
  - Hi-vis workers rake the asphalt edge on each side.
  - On "around" (f695) both asphalt fronts pass the house's flanks.
  - Harold is a tiny figure on the porch (no face).
- **Camera (revised in audit pass 1):** f637–700 high 3/4 (30 m), with the fork appearing → f700–760 dip to 10 m skimming beside the L paver (wheels and the hot mat in the foreground) → f760–788 rise and swing toward the gap between the fronts. Each move follows a machine's advance (AR-16), and the house stays near centre (y≈760).
- **SFX:** paver auger churn at f651. Dump-truck tipping gravel rush at f667. Grader scrape at f680. Roller hum at f700. Reverse beeper from the visible dump truck at f720–745. Timelapse-paced engine bed, kept low under the VO.
- **Hand contacts:** none.
- **AR:** 13, 16.

### S6 · f789–900 · "The road surrounded the property,"
- **Action:** both branches curve in behind the house and **rejoin** into one road (the fronts meet at "surrounded" f811, f805–815). The rollers pass each other, and a worker waves a flag at the join. White lane paint sprays on (striping truck) f830–890. The loop is complete: the house sits on its green island.
- **Camera (revised in audit pass 1):** f789–811 completes the 60° swing down the closing gap. f811–900 cranes up as the fronts meet, passing over the porch, where **Harold does a triumphant mini fist-pump** (hands apart; smile change on "property" f860; blink f845; face ≥8% width for 60 f). It ends at 45 m on a 3/4 view of the full ring.
- **SFX:** two rollers pass with a hum crossfade at f811. Paint sprayer hiss at f830. Flag cloth flap at f815.
- **AR:** 01, 07, 10, 13, 16, 17.

### S7 · f901–1214 · "and a concrete tunnel had to be installed just so he could still enter and leave his own home." · TUNNEL CUTAWAY
- **Action:**
  - f901–935: the camera drops along the road edge to ground level. The grass lip crosses the lens (8 f wipe with blur). During the wipe the section boolean switches on, revealing a **side cross-section**: the ground is cut away with a cream/brown soil face, the road layer on top, and a trench across the road (excavator parked beside it).
  - **Time-lapse:** on "concrete" (f917) the mobile crane lowers box section 1 on slings into the trench (cables taut, f917–960). Box 2 follows (f960–1000), then box 3 (f1000–1030). Each box touches down with a dust puff and a settle of 6 f (AR-14), staggered ≥4 f.
  - Backfill soil slides in (f1030–1050), and the road layer re-paves over the top (paver pass f1045–1065).
- **Harold:** f1066–1214, he enters the tunnel from the outside steps (frame-left) at 1.9 steps/s ("enter" f1073). He walks through the bright-lit box tunnel (warm strip lights, teal concrete bounce) in profile, then climbs the steps on the house side ("leave" f1109). He crosses the yard and reaches his porch door at "home" (f1146–1180), and turns his head toward camera with a small smirk (f1180).
- **Expressions (Harold):** neutral-content walking. At f1095 a look up at the ceiling (eyes lead 5 f): brows_up, impressed. At f1150 a satisfied smile at his door. Blinks at f1080, f1130 and f1182 (the turn).
- **Camera:** side-on track at tunnel height, moving with Harold (starts within 3 f of his first step). At the steps it cranes up with him to yard level (f1110–1150), then arcs 25° toward his face (f1160–1214).
- **SFX:** crane winch whine at f917. Chain/sling clink at f925. Concrete box thud at f958, 998 and 1028. Dust puff hiss at f960. Backfill soil rush at f1032. Paver churn at f1048. Harold's footsteps on concrete with a tunnel echo at f1073, 1103, 1133 (then on steps at f1110 and f1125). Porch board at f1170.
- **Hand contacts:** none (he walks hands-free; the porch door is already open).
- **AR:** 01, 03, 04, 07, 12, 13, 14, 16, 17 (face ~35% of the shot).

### S8 · f1215–1370 · "At first, he had managed to keep the house." · PRIDE
- **Action:** Harold steps down into the sunny yard, turns to face the house (eyes lead, head, shoulders, hips, AR-06), and looks it up and down.
  - On "managed" (f1269) he puffs his chest with a deep breath, a proud smile and brows_up.
  - On "keep" (f1297) he makes an open-palm "see?" gesture toward the house with his right hand (stroke 8 f, hold 18 f, hands apart).
  - Then he nods twice (f1320–1350).
  - The ring road is empty and clean behind him.
- **Camera:** arcs from behind him (the house in view) round to a medium-close of his face (f1215→1300, matches his turn, AR-16), then a slight push on the proud smile (f1300–1370). Face ≥15% frame width.
- **Expressions:** content at f1226 ("first"). Pride on "managed" f1269 (happy 70%, smile). Smug on "keep" f1297 (smile + slight brow raise). Relaxed exhale at f1340.
- **Blinks:** f1230 (turn), f1305, f1365.
- **SFX:** footsteps on porch steps then grass at f1218, 1248, 1278. Shirt rustle on the gesture at f1297. Nose exhale on the breath at f1340 (visible chest rise).
- **AR:** 01, 03, 04, 05, 06, 07, 08, 10, 13, 14, 16, 17.

### S9 · f1371–1484 · "But then the traffic started."
- **Action:** f1377: the first car enters along the ring from frame-right (wheels turning) and passes 12 m behind Harold at "traffic" (f1400). His eyes snap to it (3 f), then his head turns 70° (24 f, eased), shoulders follow +5 f. A second car follows at f1430, and a third at f1465.
- **Expressions:** surprise on "But" f1371 (eyes_wide 5 f, brows_up). Annoyance builds over "started" f1417–1450 (brows_down + angry 50%, frown, 12 f). He follows the third car with his eyes only.
- **Camera:** whip pan 50° with the first car (f1395–1405, 10 f, motion blur), settling back onto Harold's face in a medium-close (f1420–1484). Face ≥25% from f1430.
- **Blinks:** f1398 (on the turn), f1440, f1480.
- **SFX:** car pass-by doppler whoosh at f1400, 1432, 1467 (each matches a visible car). Tyre hum on asphalt under each.
- **AR:** 01, 03, 04, 05, 07, 08, 09, 13, 16, 17.

### S10 · f1485–1646 · "Cars passed beside him all day and night," · DAY→NIGHT
- **Action:** Harold sits on the porch step, elbows on his knees, hands apart and loose. Cars stream both ways (a car every ~0.4 s, staggered).
  - On "day" (f1578) the sun drops: the sky ramps from the day gradient to the night gradient over f1578–1630. Headlights and taillights switch on staggered from f1595, streetlights from f1605, and the porch lamp from f1610.
  - The light never goes below the readable floor. A warm porch light keys Harold's face.
- **Expressions:** irritated on "Cars" f1485 (brows_down 60%). His eyes flick after a passing car on "beside" (f1518). On "night" (f1608) a tired heavy-lidded blink (20 f) and a slow head drop of 10°. He rubs nothing: hands stay apart.
- **Camera:** rises from the porch to a high 3/4 (8 m) over his shoulder so the ring of traffic fills the background (f1485–1580, following a passing truck's direction). Then it slowly pushes down toward the lit kitchen window beside him (f1580–1646).
- **Blinks:** f1500, f1560, f1608 (slow).
- **SFX:** pass-bys at f1490, 1515, 1545, 1570, 1600 and 1630, each on a visible car crossing frame centre (alternate L/R pans). Porch lamp switch-on buzz at f1610 (visible bulb).
- **AR:** 01, 02 (sad blink), 07, 08, 13, 16, 17 (face ~45%).

### S11 · f1647–1889 · "while heavy trucks created enough vibration to make the house shake." · NIGHT SHAKE
- **Action:** the camera pushes through the open kitchen window (the frame edge crosses the lens in 6 f; no mesh penetration, it passes through the opening). Night interior: warm pendant lamp, teal walls.
  - Harold (same light-blue shirt, sleeves rolled) sits at the table, with 3 cups and a framed picture on the wall behind him.
  - Through the window, the headlight glow of a semi truck grows (f1652 "heavy"). The truck passes the window f1669–1770, and its trailer side reads **DA KRAS FILMS** (lit by streetlight, ≥90 f).
  - **Vibration** on "vibration" (f1736): the cups rattle (noise-modifier rotation/location, staggered ≥4 f: cup1 f1736, cup2 f1741, cup3 f1747). The lamp sways ±6°, with the overlap lag 4 f. Harold's tea surface ripples.
  - On "shake" (f1819) the picture frame **tilts** 12° on its nail, with a 10 f settle.
- **Harold's reaction:**
  - His eyes snap to the cups (f1738).
  - Glare up at the swaying lamp (f1790).
  - **Annoyed close-up** at "shake": brows_angry, frown, nostrils flare (angry 70%), jaw clenched.
  - He looks at the tilted frame, then straight to camera with a flat "really?" face (f1850).
- **Camera:** after the window push, it drifts to a medium two-thirds of Harold + the cups (f1690–1780). A gentle 2–3 px camera tremor runs while the truck passes (f1730–1830, the shake is on the camera too, low amplitude, no nausea). Then a push to the close-up (face ≥30%) at f1800–1889.
- **Blinks:** f1660, f1740 (startle, a fast 8 f blink), f1830.
- **SFX:**
  - Truck engine rumble rising from f1652, peaking at f1720, panned with the visible truck.
  - Cup rattles: ceramic clinks at f1736, 1741, 1747, 1760 and 1775.
  - Lamp chain creak at f1745. Picture frame scrape on the wall at f1819. Window glass buzz at f1725 (the visible pane vibrates).
- **Hand contacts:** none (his hands rest flat beside the cup, apart, no grip).
- **AR:** 01, 03, 04, 07, 08 (startle 4–6 f), 09, 13, 14 (stagger), 16, 17 (close-up).

### S12 · f1890–2162 · "Eventually, living there became so miserable that he moved out anyway." · MOVING OUT
- **Action:**
  - Night→morning: the window light ramps to bright day over f1890–1935 and the sky returns to the day gradient.
  - The same kitchen is now bare, with a closed cardboard box on the table. The box has the **DA KRAS FILMS** logo printed on its side facing camera.
  - Harold stands, shoulders slumped, and looks around the room (eye darts at f1945 and f1975).
  - On "miserable" (f2015) a long sigh: chest rise, shoulders drop.
  - f2030–2050: his hands shape flat palms ≥4 f before contact (f2042), the palms press the box sides, and he lifts at f2050 (no crouch needed, the box is on the table).
  - On "moved out" (f2076) he turns and walks out of the front door (open) at 1.6 steps/s (sad), box held at chest height, the logo facing camera f2060–2162 (≥1.5 s).
- **Expressions:** sad 60% on "Eventually" (f1890, a 30 f soft transition). Brows_sad + frown on "miserable" (f2015). A sad blink (20 f) on "anyway" (f2099). Lips pressed.
- **Camera:** after the light change, it leads Harold backward ahead of him, a medium shot at chest height (face + box + logo in frame, y 350–1050). It starts retreating within 4 f of his first step (AR-16), out through the doorway (the door is open, the camera passes through the opening) onto the porch, and down the yard toward the tunnel steps.
- **Blinks:** f1900, f1990, f2099 (sad 20 f).
- **SFX:** chair scrape at f1900 (he stands). Long exhale at f2015. Cardboard creak as the palms press at f2042. Box lift rustle at f2050. Footsteps on floorboards at f2076, 2113 and 2150. Porch screen-door spring at f2130 (the door swings on its spring after the box brushes it: no hand).
- **Hand contacts:** (3) Harold's two flat palms on the box (box parented between both hand bones, mid-palm, fingers straight and flat; check the box side for no finger penetration).
- **AR:** 01, 02, 04, 07, 08 (soft 20–40 f), 11, 12 (sad 1.6), 13, 14, 16, 17.

### S13 · f2163–2366 · "By then, the road was already finished around the property," · THE LOOK BACK
- **Action:**
  - f2163–2190: Harold descends the tunnel steps on the house side. The camera rises over the ring road, and a passing truck (the same DA KRAS trailer) crosses the lens (12 f wipe, f2190–2202, motion blur).
  - When it clears, Harold is emerging from the OUTER tunnel mouth into the gravel lot, with his hatchback parked there, trunk already open.
  - He sets the box into the trunk (f2232–2260: lowers, palms release flat, then hands come off 2 f after the box settles).
  - On "finished" (f2265) he stops and turns to look back across the finished ring road at his house (eyes lead 6 f, head 60° in 24 f, shoulders, hips).
  - Traffic streams both ways between him and the house.
- **Expressions:** sad-neutral at f2174. Wistful brows_sad on the turn (f2270). On "property" (f2313) his lips part slightly (jaw 10%) and he swallows: throat move + head dip.
- **Camera:** rises over the road, then descends behind Harold's left shoulder to frame him in the foreground (frame-left, face 3/4) with the traffic + house beyond, centre-right (f2210–2300). It arcs 30° round him toward his face as he turns (f2265–2366, starts within 4 f of his head turn).
- **Blinks:** f2180, f2268 (turn), f2340 (sad 20 f).
- **SFX:** footsteps on the concrete steps at f2165 and f2180. Truck whoosh past the lens at f2195. Gravel footsteps at f2210 and f2240. Box set into the trunk with a cardboard thud at f2255. Pass-by cars at f2280, 2310 and 2350, each visible.
- **Hand contacts:** (3, continued) box into the trunk.
- **AR:** 01, 02, 03, 04, 05, 06, 07, 13, 14, 16, 17.

### S14 · f2367–2574 · "and he regretted not accepting the money when he had the chance." · REGRET + LOOP
- **Action:**
  - **Regret close-up** f2367–2480: Harold's face fills ~35% of the frame width, with traffic blurred behind.
  - On "regretted" (f2382), brows_sad 80%, eyes glisten (spec boost), slow 30 f transition.
  - On "money" (f2455) his eyes drop to his right hand, which lifts into an **open empty palm**, palm up, at chest height (stroke 8 f, starts at f2449). This is the callback to Benny's held-out cheque in S2, in the same screen spot.
  - On "chance" (f2501), a slow sad blink (22 f), a small head shake (one swing ±10°, regret), then a breath out.
- **Camera:** close push-in (f2367–2440) → holds with micro drift on the palm beat → on "when" (f2468) cranes up and back, following his look back toward the house (AR-16), rising to the S1 aerial lens/heading (25 m, 35° tilt). The encircled house sits at y≈760 with traffic flowing round it. The final frame (f2574) matches S1 f1's composition, with the road now a ring.
- **Blinks:** f2385 (with the expression change), f2440, f2501 (sad 22 f).
- **SFX:** soft exhale at f2382 (visible chest/shoulder drop). Shirt cloth rustle on the palm lift at f2449. Traffic bed swelling with the rise from f2468. A pass-by whoosh under the lens at f2530.
- **Hand contacts:** none (open palm, no prop).
- **AR:** 01, 02, 03, 04, 07, 08 (soft), 10 (palm on "money"), 13, 16, 17 (close-up ~110 f).

## Hand-contact budget (max 6; used 3 + 1 optional)
1. Benny's right fist round the cheque (S2–S4).
2. Harold's arm cross (S3–S4, self-contact, gated).
3. Harold's two flat palms on the box (S12–S13).
4. Optional: none. Doors are pre-opened or spring-swung, so Harold never grips a handle.

Mandatory: a per-frame L-arm/R-arm/torso intersection check on both characters (0 hits). Full-resolution crops of f300, f490, f2050 and f2255.

## Caption list (3–5 words, mid-lower band y 1150–1450, white bold with dark outline)
| Frames | Caption |
|---|---|
| 1–174 | A HOUSE IN THE PATH |
| 175–263 | DEVELOPERS OFFERED HIM |
| 264–434 | MORE THAN $200,000 TO MOVE |
| 435–521 | HE REFUSED. (2-word exception for the punch beat; the alternative "HE FLAT OUT REFUSED" adds a word that isn't in the VO) |
| 522–636 | INSTEAD OF DEMOLISHING IT |
| 637–788 | BUILT THE HIGHWAY AROUND IT |
| 789–900 | THE ROAD SURROUNDED IT |
| 901–1009 | A CONCRETE TUNNEL INSTALLED |
| 1010–1094 | JUST SO HE COULD |
| 1095–1214 | ENTER AND LEAVE HOME |
| 1215–1370 | AT FIRST, HE KEPT IT |
| 1371–1484 | THEN THE TRAFFIC STARTED |
| 1485–1646 | CARS PASSED DAY AND NIGHT |
| 1647–1789 | HEAVY TRUCKS, ENOUGH VIBRATION |
| 1790–1889 | TO MAKE THE HOUSE SHAKE |
| 1890–2069 | LIVING THERE BECAME MISERABLE |
| 2070–2162 | HE MOVED OUT ANYWAY |
| 2163–2366 | THE ROAD WAS ALREADY FINISHED |
| 2367–2467 | REGRETTED NOT ACCEPTING THE MONEY |
| 2468–2574 | WHEN HE HAD THE CHANCE |

- **CC-BY credit line:** f1975–2275 (end −10 s → end −5 s), small, centred under the captions.
- **No frame stamp.**
- **Logo:** primary on the moving box f2060–2162 (102 f = 1.7 s, bright day, facing camera). Secondary on the truck trailer f1669–1770 (S11 window) and f2190–2202 (S13 lens wipe).

## Face and close-up budget (AR-17)
- **Face on screen:** S2 ~180 f, S3 87, S4 ~60, S7 ~110, S8 156, S9 ~100, S10 ~75, S11 ~200, S12 ~220, S13 ~150, S14 ~110. Total ≈ 1448 / 2574 = **56%** (target ≥35%).
- **Close-ups (≥25% width):** S3 87, S9 ~55, S11 ~90, S14 ~110. Total ≈ 342 = **13%** (target 5–10%+).

## Production notes for the build session
- **One shared outdoor set:** terrain 200×200 m, the house, and 3 road curves (trunk, branch L, branch R; plus the S1 straight approach and the outer service lot). Each is a curve→mesh with a keyed `trim_end`, and the machine path offsets are driven from it.
- **Tunnel section:** a boolean box on the terrain + road, enabled from f908 (during the grass-lip wipe) to f1150. The section face uses a cream/brown strata material. The tunnel box mesh lives in the same set, so it is reused at f2163–2210.
- **Kitchen:** a separate room placed behind the real house's window wall, so the window push is physically continuous.
- **Day→night:** keyed sky gradient colours + sun strength (5→0) + moon (0→0.35) + emissives. Night→morning: the reverse at f1890–1935.
- **Render budget:** about 60–90 s/frame at full resolution on CPU. Use instanced traffic (≤14 cars), 128 spp + denoise, and no volumetrics (the asphalt steam is a small sprite card).
- **Fallbacks:**
  - S5/S6 machines too heavy → keep 1 paver + 1 roller per branch, with workers as instanced cards.
  - Crane slings fail → the crane hook lowers each box on 4 straight cables parented to the hook.
  - Arm-cross intersection fails → a "hands at the belt" stubborn pose with hands apart + chin up + a stronger head shake.

## Phase E: retention and quality audit

### Pass 1 (as a first-time viewer on a phone, then as a rewatcher)
| Test | Result | Notes |
|---|---|---|
| L1 Primary narrative | PASS | One VO fact per shot, all key action in y 250–1100, clear of the caption band. |
| L2 Visual interpretation | PASS | The road front coming at the lens + the split round the house beats a literal top-down. |
| L3 Performance | **FAIL** | S10: Harold sits for 160 f with only two expression keys, and the "all day" beat (f1578) had no face change. S6: no face at all for 112 f. |
| L4–5 Secondary/background | N/A by client rule | Crew and traffic only reinforce the current beat. |
| L6 Anticipation | PASS | The road front (S1→S5), the cheque (S2→S3), the trench (S7), the truck headlight (S11). |
| L7 Cinematography | **FAIL** | S5→S6 is one continuous orbit for 264 f (~4.4 s) with the same composition: the angle doesn't change every ~1 s. |
| L8 Retention / static | PASS | No hold >15 f; the camera always moves with the action. |
| L9 Callbacks | PASS | Cheque hand → empty palm; S1 composition → loop ending; DA KRAS trailer S11 → S13. |
| MUTE | PASS | Road coming, cheque, head shake + arm cross, split, crane boxes, traffic, rattling cups, box, look back all read without sound. |
| CLARITY | PASS | The amount is on screen at "$200,000"; the split and the rejoin are framed top-3/4. |
| PREDICTABILITY | **FAIL** | S6 (rejoin) is obvious after its first second: the loop closes with no new information. |
| CONTINUITY | PASS | Car parked on the OUTER lot (it can't be inside the ring). Box logo side kept to camera. Sun from the left in day shots. Kitchen time: night S11 → morning S12. |
| PERFORMANCE | PASS (after the L3 fix) | See below. |
| PAYOFF | PASS | Every question is resolved; no DCU mystery. |
| REWATCH | PASS | (1) The paver is always exactly at the asphalt edge, i.e. the road is truly being laid. (2) Harold's empty palm at "money" sits where Benny's cheque was. (3) The final frame = frame 1 with the road now a ring. (4) The S11 trailer logo returns as the S13 lens wipe. |
| PRODUCTION | PASS w/ risks | ≤90 s/frame est., one camera, hands budget 3, camera through openings only (window and doorway, both ≥1 m wide, with the lens clear of the frame). |
| ORIGINALITY | PASS | Own cast, own staging, no reference shots copied. |
| Fault gates | PASS | Logo ≥1.5 s (box 1.7 s), SFX all visible-source (no horns, clocks, heartbeats), no gore, facts checked, frame 1 bright, night readable. |

### Fixes applied after pass 1
- **S10 performance:**
  - Add a head turn following a truck at f1545 (eyes lead 5 f, 30° in 16 f, with a blink).
  - On "all day" (f1559–1578), a weary eye-roll + exhale (brows_down → brows_sad, 12 f).
  - On "night" (f1608), the heavy-lidded sad blink as already planned.
  - Face expression changes now land on f1485, 1518, 1545, 1578 and 1608, which is ≥1 per 1.5 s.
- **S5/S6 cinematography + predictability:**
  - The orbit is broken into 4 distinct beats ~1 s apart:
    - f637–700: high 3/4, fork appears.
    - f700–760: dip to 10 m, skimming beside the L paver (machine-level, wheels and the hot mat in the foreground).
    - f760–811: rise and swing 60° to look down the gap between the two closing fronts.
    - f811–900: crane to 45 m as they meet, ending on the ring.
  - To give S6 new information and a face: at f840–900 the camera's rise passes over the porch, where **Harold stands with a triumphant mini fist-pump** (hands apart, no contact). He is visible at ≥8% frame width for 60 f, and his smile change lands on "property" (f860).
- These update the S5/S6 camera lines above. The face budget is now ≈ **58%**.

### Pass 2 (re-run of every test after the fixes)
| Test | Result |
|---|---|
| L1, L2, L6, L8, L9 | PASS (unchanged) |
| L3 Performance | PASS: every on-screen face changes within −6…+12 f of each VO beat (S2 4/4, S3 2/2, S4 3/3, S7 3/3, S8 3/3, S9 2/2, S10 5/5, S11 4/4, S12 4/4, S13 3/3, S14 3/3). Blinks ≤4 s apart everywhere a face shows. |
| L7 Cinematography | PASS: angle change ~every 1 s (S5/S6 now 4 beats). No repeated composition except the deliberate S1↔S14 loop match. |
| MUTE / CLARITY / PREDICTABILITY / CONTINUITY / PERFORMANCE / PAYOFF / REWATCH / ORIGINALITY | PASS |
| PRODUCTION | PASS with the 3 flagged risks below |
| Studio fault gates | PASS |
| AR-17 | Face ≈58%, close-up ≈13%: PASS (to be verified with `motion_check.py` on the preview) |

**VERDICT: PASS. Cleared for build** (style_check + motion_check + intersection check must pass on the preview before the client sees it).

**Open risks (build session must verify):**
1. **Arm cross (S3–S4):** the client wants it, but LESSONS bans crossed arms unless a per-frame intersection check shows 0 hits. Pose the forearms 2–3 cm apart, check, and use the fallback pose if any hit remains.
2. **Cheque amount:** "$200,000.00" (accurate) vs the client's "$200,000". The caption reads "MORE THAN $200,000" at f264. Flag it on delivery; the swap is one texture.
3. **Tunnel section boolean + the grass-lip wipe (S7):** the lens must never be inside terrain. Keep the camera ≥0.3 m outside the section plane and test-render f900–940 at full resolution. Fallback: a whip down past the road edge with the boolean already on, kept out of frame until the wipe.
4. **Night luma (S11)** and **style_check** on the night/kitchen frames. The interior must stay warm-lit with teal walls, and the window must show the night-blue sky gradient, not black.
5. **Caption exception:** "HE REFUSED." is 2 words. The client may want 3; the alternative is "HE FLAT OUT REFUSED" (not verbatim).
