# C22 She Poured Concrete Into A Storm Drain: next-level rebuild plan (FAST plan)
VO: `blender/briefs/batch3/vo/C22_VO.mp3`, 40.91 s · Frames 1–2455 @60 fps (frame = 1 + round(start×60)) · Build folder `blender/ConcreteDrain_v201/`
Plan v1 (fast, ~20 min) · Status: **AUDITED (pass 2), PASS with open question Q1 (pronoun)** · DCU: not used (client: no recurring side characters).

## A. Facts (quick check) and accuracy rules
- Real case: Shadow Bay, Longwood, Seminole County, Florida, 2024. A homeowner filled a stormwater pipe beside her yard with concrete (Apr 2024), neighbourhood streets/yards flooded, residents complained of standing water and mosquitoes, the county ordered the pipe reopened/repaired, with fines **up to $300/day** if she did not comply. Sources: [ClickOrlando timeline](https://www.clickorlando.com/news/local/2024/07/26/timeline-longwood-woman-fills-drainpipe-with-concrete-sparks-neighborhood-flooding), [FOX 35, 10 days or fines](https://www.fox35orlando.com/news/florida-woman-ordered-fix-concrete-filled-drainage-pipe-within-10-days-face-fines), [FOX 35, lawsuit/code violation](https://www.fox35orlando.com/news/woman-faces-lawsuit-code-violation-after-filling-storm-drain-concrete-court-records-show), [WTSP](https://wtsp.com/article/news/regional/florida/florida-woman-sued-concrete-storm-drain-flooding/67-19dfa8d3-ee2b-4654-b47b-b84f484ac157).
- Rules: never name the person; Florida suburb look (single-storey stucco houses, palms, curb-and-gutter street, open **curb inlet** drain, a retention pond with reeds). The notice reads "NOTICE OF VIOLATION · REOPEN STORM DRAIN · FINE $300 PER DAY" (the VO's "$300 fine for every day" matches "up to $300/day"; no extra claims). The counter only ticks (no running total claimed as paid).

## Q1. PRONOUN (open question for director/client)
The VO says "She/her" (the real person is a woman); the batch table makes **MAIN (a man) the homeowner**. Captions carry "She", so a man on screen at "She poured…" reads as an error to some viewers.
- **Default (built): follow the table.** MAIN = homeowner, WOMAN = neighbour. Mitigation: the captions keep the VO words verbatim (we never edit VO text); MAIN's face is NOT on screen on the words "She" (f1–11, f373–392); those frames show hands/concrete/drain so the pronoun lands on the object, not on a man's face.
- **Recommended alternative (one-line swap, flag to client):** WOMAN = homeowner who pours, MAIN = the neighbour who wades through the flood, swats the mosquitoes and watches the notice being posted. All rigs share the same actions; the build keeps two role slots `HOMEOWNER` and `NEIGHBOUR` (collection + action names) so the swap is a re-assignment, no re-staging. MAIN's share in the swap drops to ~35% (still a real role, passes the MAIN rule). The director should decide before the final render; the preview is built on the default.

## B. Approaches (scored 1–5: clarity / retention / feasibility)
| # | Idea | Cl | Ret | Feas |
|---|---|---|---|---|
| 1 | Literal brief: glug, pipe dive, sinkhole, x-ray map, flood, swarm, notice, counter | 5 | 4 | 4 |
| 2 | "One curb inlet" spine: every beat returns to the same drain mouth (open → sealed → drowned → buzzing → notice-ringed), the loop ends on the frame-1 composition | 5 | 5 | 5 |
| 3 | Miniature diorama of the whole street on a table, god-hand pours | 3 | 3 | 3 |
**Chosen: 2 built with 1's images.** The drain mouth is the spine object: it gets a device each time it changes state, and the viewer tracks one thing. The x-ray becomes a **clean soil cross-section** (LESSONS rule 13: no see-through solids).

## C. Architecture
- **Hook (f1):** ECU, MAIN's two fists on the wheelbarrow handles tipping it; a thick grey concrete tongue slides off the tray lip toward the curb-inlet slot. Bright noon, teal sky, wet glossy concrete highlight. Question: why is he pouring concrete into a drain?
- **Primary line:** pour → seal → his reason (erosion, sinkhole) → satisfied → the hidden network → the plug → water backs up → street lake → mosquitoes → notice → $300/DAY.
- **No secondary story, no background gags.** Extras (2–4 distant neighbours wading) appear only in B14/B15 and react to the flood.
- **Reveals:** B3 pull-back (who/where), B8–B10 the underground cross-section and pond, B13 the street lake.
- **Anticipation:** grey clouds roll in at the end of B12 before the rain; the counter's "$300" sits on the notice before it becomes a 3D counter.
- **Callback / loop:** the last frame returns to the frame-1 curb-inlet composition, now with the concrete plug, water and a red ring; the counter number sits where the wheelbarrow lip was.
- **Logo:** "DA KRAS FILMS" stencil on the wheelbarrow tray side (readable f1–200, 3.3 s) and on the end card corner f2365–2455 (1.5 s).
- **Caption band:** y 55–72%. Key action in the top 55% (drain mouth framed high, ground plane filling the band).

## D. Beat table (60 fps; shot sizes ECU/CU/MCU count as close-ups)
Devices: D2 neon rim, D3 lime fill, D5 sticker panel, D6 3D readout, D7 ground/dashed path or X, D8 ring. One device per beat, on the word ±6 f.
| # | Frames | VO (key word @f) | Shot / camera | On screen, action | Expression (MAIN unless noted) | Props | SFX (visible source, frame) | Device |
|---|---|---|---|---|---|---|---|---|
| 1 | 1–68 | "She poured wet concrete" (poured@12, concrete@44) | ECU hands; 0.5 s push-in, then 12 f tilt down with the tray | MAIN's fists round both handles lift and tip; concrete slides to the tray lip | face off-frame | wheelbarrow (logo), wet concrete blob | handle creak f6, wheel squeak f14, concrete slide/slurp f30–68 | D2 grey-white rim on concrete @44 |
| 2 | 69–169 | "directly into a storm drain" (drain@153) | ECU low at curb, slow arc 15°; 8 f whip to the slot @138 | concrete tongue glugs into the curb-inlet throat, sagging, folding | — | curb inlet, gutter, concrete blob (animated displaced mesh + shape keys) | heavy glug f75, f110, f140; splat on gutter f95 | D2 red rim on the drain mouth @153 |
| 3 | 170–246 | "beside her yard" (yard@203) | pull-back reveal MS→WS-ish (still ≤2.5 s), crane up 1.5 m | MAIN at the curb tipping the barrow; his lawn, stucco house, palm, mailbox | concentrating, tongue at lip corner (head down) | house, lawn, palms, mailbox, hose reel | barrow tip clunk f180, lawn ambience bed (visible sprinkler) from f170 | D7 dashed lime outline of the yard boundary @203 |
| 4 | 247–372 | "and completely sealed the pipe" (sealed@276) | camera dives through the open inlet throat into the pipe (empty space), concrete chases from behind; 180° whip to face it filling the pipe; hard cut back out @360 | inside: lit by the daylight shaft from the slot; grey mass fills the bore and turns matte (roughness 0.15→0.8, faint crack normal) = hardened | — | pipe interior (cylinder, concrete PBR, wet streaks), plug mesh | whoosh on dive f250, glug echo f265, f290, settling crunch f330 | D8 red ring around the bore @276 |
| 5 | 373–534 | "She believed the drain was washing away her property" (believed@393, washing@446) | MCU, slow arc around MAIN at the curb (f373–392 frame his hand wiping the trowel, not his face); push-in on "believed" | MAIN looks at the eroded lawn edge by the inlet; a sticker panel pops: water carrying soil crumbs into the slot | frown → squint → brows pulled together (posture: head tilt, hand on hip) | trowel (one hand, Child Of), eroded turf edge | trowel scrape f378, panel pop f393, panel water trickle f446–520 (source inside the panel) | D5 cyan sticker panel @393 |
| 6 | 535–610 | "and causing sinkholes" (sinkholes@547) | CU top-down on a small lawn sinkhole, 6 f push | a pebble and sand rim crumble into a 40 cm hole beside his slide | (feet only) | sinkhole mesh, pebbles (rigid keyed) | sand trickle f550, pebble plink f570 | D8 red ring round the hole @547 |
| 7 | 611–779 | "so blocking it seemed like the easiest solution" (blocking@621, easiest@693) | CU on the smooth plug in the inlet (f611–660) → whip up to CU face, slow arc; push-in on "easiest" | MAIN nods twice, gives a thumbs-up to lens @693, holds with drift | satisfied: chin up, smug nod, thumbs-up (NL-G) | hardened plug, trowel lowered | trowel tap on plug f630, cloth on arm lift f690 | D3 lime fill on the plug @621 |
| 8 | 780–1000 | "But the pipe wasn't only carrying water away from her house" (pipe@810, house@947) | pull-down through the turf into a **clean soil cross-section** (diorama cut face, MAIN's legs and house above ground at top of frame); slow lateral track | cyan-tinted "past" flow: blue water ribbon runs from his inlet along the pipe, away from the house | (MAIN above, small, standing proud) | soil section block (layered soil PBR, roots), pipe (cut open in section only) | soil crumble whoosh on drop f785, water flow in pipe f810–1000 | D2 cyan rim on his pipe @810 |
| 9 | 1001–1111 | "It was part of the neighborhood drainage system" (neighborhood@1039, system@1079) | pull-back + rise, cross-section widens to 4 houses' inlets joining one trunk line | dashed glowing paths run along all pipes | — | 4 house fronts above section, trunk pipe, manhole | flowing water bed in the visible pipes | D7 cyan dashed path network @1039 |
| 10 | 1112–1336 | "sending rainwater underground toward a nearby pond" (underground@1187, pond@1269) | tracking follow along the trunk (5% follow), rise up out of the section at the outfall to MS of the pond | water exits the outfall headwall into a retention pond with reeds | — | outfall headwall, pond (water plane + ripple normal), reeds, fence | outfall splash f1270–1336, reed rustle f1300 | D8 ring/pin on the pond @1269 |
| 11 | 1337–1436 | "Once the concrete hardened" (hardened@1386) | whip back (10 f, blur) along the trunk to his pipe, push-in CU on the plug in section | the plug turns matte grey and pulses | — | plug in section | whip whoosh f1340, low crack-settle f1386 | D2 red rim on the plug @1386 |
| 12 | 1437–1519 | "that water had nowhere to go" (nowhere@1477) | CU section, slow push up the inlet shaft | blue water presses against the plug, swirls, rises up the inlet toward the street | — | water volume (rising plane in shaft + swirl normal) | water slosh f1450, gurgle f1480 | D7 red X on the plug face @1477 |
| 13 | 1520–1668 | "It began collecting in the street" (collecting@1577, street@1623) | rise out of the inlet into CU on the curb as rain starts (bright overcast, cool blue), then 8 f whip to a low MS of the street | water plane rises over the gutter and the plug; raindrops ripple; MAIN's slides at the curb edge step back | (MAIN legs) | rain particles (streak quads), water plane + ripple/rain normal | rain bed f1520 (visible rain), puddle splashes f1560, slide step splash f1600, f1630 | D3 lime-to-blue fill on the street water @1623 |
| 14 | 1669–1811 | "flooding nearby yards and sidewalks" (flooding@1669, yards@1706, sidewalks@1751) | slow arc MS→WS of the street lake (≤2.4 s), then push to WOMAN | WOMAN (neighbour) wades ankle-deep on the sidewalk, arms out for balance; 2–4 distant extras wade; water across lawns | WOMAN: dismay, head turns to his house; MAIN small in his doorway, hand on frame | parked car, mailboxes, lawns under water | wading splashes synced to WOMAN's feet f1690, 1720, 1750, 1780; door creak (MAIN) f1700 | D2 blue rim on the sidewalk edge @1751 |
| 15 | 1812–2047 | "while the standing water attracted huge swarms of mosquitoes" (standing@1823, huge@1892, mosquitoes@1965) | rain stops (sun breaks, bright); ECU macro: one mosquito lands on the still water (f1812–1890); 10 f pull-back on "huge" to MS: swarm cloud over the street lake; whip to MCU WOMAN swatting | swarm = instanced mosquito particles (≈400, boids-style noise path); WOMAN waves a hand near (not touching) her face; MAIN in doorway waves | WOMAN: wince, eyes squeeze; MAIN: grimace, step back | mosquito mesh, still water (mirror-smooth), sunlit puddles | wing whine source = swarm, volume rises f1892–2047; one landing tick f1860; hand-wave whoosh f1990, f2020 | D2 pink rim on the swarm @1965 |
| 16 | 2048–2228 | "Officials eventually ordered her to reopen the drain" (Officials@2048, ordered@2106, reopen@2147) | MS: county truck at the curb, an official (SECOND recolour, hi-vis vest overlay) walking back to it, defocused; rack focus to the notice **already taped** on MAIN's door as he opens it; CU notice, push-in on "REOPEN"; 8 f whip to the plugged inlet | MAIN reads the notice (no handover, his hands on door handle only) | brows up → jaw drop (head pulls back) | notice sheet (decal), door, county pickup, hi-vis vest | truck door slam f2055, official footsteps f2060–2100, front door open f2080, paper flutter f2110 | D2 red rim on "REOPEN STORM DRAIN" text @2147 |
| 17 | 2229–2455 | "or pay a $300 fine for every day it remained blocked" ($300@2267, every@2351, day@2365, blocked@2411) | CU MAIN at the curb, the 3D counter "$300/DAY" rises from the water beside the plug; slow arc; whips between face and counter on each tick; final pull-back into the frame-1 curb composition | counter ticks $300 → $600 → $900 → $1,200 (DAY 1–4) with a sun-arc shadow sweep on each tick | jaw drop @2267, palms-up shrug @2351 (hands apart, no crossing), head sinks @2411 | 3D text counter (emissive), plug, water | counter tick clicks f2267, 2351, 2380, 2411 (counter is visible on screen); water lap f2300 | D6 3D readout @2267 (only device in beat) |
End: f2395–2455 bright frame-1 composition with the plug, ring and counter; logo corner f2365–2455; CC-BY credit line f1855–2155 (end −10 s to −5 s).

## E. Shares
- **MAIN on screen** (hands, legs or body): f1–246, 373–779, ~110 f of B8, 1520–1668, ~50 f of B14, ~100 f of B15, 2048–2455 ≈ **1470 / 2455 = 60%** (lead).
- **Close-ups** (ECU/CU/MCU of hands, props, face): B1 68, B2 101, B4 126, B5 162, B6 76, B7 169, B11 100, B12 83, B13 75, B15 80, B16 181, B17 120 ≈ **1341 / 2455 = 55%** (target 45%+: PASS).
- Framing changes: 17 beats × 2–3 sub-framings ≈ 45 framings / 40.9 s ≈ one per 0.9 s (NL-C1 edge; the build adds micro-reframes in B8–B10).

## F. Assets (free first; CREDITS.md records creator/licence/URL; verify each licence at download)
| Asset | Source (CC0/CC-BY) | Fallback |
|---|---|---|
| MAIN, WOMAN | cast_nl rigs (Tripo, existing) | — |
| Official (B16, defocused) | SECOND rig with a hi-vis vest overlay (recolour, no cloth sim) | Quaternius CC0 character in vest, far and defocused |
| Distant wading extras (2–4) | Quaternius CC0 animated characters (Ultimate Animated Character pack), defocused | omit; keep WOMAN only |
| Wheelbarrow | Sketchfab CC0/CC-BY search "wheelbarrow" (PBR) | procedural tray + Poly Haven metal/plastic textures |
| Houses (Florida stucco, 4) | Sketchfab CC-BY "suburban house" | Quaternius CC0 house + Poly Haven plaster texture |
| Palms, shrubs, grass | Poly Haven plant models + Sketchfab CC0 palm; scattered real grass (NL-S) | — |
| Curb inlet, gutter, pipes, headwall, plug | procedural (bevelled) with Poly Haven concrete textures | — |
| Asphalt, concrete, soil layers, mud | Poly Haven textures (asphalt, concrete, brown mud/soil, rocky ground) | — |
| Parked car, mailbox, county pickup | Sketchfab CC0/CC-BY | Quaternius CC0 cars |
| Mosquito | Sketchfab CC-BY "mosquito" low-poly | procedural (capsule body, plane wings, thin legs) |
| Pond reeds, fence | Poly Haven / Quaternius CC0 nature | — |
| Lighting | Poly Haven HDRI (sunny noon; overcast for B13) for light only; sky = brief gradient #2CD3D9→#B8D8E0 | — |
Faked effects: concrete = displaced blob with shape keys + wet→matte shader ramp; flood = rising water plane with ripple/rain normal; rain = streak particles; counter = 3D text with driver digits.

## G. Risks and simplest re-stage
| Risk | Simplest re-stage |
|---|---|
| Wheelbarrow two-hand grip (only real contact) | Child Of hand bones on both handles, fists closed round the grips, camera on the hand side; if fingers clip, frame from below the handles (fists read, fingers hidden by grips). |
| Concrete blob looks like clay | wet shader (spec 0.6, roughness 0.15), small surface noise, slump shape keys; keep it moving, never a static hold. |
| Camera inside the pipe goes dark/black | warm area light in the bore + daylight shaft from the slot; camera exits before the plug reaches it (no camera in mesh). |
| Cross-section reads as x-ray (rule 13) | solid cut face with layered soil, roots and stones; only the section is open; nothing is transparent. |
| Rain makes the scene dark | overcast but key light stays; luma mean ≥90 (NL-K); cool blue grade, not grey; rain lasts f1520–1811 only, sun returns B15. |
| Notice handover (hand contact) | notice already taped on the door; MAIN only touches the door handle. Fallback: show the notice on the door with MAIN's face reacting beside it. |
| Mosquito swarm = "ball-pit clutter" (negative ref) | one hero mosquito ECU first, then a swarm with clear silhouette (cloud shape) and the pink rim; ≤400 instances. |
| Swatting hand through face | hand stays ≥10 cm from face; limb_check + body_prop_cross = 0. |
| Expressions limited (no shape keys) | act with head angle, nods, posture, shrug, thumbs-up; face CUs only where the fixed face fits (B7 satisfied, B16 shock via head pull-back). |
| Pronoun mismatch (Q1) | roles are slots; swap HOMEOWNER/NEIGHBOUR if the director decides. |
| Render budget (rain + water + swarm) | rain as camera-near streak quads, water plane not fluid sim, swarm instanced; target ≤90 s/frame. |

## H. Audit (AUDIT_CHECKLIST + HQ_V2 + NL rules)
Pass 1 (draft): FAIL items found and fixed:
- F-a: B8–B10 underground ran 5.6 s with MAIN absent → added MAIN's legs and house above ground at the top of the section in B8 (share 54% → 60%).
- F-b: B14 wide street hold risked >2.5 s single framing → split into arc + push to WOMAN.
- F-c: B16 had an official handing the notice → re-staged as notice taped on the door (no handover).
- F-d: MAIN's face on the word "She" → frames f1–11 / f373–392 moved to hands and trowel.
- F-e: devices doubled in B15 (ring + rim) → rim only.

Pass 2:
| Item | Result |
|---|---|
| Frame 1 bright, hand mid-action, no establishing wide in first 2 s | PASS |
| Every VO phrase shown literally (17 phrases → 17 beats) | PASS |
| No side gags / secondary stories / recurring background characters | PASS (extras only react to the flood) |
| One continuous camera; transitions motivated (dive, whip, rise, rack); hard cuts only between set-ups | PASS |
| No hold >2 s; any framing ≤2.5 s; move every ≤0.5 s | PASS (on paper; verify in preview) |
| Close-up share ≥45% | PASS (55%) |
| MAIN in a real role, share stated | PASS (60%, lead) |
| Highlight device every 4–6 s and on named objects, one at a time, on word ±6 f | PASS (17 devices / 40.9 s) |
| SFX: every action has a visible-source SFX, no illustrative sounds (no bells, sirens, heartbeats) | PASS |
| Hand contacts minimal and stageable | PASS (wheelbarrow, trowel, door handle only) |
| No x-ray of solids; clean cross-section | PASS |
| No dark/night; rain stays readable | PASS (luma check in preview) |
| Caption band clear of key action; logo ≥1.5 s | PASS (wheelbarrow 3.3 s, end 1.5 s) |
| Facts accurate; person unnamed; "$300 per day" matches sources | PASS |
| Free assets first, Tripo only for existing cast | PASS |
| Loop ending, bright final frame | PASS |
| Render ≤120 s/frame | PASS (planned; measure) |
| Pronoun consistency VO vs cast | **OPEN (Q1)**: built on the table default; swap path ready |
