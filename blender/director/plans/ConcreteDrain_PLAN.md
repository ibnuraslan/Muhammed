# C22 "She Poured Concrete Into A Storm Drain": FAST Production Plan
No VO yet. Timing = 2.5 words/s + 0.5 s per sentence break (plus 0.5 s for the "..." pause), 0.3 s lead-in and a 2.4 s logo tail. **51.0 s = frames 1–3060 @60 fps** (frame = round(t×60)+1).
Build folder: `blender/ConcreteDrain_v101/` · Plan v1 (FAST, 20-min cap) · Status: **AUDITED (pass 2), buildable**
Look: STYLE_BIBLE + HQ_V2_BRIEF (sky-blue gradient #5CCFF5→#0E8FCF with no clouds, glossy orange/teal, warm subjects on cool ground, AgX Punchy, no haze, no side gags).

## Phase A: research (brief)
- Real case: Longwood (Seminole County), Florida, 2024, Shadow Bay neighbourhood. A homeowner filled a drainage pipe on her property with concrete. The street and neighbours' yards flooded after storms and neighbours complained of mosquitoes in the standing water. A county special magistrate ordered her to fix it, with daily fines if she didn't. Sources: [WKMG timeline](https://www.clickorlando.com/news/local/2024/07/26/timeline-longwood-woman-fills-drainpipe-with-concrete-sparks-neighborhood-flooding), [WKMG "real nightmare"](https://clickorlando.com/news/local/2024/07/17/a-real-nightmare-longwood-woman-faces-fines-after-filling-drainage-pipe-with-concrete), [WTSP](https://wtsp.com/article/news/regional/florida/florida-woman-sued-concrete-storm-drain-flooding/67-19dfa8d3-ee2b-4654-b47b-b84f484ac157), [FOX35 10-day order](https://www.fox35orlando.com/news/florida-woman-ordered-fix-concrete-filled-drainage-pipe-within-10-days-face-fines), [FOX35 lawsuit](https://www.fox35orlando.com/news/woman-faces-lawsuit-code-violation-after-filling-storm-drain-concrete-court-records-show), [WKMG fixed](https://www.clickorlando.com/news/local/2025/01/09/concrete-filled-drainpipe-finally-fixed-in-longwood-whats-next-for-the-woman-responsible).
- **Accuracy rules.** Never name her (Mia Chen plays "a homeowner"). The fine is "$300/DAY", which matches the VO and WTSP (WKMG reported $250; the VO wins, and nothing on screen contradicts it). The setting is Florida suburbia: flat land, single-storey stucco houses, palms, a retention pond. The VO says "sinkholes" as *her belief*, so show a small dip, not a crater. Show no damage beyond flooding, mosquitoes and the order. The official is a county code officer (badge, clipboard, notice), not police.
- **Needs:** Mia (homeowner), Leo (officer), Adam Shah (1 wading neighbour), a wheelbarrow, wet and set concrete, a curb inlet, a pipe network cross-section, a pond, rain, a flood water plane, a mosquito swarm, a notice and a $/day counter.

## Phase B: approaches (1–5: originality/clarity/retention/feasibility)
| # | Approach | O | C | R | F |
|---|---|---|---|---|---|
| 1 | Literal brief: pour, dive, yard, x-ray, flood, swarm, fine | 2 | 5 | 3 | 4 |
| 2 | **"The diorama slice"**: the whole street is one cut-away diorama block (clean soil cross-section face). The camera travels above and below ground in one continuous move, so the cause (the plug) and the effect (the flood) share one frame | 4 | 5 | 5 | 4 |
| 3 | "Follow the water drop": one raindrop's journey from roof to pipe to plug to street to mosquito | 4 | 3 | 4 | 2 |

**Chosen: 2, with 1's beats and 3's water-follow used only for S5→S6 (the camera rides the water flow up to the plug).** The cross-section diorama replaces the brief's "x-ray" (the studio bans see-through ground). The **spine is the plug**: a red emissive ring glows around it from S5 on, and the same plug is seen from above (her flat slab) and below (red), so the viewer always knows where the problem is.

## Phase C: architecture
- **Hook (0–1.5 s), bright and sunny:** a low lens inside the curb gutter looks up at a tipping orange wheelbarrow, and thick glossy grey concrete glugs straight at the lens into the drain mouth. Open question: why would anyone do that?
- **Primary line:** pour → seal → her reason (sinkhole) → satisfied → the hidden network → the plug → rain backs up → street lake → mosquitoes → order + fine.
- **Secondary line / background:** NONE (client rule). The only extra life is the narrated consequence itself: Adam wading = "flooding nearby yards".
- **Escalation:** calm DIY (1) → smug (2) → reveal of the system (3) → the water hits the plug (4) → lake (5) → swarm (5) → bill ticking (peak).
- **Reveals:** 15.6 s the ground slices open; 21.0 s pull-out showing the whole network and the pond; 27.0 s the red plug backs water up the inlet.
- **Anticipation:** red plug glow (S5) → "what happens when it rains?" → the counter digits are about to roll (S8).
- **Callbacks / loop:** S8 ends low in the gutter on the same drain mouth composition as frame 1, now underwater with the counter's orange digits reflected in it. The wheelbarrow from S1 sits by the sign. The last frame matches frame 1, so the film loops.
- **Logo:** "DA KRAS FILMS" decal on the orange wheelbarrow tray side (readable 0.0–3.0 s) + the top plate of the counter sign (readable 48.6–51.0 s).
- **Caption band:** y 55–72 %. Key action in the top 55 % (drain mouth / sign / faces) or the band falls on asphalt/soil.

## Beat table (put into `ConcreteDrain_v101/TIMING.md`)
| # | Sentence | Words | Start s | End s | Frames |
|---|---|---|---|---|---|
| 1 | She poured wet concrete … sealed the pipe. | 17 | 0.30 | 7.10 | 19–427 |
| 2 | She believed the drain … easiest solution. | 20 | 7.60 | 15.60 | 457–937 |
| 3 | But the pipe wasn't only … her house. | 11 | 16.10 | 20.50 | 967–1231 |
| 4 | It was part of the neighborhood … nearby pond. | 15 | 21.00 | 27.00 | 1261–1621 |
| 5 | Once the concrete hardened … nowhere to go. | 10 | 27.50 | 31.50 | 1651–1891 |
| 6 | It began collecting … swarms of mosquitoes. | 20 | 32.00 | 40.00 | 1921–2401 |
| 7a | Officials eventually ordered her to reopen the drain… | 8 | 40.50 | 43.70 | 2431–2623 |
| 7b | …or pay a $300 fine for every day it remained blocked. | 11 | 44.20 | 48.60 | 2653–2917 |
| – | Logo tail / loop frame | – | 48.60 | 51.00 | 2917–3060 |

## Phase D: shot list (8 shots, one continuous camera; the S2→S3 and S7→S8 joins are motivated wipes)
Global set: **one diorama block** (~40 m street) = an asphalt street with curb + gutter + a **curb inlet** (drain mouth) in front of Mia's single-storey stucco house (teal-painted walls/trim, orange door), a lawn, 2 palms, a neighbour's house, and a pond at the far end. The block's front face is a clean **cross-section cut**: warm sandy-orange soil layers, a grey RCP pipe cut in half, a main trunk pipe and the pond basin. It is hidden behind a soil "skirt" until S4 (the camera is above ground before then, so the cut is never seen early). Sky = gradient world. Sun high, crisp glints on concrete/water.

**S1 · 0.00–4.00 s (f1–241) · HOOK: the pour**
- Camera: 18 mm, low in the gutter 0.3 m from the drain mouth, tilted up 20°. Slow push-in 0.4 m, slight roll-settle.
- Action: the wheelbarrow (orange tray, DA KRAS decal toward the lens) tips at f20–90. Concrete glugs out in 3 pulses (f60, f110, f160) into the drain mouth. Mia is seen from the waist down/torso, hands on the handles, face out of frame or turned to the barrow (avoids smile issues).
- Hands: **the one grip.** Fists closed round the handle grips, camera on the hand side, handles parented to the hand bones before the pose. Check the zoomed render.
- Concrete: NO fluid sim. Use a shape-keyed/curve-extruded blob mesh (3 pre-modelled "glug" stages + Displace noise animated), glossy dark grey (roughness 0.25, specular 0.6) so it catches sun glints.
- Props: wheelbarrow (Sketchfab CC-BY "wheelbarrow", recoloured orange), curb inlet (Sketchfab "storm drain"/"curb inlet" CC-BY or procedural bevelled concrete with a slot + Poly Haven `concrete_floor_02`), asphalt (Poly Haven `asphalt_02`), curb (Poly Haven `concrete_pavement`/`rough_concrete`, verify names).
- SFX: wheelbarrow wheel creak f20; tray tip clunk f55; wet concrete glug f60/f110/f160; heavy slop splat into the drain f70/f120/f170; handle grip squeak f20.

**S2 · 4.00–7.60 s (f241–457) · Dive into the pipe; it seals**
- Camera: dives forward through the drain mouth slot (an open gap, the camera never enters a mesh) and travels backward down the pipe, looking up-pipe at the bright inlet opening. The concrete front chases the camera. At f400 the camera stops and the front fills the bore.
- Lighting (never dark): the pipe interior is a light teal-grey concrete tube lit by a sun shaft from the inlet + a soft area fill riding with the camera (hidden, no visible source). Wet concrete glistens.
- Hardening: f380–440, a wave of colour sweeps the concrete from glossy dark grey to matte pale grey (roughness 0.25→0.8) and a few fine set-cracks appear (texture mask). At "sealed the pipe" (≈6.8 s) the flat pale face fills the frame = **wipe**.
- Props: pipe = cylinder with Poly Haven `concrete_wall_00x` (verify), concrete material as in S1.
- SFX: dive whoosh f250; sloshing rumble chasing f270–400; a stony "set" crunch f410; a low thunk as it fills the bore f440.

**S3 · 7.60–15.60 s (f457–937) · Her reason: the "sinkhole", she's satisfied**
- 7.6–11.5 s: from the pale concrete face (match-move: it becomes the flat slab now capping the drain mouth, seen from above), the camera rises and slides along the lawn edge to a **small dip** in the grass by the curb. Soil crumbs trickle into it (a few rigid-body/keyed pebbles), and a thin muddy rivulet track leads from it toward the old drain (illustrates "washing away her property").
- 11.5–15.6 s: camera rises/orbits to a 3/4 mid of Mia standing between the dip and the capped drain, the wheelbarrow beside her. **She looks at the dip, then the slab, and gives two slow nods** (neck bone, f760–860), hands relaxed at her sides or on her hips (no crossed arms, no contact). The fixed smile = satisfied, so it is correct here. Mid shot, face ~25 % of frame.
- Set: her house (Sketchfab CC-BY "suburban house"/"florida house", repainted teal walls/orange door), palms (Sketchfab CC "palm tree"), lawn (Poly Haven `aerial_grass_rock` or a grass scatter), shrubs (Poly Haven `shrub_0x`, verify).
- SFX: soft rise whoosh f470; pebble trickle f560–640; grass footstep shift f740; tiny cloth rustle on the nods f760, f820.

**S4 · 16.10–20.50 s (f937–1261) · "But the pipe…": the ground slices open**
- Camera: drops down past the curb and swings 90° to look at the diorama's front face. The soil skirt slides away (keyed, f940–1000) to reveal the **clean cross-section**: the yard surface on top, the half-cut pipe running under the yard *away from her house*, and the pale concrete plug at its top. Mia stays small on top, visible at the surface.
- Readability: the pipe interior is cut in half so water flow is visible as a bright cyan ribbon (emissive + glossy) running in the pipe downstream of the plug (the remaining water drains away).
- Soil look: warm orange/tan layered bands (stylised, clean, slightly glossy edge bevel). NOT transparent ground.
- SFX: whoosh on the swing f950; earth slide scrape f960–1000; gentle water trickle f1000+ (visible ribbon).

**S5 · 21.00–27.00 s (f1261–1621) · The network to the pond; the plug glows red**
- Camera: a smooth pull-back + slight rise (f1261–1500) to a wide diorama: 3 other curb inlets along the street feed pipes into a **main trunk pipe** that slopes down to a **teal pond** (reeds, glossy water) at the end of the block. Cyan flow ribbons pulse along every pipe toward the pond. Her pipe is the only one with no flow; at f1450 a **red emissive ring pulses** round the plug (2 pulses, then steady).
- Then a slow drift back toward her pipe (f1500–1621) to set up S6.
- Props: pond water (Principled glass-blue, Poly Haven `brown_mud` banks), reeds (Sketchfab CC0 "reeds/cattails"), pipes procedural with a concrete texture, manhole lids.
- SFX: whoosh on the pull-back f1270; flowing-water bed under the ribbons f1300+; water splash into the pond f1400; low "warning" hum ONLY as the red glow's own sound? **No: the glow has no sound** (no illustrative SFX). Pond lap f1500.

**S6 · 27.50–31.50 s (f1621–1921, starts at the end of S5) · Rain, nowhere to go**
- Rain starts: bright rain streaks (particle hair/instanced stretched drops, motion blur). The sky deepens slightly toward #0E8FCF, but the gradient stays and the scene stays bright (key sun kept, more fill). This is a "Florida sun-shower" look; no grey clouds.
- In the cross-section, a cyan ribbon runs down her inlet, hits the plug (splash spray, keyed particles), backs up and rises in the inlet (a water plane rising inside the inlet), then spills over the curb into the street (f1800–1900).
- Camera: rides up the cut face alongside the rising water, tilting up from below ground to street level (outside the block, never inside soil), arriving at the curb as the water overflows.
- SFX: rain onset hiss f1630 (visible rain); drip splashes in the inlet f1700; splash on the plug f1720, f1760; gurgle as the water rises f1780–1880; overflow slosh f1890.

**S7 · 31.50–40.50 s (f1891–2431) · Street lake, wading neighbour, mosquito swarm**
- 32.0–36.0 s: camera at 1.2 m height tracks slowly along the street. A **water plane rises** (displace ripples, glossy cyan with sun glints) over the gutter, sidewalk and front lawns. Adam Shah (grey tee, mid-wide, never close) wades through shin-deep water toward the camera, lifting knees high (mocap walk with exaggerated knee lift; the water hides the feet, so no foot sliding). Benny optional at the far background, also wading. Mia is not shown.
- 36.0–40.0 s: the camera lowers to just above the still water by the lawn edge (still water = "standing water"). From the surface, a **mosquito swarm** rises (instanced mosquito mesh, ~2–4k instances on a vector-field/noise path, motion blur), thickens into a cloud and **rushes the lens** at f2380–2431 = **wipe** (the swarm covers the frame, never a black frame: the cloud is a dense dark-brown/amber mass with sky visible between bodies).
- Props: mosquito (Sketchfab CC-BY "mosquito", low-poly instance), street signs, mailbox (Sketchfab CC), a parked car (Sketchfab CC-BY "sedan") half-submerged for scale.
- SFX: water lapping bed f1920+; wading slosh on each of Adam's steps (≈ every 33 frames from f1950); water rises over the curb with a soft ripple f2000; tiny bubbles f2170; mosquito whine swells with the swarm f2180–2431 (visible swarm = valid source); swarm whoosh past the lens f2400.

**S8 · 40.50–51.00 s (f2431–3060) · The order and the $300/DAY counter; loop**
- 40.5–43.7 s: the swarm clears to reveal Leo (county code officer: a navy cap + badge prop + clipboard, base outfit kept) standing on a dry driveway apron facing Mia. Camera over Mia's shoulder (her back/hair, no face), Leo mid. He holds out a printed **NOTICE**. **Handover framed simply:** Leo's hand holds the sheet (parented, fist round the edge); at f2560 a camera push-in to the notice. The sheet leaves his hand off-frame, and the next frame shows it in Mia's hand (her hand side to camera, a pre-posed grip). No visible two-hand contact moment.
- Notice text (large, readable): "COUNTY CODE ORDER: REOPEN STORM DRAIN" + "$300 / DAY UNTIL CLEARED". Text sits in the top 55 %.
- 44.2–48.6 s ("or pay a $300 fine…"): the camera whip-pans (motion blur) right to an **orange roadside message-sign trailer** standing in the flood. Its amber LED digits roll: $300 → $600 → $900 → $1,200 … one step every 0.6 s, accelerating (flip-digit keyed). "PER DAY" on the sign's lower line. The wheelbarrow sits next to it.
- 48.6–51.0 s: the camera cranes down from the sign to the gutter, ending in the **frame-1 composition** (the same drain mouth, same lens), now underwater, with the sign's orange digits reflected in the water. The sign's top plate "DA KRAS FILMS" is readable 48.6–51.0 s (in the reflection and the top of frame). Gentle ripples keep motion alive (no frozen hold).
- Props: sign trailer (Sketchfab CC-BY "variable message sign"/"road sign trailer", or a procedural trailer with Poly Haven metal + an emissive digit texture), clipboard (Sketchfab CC0), notice = plane + text.
- SFX: swarm clear whoosh f2431; paper rustle as Leo extends it f2470; clipboard tap f2500; paper take rustle f2600; whip whoosh f2660; LED digit tick on each roll (f2680, 2716, 2752, 2782, 2808, 2830 …); water lap under the crane-down f2920+; soft ripple plop f3000.

## SFX rule recap
Every cue above has a visible source on screen. No thunder (no lightning shown), no siren, no phone/clock, no "warning" stings. Keep the bed (rain/water) −18 dB under the VO, with the action spots −10 dB.

## Asset list
| Asset | Source |
|---|---|
| Mia Chen, Leo Hartley, Adam Shah (Benny opt.) | Cast GLBs (`blender/characters/cast/models/`). **No new Tripo.** |
| Wheelbarrow, curb inlet, house ×2, palms, reeds, car, mailbox, mosquito, clipboard, sign trailer, officer cap | Sketchfab CC0/CC-BY (credit in `CREDITS.md`); inlet and sign trailer have procedural fallbacks |
| Asphalt, concrete, soil bank, grass, shrubs | Poly Haven (`asphalt_02`, `concrete_floor_02`, `brown_mud`, `aerial_grass_rock`, shrubs; verify exact names) |
| Concrete glug, hardening sweep, flow ribbons, red plug glow, rain, flood plane, swarm, digit counter, soil cross-section | Procedural (shape keys/curves, emission masks, particles, displace) |

## Phase E: audit
**Pass 1 (as a viewer)**
| Test | Result |
|---|---|
| MUTE | PASS: pour → seal → nod → red plug → overflow → lake → swarm → ticking $ all read without sound. |
| CLARITY | PASS: no side action; one idea per shot. |
| PREDICTABILITY | FAIL: S3 at 8 s is long and static-prone (one character standing). |
| CONTINUITY | FAIL: S6 rain under a "no clouds" sky could read as wrong/inconsistent between the bright S5 and the rainy S7. |
| PERFORMANCE | FAIL: Mia's smile at S8 contradicts "ordered/fined". |
| PAYOFF | PASS: the plug question (S2) is paid by the red glow (S5) and the overflow (S6); the order to reopen is paid by the counter. |
| REWATCH | PASS: 1) the rivulet track in S3 runs *toward* the drain (her logic is visible); 2) the 3 other inlets in S5 are the same ones that later overflow in S7; 3) the loop-frame reflection of the counter. |
| PRODUCTION | RISK: the concrete pour and the mosquito swarm, and the camera through the drain slot. |
| ORIGINALITY | PASS: the diorama-slice cause/effect frame is ours (no copied shots). |
| Gates | Hands: 1 grip (S1) + 1 simple hold (S8): PASS. Logo 3.0 s + 2.4 s: PASS. Frame 1 bright: PASS. No black frames: swarm wipe kept translucent: PASS. Holds < 2 s: see S3 fix. |

