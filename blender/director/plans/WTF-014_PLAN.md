# WTF-014 "A Second Skeleton Inside a Boy": production plan (FAST MODE, Dec 24 2026)

Director plan, lean version for the 4-hour build. The build session follows this plan. LESSONS_LEARNED checks still apply.
VO: `blender/director/vo/WTF-014_VO.mp3`, 34.51 s. Script: `blender/briefs/sheet_dec23/WTF2_SCRIPTS.md` § WTF-014.
Frame rule: frame = 1 + round(s × 60). **frame_start 1, frame_end 2161 (36.0 s)**. VO ends 34.32 s (f2060); the 1.6 s tail is the end-card window.

## A. Comprehension (no web research, fast mode)
- The case type: "fetus in fetu" (a malformed parasitic twin enclosed in its sibling's body) vs. a **mature teratoma** (a germ-cell
  tumour that can grow hair, teeth and bone). In the literature a **vertebral axis (spine)** is the usual sign pointing to fetus in fetu,
  which is why the VO lists "even a tiny spine" before the doubt. The film states only what the VO says. On-screen text is limited to
  the label "14 cm" (no diagnosis text, no invented numbers).
- Location: abdomen, beside the intestines (retroperitoneal side), not the chest. The scan graphics put the mass there.
- Tone: medical wonder, not horror. Non-graphic: no surgery, no blood, no open body, no realistic fetus. Every "inside" view sits on a
  **monitor screen** (2D graphic on a screen plane) or is a **clean, glossy cross-section model on a tray** (LESSONS 2.13). No x-ray
  version of any solid prop or body in the 3D world.

## B. Approaches (scored /10: retention, clarity, feasibility in 4 h, safety)
1. **Scan room + monitor wall + bench tray, one room (CHOSEN, 8.6).** The CT couch slides the boy into the gantry, MAIN reads the
   scan on a wall monitor above a lab bench, and the tray with the mass sits on that bench under the monitor. The camera only tilts or
   arcs between screen and tray, so MAIN never has to walk between set-ups.
2. Hologram table: MAIN gestures at a floating 3D hologram of the boy (7.1). Fails the see-through rule risk (reads as an x-ray body).
3. Surgery-theatre version with gowned surgeons (5.0). Too many bodies and hand contacts, close to graphic.
Combine: approach 1, plus one idea from 2: the monitor graphics are glossy teal "hologram style", but always inside the bezel.

## C. Narrative architecture
- **Hook (0–2 s):** frame 1 is a bright close-up of the boy's face on a white pillow under a warm orange blanket. He winces and turns his
  head while the camera is already pushing and arcing. At 1.0 s MAIN (white coat) steps into frame and leans over the couch, concerned.
- **Primary line:** pain, then the scan, the hidden skeleton on screen, the mass on the tray, the cross-section reveal, the twin theory on
  screen, the doubt, the tumour theory on screen, then back to the boy.
- **Open visual question:** what is that amber shape inside the scan (3–6 s)? It is answered at the tray (12.5–18 s), then reopened by
  the doubt (25 s): twin or tumour?
- **Escalation:** the scan glow, then a physical object, then tiny parts inside it (limbs, hair, nails, spine), each on its word.
- **Reveal device (key idea):** the mass is **never opened by a hand**. The tray already holds the mass as two halves: the camera first
  frames the domed half (closed), then arcs over it and reveals the second half lying cut-face up behind it. No prop moves by itself and
  there is no grip.
- **Cause and effect:** each screen change is triggered by something visible: the scan finishing (B3), MAIN's point (B4) or MAIN's
  fingertip tap on the bench touch-console (B9).
- **Secondary line / background events / DCU:** NONE (client rule: narrated story only; nine-layer plan layers 4 and 5 are skipped).
- **Callback and loop:** the film ends where it began, on the boy's face on the pillow (now calm, a small smile), with the camera still
  pushing in. The last frame matches frame 1's framing, so the film loops.

