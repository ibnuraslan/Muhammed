# WTF-019 "Orcas Smashing a Sunfish": Final Animation Production Plan (FAST PLAN)
Plan v1 · Status: **AUDITED (pass 2 PASS)** · 1080×1920 · 60 fps · Cycles · one continuous camera · documentary fact (stylised, no gore).
Script: `blender/briefs/sheet_dec23/WTF2_SCRIPTS.md` (verbatim below). VO: `blender/director/vo/WTF-019_VO.mp3` = **28.92 s = frames 1–1736**.
Proposed end-card tail (keeps moving): **frames 1737–1856 (2.0 s)**, which brings the film to 30.9 s. See Risk R6.

> "An orca grabbed a dead sunfish by its tail and held it in place while another orca accelerated toward it. Just before they collided, the first orca released the fish, allowing the other to slam into it so hard that thousands of fragments scattered through the water. A younger orca then swam into the cloud of flesh and started eating the smaller pieces. Scientists believe the adults may have been preparing bite-sized pieces for their young, although there's another possibility. The orcas might have been doing it for fun."

## A. Research (facts the visuals must respect)
- Source study: Ayres, Higuera et al., 2026, *Frontiers in Ethology*, doi 10.3389/fetho.2026.1835536. Two events in the **Gulf of California** (Jul 2024, Sep 2025).
  The fish was a **sharp-tail sunfish** (*Masturus lanceolatus*), already dead. One orca held it **by the tail fin** while another rammed it. The **juvenile collected the loose pieces**
  while the adults fed on the remaining carcass. The authors offer two explanations, juvenile feeding and play. Pitman (not involved) leans towards feeding, and Ayres says it could be both.
  Sources: frontiersin.org/journals/ethology/articles/10.3389/fetho.2026.1835536/full · scientificamerican.com/article/video-reveals-orcas-smashing-fish-to-smithereens-possibly-for-fun ·
  npr.org/2026/07/24/nx-s1-5905327/orcas-ram-sunfish-hard-explodes · discovermagazine.com (orcas-make-a-dead-sunfish-explode…).
- Accuracy notes for the build:
  - Sunfish: the sharp-tail has a **pointed central lobe on its clavus** (tail band). Modify a free mola model by adding that lobe. The fish is pale silver-grey, its eye is closed or flat, and it does not move by itself.
  - Juvenile orca: about half adult length. Its eye patch and belly are **tinted pale orange/peach**, which is accurate for young orcas and doubles as a rewatch detail.
  - Adults: one has the tall straight dorsal fin of a male and one has the curved fin of a female, so the viewer can tell holder from rammer. Orcas ram with the **head/rostrum**, not with an open mouth.
  - Warm tropical water means bright aqua water is plausible.
- Needs list. Cast: 2 adult orcas, 1 juvenile, 1 sunfish, MAIN. Set: open-water gradient, sunbeam cards, light particulate, small research boat (white hull, orange trim), clear sky (no clouds).
  FX: instanced fragment burst (no sim), surface split, breach splash.

## Assets (free first, no Tripo)
| Asset | Source (free) | Notes |
|---|---|---|
| Orca adult ×2 | Sketchfab CC0/CC-BY "orca / killer whale" rigged model (search: licence filter CC0 + CC-BY, downloadable). Fallback: Quaternius animal packs | Duplicate it. Male gets the tall dorsal fin (scale the fin bone or shape key). Fluke and jaw bones are required |
| Orca juvenile | Same model at 0.5 scale, with peach-tinted white patches | Shorter, rounder head (scale the head bone 1.15) |
| Sunfish | Sketchfab CC0/CC-BY "ocean sunfish / mola" | Add the pointed clavus lobe. Restyle to STYLE_ANIMATED |
| Research boat | Sketchfab CC0/CC-BY small motorboat or fishing boat, or Quaternius boat | White hull with orange trim. **DA KRAS FILMS** painted on the bow hull side (logo surface) |
| Rail camera on clamp mount | Poly Haven or Sketchfab CC0 camera | Bolted to the rail. **MAIN never grips it** |
| Fragments | Procedural: 6 low-poly chunk variants (pale pink/white, subsurface off, slight gloss), instanced via Geometry Nodes, ~2,500 | No blood, no red cloud, no gore |
| Water, sky, beams, particulate | Procedural (gradient world, emission beam cards, sparse soft specks) | No volumetrics (render budget) |
| MAIN | Our cast, Tripo 01a29ec3 (rig: c27-fortyfruit-v201 plus the hair/skin fix from c32-highway-v201) | Mustard tee, off-white chinos, grey slides, unchanged |
Record every asset in `CREDITS.md` (creator, licence, URL).

