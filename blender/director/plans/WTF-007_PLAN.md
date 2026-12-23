# WTF-007 "A Live Worm Was Crawling Under Her Eye": Final Animation Production Plan
VO: client VO, word timestamps supplied (speech 0.00–29.60 s) · frames 1–1800 @60 fps (30.0 s), frame = 1 + round(s × 60) ·
Plan v1 (FAST, 4-hour build on 4 CPU) · **Status: AUDITED (pass 2), ready to build** · Folder `blender/WTF-007_v201`.

## Phase A: research & comprehension
- **Facts (checked)**
  - Real case: a woman in the UK saw a live worm moving under the conjunctiva of her RIGHT eye, 4 years after moving from Nigeria
    (no visit since). It was a live male *Loa loa*, about 28–30 mm, removed intact after anaesthetic drops; vision normal, mild soreness only.
    [Medical Daily](https://www.medicaldaily.com/live-loa-loa-eye-worm-uk-pregnancy-478998)
  - *Loa loa* ("African eye worm") is spread by the bite of day-biting *Chrysops* flies (deer/mango flies). Infective larvae enter
    through the bite, adults migrate through subcutaneous tissue and can cross under the conjunctiva; adults live for many years
    (males about 2–3.5 cm, females 5–7 cm). [AAO EyeWiki](https://eyewiki.aao.org/Loa_Loa_Filariasis_(African_Eye_Worm)), [CDC DPDx](https://www.cdc.gov/dpdx/monthlyCaseStudies/2003/case111.html)
  - Accuracy rules: the worm is ~3 cm (show 3 cm, not longer). It lies UNDER the clear membrane (conjunctiva), not inside the eyeball.
    The larva enters at the bite, tiny; it grows to adult under the skin. The fly is a *Chrysops* look (banded dark wings, green-gold eyes),
    not a housefly or mosquito. No blood: the incision is a tiny clean slit with pale-pink edges.
- **Needed:** WOMAN rig + MAIN rig (doctor); a real-scale hi-res right-eye insert (eyeball, clear membrane shell, lids, lashes) parented to
  WOMAN's head bone; a 3 cm worm (curve tube); bathroom vanity corner with a real mirror; clinic corner with slit lamp, table, 2 stools,
  desk globe, glass dish + tick-mark ruler (no numerals), forceps, micro needle, logo sign; a gradient cutaway with skin cross-section block and fly.
- **Tone:** creepy-curious body horror, clean and stylised. Uncomfortable, never gory. The patient is fine at the end (no tragedy).

## Phase B: creative exploration
| Approach | Idea | Orig. | Clarity | Ent. | Ret. | Emo. | Feas. (4 h) |
|---|---|---|---|---|---|---|---|
| 1 Real-scale macro, one world | The eye insert lives on her real head; the camera physically flies from mirror to eye, from clinic wide to eye, no swaps of scale | 4 | 5 | 4 | 5 | 4 | 4 |
| 2 Detached macro eye on gradient | Every eye beat is a floating giant eye on the sky-blue gradient | 2 | 4 | 3 | 3 | 2 | 4 (but continuity jumps, looks like a diagram) |
| 3 Doctor-presenter explainer | MAIN presents everything to camera on the gradient, story told as a lecture | 3 | 4 | 2 | 2 | 2 | 3 (lip/hand acting heavy) |
**Chosen: 1**, with approach 2's gradient used ONLY for the fly/skin cutaway (one beat), and MAIN as the hands-on doctor (not a lecturer).
Swap devices: the **eyelid blink** (closed lid fills frame) carries us between the bathroom mirror and the clinic, in both directions
(opening and ending echo each other); a **white dish floor to white gradient floor** colour match carries us into the cutaway; one **whip-pan** brings us back.

## Phase C: visual narrative architecture
- **Hook (F1):** bright teal-tiled bathroom, 3/4 front close-up of WOMAN flinching, right eye squeezed shut mid-blink, brows knotted. Face mid-action, sharp, warm skin on cool tiles.
- **Primary line:** feels it → sees it in the mirror (macro of the worm under the membrane) → clinic: the doctor (MAIN) at the slit lamp →
  incision → extraction, worm wriggles in forceps → measured 3 cm in the dish → how it got in (fly bite, travel under skin) → she left Nigeria 4 years ago (globe)
  → the worm lived in her 4 years → flashback to the mirror (loop).
- **Secondary line / background events:** none (client rule: narrated story only; DCU on hold). Life comes from the doctor's and patient's reactions.
- **Escalation:** sensation → sight → cut → pulled out alive → it came from a fly → it was in her for four years (the WTF peak).
- **Anticipation:** the slit lamp beam and the forceps approach (8.1–10.9 s); the open question "how long was it in there?" pays off at 26.4 s.
- **Callbacks / loop:** the worm-under-membrane macro returns at 28.6 s (flashback, mirror), and the last frame matches frame 1, so the replay is seamless.
- **MAIN's role: the eye doctor**, on screen ≈ 11.4 s of 30 s = **≈38 %** (F420–507, F760–900, F1254–1690). Costume: his normal mustard tee + chinos,
  no coat (no cloth risk). Optional: a rigid white-coat overlay mesh skinned to the torso if time allows; never a cloth sim.
- **WOMAN:** the patient (VO "she"), on screen ≈ 15 s (face) plus her eye in every macro.

## Beat table (exact frames)
| Beat | Frames | Seconds | VO | Set | Picture |
|---|---|---|---|---|---|
| B1 | 1–196 | 0.00–3.25 | She suddenly felt something wriggling inside her right eye | Bathroom | CU flinch, blink, hand to sink edge, right eye highlighted on "eye" (F152) |
| B2 | 197–403 | 3.26–6.70 | and when she looked in the mirror she could actually see it moving beneath the surface | Bathroom | lean in, OTS into the mirror, push + zoom into reflected eye, worm slides under membrane |
| B3 | 404–487 | 6.72–8.11 | (pause) | Bathroom → clinic | blink swap (F404–418), eye opens under slit beam, pull back to reveal the doctor at the slit lamp, logo sign |
| B4 | 488–654 | 8.12–10.89 | Doctors made a tiny incision in the membrane covering her eyeball | Clinic | fast push back in to macro, needle draws tiny slit, membrane outlined |
| B5 | 655–857 | 10.90–14.27 | and pulled out a living worm almost three centimeters long | Clinic | forceps draw worm out, it wriggles, pull back, worm laid on dish along tick ruler, 3 cm glows |
| B6 | 858–1253 | 14.28–20.87 | The parasite enters the human body through the bite of an infected fly and can travel beneath the skin | Dish → gradient | colour-match into gradient, fly lands on skin block, larva enters, grows, glides under skin |
| B7 | 1254–1671 | 20.88–27.83 | But the woman had left Nigeria four years earlier, meaning the worm had likely been living inside her body for at least four years | Clinic | whip to desk globe, doctor's fingertip on Nigeria, arc to UK, 4 rings; 2-shot, doctor points dish → her, her horror |
| B8 | 1672–1800 | 27.84–30.00 | before she finally saw it in the mirror | Clinic → bathroom | push into her (now clean) eye, blink swap, flashback macro in mirror, pull out to frame-1 composition |

## Camera path (one per second; continuous, no cuts; DOF OFF everywhere; caption band = 58–75 % height kept clear of key action)
| t | F | Framing / move |
|---|---|---|
| 0 | 1 | 3/4 front CU of WOMAN (her right side to camera), eyes upper third, bathroom tiles + bright frosted window behind; slow push-in |
| 1 | 61 | tighter; hard blink on "wriggling" (F73), head jerks 5° |
| 2 | 121 | right eye side of face fills upper half; yellow outline pops on the right eye (F152–170); her right hand lands on the sink edge (frame bottom) |
| 3 | 181 | arc begins left-behind her as she turns and leans to the mirror |
| 4 | 241 | OTS behind her right shoulder: her reflection's face upper-centre, leaning in; mirror frame outline pops F246 |
| 5 | 301 | push past shoulder toward glass + focal 35 → 300 mm; reflected right eye fills 70 % at F333 ("see it") |
| 6 | 361 | macro of the reflected eye (frame width ≈ 5 cm): worm S-slides from the outer corner under the membrane, camera drifts with it; worm outline F344 |
| 7 | 421 | (blink swap done) clinic macro of her DIRECT right eye, slit beam band across the sclera, worm still under membrane; pull back starts F425 |
| 8 | 481 | profile-3/4 medium from her right side: her chin on the chin rest, slit lamp, MAIN behind the eyepieces, logo sign upper third behind him |
| 9 | 541 | fast push (F488–510) back into macro (temporal side); needle tip from lower right draws a 2 mm slit F512–540; membrane outline F558 |
| 10 | 601 | 20° arc around the eye so the thin clear membrane edge at the slit reads as a layer over the white (F596–630) |
| 11 | 661 | forceps tips enter lower right (the doctor's LEFT hand, her right side), grip the worm end F668, draw it out in an S (F670–712) |
| 12 | 721 | worm free in forceps, wriggling (F714–750); camera rises with it |
| 13 | 781 | physical pull back to medium: MAIN lifts the forceps clear of her face, brows up, lays the worm on the dish on the table (F770–800) |
| 14 | 841 | high 3/4 CU of the dish: worm stretched along a tick-mark ruler, 3 cm span glows (F776–857); slow arc; MAIN's face soft-sharp top |
| 15 | 901 | push down into the dish until white glass floor fills the frame (F880–910); colour-match swap to the gradient F912; tilt up, worm floating, outline F925 |
| 16 | 961 | boom down past the worm to the skin cross-section block (peach skin / yellow fat / red muscle); fly already approaching from top right |
| 17 | 1021 | fly in frame, wings blurring, banded wings; outline F1060 ("fly") |
| 18 | 1081 | fly lands F1040, mouthparts touch skin, three tiny white larvae slip under the surface F1065–1095; fly lifts off F1100 |
| 19 | 1141 | lateral track along the block; the larva grows into the adult worm gliding through the fat layer; soft bulge rolls along the skin surface |
| 20 | 1201 | track continues; whip-pan right F1236–1252 (motion blur on for these frames only) |
| 21 | 1261 | CU desk globe on the clinic table, MAIN's face behind it; his left index fingertip touches West Africa F1262; Nigeria outline glows green F1270 |
| 22 | 1321 | dotted arc rises Nigeria → UK, a glowing dot travels it; camera arcs over the globe to follow |
| 23 | 1381 | four thin white rings stack around the globe, one per beat F1336/1356/1376/1396 ("four years earlier"); pull back starts |
| 24 | 1441 | medium 2-shot across the table: WOMAN left on her stool, MAIN right; he points at the dish F1429 ("the worm") |
| 25 | 1501 | his point travels from dish to her F1479 ("inside her body"); she looks down at the dish, recoils on the stool, mouth open |
| 26 | 1561 | push toward her face, MAIN's shoulder soft at frame right; she touches below her right eye (fallback: no touch, brows up, jaw drop) |
| 27 | 1621 | CU WOMAN, MAIN nodding behind; on "four years" (F1583–1649) she slowly shakes her head in disbelief |
| 28 | 1681 | push into her right eye (now clean, tiny closed slit) F1672–1705 |
| 29 | 1741 | blink swap F1711–1724 → bathroom mirror macro, worm moving again (flashback); mirror outline F1765; pull back out of the reflection F1730–1780 |
| 30 | 1800 | arc forward to the frame-1 3/4 CU, she flinches: seamless loop |

## Phase D: shot plan (fields 1–17 per shot; one shot per beat)
**S1 · B1 · 0.00–3.25 s (F1–196)** · 3 VO: "She suddenly felt something wriggling inside her right eye" · 4 Action: flinch, blink, right eye squeezes, hand to sink edge ·
5 Expressions: wince → wide-eyed alarm → squint, changes every ~0.3 s; shoulders lift · 6–7 none (rule) · 8 Env: bright frosted window, plant, towel; no water running ·
9 3/4 front CU, eyes upper third · 10 slow push 0.4 m → 0.3 m · 11 right eye (outline at F152) · 12 face mid-action, "what's in her eye?" ·
13 she turns to mirror, camera arcs behind (motivated by her turn) · 14 SFX: cloth rustle on flinch F40; palm on ceramic sink edge F150 ·
15 WOMAN, bathroom corner, eye insert · 16 facial shape keys, a 3-frame hard blink at F73; hand to sink = flat palm on a flat edge (Child Of off, contact by placement) ·
17 hair/shirt as cast sheet; window light key from camera left in all bathroom shots.
**S2 · B2 · 3.26–6.70 s (F197–403)** · 3 "and when she looked in the mirror she could actually see it moving beneath the surface" · 4 she leans in, eyes widen; macro worm slides ·
5 lean, brows climb, lips part (seen in reflection) · 8 reflection shows the bathroom behind her · 9 OTS right shoulder → macro of reflection · 10 arc, then push + zoom to 300 mm,
camera stops 6 cm from glass (never through it) · 11 reflected right eye, then the worm · 12 the reveal; outline on mirror F246, on worm F344 ·
13 blink swap at F404–418 · 14 cloth rustle on lean F200; soft wet "slither" (worm visibly moving) F344–400, very low · 15 mirror with true glossy glass, eye insert with worm ·
16 worm = bevelled curve, Curve-modifier along a path under the membrane shell, offset keyed F330–403 + small wave; membrane = thin shell, alpha 0.3, clearcoat 1, transmission 0 (black-eye recipe) ·
17 worm under the RIGHT eye (on the left of the reflection; mirror does this for free).
**S3 · B3 · 6.72–8.11 s (F404–487)** · 3 (pause) · 4 she blinks (closed lid fills frame, F404–418); swap behind the lid: WOMAN rig keyed to the clinic stool, camera to clinic macro;
eye opens under the slit beam; pull back reveals MAIN at the eyepieces · 5 MAIN leaning to the eyepieces, focused, slight head tilt; her eye darts · 8 slit beam on, cabinet, plant ·
9 macro → profile-3/4 medium from her right · 10 smooth pull back 0.05 → 1.1 m in 1.2 s · 11 beam on eye, then MAIN's face · 12 "who is that?" answered on "Doctors" ·
13 fast push back in at F488 · 14 lamp click as the beam switches on F420; whoosh on pull back F425 · 15 clinic corner, slit lamp, 2 stools, logo sign ·
16 SEATING RULE on both stools (pelvis on seat, feet on floor); her chin ON the chin rest, forehead touching the band (no penetration) · 17 she wears the same shirt.
**S4 · B4 · 8.12–10.89 s (F488–654)** · 3 "Doctors made a tiny incision in the membrane covering her eyeball" · 4 needle tip draws a 2 mm slit; membrane edges part slightly ·
5 (macro, no faces) eye looks up-left, lids still · 9 macro from the temporal side · 10 fast push F488–510, then 20° arc F596–630 · 11 needle tip, slit, membrane outline F558 ·
12 tension: blade near the eye · 13 continues into extraction · 14 whoosh on push F490; tiny "tk" as the needle touches F512 · 15 micro needle (from his left hand, established in S3) ·
16 slit = shape key on the membrane shell, pale-pink edge material, no red fluid · 17 needle leaves frame lower right before the forceps enter.
**S5 · B5 · 10.90–14.27 s (F655–857)** · 3 "and pulled out a living worm almost three centimeters long" · 4 forceps grip and draw the worm out in an S, it wriggles, he lays it on the dish ·
5 MAIN: brows up, small satisfied nod, eyes to the dish; WOMAN: blinks, exhales · 9 macro → medium → high 3/4 CU of dish · 10 rise with worm, pull back, arc on dish ·
11 worm (outline F714), then the 3 cm span · 12 payoff of the extraction; "how big?" answered by the ruler · 13 push into the dish floor · 14 metal click on grip F668; soft slither out F675–712;
glass tick as the worm touches the dish F800 · 15 forceps (Child Of left hand bone, pen grip, tips 0 gap), glass dish, tick-only ruler · 16 worm hidden from the eye insert from F712 (one instance only) ·
17 the eye shows a closed tiny slit from F712 to the end of the clinic scenes.
**S6 · B6 · 14.28–20.87 s (F858–1253)** · 3 "The parasite enters the human body through the bite of an infected fly and can travel beneath the skin" · 4 worm floats on gradient (outline F925);
fly arrives, bites, larvae enter, grow, glide · 5 none (no characters) · 8 gradient #4FC3F7 → #E8F7FF · 9 floating worm → skin block 3/4 top · 10 tilt up, boom down, lateral track, whip ·
11 worm → fly (outline F1060) → bite point → gliding worm, skin outline F1185 · 12 cause revealed, constant motion · 13 whip-pan F1236–1252 · 14 fly wing buzz F990–1040 and F1100–1120;
soft landing tick F1040; tiny pierce "tsk" F1065; soft slide under skin F1130–1200; whoosh on whip F1236 · 15 skin block (procedural, colour-coded per STYLE_ANIMATED), fly, worm ·
16 larvae = 3 short white curves; growth = one `grow` float drives scale + path offset; bulge = displacement on the skin top following the worm · 17 worm colour identical to S5.
**S7 · B7 · 20.88–27.83 s (F1254–1671)** · 3 "But the woman had left Nigeria four years earlier, meaning the worm had likely been living inside her body for at least four years" ·
4 fingertip on Nigeria, arc to UK, four rings; pull back to 2-shot; point dish → her; her horror · 5 MAIN serious, eyebrows up, then gentle nod; WOMAN: confusion → realisation → disgust → disbelief head-shake ·
8 slit lamp beam off, room bright · 9 globe CU → medium 2-shot → CU of her · 10 arc over globe, pull back, push in · 11 Nigeria glow, rings, dish, her face · 12 the WTF peak, faces ·
13 push into her eye · 14 finger tap on globe F1262; soft globe bearing whirr as it turns F1300–1340; stool creak as she recoils F1490; cloth rustle F1500 · 15 desk globe (country shapes, no labels) ·
16 one fingertip contact (left index on the globe surface, other fingers relaxed curl); the point is a no-contact gesture with a bent elbow · 17 dish and globe stay where S5 left the dish.
**S8 · B8 · 27.84–30.00 s (F1672–1800)** · 3 "before she finally saw it in the mirror" · 4 push into her clean eye, blink, flashback macro of the worm in the mirror, pull out, she flinches ·
5 flinch matching F1 · 9 macro → OTS → 3/4 CU · 10 push, swap behind the lid, pull back out of the reflection, arc forward · 11 worm, mirror outline F1765, her face ·
12 callback + loop · 13 loops to F1 · 14 whoosh on push F1675; slither F1725–1760 (low); cloth rustle on flinch F1790 · 15 bathroom again · 16 rig keyed back to the bathroom pose during the closed lid ·
17 worm present again in the bathroom (flashback), absent in the clinic; final pose and camera = F1 values.

## Logo, captions, SFX rules
- **Logo:** "DA KRAS FILMS" as a frosted-glass wall sign behind MAIN in the clinic, upper third, facing camera, sharp (DOF off). Readable F445–507, **F760–900 (2.3 s)**,
  **F1400–1671 (4.5 s)**. Never seen in a mirror (no mirrored text). No other text anywhere (ruler has ticks only, globe has no labels).
- **SFX:** only the visible sources listed per shot; all clean, low under the VO; no heartbeat, no stinger, no "horror" drone.

## Risks and simplest fallbacks
| Risk | Fallback |
|---|---|
| Eye insert does not blend into the rig face in medium shots | Show the insert only below 15 cm camera distance; rig eye above that (swap behind a blink or while the frame is filled by the eyeball) |
| Mirror push/zoom looks soft or shows the camera gap | Skip the mirror zoom: arc to her face and push into the direct eye (the reflection already read at F246) |
| Blink swap reads as a jump (lash side flips) | Hold the closed lid 6 frames centred so the corners are out of frame; or swap behind the slit-lamp arm swinging across the lens |
| Forceps grip / hand near her face | Macro shows forceps tips only, hand always on her right (temporal) side; if the medium lift is not clean, keep the camera on the dish and let the forceps enter from frame top with the arm leading to MAIN |
| Two seated characters | Run body_prop_cross on both stools; fallback: MAIN stands bent at the hips with a stool removed |
| Fly asset (Chrysops look) | Sketchfab CC0/CC-BY horsefly or deer fly, recoloured; worst case a procedural fly (body, 2 banded wing planes) |
| Whip-pan jump | Replace with the worm tube crossing the lens as a wipe (4 frames) |
| Four rings read as abstract | Keep the arc only; the VO carries "four years" |

## Phase E: audit
### Pass 1 (as a first-time viewer on a phone)
- Nine-layer: 1 PASS · 2 PASS · 3 **FAIL**: S5 had MAIN idle while the worm was measured · 4–5 skipped (rule) · 6 PASS · 7 **FAIL**: macro worm appeared twice with the same drift (S2 and S8) ·
  8 **FAIL**: dish CU F776–857 was a static top-down hold ~1.4 s · 9 PASS.
- MUTE PASS · CLARITY **FAIL**: "enters the human body" (F960) showed only the skin block before the fly arrived (F1021), so "how?" read late ·
  PREDICTABILITY PASS · CONTINUITY **FAIL**: the worm was still under her eye in the clinic macro of S8 (it was already extracted) · PERFORMANCE PASS ·
  PAYOFF PASS · REWATCH PASS (the worm's S matches its later S in the skin; the slit is still on her eye in S7) · PRODUCTION **FAIL**: the doctor's right hand crossed her face to reach her right eye ·
  ORIGINALITY PASS · Gates: logo only 1.05 s in S3 **FAIL** (if alone).
- Fixes: MAIN acts in S5 (brows up, nod, eyes to dish) · S8 macro drifts the other way and is shorter, and the reflection is the flashback · dish CU gets a slow arc + worm wriggle ·
  the fly is already approaching at F960 · S8 clinic eye is clean with a closed slit and the worm returns only in the bathroom flashback · the doctor uses his LEFT hand (her right side, camera on the hand side) ·
  the logo also holds in S5 (2.3 s) and S7 (4.5 s).
### Pass 2
- Nine-layer 1–3, 6–9: PASS on every shot. MUTE PASS (faces + worm tell it) · CLARITY PASS · PREDICTABILITY PASS (new framing every ≤1 s) · CONTINUITY PASS ·
  PERFORMANCE PASS (expressions change ~0.3 s) · PAYOFF PASS ("how long?" → four years; mirror loop) · REWATCH PASS · PRODUCTION PASS (2 sets, 2 rigs, 3 hand contacts:
  palm on sink, forceps grip, fingertip on globe; ≤60 s/frame expected) · ORIGINALITY PASS.
- Gates: hands staged clean PASS · no camera in meshes (camera stops 6 cm from the mirror, approaches the eye from the open side) PASS · no blank frames (swaps are behind a lid or a colour match) PASS ·
  no hold >2 s PASS · logo ≥1.5 s PASS · SFX visible only PASS · no gore PASS · facts match sources PASS.
- NEG: no static framing >1 s · no particle clutter · skin smooth, not waxy · ending moves (flinch + arc) · every named object (eye, mirror, worm, membrane, parasite, fly, skin, Nigeria, body) has its outline: PASS.
- DCU: none (client rule).
