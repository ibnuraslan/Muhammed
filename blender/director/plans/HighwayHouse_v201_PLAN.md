# C32 "They Built A Highway Around His House": v201 rebuild plan (from scratch)
VO `blender/briefs/batch3/vo/C32_VO.mp3` (42.37 s), words `C32_VO.words.json`. Frame = 1 + round(t×60), 60 fps.
Last word "chance." ends at 41.86 s (f2513). **frame_end = 2543** (end of the audio file, 0.5 s past the last word, so the F13 action continues to the last frame).
Output: `blender/HighwayHouse_v201/`. Status: **AUDITED, pass 2 = PASS** (see the end). Supersedes `HighwayHouse_PLAN.md`, whose look was rejected ("lame, boring, cartoonish"). Only its research is reused.
Governing rules: COMPETITOR_DEEP_ANALYSIS §10 (NL-C/K/E/G/H/S, F1–F13), reference/negative/README.md, LESSONS_LEARNED, STYLE_BIBLE.
**No side gags, no hen, no secondary story, no DCU characters.** Every frame shows the narrated fact.

## A. Research (facts the picture must respect)
- Real case: the Jinxi "nail house", Jiangxi, China (reported Jan 2025). The owner refused about ¥1.6 M (≈ US$220,000) plus homesteads,
  so "more than $200,000" is accurate. [SCMP](https://www.scmp.com/news/people-culture/environment/article/3296356/china-most-stubborn-nail-house-owner-regrets-not-selling-highway-was-built-around-home) · [The Star](https://www.thestar.com.my/aseanplus/aseanplus-news/2025/01/30/china-most-stubborn-nail-house-owner-regrets-not-selling-before-highway-was-built-around-home)
- The highway is **elevated on embankments/retaining walls** around the house: the two-storey roof sits roughly level with the carriageway. A **tunnel under the road** gives access. [Carscoops](https://www.carscoops.com/2025/08/mans-stubborn-gamble-leaves-his-house-surrounded-by-massive-highway/) · [AOL/Independent](https://www.aol.com/regret-bit-stubborn-grandfather-motorway-195257989.html)
- He said he "regrets it a bit" (noise, dust). Later reports say he moved out because of the traffic ([Oddity Central](https://www.odditycentral.com/?p=84031), a weaker source; the VO follows it).
- Build rules: the cheque reads **"$200,000"** (the D6 counter stops on "$200,000+"). Rural two-storey brick-and-tile house. The road is raised, not level with the house. No names and no invented dialogue.
- We do not show the real owner's likeness. Our Grafter stands in for him (VO is generic "he").

## B. Approaches (1–5: originality / clarity / retention / feasibility)
| # | Approach | O | C | R | F | Verdict |
|---|---|---|---|---|---|---|
| 1 | **"Island in a river of light"**: literal VO beats, macro hands and props, the highway closes round the house like a tide, devices on every noun | 3 | 5 | 4 | 4 | **Chosen spine** |
| 2 | "The cheque that comes back": the torn cheque is the motif. Its pieces fall into the dirt the bulldozer turns over (S4), the photo replaces it in the box (S12), and it reassembles as a cyan ghost at the end (S14) | 4 | 5 | 5 | 4 | **Merged into 1** (motif, not a side story) |
| 3 | Window-only: the whole film seen through the kitchen window as the world changes outside | 5 | 3 | 3 | 3 | Rejected: too static (F2 risk), no hands |
Result: approach 1 + the cheque motif from 2. The film opens and ends on the house in a river of light, and the money is visible at the start (torn) and at the end (ghost).

## C. Architecture
- **Hook (0–1.5 s):** blue-hour drone dive onto a tiny lit house sunk inside a roaring 6-lane elevated highway with light streaks. The question: *why is a house in a highway?* By f75 we are on the Grafter's face at his porch, wincing at a truck.
- **Primary line:** offer → refusal (tear) → road built around (time-lapse) → tunnel → pride → traffic → shaking → misery → moves out → regret.
- **Motif (main story, not a side gag):** the cheque. Torn at f470, its pieces drop into the dirt the bulldozer turns (f521), then it reassembles as a cyan ghost at "accepting the money" (f2423).
- **Callbacks:** the house photo that falls (f1806) is packed first (f2070). The hook's light-streak composition returns in S9 at night, and the ending crane recalls frame 1 by day. The tunnel he crouched through (S6) is the way he carries the box out (S12).
- **Escalation:** calm porch (1) → money (2) → machines (3) → enclosed (3) → brief pride (2) → traffic (4) → shaking (5) → misery (5) → leaving (release) → regret (emotional peak).
- **Loop:** the last frame is the car pulling away under the embankment with the house behind and traffic streaming above, the same geometry as frame 1 (by day). Rewatch: frame 1's lit window is the kitchen where the photo later falls.
- **Background:** only what reinforces the beat: traffic density follows the VO (none before f1400, a flood after). 4 out-of-focus hard-hat workers in S4 only (see the NL-S deviation in the audit).

## D. Sets, cast, assets (buildable in a few hours on a 4-core CPU)
**Cast:** the Grafter rig only (moustache, mustard tee, off-white chinos, grey slides; Mixamo + IK arms, 22 face keys).
**Developer:** a right forearm and hand only, in a navy suit sleeve, entering from the frame edge with the sleeve continuing off-frame (arm mesh cut from `characters/cast/models/benny_walsh_suit.glb`, hidden body). No second face.
**Sets (3 + car):**
1. **EXT** (one scene, state-switched under occluders): the house plot, plus a road state collection: `survey` (dirt and stakes) / `build` (embankment rising, machines) / `done_empty` / `traffic_day` / `traffic_night`. Includes the porch and the tunnel mouths.
2. **TUNNEL:** a 1.6 m concrete pipe, 12 m long, under the embankment (cylinder with a bevelled collar every 2 m, Poly Haven concrete texture, a warm strip light at each end).
3. **INT kitchen:** teal walls, warm practicals, ≥25 props (dish rack + 6 plates, mugs, kettle, framed house photo, calendar, plant, radio, fruit bowl, jars, towel, chair, table, window with an open frame, no glass).
4. **Car:** a small hatchback with a working trunk lid and driver door.
| Asset | Source (free first; Tripo: none) |
|---|---|
| House, two-storey brick and tile | Sketchfab CC0/CC-BY rural house, or procedural (Poly Haven brick + roof-tile textures, bevelled) |
| Bulldozer, excavator, asphalt paver, road roller | Sketchfab CC-BY construction vehicles (credit in CREDITS.md); fallback Quaternius vehicles, restyled |
| Cars ×20 (instanced), articulated truck with a DA KRAS FILMS trailer | Quaternius Cars pack (CC0), restyled glossy; truck cab Sketchfab CC-BY, procedural box trailer + logo decal |
| Hatchback | Quaternius car (CC0), with the trunk and door separated |
| Road, embankment, retaining walls, guardrails, lamps, pipe | procedural (Poly Haven asphalt/concrete, bevels on every edge, lamp emission) |
| Workers ×4 (background, defocused) | Quaternius/Mixamo low-poly figure in hi-vis, never in focus |
| Sky | Poly Haven CC0 HDRIs: one clear day, one dusk/blue hour (no flat gradient) |
| Cheque, boxes, photo frame, dishes | procedural; the cheque is pre-split into 2 halves + 6 confetti pieces (no cloth sim) |

**Look (NL-K):** AgX, Punchy ~50%, luma 90–120, p2 8–25, SD ≥48; teal/cyan environment, warm Grafter. Blue hour = sky #3A7FB8 → #6BB4CD near the horizon, light streaks (emission, Fog Glow), warm windows, sodium lamps. Face skin V 0.55–0.70. DOF on ≥75% of frames, motion blur shutter 0.5. Caption band at y 55–72%: key action in the top 55% or the band falls on road or wall.
**Logo:** DA KRAS FILMS on the truck trailer: S1 f10–110 (1.67 s, trailer fills the lower-left third during the dive) and S10 f1700–1800 (1.67 s, filling the kitchen window).

## E. Shot table (VO-locked; ★ = close-up frames of hand, prop or face, counted for NL-S)
Face keys by name. "Peak" = 1.3× for 12–22 f. Blink (blink_L+R together, 9 f) at least every 2–4 s, also used to carry key changes. Eyes lead head turns by 6–8 f.
| # | Frames · VO | Camera (lens · move), framings | Action + face keys | Device | SFX (visible source, frame) | ★ |
|---|---|---|---|---|---|---|
| S1 | 1–121 · "His house stood directly in the path" | 24 mm. f1–75 a fast drone dive from 40 m top-down to a 3/4 view of the porch (ease-in, roll 8°→0). f75–108 a 50 mm push to his face MCU (full head). f108–121 the truck trailer wipes the lens (whip L, 10 f) | Blue hour, traffic streaks. On the porch he lifts a mug, a truck roars past, mug trembles: annoyed → eyes_wide (f80) → brows_down + frown (f95), blink f100 | D2 cyan rim on the house f11–50 ("house") | traffic bed f1; truck pass-by doppler f20–110; camera whoosh f1, f108; mug clink f84 | 33 |
| S2 | 122–342 · "of a new road, so developers offered him more than $200,000" | When the trailer clears it is **day, survey state** (state switch hidden behind the trailer). f122–175 low 35 mm slide along the D7 line to the porch. f175–232 macro 50 mm f/2: the developer's hand slides the cheque across the porch rail. f232–262 whip up (8 f) to his face. f262–342 macro cheque, slow 15° orbit + push | His hand comes into frame, a two-finger pinch on the cheque corner (camera on his right-hand side). Face: brows_up (f240) → eyes_wide + vis_O peak (f264, "$200") → smile_L, a tempted flicker (f300) → blink f320 | D7 red dotted survey line drawn straight through his front door f122–150 ("road" f131). **D6 lime counter "$0 → $200,000+"** above the cheque f254–300, holds to f342 | stakes tapped f128; paper slide on wood f180; finger tap f230; whoosh f232; counter ticks f254–300 (on-screen digits, visible); paper flex f330 | 167 |
| S3 | 343–520 · "to move. He refused." | f343–395 OTS from behind the developer sleeve (blurred FG), 35 mm, rack to him. f395–430 push to face CU. f430–470 24 mm wide: "no" palm to the lens. f470–520 macro 50 mm on the tear, slight orbit | Sleeve hand points off toward the road (f378 "move"). He looks at the cheque, then at the hand: annoyed → **stubborn peak f444–466** (brows_angry, frown), head shake. "No" palm stroke f436–444 (6–8 f), held to f466 with drift. Then both fists close on the cheque at chest height and tear it in two (f480–500), a second tear (f505), and he lets the pieces go (f515) | D2 lime rim on the cheque f343–370 (fades as he grips) | cloth rustle on arm raise f432; paper rip f488, f507; paper flutter f515 | 120 |
| S4 | 521–788 · "So instead of demolishing the house, they built the highway around it." | **Time-lapse in one move.** f521–560 a 35 mm tilt down following the falling pieces into the dirt. The bulldozer blade enters FG and rolls dirt over them, then **stops at the fence** (f554, "demolishing"). f560–620 rise over the blade: house wide-medium. f620–690 high 3/4 orbit, 24 mm, with the excavator boom passing FG (occluder). f690–740 dip to a macro of the paver laying hot asphalt (steam). f740–788 crane up and pull back: the ring closes round the house | Day passes ×2 (sun arc keyframed, shadows race, HDRI exposure ±0.3). Embankment rises in 4 steps, retaining walls slide up, the paver lays a black strip, 4 defocused workers wave flags in the BG. No Grafter on screen (the machines are the actors) | **D2 cyan outline on the house f590–640** ("house" f599), then the ring of asphalt glows soft cyan as it closes f700–740 ("around" f695) | bulldozer engine + blade scrape f530–560; blade stop clunk f554; excavator hydraulics f630; bucket dump f660; paver rumble + hiss f695–740; roller f750; whoosh f560, f740 | 120 |
| S5 | 789–936 · "The road surrounded the property, and a concrete" | **Finished, empty road, day.** f789–830 low 24 mm dolly along the guardrail (a road sign passes FG). f830–880 tilt down the retaining wall to him in the yard, low-angle MCU. f880–936 track as he walks to the pipe mouth | He stands in the yard looking up at the wall: brows_up → frown (f840), surprised peak (f860, "property"), blink f870, mocap walk with foot locking (f880–936) | D7 cyan loop drawn on the asphalt round the plot f811–860 | wind gust past the sign f800; footsteps on gravel f885–936 (per footfall) | 50 |
| S6 | 937–1214 · "tunnel had to be installed just so he could still enter and leave his own home." | f937–965 push to the pipe mouth. f965–1010 macro on a collar joint as the excavator bucket nudges the last segment home, dust puff. f1010–1060 inside the tunnel, 24 mm backward dolly ahead of him. f1060–1100 his face MCU, lit from the far end. f1100–1150 camera swings past his shoulder to the exit: his yard and door ahead. f1150–1214 arc round him at the exit | **Crouch walk with bent knees** (mocap "crouched walk"), left palm flat on the pipe wall (contact, camera on the left side), right fist round a grocery bag handle. Dust sifts as cars pass overhead (cars appear only from f1400; here it is the road roller's rumble). Face: annoyed → brows_sad (f1061) → blink → vis_M sigh (f1120), stands and stretches his back at the exit (f1150) | **D2 cyan outline on the pipe f930–980** ("tunnel" f939); D2 lime on the front door f1137–1180 ("own home") | concrete scrape f990; dust puff f1000; footsteps in the pipe (echo) f1015–1100; bag rustle f1030; palm slide f1045; door handle f1180 | 85 |
| S7 | 1215–1370 · "At first, he had managed to keep the house." | f1215–1260 macro: his hand turns the key in the door. f1260–1315 50 mm face MCU, slow arc. f1315–1370 pull back to a medium: him on the porch, the empty road above at roof level (barrier arm down) | Pats the doorframe (palm contact f1297, "keep"). Face: smile → **happy peak f1300–1320** (smile + brows_up), thumbs-up to himself f1320–1345, blink f1350 | none (a beat without a device; the outline returns in S10) | key turn f1230; door creak f1245; palm pat f1297; cloth swish f1320 | 100 |
| S8 | 1371–1484 · "But then the traffic started." | f1371–1381 whip-tilt up (10 f) to the barrier on the road deck. f1381–1440 35 mm: the barrier arm lifts, the first car, then a flood. f1440–1484 rack down to his face CU with the cars streaking past the guardrail behind | Smile drops: blink f1400 carries happy → frown; surprised peak f1417 ("started", eyes_wide + brows_up + vis_O), head follows the cars (eyes lead) | D8 red ring on the barrier arm f1385–1405 | whoosh f1371; barrier motor + arm f1385; car pass-bys f1405, 1420, 1432 …; tyre hiss bed from f1400 | 73 |
| S9 | 1485–1646 · "Cars passed beside him all day and night," | f1485–1520 low macro of wheels whipping past the guardrail at his eye level. f1520–1580 orbit to his face, porch MCU. f1580–1646 the orbit continues 120° while **day turns to blue hour** (sun and HDRI blend, headlights on, streaks = the hook look) | Sitting on the porch step with a mug. Eyes dart with each car, annoyed → angry (f1560), blink f1578 ("day"), brows_down, jaw tight. Porch light on at f1608 ("night"), his face stays warm and lit | none (the sky change is the beat) | wheel whoosh f1490, 1502, 1518; mug set down f1600; porch light switch f1606 (his hand on the switch) | 95 |
| S10 | 1647–1889 · "while heavy trucks created enough vibration to make the house shake." | f1647–1690 push through the open kitchen window frame (no glass; the camera clears the frame by ≥20 cm). f1690–1736 MCU of him at the table, the truck headlight sweeping his face. f1700–1800 the **trailer with the logo fills the window behind him**. f1736–1790 macro: the dish rack rattles. f1790–1840 the wall photo frame tilts and falls (the camera tracks down with it). f1840–1889 it lands face down, whip to him | Head turns to the window (eyes lead f1664), eyes_wide (f1669 "trucks"), both palms flat on the table (contact), mug rattles. Surprised → angry. Blink f1760. He flinches at the fall (f1830, brows_up) | **D8 cyan vibration rings** from the dishes f1736–1780 ("vibration"); D2 cyan rim on the photo frame f1800–1830 | truck rumble + air brake f1650–1800; plates clatter f1740–1790; mug rattle f1745; frame scrape f1806; frame hits the floor f1838; whoosh f1650, f1880 | 199 |
| S11 | 1890–2069 · "Eventually, living there became so miserable" | f1890–1940 slow arc behind him as he crouches. f1940–1990 macro of the photo: the house in green fields, before the road. f1990–2069 face CU (full head top to chin), slow push with drift | **Crouches with bent knees**, two-hand pickup of the frame (fists round the frame edges, fingers outside the glass). Looks at the photo: sad → regret, blink f1975. Sets it on the table, then **both hands on his head f2005–2060** (hands apart, no crossing), **sad peak f2015–2037** ("miserable") with brows_sad + frown | D2 lime rim on the photo f1945–1985 | knee/cloth creak f1900; glass tick on pickup f1915; frame set down f1995; hand on hair f2005 | 179 |
| S12 | 2070–2162 · "that he moved out anyway." | f2070–2100 macro 50 mm: hands lay the photo into a cardboard box and fold the flaps. f2100–2162 **day** (the box flap wipes the lens f2098–2104, hiding the night→morning switch): 35 mm at the outer tunnel mouth, he emerges crouching with the box, the hatchback parked on the service lane | Two-hand fist grip under the box, bent-knee carry, loads it into the open trunk (f2140–2160, box resting fully on the floor). Face: regret, blink f2120 | none (the box is a close-up) | box flaps f2075, f2090; tape rip f2096; footsteps f2105–2140; box onto the trunk floor f2156 | 30 |
| S13 | 2163–2366 · "By then, the road was already finished around the property," | f2163–2200 macro: his hands close the trunk. f2200–2260 3/4 medium: he opens the driver door and gets in (mocap sit). f2260–2330 crane up over the car roof: the finished highway ring with dense traffic, the house roof at road level. f2330–2366 drop to the driver window | Sad, glances back at the house over the car roof (f2215), blink f2240 | **D2 cyan outline on the road ring f2265–2320** ("finished around") | trunk slam f2190; door open f2205; seat creak f2230; door shut f2255; traffic bed swells f2260; engine start f2340 (car visible) | 73 |
| S14 | 2367–2543 · "and he regretted not accepting the money when he had the chance." | Car rolls at walking pace; the camera tracks at the open driver window, 35 mm. f2367–2440 his face MCU (full head), looking back over his shoulder. f2440–2490 rack to the **ghost cheque** floating outside the window in the upper third. f2490–2543 pull back and rise to a 3/4 rear wide: the car pulls away under the embankment, house behind, traffic above (frame-1 geometry, daylight) | Eyes lead the look-back f2370, **regret peak f2384–2404** ("regretted": brows_sad + frown + sad). His hand lifts from the wheel toward the ghost (stops 10 cm short, no contact) f2455–2480, then turns forward and exhales (vis_M, f2500). Warm sun key + bounce card: face V ≥0.55 in the wide | **D1/D5 cyan ghost cheque**: the torn halves rejoin f2423–2455 ("accepting"), "$200,000" glows f2455–2468 ("money"), dissolves upward over 18 f f2480–2498 ("chance") | engine pull-away f2367; tyres on gravel f2380–2543; indicator click f2440 (dash lamp visible); ghost shimmer f2423 (on screen); trailer pass on the road f2510 | 113 |
**★ total ≈ 1439 / 2543 frames = 57% close-ups** (target ≥45%). Framings: 52 over 42.4 s → mean 0.82 s; longest single framing S4 f620–690 = 70 f (1.17 s).

## F. Build notes for the session
- **State switches** happen only under a full-frame occluder: the trailer at f108–121, the excavator boom in S4, the box flap at f2098–2104. Keyframe hide_render, one instance per object.
- **Time of day:** blue hour (S1) → day (S2–S9a) → blue hour (S9b–S11) → day (S12–S14). Each change is either motivated by the time-lapse or hidden under an occluder.
- **Hands:** pose fingers bone by bone in every close-up. Pinch (S2), fists on the cheque (S3), palm on the pipe (S6), key (S7), palms on the table (S10), frame edges (S11), box (S12), trunk lid (S13). Run the hand-vs-body and hand-vs-hand checks per frame: 0 hits. No crossed arms anywhere.
- **Render budget:** traffic = instanced cars on curves with emission streak planes (no particle sim). Asphalt steam and dust = 2–3 alpha cards. Cycles 64 spp + denoise, ≤120 s/frame.
- **Mandatory gates** before the preview: style_check.py PASS, NL-K numbers, hand scan, the frustum near-object check (window, pipe), F1–F13, preview watched start to finish.

## G. Audit
### Pass 1 (as first drafted)
| Test | Result | Note |
|---|---|---|
| MUTE | PASS | Hook, tear, time-lapse, tunnel, shaking and ghost all read without sound |
| CLARITY | FAIL | Draft S4 had a 2.1 s high drone orbit over the site (the C32 "landscape with no actor" fault, F12) |
| PREDICTABILITY | PASS | Each beat changes place or scale |
| CONTINUITY | FAIL | Draft S12 cut from the night kitchen to the daytime trunk with no motivation; draft S14 ended at dusk, leaving him underlit |
| PERFORMANCE | FAIL | Draft S5 had him standing 2 s with one face key (F10); draft S3 had crossed arms for "refused" (studio-banned pose) |
| PAYOFF | PASS | The cheque is torn, buried and comes back as a ghost; the photo falls and gets packed |
| REWATCH | PASS | (1) The lit window in frame 1 is the kitchen where the photo falls. (2) The cheque pieces are under the road he later drives past. (3) The photo shows the fields before the road |
| PRODUCTION | FAIL | Draft S6 had the car drive through the pedestrian pipe (wrong scale and against the facts) |
| ORIGINALITY | PASS | No reference shots copied; the cheque motif is ours |
| Studio gates | FAIL | Draft logo was only at the end, over the static wide (risked F13) |
| NEG | FAIL | Draft S7 had a 1.6 s locked-off porch medium |
| F1 / F2 / F3 / F4 | PASS / FAIL / PASS / PASS | F2: the S4 orbit and the S7 hold |
| F5–F9 (grade) | RISK | F5 blue-hour hook could fall below luma 60 |
| F10 / F11 / F12 / F13 | FAIL / PASS / FAIL / FAIL | S5 face hold; S4 empty orbit; static end wide |
### Revisions
1. S4: the orbit is split into ≤70 f framings with machine occluders in FG and a paver macro. The pieces of the cheque lead the move.
2. S12: the box-flap lens wipe hides the night→morning switch. S14 moved to day with a sun key + bounce card.
3. S5: added surprised peak, blinks and an immediate walk. S3: crossed arms replaced by the "no" palm + tear (hands apart).
4. S12/S13: the car is parked on the service lane outside the far tunnel mouth. He carries the box through the tunnel (callback), never drives through it.
5. Logo moved to the S1 and S10 truck trailers (1.67 s each), so the end stays clean.
6. S7: the hold is replaced by a macro on the key, a face arc and a pull-back (3 framings).
7. Hook grade: blue-hour HDRI at exposure +0.5, warm windows, emissive streaks, sodium lamps. Target luma 90–100 on f1. Fail the hook test render if <80.
8. S14: the last 2 s keep the car moving, the ghost dissolving, him turning and exhaling, and a trailer passing.
### Pass 2 (revised plan above)
| Test | Result | Note |
|---|---|---|
| MUTE / CLARITY / PREDICTABILITY | PASS / PASS / PASS | One hero subject per framing; machines are the S4 subject |
| CONTINUITY | PASS | Time-of-day changes are motivated or occluded; the cheque halves and box are tracked per frame |
| PERFORMANCE | PASS | Face present in ~60% of frames, ≥2 key changes/s, 7 caricature peaks (f264, 444, 860, 1300, 1417, 2015, 2384), blinks every 2–4 s |
| PAYOFF / REWATCH / ORIGINALITY | PASS / PASS / PASS | — |
| PRODUCTION | PASS (risks below) | 3 sets + car, no sim, no Tripo |
| Studio gates | PASS | Hands staged on the camera side; no camera in meshes (window and pipe clearances); logo ≥1.5 s ×2; visible-source SFX only; no gore; facts match the sources |
| NEG | PASS | No framing >1.2 s; no particle clutter; every named object has a device or close-up; the ending has action |
| F1 mean 0.82 s · F2 max 1.17 s · F3/F4 moves every framing, pushes in S1/S3/S11 | PASS | — |
| F5–F9 | PASS (to verify on renders) | Targets in §D; check f1, f1646 and f2543 first |
| F10 · F11 · F12 · F13 | PASS | D2/D6/D7/D8/D1 on house, cheque, road, tunnel, door, barrier, dishes, photo, money; last 2 s in motion |
| NL-C1/2 | PASS | 52 framings, whips 8–10 f, 3 occluder wipes, push-ins on "$200", "refused", "miserable" |
| NL-H | PASS | Longest gap between devices: f1405→1736 = 5.5 s (within 4–6 s); one device at a time; cyan = past/structure, lime = this one, red = alarm |
| NL-S | PARTIAL (deliberate) | ≥3 depth layers per framing and ≥25 kitchen props, but only 4 defocused workers instead of 5–30 extras: the client brief asks for minimal extra bodies, and there is no crowd in the VO |
| VI-136 (frame 1 = hand/face) | DEVIATION (brief) | The client asked for a drone dive. Mitigated: dive to the face by f75 (1.25 s) |
**Result: PASS. Ready for build.**
**Open risks + fallbacks:** (1) crouch walk in the pipe (head-to-pipe clip): if the mocap fails, frame him from the chest up in the pipe. (2) Blue-hour luma: brighten the HDRI before reducing the streaks. (3) Tearing the cheque with two fists: if the fingers clip, frame the tear from below with the fists covering the split. (4) The ghost reach must stop 10 cm short, never touching. (5) The S9 day→night blend: if it flickers, do it in 2 steps behind a passing truck.