## B. Approaches (scored /10: hook · clarity · MAIN · feasibility)
1. **All underwater "nature doc"**, with MAIN as a diver: 9·9·4·5. A diver needs swim animation and a mask (hides his moustache). Rejected.
2. **Topside only**, MAIN watching a monitor: 4·5·9·8. Kills the hook and the impact. Rejected.
3. **Underwater action, then one camera rise through the surface to MAIN at the rail; his look down through clear water shows the juvenile; breach payoff on "fun"**: 9·9·8·7. **CHOSEN.**

## C. Narrative architecture
- **Hook (f1):** close and mid-action. Orca A's jaws clamp the sunfish's tail and yank it, with a bubble burst. Bright aqua and sunbeams.
- **Primary line:** hold → charge → release → SLAM → fragment burst → juvenile feeds → surface → scientist's two theories.
- **Anticipation (VI-002):** the research boat's hull silhouette sits at the top of frame in the wide at f145–211 and again during the fragment spiral. The open question "whose boat?" is paid off at the surface break (f1227).
  The charge (f277–655) is the countdown.
- **Reveal:** the camera breaks the surface on "Scientists", and MAIN appears at the rail beside the DA KRAS FILMS hull.
- **Payoff / "fun":** an adult orca breaches beside the boat on "doing it". MAIN laughs on "fun". This is a narrated-beat visual (the orcas having fun), not a side gag.
- **Loop ending:** the camera keeps rising to an aerial view. The pale fragment patch and the circling fins under the clear water echo the opening burst. The camera never stops.
- Secondary line and background characters: **none** (client rule). DCU layers 4–5 skipped.

## D. Beat table (timed to the VO)
**Timing method:** whisper (`transcribe.py`) is not installed in this container, so the build session **must re-run it** (or align by ear) before animating.
Anchors come from `silencedetect` (n=-35 dB): pauses at 6.01–6.65, 7.79–8.06, 14.95–15.58, 19.87–20.43, 24.40–24.78 and 26.29–26.87 s. Words inside each phrase are spread at the measured pace (~0.3 s/word).
Frame = 1+round(s·60). Blocks can stretch ±15% without restaging.
"OL" = 6-frame white outline highlight on the named object (NEG test).

