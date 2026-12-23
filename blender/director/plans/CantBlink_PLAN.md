# C25 CantBlink — PRODUCTION PLAN (FAST, Dec 23 2026)
Build target: `blender/CantBlink_v201/` · 1080×1920 · 60 fps · Cycles CPU ≤120 s/frame · VO `briefs/batch3/vo/C25_VO.mp3` (37.95 s)
Frame range **1–2290** (last word "instead." ends 37.52 s = f2252, then a 38-frame payoff tail). Beat frame = 1 + round(s × 60).
Rules applied: NL-C/K/E/G/H/S, F1–F13, NEG test, LESSONS_LEARNED §1/§2/§8 + Dec 2026 notes, HQ_V2 caption + sky, CAST_AND_BRIEF.

## A. Research (facts the visuals must respect)
- The condition is **congenital ptosis with absent or very weak levator palpebrae superioris** (the muscle that lifts the upper lid).
  The lid **droops and cannot lift fully**, so a blink cannot complete its open phase. Children often tilt the chin up and lift the brows to see.
- The fix is a **frontalis sling (brow suspension)**: a thin silicone rod or a fascia strip passed under the skin from the lid's tarsal plate
  up to the frontalis (eyebrow/forehead) muscle. Raising the brow lifts the lid; relaxing it lets the lid fall closed.
- Sources: AAO EyeWiki "Frontalis Sling" and "Congenital Ptosis" (eyewiki.aao.org); Cleveland Clinic "Ptosis (droopy eyelid)";
  StatPearls "Congenital Ptosis" (NCBI Bookshelf NBK560600).
- **Accuracy correction to the brief's direction:** the brief says "an eye that can't close". The VO (the sling pulls the lid *open*) and the
  medicine both mean a lid that **can't lift**. We show a **drooping lid that strains and fails to rise**. Never show a staring eye that can't shut.
- The film needs: a stylised eye macro asset, an exam room, an OR, a school corridor, a bedroom, a clinic office, a generic social-post UI, the cast (MAIN and WOMAN).

## B. Creative approaches (scored /10: hook, clarity, feasibility, MAIN role)
1. **"The Missing String"** (CHOSEN, 8.6): the eyelid is a puppet whose string is missing. MAIN, the surgeon, builds a new string (the lime sling).
   The eye macro carries all the lid and brow acting. One colour code throughout: missing muscle = pink dashed slot, sling = lime, brow muscle = cyan.
2. "Mirror diary" (6.9): told through her mirror across the years. Weak for the surgery beats, and MAIN is barely in it.
3. "Blueprint" (7.2): everything shown as holographic diagrams on MAIN's tablet. Clear, but too many screens and too little human acting (NEG risk).
Combination: approach 1, borrowing the tablet diagram from 3 for a single beat ("a new way").

## C. Narrative architecture
- **Hook (f1):** extreme close-up of a drooping eyelid straining and shuddering, failing to lift, while the brow strains above it. The viewer asks "what's wrong with that eye?"
- **Primary line:** missing muscle → MAIN diagnoses → MAIN designs the sling → surgery (macro sling weave) → brow-lid demo → she grows up and is bullied → she posts → support floods in.
- **Secondary line (no side story):** MAIN's arc as her surgeon: he explains, operates, celebrates the follow-up, and years later likes her post. His heart lands on her screen, which motivates the payoff.
- **Escalation:** pink "missing" slot → lime sling grows → cyan brow fires → lid opens. **Reveals:** the push-through into the lid (S02); the pull-out from the macro onto MAIN's monitor (S03).
- **Anticipation:** each brow raise is held 6–8 frames before the lid moves. **Callback:** the opening eye macro returns at the end, now opening cleanly.
- **Loop:** the last frame is the same eye macro framing as f1, but the lid **lifts open** with a lime sling glint, so the restart reads as before/after.
- **MAIN role and screen share:** the surgeon who builds the sling (cap + teal scrub recolour in the OR, an off-white coat overlay in clinic).
  He is in **13 of 25 shots (52%)**, ≈ 40% of runtime. He has a reason in every act: diagnose (Act 1), operate and follow up (Act 2), like her post (Act 3).