**Fixes applied (already in the shot list above)**
- S3 split into two camera phases (dip push-in with trickling crumbs, then orbit + two nods) so motion never stops > 2 s.
- S6: the sky darkens only toward #0E8FCF (the gradient's own deep end) and the sun stays: a bright "sun-shower", consistent from S5 into S7. Wet glossy surfaces raise highlights (helps style_check).
- S8: Mia is shown from behind/over the shoulder only; her face is never on screen after S3.
- Production fallbacks: **pour**: if shape-key glugs look rubbery, use a single thick curve-bevel "rope" growing along a path with animated noise (cheap and clean). **Swarm**: cap at 2k instances, low-poly 50-tri mosquito, motion blur on; render-test one frame at full res ≤120 s. **Drain-slot dive**: widen the slot gap to 0.4 m and check the camera clip distance; fallback = the concrete front fills the lens at the slot and the S2 interior starts on a hard cut.

**Pass 2**
MUTE PASS · CLARITY PASS · PREDICTABILITY PASS (every shot changes space or scale) · CONTINUITY PASS (one diorama block, one sun, a sky that only deepens) · PERFORMANCE PASS (nods, wading knee-lift, Leo's extend; no face close-ups against the beat) · PAYOFF PASS · REWATCH PASS · PRODUCTION PASS with fallbacks · ORIGINALITY PASS. **Plan approved for build.**

**Open risks:** style_check during rain (keep saturation up: cyan water, orange sign, teal house); the readability of soil-section colours under the caption band (put the pipe line above y 55 %); Adam's walk rig quality (keep him mid-wide, legs mostly in water).