| # | VO phrase | Frames | Camera (one move, new framing ≈1 s) | Action | SFX (visible source, frame) |
|---|---|---|---|---|---|
| 1 | "An orca grabbed" | 1–54 | Low 3/4 close on jaws, lateral dolly L→R | **f1 mid-clamp**: A's jaws on the sunfish clavus, head yanks back, bubble burst | jaw clamp thud f1, bubble burst f4 |
| 2 | "a dead sunfish by its tail" | 55–144 | Slide along the sunfish body to the tail grip | Limp sunfish sways from the tug. OL on sunfish f75 and tail f132 | water swish (tug) f90 |
| 3 | "and held it in place" | 145–210 | Pull back and rise to medium wide. **Boat hull silhouette at top** | A treads water with small fluke strokes, fish anchored | fluke swish f160, f195 |
| 4 | "while another orca" | 211–276 | Pivot 90° to look down the attack line, rack focus to the deep blue | Male B appears far off, dorsal fin first. OL f230 | distant fluke f240 |
| 5 | "accelerated toward it" | 277–360 | Fast dolly backward ahead of B (B fills more of the frame each second) | B charges with a bubble trail | rising whoosh f280–360, fluke beats f300, f330 |
| 6 | (pause) "Just before they collided," | 361–484 | Whip round to a side-profile wide: A+fish on the left, B closing from the right | Tension: B is two body-lengths away. A's eye flicks toward B | camera whoosh f362, B whoosh continues |
| 7 | "the first orca released the fish," | 485–576 | Push in to A's jaws | Jaws open, fish drifts free. A twists down and away with a bubble curl | jaw release pop f490, swirl f520 |
| 8 | "allowing the other to slam into it" | 577–684 | Hold side profile and drift in. 6-frame shake on impact | **SLAM at f655**: B's rostrum hits the flank, stylised ring shockwave | pre-whoosh f630, deep impact thud f655 |
| 9 | "so hard that thousands of fragments" | 685–798 | Spiral pull-back and rise through the cloud (clearance radius ≥0.3 m, no chunk crosses the lens) | Burst of ~2,500 pale-pink/white chunks. OL on fragments f770 | debris tumble f690, bubble fizz f720 |
| 10 | "scattered through the water" + pause | 799–935 | Continue the spiral. Hull silhouette at the top again, then drift down | Cloud expands and slows. Adults circle the remaining carcass | soft fizz tail f800–880 |
| 11 | "A younger orca" | 936–990 | Tilt down-left to the juvenile entering from below | Peach-tinted juvenile swims up. OL f950 | small fluke swish f945 |
| 12 | "then swam into the cloud of flesh" | 991–1092 | Side tracking alongside the juvenile into the cloud | Chunks part around its head | swim swish f1000, f1060 |
| 13 | "and started eating the smaller pieces" | 1093–1192 | Close on the snap, then the camera **starts rising**. Hull and bright surface overhead | Juvenile snaps two small chunks | snap f1110, gulp f1150 |
| 14 | (pause) | 1193–1226 | Rise accelerates to the bright surface | Fragments float up alongside the lens | bubble rise f1195 |
| 15 | "Scientists believe" | 1227–1278 | **Break the surface** (2-frame waterline split, droplet overlay). Reveal the boat: **DA KRAS FILMS on the bow hull** and MAIN at the rail | MAIN leans on the rail, forearms resting, looking down. Curious brow | surface splash f1227, gentle wave lap bed |
| 16 | "the adults may have been preparing" | 1279–1356 | Arc behind MAIN's shoulder (logo still in frame to f1320) and tilt down over the rail | Through clear water: the adults nudge the carcass, chunks drift free | water lap f1290 |
| 17 | "bite-sized pieces" | 1357–1410 | Top-down push-in on the chunks | OL on a piece f1365 | soft plip f1370 |
| 18 | "for their young" | 1411–1464 | Pan to the juvenile surfacing by the hull | Juvenile blows (blowhole spray) and grabs a piece | blow puff f1420, splash f1440 |
| 19 | (pause) | 1465–1487 | Tilt back up to MAIN, medium | MAIN smiles down at the juvenile | – |
| 20 | "although there's another possibility" | 1488–1577 | Slow push-in to a medium close (camera on his right) | Head turns to the lens, one eyebrow up, slight lean back. **Hands stay on the rail** | cloth rustle f1495 |
| 21 | (pause) | 1578–1612 | Ease out and up to frame the water behind him | Water bulges behind the boat (anticipation) | water rumble f1590 |
| 22 | "The orcas might have been doing it" | 1613–1674 | Tilt and widen to fit the breach | **Adult A breaches** beside the boat with a big splash. MAIN rocks back from the hips (feet planted) | breach whoosh f1615, splash f1650 |
| 23 | "for fun." | 1675–1736 | Medium on MAIN, droplets falling past (not on the lens) | **MAIN laughs** (VI-138 peak, 18 frames), shakes his head | spray patter f1680 (no added vocal laugh) |
| 24 | End card (tail) | 1737–1856 | Continuous rise to an aerial top-down with a slow rotation | Boat, logo crate on deck, circling fins, pale fragment patch under clear water (loop echo). **Credit line small, bottom centre, f1737–1856 only** | wave lap bed, fluke slap f1760 |

**MAIN role and screen share:** the **on-screen scientist** at the research-boat rail. He is clearly on screen during f1227–1300 (≈73), f1465–1736 (≈272) and a small figure at f1737–1800.
That is **≈345 of 1736 VO frames = 20%**, and ≈22% counting the tail. Poses: standing, forearms on the rail (contact checked), head and face acting, hip rock-back. No walking, no kneeling, no sitting, no grips, no crossed arms.

