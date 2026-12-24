# WTF-020 "One Worm, 500 Branches": Production Plan (FAST plan, Dec 24 2026)
Status: **AUDITED (self-audit pass 2 PASS)** · 1080×1920 · 60 fps · Cycles CPU · one continuous camera · factual.
VO: `blender/director/vo/WTF-020_VO.mp3`, 32.44 s. Speech ends ~32.29 s. **Film = frames 1–2040 (34.0 s)**, with a 1.7 s logo/loop tail.
Build budget: ~3 h, one agent. Everything except MAIN is procedural. No Tripo.

## 0. Facts (Phase A, compact)
- Animal: *Ramisyllis multicaudata* (Syllidae, Annelida). It lives in the canals of a *Petrosia* sponge in Darwin Harbour, Australia.
  It has **one head**, buried deep inside the sponge, and a body that branches repeatedly through the sponge's canals.
  Sources: Glasby, Schroeder & Aguado 2012, *Zool. J. Linn. Soc.* 164: 481–497 ([plazi](https://treatment.plazi.org/GgServer/html/03BE1750FF830202FC0B3990FA885A2C)).
  [Wikipedia](https://en.wikipedia.org/wiki/Ramisyllis_multicaudata). Sister species *R. kingghidorahi*, Japan 2021 ([Springer](https://link.springer.com/article/10.1007/s13127-021-00538-4)).
- The gut branches with the body, and the stolons (terminal reproductive units) form at the **ends of branches**. They develop their own
  eyes and brain, detach and swim off carrying the eggs or sperm (Ponz-Segrelles, Aguado et al. 2022, *J. Morphology*).
- "More than 500 branches" comes from the script and the 2022 reporting. Not verified in the full text: **open risk R1**, so the build must keep the counter at "500+", never more.
- Look (stylised but true to the animal): the worm is thin, pale and segmented, with small parapodia bristles. We push its colour to a warm peach #F2A36B so it reads against the sponge.
  The sponge is a massive lumpy demosponge in dusky mauve-brown #8A5A6E, with a lighter cream interior #E8D3B0 and dark round canals.
  Never show a stolon feeding. Eyes are 2 small dark dot pairs at the front of the stolon (syllid style), so no cartoon eyeballs.

## 1. Approaches (Phase B)
| # | Approach | Hook | Clarity | Build cost | Score |
|---|---|---|---|---|---|
| A | **Boat-deck lab:** MAIN cuts the sponge in a seawater dish. The camera dives into the cut face and the worm tree, and comes back out through a desk magnifier | 9 | 9 | 7 | **25** |
| B | Diver: MAIN underwater collects the sponge, then the camera goes into the reef | 8 | 7 | 4 (water, diver rig) | 19 |
| C | Cyan studio explainer: a floating sponge slice with MAIN pointing | 6 | 8 | 9 | 23, but MAIN's role is weak and the hand points are risky |
**Pick A.** It takes C's clean graphic devices (glow trace, counter) and puts them on the cut face, so we get no x-ray.

## 2. Architecture (Phase C)
- **Hook (0–2 s):** a bright aqua sky over the boat deck, with MAIN at a lab table. The camera is already pushing in fast. The sponge halves fall open and a hundred peach tails wriggle out of its canals.
- **Primary line:** "many worms?" → glow trace shows ONE head → the tree regrows → its gut branches → the counter hits 500+ → the tail tips grow heads and eyes → they snap off and swim.
- **Secondary line:** MAIN's reactions only (curious, then stunned, then delighted). No side gags, no background characters (client rule).
- **Escalation:** the scale grows each beat, from 1 head to 16 to 100 to 500+, then the twist (the tips become animals).
- **Reveals:** (1) the cut opens; (2) every tail traces back to one head; (3) a gut cross-section; (4) eyes pop on.
- **Anticipation:** a tail tip swells and pulses for 0.5 s before the eyes appear.
- **Payoff and loop:** a stolon swims up past MAIN's grinning face into the opening framing of shot 1. The last frame matches frame 1's composition (MAIN, dish, sky), so the film loops.

## 3. Set, cast, assets
- **Set:** the white deck of a small research boat (procedural). The sky is cloudless aqua-cyan, a Nishita world tinted to #31B7E8, and the sea is calm teal #1FA3B5 to the horizon.
  On deck: a teal-painted lab table, a white tray, a clear shallow glass dish of seawater with the sponge in it, and a steel scalpel/knife **lying on the tray**.
  Also a desk **magnifier lamp on an articulated arm, clamped to the table and already in position** (no hand contact). Dense, tidy props:
  sample jars, labelled tubes in a rack, a cyan cool box, coiled orange rope and a life ring on the rail. Frames are never near-empty.
- **MAIN** (Tripo 01a29ec3 and the C27/C32 rig): a marine biologist with a blue lanyard ID. He stands throughout and never kneels or crosses his arms.
  **Role: the scientist who opens the sponge and witnesses everything. Screen share ≈ 45 % of frames** (shots 1, 3 end, 5, 7, plus the lens frame).
  **Hands:** both forearms rest relaxed, with the hands kept **below the dish rim and table edge, out of frame or occluded** for the whole film.
  He does no grip, no touch, no hand-over. Acting comes from his head, brows, moustache, a lean-in and shoulders.
  The "cut" is implied: in frame 1 the sponge already has a fresh straight cut line, and the knife lies beside it on the tray.
- **Procedural:** the sponge (displaced metaball/remeshed blob, two halves, boolean canals; the cut face is a flat cream plane with round canal holes).
  The worm tree: a recursive L-system of Bezier curves, bevelled, with a segment ring texture and animated `bevel_factor_end` for growth.
  The gut is a thinner teal-emissive curve, shown ONLY inside a lengthwise-cut branch on the cut face. The stolons are short segmented curves with 4 eye dots.
  Graphics: glow outline (emission rim), arrow, and a "500+" counter as 3D text in the scene, top third.
- **Tripo list:** none. Free sources: MAIN (existing), deck props from Poly Haven (rope, jars) or procedural.

## 4. Shot plan (Phase D), keyed to the VO
Timing: `ffmpeg silencedetect` (-35 dB, 0.18 s) found pauses at 5.19, 8.65, 13.17, 16.41, 23.22, 25.01, 28.58 and 29.89 s, and the speech ends at 32.29 s.
The pauses map to the sentence and clause ends by word count (~3.2 w/s). The build must confirm each marker by ear. Frame = round(t·60)+1.
Layout: the caption band is y 58–76 %, so the key action sits in y 12–55 %. The counter sits at y 8–14 %.
Compact fields per shot: 1 VO · 2 frames · 3 purpose · 4 camera · 5 action · 6 MAIN · 7 focal point · 8 highlight device · 9 transition out · 10 colour/light · 11 props · 12 hands · 13 motion check (no hold >2 s) · 14 SFX@frame · 15 caption safety · 16 accuracy · 17 risk.

**S1. Hook: the cut opens.** 1 "If you cut open certain sea sponges, you might find what looks like hundreds of worms crawling through them." 2 f1–340 (0–5.66 s).
3 Bright, striking hook, and MAIN establishes what's going on. 4 f1 is a 3/4 medium from across the table at chest height: MAIN's face in the upper-mid frame, the dish in the lower-mid, sky behind. The camera dollies in fast and cranes down (35→50 mm) to finish on a top-down 3/4 over the dish at f340.
5 f20: MAIN leans in, eyes on the sponge. f70–110: the two halves topple apart in the water (rigid keys, ease-out, small settle bounce) and show the cream cut face. f110–340: about 120 peach tail tips wriggle out of the canal holes (a noise-driven curve wiggle, tips only).
6 He leans in, then his brows rise at f120 and he glances to the camera at f200 (0.5 s). 7 The opening cut. 8 A soft white rim glow on the cut line, f40–70 only.
9 The crane-down continues straight into S2. 10 High-key sun with warm key and cool fill. The peach worms pop against the cream face. 11 Dish, tray, knife, jars, lamp. 12 Hands out of frame. 13 The camera is always moving.
14 SFX: f20 slide scuff (only if the slides are in frame, else omit) · f78 + f92 two soft wet thunks plus a small water slosh (halves land) · f115 onward, a faint wet wriggle bed, low · f150 camera whoosh (crane), soft · sea lap ambience, very low (the sea is in frame).
15 Caption band over the table front, with the dish above it. 16 Sponges are cut in seawater; tails come from the canals. 17 Risk: wriggle on 120 curves; use 1 driver + per-curve phase offset.

**S2. "One single head."** 1 "But they're actually all connected to one single head." 2 f341–540 (5.66–9.01 s).
4 A top-down push to 25 cm over the cut face, then a slow lateral track. The cut face shows the worm tree **half-exposed in its canals** (cut-open relief), not see-through.
5 f360–470: a warm glow pulse runs from every tail tip back along the branches, converging on one node deep in the face. f470: the head is revealed (a tapered front end with palps and 4 eye dots) and gets a glow ring plus an arrow. 3D label "1 HEAD".
6 Not on screen (≤3 s). 7 The head. 8 Glow trace + arrow + label. 9 A push into the canal by the head; camera follows the body along its tunnel (camera inside the open half-tunnel, never inside a mesh).
13 The pulse is always travelling. 14 No SFX on the glow (it has no physical source) · f480 camera whoosh (push), soft. 15 Head at y 35 %. 16 One head is correct. 17 Make the tunnel half-open (cut face), so there's no clipping.

**S3. Growth like roots.** 1 "As the worm grows, its body repeatedly branches into smaller branches, spreading through the tunnels inside the sponge like the roots of a tree." 2 f541–1008 (9.01–16.80 s).
4 Camera rides just above the open tunnel behind the growing tip (f541–791), rises to a wide top-down of the whole cut face (f807–930), then **pulls back through the magnifier lens** (lens fills frame at f930, glass edge wipes past at f975) to reveal MAIN looking through it.
5 Growth time-lapse: the tree regrows from the head (bevel_factor animation). Each fork makes a small bright pop ring at the Y; there are 5 branching orders, 1 → 2 → 4 → 8 → 16 terminal tips by f791, then ~100 by f930.
At "roots of a tree" (f930–985) the camera rolls 180° so the tree hangs downward, and a thin white line-drawn tree trunk and crown draws itself above it, so the worm sits as its roots (graphic overlay, 1.2 s, then it fades).
6 f975–1008: MAIN at the magnifier, one eye enlarged through the lens, moustache twitch. 8 Fork pop rings, root-tree line art. 9 Pull-out through the lens. 13 Continuous.
14 f560/f640/f720/f790 soft wet "tick" per fork (visible growth): keep them very low, max 4 · f975 glass-edge whoosh (lens passes the camera). 15 Line-art tree in the top half. 16 Branches spread through the canals: correct. 17 Roll + lens pass: test for disorientation; cap roll speed at 180°/55 f.

**S4. Gut branches, 500+.** 1 "Even its digestive system branches along with its body, and some specimens have developed more than 500 branches." 2 f1009–1413 (16.80–23.56 s).
4 Back through the lens (a push-in, the mirror of S3's exit) to macro on one Y-junction that the cut has **sliced lengthwise**. f1009–1200 macro, then a fast pull-out to an extreme wide of the full face plus the second half, f1200–1394.
5 Inside the cut body, the gut (a teal glowing tube) splits at the same fork as the body (f1060–1150, the glow flows into both arms). Then, on the wide, the branch tips light up in a wave while the **counter ticks 0 → 500+** (f1220–1380; the last 500 lands on "500 branches" ≈ f1370 and bumps up in scale).
6 Off-screen. 7 Gut fork, then counter. 8 Teal gut glow + counter. 9 The pull-out ends framed through the lens, which carries into S5.
13 Continuous. 14 f1009 lens whoosh · counter: soft UI ticks in groups (≈10 ticks, not 500) plus a single soft "ding-less" thump at f1370 when 500+ locks (the counter is visible, low level) · no gut SFX.
15 Counter y 8–14 %, tips light above the band. 16 The gut branches with the body: correct. 500+ = R1. 17 500 glowing tips is only emission on curve ends: cheap.

**S5. "Time to reproduce."** 1 "But when it's time to reproduce," 2 f1414–1520 (23.56–25.33 s).
4 Lens pull-back to a medium close-up of MAIN at the magnifier, with a slow arc left. 5 Over his shoulder, past the lens, one tail tip on the face starts to swell and pulse (anticipation).
6 He leans closer, eyes narrow, small head tilt. 8 A pulse glow on the tip. 9 A push past his ear down to the tip. 13 Arc + pulse. 14 f1440 slide scuff only if feet visible, else none · f1490 whoosh (push). 15 Face at y 25–40 %.

**S6. Heads and eyes, detach.** 1 "sections at the ends of its tails develop heads and eyes of their own, detach from the worm," 2 f1521–1809 (25.33–30.15 s).
4 Macro on 3 tail tips at the cut face, a slow orbit of 40°. 5 f1540–1650: the end segments swell into a stolon, a groove pinches in, the front tapers into a head, and **4 eye dots pop on** (glow ring, f1620). f1650–1736: the other 2 tips repeat the motion, staggered.
At "detach" (f1737–1794): the pinch snaps and each stolon twitches free into the water (a tiny bubble puff).
6 Off-screen. 8 Eye pop ring + arrow "EYES" (f1620–1700). 9 The camera follows the first stolon rising off the face. 13 Continuous.
14 f1620 tiny soft pop (eyes appear, low) · f1745/f1760/f1778 three small wet snaps plus micro-bubbles (each visible detachment). 16 Stolons form at the branch ends: correct. Eyes are real. 17 Pinch = a scale-key shrink on one ring: simple.

**S7. Swim away + loop.** 1 "and swim away independently to reproduce." 2 f1810–2040 (30.15–34.0 s, VO ends ≈ f1938).
4 The camera tracks up with ~6 stolons swimming up and out (sine undulation, rotated paddle-bristles) through the dish water, rises above the water line, and pulls back. MAIN's delighted face is behind the dish. The camera settles on the **frame-1 composition** (MAIN, dish, sky) and keeps a slow drift in to the end.
5 Stolons spread to the dish edges (they never leave the water). MAIN grins, gives a slight nod, then leans in again at f1990 (matches f20 for the loop).
6 On screen f1880–2040. 8 None. Logo: **DA KRAS FILMS** at upper-mid, f1900–2040 (2.3 s, ≥1.5 s). The end card's credit lines go in the lower band f1950–2040 only.
13 Drift + stolons + lean: no static ending. 14 f1810–1870 tiny bubble flutters per stolon, very low · f1850 soft whoosh (camera rises through the water line) · f1990 slide scuff if feet visible. 16 Stolons swim free to spawn: correct.

## 5. Production notes
- Order: deck set + MAIN blocking (40 min) → sponge + cut face + worm tree (60 min) → graphics/counter/stolons (40 min) → camera + SFX + style check + preview (40 min).
- Render: one Cycles scene, 64 spp + denoise, dish water as a simple glass plane with caustics off. The macro shots are a second camera parented to the same continuous path (one camera object, animated focal length).
- `style_check.py` must PASS on f1, f500, f1200, f1700 and f2040 test frames, then on the preview. Watch the full moving preview before any link.

---
## 6. Self-audit (Phase E)
**Pass 1 (viewer run).** FAIL items found:
- S2 draft had an SFX on the glow pulse → decorative. **Fixed:** removed.
- S4 draft had a "ding" on 500 → bell-like illustration. **Fixed:** a soft thump tied to the visible counter, low.
- S7 draft ended on a static logo card → **Fixed:** continuous drift plus MAIN's lean (loop).
- S3 roll was 1 s: too fast. **Fixed:** capped speed.
- S1 slide scuff with feet off-screen = invisible source. **Fixed:** plays only if the feet are in frame.

**Pass 2:**
| Test | Result |
|---|---|
| Hook: moving 3D shot, MAIN visible, bright, in the first 2 s | PASS |
| Frame 1 bright, aqua cloudless sky, saturated cool env + warm subject | PASS |
| One continuous camera, every transition motivated (crane, tunnel, lens pass, push, rise) | PASS |
| No hold >2 s without motion; no static ending | PASS |
| No near-empty frames (deck props, dense cut face) | PASS |
| MAIN in a real visible role, ≈45 % screen share; no kneel, no crossed arms | PASS |
| Hand contacts: none (knife lies on the tray, hands occluded) | PASS |
| No x-ray: insides shown only as a cut face, a lengthwise-cut branch, or camera in an open tunnel | PASS |
| No side gags, no background characters | PASS |
| SFX only from visible sources, frame-listed, low under the VO | PASS |
| Captions mid-lower, action clear of the band; logo ≥1.5 s; credits only on the end card | PASS |
| Facts accurate (one head, branching gut, terminal stolons with eyes that detach and swim) | PASS (R1: 500 figure from script) |
| Render ≤120 s/frame (procedural, no sims, caustics off) | PASS (verify on the f1200 wide) |
| Escalation + reveal each ≤5 s; loop ending | PASS |

**Open risks:** R1 the "500+" figure isn't verified in the full paper. R2 the VO markers are estimated from silencedetect, so confirm them by ear.
R3 the S3 roll and the lens passes may disorient: test in the preview. R4 the wriggle and growth rig on ~120–500 curves: keep it to one driver system.