## Cast, roles, screen share
| Who | Asset | Role | Screen share |
|---|---|---|---|
| MAIN | Tripo 01a29ec3 rig (FortyFruitTree_v201 + C32 hair/skin fix) | **the doctor/radiologist** who reads the scan and explains. White lab coat overlay (free Sketchfab CC0/CC-BY lab coat, fitted with Surface Deform/Data Transfer weights to the rig; fallback: a white coat recolour of an overlay shell built from his own torso and arms, offset 1 cm). He wears a mustard tee under it, and the coat stays white throughout. | about 16 s of 36 s = **44%** |
| BOY | `blender/characters/kids_nl/child_tee.glb` (**UNRIGGED**: 1 mesh node, no skin) | the patient, **lying on the CT couch** under a blanket, head on a pillow, arms under the blanket (no limb animation). Add a minimal 3-bone armature (spine, neck, head) with auto weights limited to the neck and head, for head turns and a wince-tilt. Breathing comes from a lattice on the blanket. | about 4 s (11%) |
Max 2 characters on screen. No other people.

## Sets and assets (2 set-ups in one room, bright cool teal walls, warm subjects)
| Item | Source | Notes |
|---|---|---|
| Room shell | procedural: teal-cyan wall panels, pale floor vinyl, white ceiling softbox panels | Bright high-key. No windows (if one is added: aqua sky, no clouds). |
| **Set-up A: CT scanner gantry + couch** | Sketchfab CC0/CC-BY "CT scanner" (record the creator and licence in CREDITS); fallback: a procedural torus-gantry with bevels and a white/teal plastic material | Gantry front face carries a **DA KRAS FILMS** printed label (logo exposure 1). Couch top has a mattress pad, a **pillow under the head** and an **orange blanket** (sculpted shell, shrinkwrap + solidify, no cloth sim) so the bed reads as a bed. The couch slides on a keyed motor track; the boy, pillow and blanket are parented to the couch top. |
| **Set-up B: monitor wall above a lab bench** | procedural, bevelled screen bezels (2×2 wall or one 75" screen) over a steel bench | **DA KRAS FILMS** on the lower bezel (logo exposure 2, 3 s). Screen content = pre-rendered 2D image sequences (teal hologram style with amber/coral accents) on an emission screen plane at strength 1.5–2 (no bloom wash). A small tilted touch-console is built into the bench edge for B9. |
| Tray + ruler | procedural steel tray (teal tint) + steel ruler with a cm texture (14 cm mark highlighted) | The tray sits on the bench, centred under the monitor. |
| **Mass model** | procedural: subdiv ellipsoid about 14 cm long, glossy soft-peach (roughness 0.35, light SSS, no wet red), cut into 2 halves with a clean boolean | Cut face: a smooth paler peach. Inside, simple glossy shapes: 2 rounded **limb buds** (capsules, no fingers), a soft dark **hair tuft** (5–8 curve strands), 3 tiny pearl **nail** ovals and a **spine** of 10–12 ivory beads. It must read like a clean educational model, never like tissue. |
| Screen graphics (2D) | rendered in Blender (Eevee is unavailable, so use Cycles at low samples or plain 2D compositing) | G1 boy silhouette + glowing amber mini-skeleton in the abdomen; G2 abdomen zoom with coral intestine loops, amber oval mass, a "14 cm" scale bar, then the mass lifting out beside the intestines; G3 a rose womb circle with two simplified bean-shaped twin icons (icon style, no fetal anatomy), the small one drifting into the larger one and enclosed; G4 a teal/amber DNA helix, then a glossy amber tumour blob; G5 icons (tooth, hair strand, limb, small skeleton) popping out of the tumour. |
| Captions | standard band, mid-lower | All key action and screens sit in the upper 60% of the frame. |
| Credits | small line, **only in the end-card window f2065–2161** | |

## D. Beat table (times from silencedetect pauses in the VO; word positions inside a phrase are estimates, so re-anchor with transcribe.py if it is available)
New angle about every 1 s: each row lists the sub-moves. The camera is one continuous path through empty space (PCHIP, level horizon, f/8+ on macros).
| # | VO phrase (s → frames) | Visual | Camera move (sub-moves) | Character action | SFX (visible source @ frame) |
|---|---|---|---|---|---|
| B1 | 0.00–2.91 "A ten-year-old boy was taken to the hospital with stomach pain," (f1–175) | Boy's face on the pillow, blanket over him, CT gantry behind. | 0.0–1.0 close-up push-in on his face with a slight arc. 1.0–2.0 pull up and back to reveal MAIN stepping in on the far side of the couch. 2.0–2.9 rise to a 3/4 high angle that shows the gantry with the DA KRAS FILMS label (f60–175, 1.9 s). | Boy: wince-tilt of the head, then a turn toward MAIN (head bones); the blanket curls slightly (lattice). MAIN: 3 steps in, leans with a bend at the hips, looks down concerned, hands relaxed with a slight elbow bend. | blanket rustle @f4, pillow creak @f30, MAIN slides on vinyl @f62/f86/f110, coat rustle @f140, soft whoosh on the rise @f125 |
| B2 | 3.39–4.92 "but when doctors scanned his abdomen," (f204–296); the couch starts at f176 | The couch glides the boy into the gantry ring; a thin teal laser line sweeps across the blanket at his abdomen; the ring lights rotate. | 2.9–3.9 low side-track parallel with the couch. 3.9–4.9 tilt up to the ring lights (the camera never enters the ring). | Boy breathes, eyes on the ring. MAIN stands by the gantry watching (background, face visible). | couch motor whirr @f176–290, gantry spin-up hum @f210, couch stop thunk @f290 |
| B3 | 5.22–8.01 "they discovered a second skeleton inside his body." (f314–482) | Monitor wall: G1. On "second skeleton" (about 6.3 s, f379) the amber mini-skeleton lights inside the silhouette's abdomen with an outline pulse. Bezel logo visible f300–482 (3 s). | 4.95–5.25 whip pan across the empty room to the monitor wall (≤60°/frame). 5.25–6.2 push in over MAIN's shoulder (shoulder ≤20% of the frame). 6.2–7.1 slide to a front 3/4 close-up of MAIN's face in the screen glow. 7.1–8.0 push into the screen (screen about 70%, bezel logo in view). | MAIN: one step to the screen, brows up, leans in at about f390. | whoosh on the whip @f300, slide step @f330, screen scan tick as G1 appears @f318 (source: the monitor), soft screen chime as the skeleton lights @f379, coat rustle @f392 |
| B4 | 8.44–12.34 "Surgeons removed a fourteen-centimeter mass from beside his intestines," (f507–741) | G2: abdomen zoom with intestines and the amber oval; the "14 cm" scale bar draws on "fourteen-centimeter" (about 9.6–10.4 s); the oval lifts out to the side ("removed"); the intestines outline pulses on "intestines" (about 11.8 s, f709). | 8.0–9.2 lateral slide along the screen. 9.2–10.4 profile of MAIN pointing, camera on his hand side. 10.4–11.3 arc round to his front 3/4, looking past him at the screen. 11.3–12.3 start the tilt down toward the bench. | MAIN: point preset, fingertip 5 cm off the glass (no contact), arm clear of his body, then lowers his hand to rest on the bench edge (hold_flat_object, fingertips ON the surface). | scale-bar draw blip @f577 (screen), graphic slide whoosh @f640 (screen), coat rustle on the point @f560, hand settles on the bench @f700 |
| B5 | 12.56–13.26 "and when they opened it," (f755–797) | Tray macro: the domed half of the mass beside the ruler (14 cm mark lit). The camera arc reveals the second half lying cut-face up behind it. | 12.3–12.6 finish the tilt down to a top-down 3/4 view. 12.6–13.6 high arc over the dome, f/9, revealing the cut half. | MAIN out of focus at the frame top, leaning in (face visible, hands on the bench). | soft whoosh on the arc @f760, tray settle clink @f756 (the tray shifts 2 mm as MAIN's hand rests on the bench; visible) |
| B6 | 13.62–18.25 "they found partially formed limbs, hair, nails, and even a tiny spine." (f818–1096) | Cross-section macros with an outline pulse on each word: **limbs** (about 14.8 s, f889), **hair** (about 15.8 s, f949), **nails** (about 16.5 s, f991), **spine** (about 17.7 s, f1063). | 13.6–14.6 push to the limb buds. 14.6–15.4 rack up to MAIN's face close-up (eyes widen; focus held on him, no blur stretch >0.25 s). 15.4–16.3 slide to the hair tuft. 16.3–17.0 tilt to the nails. 17.0–18.25 low push along the spine beads (each macro ≤1 s, f/9). | MAIN reaction: brows up, a slow lean-in. | glossy tick on each outline pulse (soft, from the highlighted object) @f889/f949/f991/f1063, coat rustle on the lean @f905 |
| B7 | 18.68–21.91 "Doctors suspected that while he was developing inside his mother's womb," (f1122–1316) | G3: rose womb circle, two bean-shaped twin icons; outline on "womb" (about 21.3 s, f1279). | 18.3–19.3 rise from the tray past MAIN's face (close-up, he looks up at the screen). 19.3–20.4 side slide to frame the screen + MAIN in profile. 20.4–21.9 push into G3. | MAIN: turns his head and upper body to the screen and gives an open-palm gesture toward it from a distance (hand apart from the body, no contact). | coat rustle on the turn @f1130, screen transition swoosh @f1140 (G2 to G3) |
| B8 | 22.27–24.49 "his twin had become trapped inside his body." (f1337–1470) | G3 animates: the small twin icon drifts into the larger one and is enclosed; outline on "twin" (about 22.6 s, f1357) and "trapped" (about 23.5 s, f1411). | 22.3–23.3 screen close-up drift. 23.3–24.5 pull back and arc to MAIN's front: slow nod, serious face. | MAIN nods twice. | soft merge swoosh @f1400 (screen), coat rustle on the nod @f1430 |
| B9 | 25.02–26.85 "But they couldn't rule out another possibility." (f1502–1612) | MAIN turns to the camera, then back to the bench console. | 24.5–25.3 quick swing to a medium close-up of MAIN. 25.3–26.0 push in (brow raise). 26.0–26.85 drop to the hand side as he taps the bench console. | MAIN: one palm-up hand (open preset, beside his body), a brow raise, then a **single fingertip tap** on the console (point preset, camera on the hand side, fingertip ON the glass for 6 frames). | whoosh on the swing @f1490, cloth on the gesture @f1520, console tap @f1590 |
| B10 | 27.20–31.78 "That the boy had developed an extremely rare tumor capable of growing" (f1633–1908) | G4: the DNA helix spins and resolves into a glossy amber tumour blob; outline on "tumor" (about 29.6 s, f1777). | 26.85–27.9 tilt up to a screen close-up of the DNA. 27.9–28.9 MAIN face close-up lit by the screen, his eyes tracking. 28.9–30.2 push into the tumour graphic. 30.2–31.8 arc round MAIN's shoulder to a wide of screen + MAIN. | MAIN: watches, a small head tilt, then a step back to take it in. | screen helix whirr (soft, from the screen) @f1640, slide step back @f1820 |
| B11 | 32.01–34.32 "its own teeth, hair, limbs, and even a skeleton." (f1922–2060) | G5 icons pop out of the tumour on each word: tooth (f1930), hair (f1965), limbs (f2000), skeleton assembling (f2040), each with an outline. | 31.8–32.9 screen close-up. 32.9–33.6 pull back past MAIN, who looks over toward the couch. 33.6–34.3 whip across the empty room toward the CT couch (now out of the gantry). | MAIN: glances from the screen to the boy. | icon pops @f1930/f1965/f2000/f2040 (screen), whoosh on the whip @f2025 |
| END | 34.32–36.00, end-card window (f2061–2161) | The boy on the couch, calm now: a small smile, breathing under the blanket. Credits line small at the bottom (only here). | Continuous push-in to the same pillow close-up framing as frame 1 (loop). Motion through the last frame. | Boy: turns his head toward the camera, eyes open (whites visible), blanket breathing. | blanket rustle @f2080, pillow creak @f2120 |

**Close-up share:** boy face 2 s, MAIN face about 6 s, tray macros about 5.5 s, screen close-ups about 8 s, about 21.5 s of 36 s = **60%** (target 45%+).
**Logo:** gantry label f60–175 (1.9 s) and monitor bezel f300–482 (3.0 s). Both are in-scene surfaces, outside the caption band.

## Risk list (with the fallback for each)
| Risk | Where | Mitigation / fallback |
|---|---|---|
| **Unrigged boy** | B1, B2, END | Minimal 3-bone armature (neck and head only); arms stay under the blanket; whole-body pose rotated flat at rest. Check the eye material for black-hole eyes and add a catchlight. If the head weights tear, freeze the head and get the motion from blanket breathing plus the camera, and keep the boy close-ups ≤1 s. |
| **Lying on the bed** (seating/lying rule) | B1, B2, END | The head is ON the pillow (no gap, no sinking >1 cm), the back is on the mattress pad, and the blanket shell is offset 1 cm with no body poke-through. Run body_prop_cross of the boy against the couch, pillow and blanket on every visible frame. Render full-res stills front, side and 3/4. Never roll the camera (the horizon stays level, so the boy reads as lying). The camera never enters the gantry ring (lens-blocker check on the gantry rim at f204–296). |
| **Hands** | B1, B4, B7, B9 | No grips anywhere in the film. Gestures only: the point (5 cm off the glass), open palms, the hand resting flat on the bench, and one fingertip tap. The camera is on the hand side each time, both arms are apart from the torso, and there are no crossed or clasped poses. Run limb_check plus the left-vs-right arm self-intersection check. Fallback: frame the hand out and let the screen change on its own at the scan-complete moment. |
| **See-through rule** | all | The boy and the mass are never shown as transparent or x-ray in 3D. The inside views are only (a) 2D graphics inside the monitor bezel and (b) the clean cut half on the tray. |
| **Graphic content** | B5, B6 | Peach/ivory glossy model, no red, no wet look, limb buds without fingers, no face or fetal anatomy; the twin icons are bean shapes. No surgery, no scalpel, no gloves touching tissue. If it still reads as fleshy in a test frame, shift the material toward pale coral/ivory "museum resin" and raise the roughness. |
| **Prop moving by itself** | B2, B5 | The couch is motorised (visible track, motor SFX). The mass halves never move; the camera reveals them. The tray clink is tied to MAIN's hand landing on the bench. |
| **Coat overlay** | all MAIN shots | Data-transfer weights from the body. Check the sleeves on the point and palm gestures (no balloon sleeves, no skin sheet). Fallback: no coat, plus a white chest name-badge decal on the tee. |
| **Screen readability / glow** | B3–B11 | Emission 1.5–2, no bloom wash, graphics at least 60% of a close-up frame, contrast against teal. style_check must PASS. |
| **Word timing** | all | Phrase bounds are measured (silencedetect); word positions inside a phrase are estimated. The build session re-anchors outline pulses and SFX to the transcribe.py words if the whisper venv exists, or by ear on the waveform. |
| **Render budget** | B6 macros | Simple SSS (or none), hair as curves with few strands, Cycles denoise. Target ≤60 s/frame. |

## E. Self-audit (first pass, then revisions, then second pass)
Pass 1 found 3 FAILs:
1. FAIL (prop moving by itself): an early draft had the mass "opening" on the tray. Fixed: it is pre-cut into two halves and revealed by a camera arc.
2. FAIL (production / CONTINUITY): an early draft whipped between separate monitor and lab corners, so MAIN would be in two places. Fixed: the bench sits directly under the monitor wall, and screen-to-tray moves are tilts.
3. FAIL (cause): screen changes happened with no visible cause and the UI SFX had no source. Fixed: scan-complete (B3), MAIN's point (B4) and the console tap (B9) drive the changes, and every UI sound comes from the visible screen.

Pass 2:
| Test | Result | Reason |
|---|---|---|
| Hook: moving 3D, a character in the first 2 s, bright | PASS | Bright pillow close-up of the boy wincing in frame 1, the camera moving, MAIN entering at 1 s. |
| Never dark / no near-empty frames | PASS | High-key teal room; every frame has a face, a screen graphic or the tray model filling ≥40%; the whips cross the furnished room, not blank walls. |
| One continuous camera, a new angle about every 1 s, no hold >1 s | PASS | Sub-moves every 0.7–1.3 s in every beat. |
| Close-ups 45%+ | PASS | About 60%. |
| MAIN in a real role, 35%+ | PASS | Doctor who reads the scan, 44%. |
| Logo ≥1.5 s on an in-scene surface | PASS | Gantry 1.9 s, bezel 3.0 s. |
| SFX synced, visible source only, no illustrative sounds | PASS | Every SFX is tied to the couch, gantry, screen, cloth, steps, bench or console. No heartbeat, monitor beeps-as-mood, gasps or sirens. |
| No side gags / secondary story | PASS | None. |
| Outlines only on named objects, on their word | PASS | skeleton, 14 cm/mass, intestines, limbs, hair, nails, spine, womb, twin, tumour, teeth, hair, limbs, skeleton. No stray outlines. |
| Credits only in the end-card window | PASS | f2065–2161. |
| No static ending, loop | PASS | The push-in and breathing continue through f2161; the framing matches frame 1. |
| Aqua sky if an exterior shows | PASS (N/A) | No exterior. |
| See-through rule (2.13) | PASS | Inside views only on the monitor or as the clean cross-section model. |
| Non-graphic | PASS | No surgery, blood or realistic fetus. |
| Hands (fewest contacts) | PASS | No grips; one fingertip tap plus one flat hand rest. |
| Lying/seating | PASS (with checks) | A body_prop_cross plus a full-res still gate is listed. |
| MUTE | PASS | The screens and the tray reveal tell the story without the VO. |
| CLARITY | PASS | One subject per moment. |
| PREDICTABILITY | PASS | The screen-to-tray-to-screen rhythm varies; the twin-vs-tumour doubt reopens the question. |
| CONTINUITY | PASS | One room; MAIN stays at the bench in B3–B11; the couch comes out of the gantry off screen (B3–B10) before the END. |
| PERFORMANCE | PASS | MAIN has a gesture, lean, nod, step or tap in every beat; the boy has head turns plus breathing. |
| PAYOFF | PASS | The amber shape (B3) is resolved at the tray (B5–B6); twin vs tumour is deliberately left open, as the VO leaves it. |
| REWATCH | PASS | (1) the 14 cm mark on the ruler matches the screen scale bar; (2) the spine beads on the tray mirror the amber mini-skeleton in G1; (3) the END framing matches frame 1. |
| PRODUCTION | PASS | 2 set-ups, procedural props, 2D screen sequences, no sims; fallbacks listed. |
| ORIGINALITY | PASS | Own staging (camera-arc reveal of a pre-cut model; console-tap screen changes). |
| NEG test | PASS | No static framing >1 s, no particle clutter, no waxy skin (check the boy's Tripo skin roughness), no static texture ending, outlines on every named object. Caveat: "stomach", "hospital" and "abdomen" get no outline; they are places or regions, not objects. |

Status: **plan PASSES; the build may start.** The build session must still run clip_scan, qa_check, limb_check, body_prop_cross,
the arm self-intersection check and style_check, and watch every frame.