**Logo:** "DA KRAS FILMS" painted on the bow hull side, readable f1227–1320 (1.55 s), and again on a deck crate in the tail f1737–1856 (2.0 s). Keep it clear of the caption band (lower-middle).
**Caption band:** key action (jaws, impact, MAIN's face) sits in the upper 55% of the frame throughout.
**Audio:** underwater = muffled ambience bed. Topside = wave-lap bed. Peak ≤ -6 dB. No music cues tied to narration, no gasps.
**Look:** STYLE_BIBLE. Cyan/teal water gradient (bright near the surface, never darker than mid-aqua at depth), warm accents from the peach juvenile, the pink chunks, MAIN's mustard tee and the orange boat trim. Sky is a clear gradient.
`style_check.py` must PASS on f1, f655, f1227, f1675 and the preview.

## Render plan (4-core CPU, ~4 h build)
- No volumetrics. Use a world gradient, mist-pass fog, emission beam cards and an animated voronoi caustic light projector. Fragments are GN instances of 6 meshes. The breach splash is a pre-shaped animated mesh, not a sim.
- Water surface: plane with displacement shader. The camera crosses it in 2 frames with a droplet overlay. Fallback: a foam splash card wipes the lens at f1227.
- Target ≤90 s/frame: 128 samples plus denoise, 4 bounces, transparency 8.

## E. Audit
### Pass 1
| Test | Result | Note |
|---|---|---|
| MUTE | PASS | Clamp, charge, slam, burst, breach and laugh all read without sound |
| CLARITY | PASS | Single subject per beat. No side gags |
| PREDICTABILITY | **FAIL** | Rows 6–7 (f361–576) are a 3.6 s approach in one side-wide. The charge feels slow and obvious |
| CONTINUITY | **FAIL** | The boat appeared at the surface with no prior entrance (C32 "pops in" fault) |
| PERFORMANCE | **FAIL** | Row 20, MAIN "points a finger": a hand pose with no prop is a rejection risk. Row 19 hold 0.4 s ok |
| PAYOFF | PASS | "Fun" is paid by the breach. The juvenile is fed |
| REWATCH | PASS | Peach juvenile patches, hull silhouette foreshadow, sharp-tail lobe on the clavus |
| PRODUCTION | **FAIL** | Camera flying through ~2,500 chunks risks "camera inside mesh". The underwater volume blew the budget |
| ORIGINALITY | PASS | Original staging. No reference shots copied |
| Fault gates | **FAIL** | "Fragments" and "pieces" lacked outline highlights (NEG). The logo was only visible 0.9 s |
| NEG static >1 s | PASS | New framing every ~1 s |

**Fixes applied:** (1) Row 6 now whips to the side profile and row 7 pushes into the jaws, so the approach is split into 2 framings, and B starts far and covers the gap with a visible bubble trail.
(2) Hull silhouette planted at f145–210 and f799–935. (3) Finger point removed: hands stay on the rail, acting is head and eyebrow only. (4) Camera clearance radius ≥0.3 m with chunks culled near the lens. Volumetrics replaced by world gradient + mist + beam cards.
(5) OL added at f770 and f1365. The logo hold was extended to f1227–1320 (1.55 s), and a tail crate (2 s) was added.

### Pass 2
| Test | Result |
|---|---|
| MUTE | PASS |
| CLARITY | PASS |
| PREDICTABILITY | PASS: every ~1 s brings a new framing or event. The pause beats carry anticipation (A's eye flick, the water bulge) |
| CONTINUITY | PASS: boat established twice before the reveal. Same daylight throughout. The juvenile is seen both under and above the surface |
| PERFORMANCE | PASS: MAIN acts with face, head and hips. Orcas have fluke cycles and eye flicks. Sunfish is limp (correct, it is dead) |
| PAYOFF | PASS |
| REWATCH | PASS (3 details) |
| PRODUCTION | PASS, with risks R1–R5 flagged below and fallbacks given |
| ORIGINALITY | PASS |
| Fault gates | PASS: hands on the rail only (contact check), no gore, logo ≥1.5 s, SFX all visible, facts match the study, never dark, no static end |

**Verdict: PASS. Cleared for build.**

## Open risks
- **R1 Timing:** word frames are estimated from pause anchors. Re-run `transcribe.py` (needs `/opt/venv/whisper`) and shift block edges, ±15% stretch built in.
- **R2 Free orca rig quality:** if no CC0/CC-BY rigged orca has jaw and fluke bones, add a simple 6-bone spine + jaw rig ourselves (≈20 min).
- **R3 Surface crossing:** a camera crossing a water plane can flash. Use the foam-card fallback.
- **R4 MAIN's forearms on the rail:** run the per-frame contact and self-intersection check. Feet stay planted during the rock-back.
- **R5 Breach splash** must look clean and stylised. Pre-shaped mesh crown + droplet instances. If it looks cheap, swap for a tail-slap (smaller splash).
- **R6 Credits rule conflict:** LESSONS_LEARNED says credit line from end-10 s to end-5 s, but this brief says end card only. The plan follows the brief: a 2 s moving tail (f1737–1856) carries the credit line. If the film must stay at 28.9 s, take the last 1.5 s (f1647–1736) as the aerial end card instead, so the credits never sit over the film body.