- Layers 4–5 skipped (client: no side gags or background stories). The bullying kids are **stylised flat silhouettes** reacting to this beat only.

## D. Assets
| Asset | Source | Notes |
|---|---|---|
| MAIN, WOMAN | Tripo cast (CAST_AND_BRIEF), existing rigs | no new Tripo spend |
| MAIN costume | surgical cap (Child Of head bone, inner rim on hair), loupe headband (Child Of head), scrub = teal recolour of tee, coat = rigid overlay weighted to spine/arms | no mask (keeps the moustache readable). Fallback: shrinkwrap mask, ATTACH=0 |
| WOMAN costume | patient gown = recolour of the rugby shirt to pale blue (OR only), backpack Child Of spine (corridor) | the red/cream shirt elsewhere |
| **Eye macro (hero)** | procedural build: eyeball (iris shader + catchlight), upper-lid mesh with a lift bone + shape key, brow mesh with a raise bone, skin cross-section slab (epidermis/dermis/fat layers, SSS), **levator ghost** (pink dashed outline + D1 ghost fill), **sling** (curve, bevel grows via `bevel_factor_end`, lime emission), **frontalis** (fibre-instanced strip, cyan emission driven by the brow bone) | the lid is driven by the brow bone through the sling (a driver), so the sync is guaranteed |
| Exam room / clinic office | Poly Haven furniture + textures (desk, chairs, shelves, plants), procedural wall monitor; ≥25 props (eye chart with no letters, models, files) | teal walls, warm practicals |
| OR | Sketchfab CC0/CC-BY "operating room" set (record the credit) or Poly Haven props + a procedural surgical lamp (disc + emission ring) | table, pillow ring, drape, tray with gauze, suture packets, a **silicone sling coil in a steel dish**. NO ring-handled instruments |
| School corridor | Sketchfab CC0/CC-BY "school hallway lockers" (credit) | daylight, teal lockers; one locker mirror (no text in the reflection) |
| Kids | 2D silhouette cards (alpha PNG cut-outs from our own posed MAIN/YOUNG renders, recoloured flat deep teal with a white 3 px rim) | no faces, no extra rigs |
| Bedroom | Poly Haven furniture, window with HDRI (sky #2CD3D9 → #B8D8E0), laptop (Sketchfab CC0 or procedural, bevelled) | **DA KRAS FILMS sticker on the laptop lid** |
| UI | generic social-post card (no real brand), heart and comment-bubble meshes (bevelled, glossy, ≤14 at once) | no readable text needed; lines are grey bars |

## E. Shot table (one continuous camera; hard cuts only where marked CUT; whip = 8–10 frames with motion blur, shutter 0.5)
Lens notes: macro = 100 mm at f/8–f/11 (LL §2.12); faces 85 mm f/2.8; mediums 50 mm f/2.8; wides 35 mm f/4. Every shot reframes at least every 0.9 s, and no camera is still for more than 0.5 s.
| # | VO words | Frames | Set | Chars | Camera (lens, move) | Action | Highlight device | SFX (visible source, frame) | Risk notes |
|---|---|---|---|---|---|---|---|---|---|
| S01 | she was born missing the | 1–70 | Eye macro, warm skin on teal bokeh | (WOMAN's eye) | 100 mm, slow push + 10° arc | **f1 mid-action:** the lid hangs half-closed and shudders upward twice, failing; the brow strains up (f20, f48) and drops | lime D8 ring around the lid at "born" f19 | soft skin-creak micro tick on each strain f20, f48 | the frame must be bright: key 3:1 and catchlight visible on f1 |
| S02 | muscle above her eye | 71–132 | Eye macro → cross-section | — | push-through the lid skin (peel, VI-EAR-01) into the layer slab, 100 mm | the layers part; an **empty slot** where the levator should sit; a cyan ghost of the muscle flickers in and dissolves upward | pink dashed outline on the slot at "muscle" f71 + D1 ghost f89–132 | tissue peel swish f72 | no camera inside a mesh: the peel opens before the lens arrives |
| S03 | that normally helps control the eyelid. | 133–280 | Exam room | MAIN (coat), WOMAN seated | pull-back out of the slab → it is MAIN's wall monitor; continue to a 35 mm two-shot, then arc 20° to MAIN | MAIN points at the screen (point pose, 10 cm off), which shows a normal lid lifted by the cyan muscle; he turns to WOMAN (eyes lead 6 f) | lime D2 on the on-screen lid at "eyelid" f224 | coat rustle f150, finger tap on the monitor bezel f175, chair creak (WOMAN shifts) f240 | pointing hand: keep a gap to the screen; it is in front of the body, not crossing her |
| S04 | that meant she couldn't | 281–338 | Exam room | WOMAN | whip to an 85 mm face close-up, slow push | WOMAN tilts her chin up and lifts her brows to see (the real ptosis sign), lids heavy | none (one device per beat; on face time) | chair creak f285 | the face rig has limited keys: sell it with the head tilt + brow bones |
| S05a | blink properly. | 339–400 | Eye macro | — | 100 mm, quick tilt-down then a micro push | the blink falls, then the lid **can't rise back** past halfway; it trembles | pink D8 alarm ring at "blink" f339 | soft lid flutter tick f345, f372 | lid shape key must not show black bars (LL §1) |
| S05b | (tail) | 401–424 | Exam room | MAIN | CUT to 85 mm close, drift left | MAIN's concerned frown → resolve (brows down, slight nod) | — | — | 24 frames only, face held <0.3 s per expression |
| S06 | so doctors created a new | 425–504 | Exam room | MAIN | 50 mm arc as he turns to a tablet on a desk stand | MAIN swipes the tablet with a fingertip (contact on glass, no grip) | — | whoosh on the arc f425, glass swipe f470 | fingertip contact only; the tablet never moves |
| S07 | way for her eyelid to move. | 505–629 | Exam room → OR | MAIN | push into the tablet (cyan diagram: a lime loop draws from lid to brow), pull-back over his shoulder to his determined nod, then dolly past the OR lamp head (foreground wipe) into the OR | the diagram line draws itself as he traces it; he nods (f575) | cyan D6 diagram + lime sling line drawing f505–570 | whoosh on the lamp-head wipe f610 (lamp is static, no lamp sound) | the wipe object stays outside the lens near-clip |
| S08 | they placed a tiny | 630–684 | OR | MAIN (cap, loupes, teal scrubs), WOMAN reclined on the table (gown recolour, eyes closed) | 50 mm low dolly over the drape toward MAIN, seated at the head end, face to camera | MAIN looks down, focused; **his hands are below the table edge, out of frame**; the surgical lamp glows above | — | lamp hum swell f632, MAIN's stool roll f650 | no arm crosses her face; his elbows stay at his sides |
| S09 | sling underneath the | 685–755 | OR tray | MAIN (soft background) | 85 mm rack focus from MAIN's face to the **sling coil in the steel dish**, then rise and match-move down into the eye macro cross-section | the coil gleams | **lime D2 on the sling** at "sling" f685 | dish clink is avoided (nothing touches it); soft whoosh on the rise f735 | NO hands with instruments: the sling is shown at rest |
| S10 | skin and connected it to the muscle | 756–886 | Eye macro cross-section | — | 100 mm, track along the sling as it grows (curve bevel), then tilt up to the brow | the lime thread weaves under the skin layer, from the lid's tarsal plate up to the brow; the **frontalis fibres light cyan** and the sling ties on (knot pulse) | lime travel on the sling f756–850; cyan D2 on the brow muscle at "muscle" f851 | soft fibre-thread zip synced to the growth f760–845, knot tick f860 | the camera stays outside the slab; motion stays slow enough for f/8 to read |
| S11 | in her eyebrow. | 887–947 | OR | MAIN, WOMAN | pull out of the macro to a 35 mm medium, slow arc | a small plaster above her brow (decal); MAIN sits back, exhales and gives a small satisfied nod | lime D8 ring on her brow at "eyebrow" f887 | stool creak f900, cloth rustle f915 | cap/loupes stay on the head (check in the close render) |
| S12 | now, when she raises her eyebrow, | 948–1079 | Exam room (follow-up; plaster gone) | MAIN, WOMAN | 50 mm arc between them, then push into her brow | MAIN demonstrates: brows up big (caricature peak) with a finger pointing near his own forehead (5 cm gap); she copies him | — (the device lands in S13) | coat rustle f955, chair creak f1010 | finger never touches the face (LL §1, tool/finger into face) |
| S13 | the sling pulls the eyelid open. | 1080–1212 | Eye macro with the cross-section window | — | 100 mm push up along the sling line | the brow rises → cyan frontalis glows → lime sling tightens (chevrons travel up) → the lid lifts; iris + catchlight revealed (anticipation 8 f before the lid moves) | lime D2 on the sling at "sling" f1083 | gentle elastic stretch f1100, soft lid "open" swish f1142 | the driver couples brow → lid so the sync is exact |
| S14 | and when she relaxes the muscle, | 1213–1300 | Eye macro → exam room | WOMAN, MAIN (after the cut) | f1213–1255 reverse arc 15° on the macro; CUT f1256 to 50 mm push on WOMAN, MAIN leaning in | the brow drops, the cyan glow fades and the sling slackens; after the cut her real brow relaxes and MAIN watches | cyan D2 fades on "relaxes" f1227 | soft release tick f1230 | device fades out, so there is still one device |
| S15 | the eyelid closes again. | 1301–1396 | Eye macro → exam room | WOMAN, MAIN | lid glides closed (f1323), then the camera pulls back to a 50 mm medium of her face with MAIN beside her nodding | she opens her eyes and smiles | — | chair creak f1360 | if her face rig has no lids: stay wide enough (3/4) that the lid detail doesn't read |
| S16 | it gave her a way to blink using | 1397–1494 | Exam room | MAIN (over the shoulder), WOMAN | 85 mm over MAIN's shoulder (head fully in frame, soft), drift; quick 30 f macro insert at "blink" f1446 | in the insert, the brow lifts and the lid opens: a full blink cycle | lime glint on the sling in the insert f1446 | soft swish f1446 | the shoulder occluder must not crop his head |
| S17 | a completely different part of her face. | 1495–1630 | Exam room | WOMAN, MAIN | 85 mm on her face, then pull back to a 35 mm two-shot; whip out at f1620 | the ring hops eye → forehead; MAIN gives a thumbs-up (NL-G) and she grins | lime D8 ring hops eye → brow at "different" f1525, "face" f1578 | thumbs-up cloth swish f1590, whip whoosh f1620 | the thumbs-up hand stays clear of her body |
| S18 | but growing up, her eyes still look different | 1631–1774 | School corridor (daylight) | WOMAN (backpack) | 50 mm tracking follow (mocap walk), then stop on the locker mirror at 85 mm | she walks, stops, and opens her locker (flat palm on the door edge); her reflection shows the asymmetric lids | soft pink D8 ring on her eyes in the mirror at "eyes" f1704 | footsteps locked to the feet f1635–1690, locker latch f1695, door creak f1700 | no text in the mirror; mocap foot lock |
| S19 | and other children bullied her because of it. | 1775–1932 | Corridor | WOMAN, silhouette kids | whip to the far end: 4 teal silhouette kids point; pink "…" whisper bubbles (no letters) pop and drift toward her; whip back and push on her face | she hunches, shuts the locker (flat palm), head bows (sad peak) | pink bubbles are the device (alarm colour) f1817–1898 | locker door clank f1880, backpack strap rustle f1890 | silhouettes are flat cards, not a ball-pit: ≤5 bubbles at once |
| S20 | years later, | 1933–2010 | Corridor → bedroom | WOMAN (older: hair up in a clip, red/cream shirt) | the locker door swings across the lens (foreground wipe) → reveal the bedroom, a 35 mm push toward her desk | she sits at the laptop, daylight window; **logo sticker on the laptop lid faces camera** | D11: a school photo on her desk fades from fresh to faded | wipe whoosh f1935, chair roll f1960 | **logo readable f1950–2045 (≥1.5 s)**, not mirrored, above the caption band |
| S21 | she shared her story online | 2011–2098 | Bedroom, laptop screen | WOMAN | 85 mm over the laptop to her face, then whip into the screen macro | she types (fingertips on the keys), the post card with her selfie appears, and she clicks Share on the trackpad | **lime D2 on the Share button** at "shared" f2011 | key taps synced f2015–2050, trackpad click f2060 | fingertip-on-key contact checked in a full-resolution crop; otherwise frame the hands out |
| S22 | and finally found people | 2099–2183 | Clinic office | MAIN (coat) | CUT to 50 mm, push on MAIN at his desk; his monitor shows her post | MAIN recognises her (eyebrows up, big smile, caricature peak) and taps the heart on the touchscreen; **a glossy pink heart pops out of his screen** | pink heart (device) f2163 | screen tap f2160, heart pop f2165 | tap = fingertip contact only |
| S23 | who supported her | 2184–2237 | Bedroom | WOMAN | whip following the heart (match-move) into her laptop screen, then pull back | the heart lands; then hearts and comment bubbles stream up out of the screen around her (≤14, staggered) | pink hearts + cyan bubbles f2184–2237 | soft pop per heart, every 6–8 f, low in the mix | no ball-pit: big, sharp, few |
| S24 | instead. (+ tail) | 2238–2290 | Bedroom → eye macro | WOMAN | push into her smiling face, then into her eye (100 mm), matching the f1 framing | she raises her brows and the lid **lifts fully open** with a lime glint: loop to f1 | lime glint on the sling f2260 | soft swish f2262 | the ending is bright and active until the last frame (F13) |

Captions: Montserrat ExtraBold, lowercase, 2–4 words, top at y = 0.765H. All key action (lid, devices, hands, logo) sits above y = 0.72H.
CC-BY credit line runs f1691–1990 (end −10 s to end −5 s), small, under the captions.

## F. Build notes (for the single build session)
- Build order: the eye macro asset first (it covers 9 shots), then the exam room (6 shots), the OR, the bedroom, the corridor and the office.
- Expression density: 3 changes/s on MAIN and WOMAN face time; blinks every 2–4 s (but **WOMAN's lids stay heavy until S15**); caricature peaks on S12 (MAIN brows), S19 (sad), S22 (MAIN delight), S23 (smile).
- Grade NL-K: AgX Punchy at 50%, key:fill 3–4:1, luma 90–120, vignette 0.85, glare only on emissives (the sling, brow fibres, hearts).
- Checks: style_check, clip_scan, limb_check, body_prop_cross = 0, ATTACH = 0 (cap, loupes), hide_render/hide_viewport paired on every swap (plaster, gown, backpack).

## G. Phase E audit — pass 1
| Test | Result | Reason |
|---|---|---|
| MUTE | PASS | lid fails → slot → sling → lid opens → bullying → hearts reads with no sound |
| CLARITY | PASS | one subject per frame; the colour code is fixed (pink missing, lime sling, cyan brow) |
| PREDICTABILITY | FAIL | S13–S15 were three eye-macro shots in a row (≈5 s of the same set), and S14 risked a static feel |
| CONTINUITY | PASS | plaster on in S11 and gone in S12; the gown only in the OR; her hair-clip marks "years later" |
| PERFORMANCE | FAIL | S08 MAIN with hands out of frame could read as a mannequin |
| PAYOFF | PASS | the f1 failing lid pays off in S24 (opening lid); MAIN's like pays off as the heart reaching her screen |
| REWATCH | PASS | (1) her chin-up tilt in S04 is the real ptosis sign; (2) the S07 tablet diagram is the exact sling path drawn in S10; (3) her S18 mirror reflection matches S01's lid |
| PRODUCTION | PASS with risks | hand contacts limited to a point, a swipe, flat palms, keys and a tap. No instruments in hand. Macro asset with driver-coupled lid. Risky: S21 typing hands (fallback: frame the hands out, screen only) |
| ORIGINALITY | PASS | the puppet-string idea and the colour code are our own; no reference shot copied; no DCU background cast (client rule) |
| Fault gates | S07 FAIL | the SFX cell had an indecisive "lamp creak? no" (sloppy); the rest pass: logo 1.58 s, no gore, facts checked vs EyeWiki |
| NEG | S14 FAIL risk | slow reverse arc on a near-static subject for 1.45 s |
| MAIN rule | PASS | 13/25 shots = 52% (S03, S05b, S06, S07, S08, S09, S11, S12, S15, S16, S17, S22 + the S03 monitor reveal counted once) |

**Revisions after pass 1**
1. **S14 (and the S13–S15 run):** S14 now intercuts. f1213–1255 stays on the macro (brow drops); f1256–1300 is a **CUT to a 50 mm on WOMAN in the exam room** with MAIN leaning in, her brow relaxing (the device fades on the macro before the cut). This breaks the macro run into ≤2.2 s pieces and adds face time.
2. **S08:** MAIN gets real acting with his hands out of frame: his shoulders work in small motions (implied hand work), his head tilts 4°, his eyes flick to the tray at f665 (motivating S09), and he blinks at f640. The camera dolly continues without stopping.
3. **S07 SFX** fixed to: whoosh on the lamp-head wipe f610 only (no lamp sound; the lamp doesn't move).
4. **MAIN count corrected:** S03, S05b, S06, S07, S08, S09, S11, S12, S14(cut), S15, S16, S17, S22 = **13 of 25 shots (52%)**.

## H. Phase E audit — pass 2
| Test | Result |
|---|---|
| MUTE / CLARITY / CONTINUITY / PAYOFF / REWATCH / ORIGINALITY | PASS (unchanged) |
| PREDICTABILITY | PASS: no set is held more than 2.3 s without a cut, whip or push-through; the macro runs are broken by face shots |
| PERFORMANCE | PASS: S08 MAIN is now active; every face has ≥2 expression changes/s; WOMAN's heavy-lid posture is deliberate until S15 |
| NEG | PASS: no framing still for more than 0.5 s; hearts are few and sharp (no ball-pit); every named object has a word-synced outline (muscle f71/f851, eyelid f224, sling f685/f1083, eyebrow f887, Share f2011); the ending is an active lid opening, not a texture hold |
| Fault gates | PASS: no hand + instrument near the face; hands minimal; logo 1.58 s; SFX are visible-source only (no heartbeat, monitor beeps, whispers or school bell); bright frame 1 and a bright ending |
| PRODUCTION | PASS. Open risks: (a) Tripo face rigs, with lid acting kept on the macro asset; (b) WOMAN cannot be de-aged for "growing up", so it is carried by the school corridor + backpack, and "years later" by the hair clip + D11 photo; (c) S21 typing (fallback: screen only); (d) OR set licence to be verified at download |
| MAIN rule | PASS: 52% of shots, a real role in all three acts |

**VERDICT: PASS. Cleared for build** (a session executes `blender/CantBlink_v201/` from this plan; preview watch + all checks still mandatory).
