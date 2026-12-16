# They Rebuilt An Eagle's Broken Beak (C21): Final Animation Production Plan (FAST)
No VO yet. Timing = 2.5 words/s + 0.5 s per sentence break (+0.5 s for the "..." pause), 0.3 s lead-in, 2.0 s tail.
Frames 1–2521 @60 fps (frame = round(t×60)+1), 42.0 s, 1080×1920. Build folder `blender/EagleBeak_v101/` (keep `EagleBeak_v001` untouched).
Plan v1 · Status: **AUDITED (pass 2, PASS with 3 flagged risks)** · DCU: none (client: no side gags / recurring characters).

## Phase A: research and comprehension
**The real case: "Beauty", a female bald eagle (Alaska, 2005; beak fitted 2007/2008 at Birds of Prey Northwest, Idaho).**
- A poacher's bullet destroyed the front of her upper beak, so she could not tear food and struggled to eat or drink. [FWS](https://www.fws.gov/media/bald-eagle-named-beauty-her-3d-printed-prosthetic-beak), [Make](https://makezine.com/article/science/health-science/beautys-bionic-bald-eagle-beak/)
- Raptor biologist Janie Veltkamp put together a team: engineer Nate Calvin, two dentists and a vet. They took **dental molds of the remaining beak**, designed the missing part in **CAD**, and **3D printed** it in a nylon-based polymer. [EngineerGirl](https://www.engineergirl.org/32761/Beautiful-Beak), [3DPrintingIndustry](https://3dprintingindustry.com/news/beauty-the-bald-eagles-3d-printed-beak-1193/)
- **Attachment:** dental glue (about 3 h of adjustment); Veltkamp also said it was "glued and screwed". The script's metal pin fits this. [3DPrint.com](https://3dprint.com/175330/3d-printed-eagle-beak-and-book/), [Mongabay](https://news.mongabay.com/2021/04/life-and-new-limbs-creative-thinking-3d-printers-save-injured-wildlife/)
- **Accuracy rules for the build:** the eagle is **female**, an adult bald eagle (white head, yellow beak). Never show her released or flying free at the end: Beauty stayed at the sanctuary. The end is **eating + a wing spread on a perch**. No shooter, no gun, no blood. The printed piece is a pale-yellow polymer with visible layer lines (not metal). No names on screen. The brief opens "soaring". The real shooting circumstances are not well documented, so a soaring eagle is acceptable as an illustration. We show nothing else about the shooting.

**Needed.** Eagle (free, rigged or simply rigged; see assets). Cast: Mia Chen (mustard tee) and Adam Shah (grey tee), Tripo, NOT rigged, fixed smile. Two MPFB gloved forearm+hand props (blue nitrile): "Mia hand" (right, frame right) and "Adam hand" (left, frame left). Props: bullet, keratin shards, 4 feathers, fish chunks, exam table, padded block + towel, steel tray, putty, finished mold, monitor, 3D printer, tweezers, steel pin, glue syringe, perch log, fish.
**Emotional beats:** shock (hit) → helplessness (food slips) → care (mold) → ingenuity (CAD/print) → precision (pin, slide, glue) → triumph (eats, wings spread).
**Visually hard:** bullet-time with fragments; a fed eagle with limited rigging; hand contacts on a beak; a print growing layer by layer with a nozzle that stays on the print.
**Tone:** hopeful and warm. The injury is serious, so it gets no comedy, and the static cast smile is never shown in close-up during the sad beats (S1–S2).

## Phase B: creative exploration (scored 1–5)
| Approach | Idea | Orig. | Clarity | Ret. | Emo. | Feas. |
|---|---|---|---|---|---|---|
| 1 Literal (brief) | Bullet-time, failed meal, putty, CAD, printer, pin, slide, glue, fish, wings | 2 | 5 | 3 | 3 | 4 |
| 2 "The missing piece" | The shattered tip is the spine: its silhouette recurs as an empty outline (in the mold, then orange on CAD), then is filled by the print and clicks home, matching frame 1 | 4 | 5 | 5 | 4 | 4 |
| 3 Eagle-eye POV | Told through her eye (reflections in the eye) | 4 | 2 | 3 | 4 | 2 |
**Chosen: 2 on top of 1's beats.** Build trick: the shattered tip in S1, the CAD orange section, the printed piece and the fitted prosthetic are **one mesh** (the beak tip cut off the eagle's beak by a plane). Their shapes match exactly, so the viewer tracks the "missing piece" as a single object (VI-100, VI-123).

## Phase C: visual narrative architecture
- **Hook (0–1.5 s):** bright sky gradient. A bald eagle soars in profile, wings spread, filling the frame. A copper bullet is already in the frame in slow motion, a bright streak heading for her beak. At 1.0 s it clips the tip: yellow keratin shards and white feathers burst outward in bullet-time. The question: will she survive like this?
- **Primary line:** hit → can't eat → mold → CAD → print → pin → slide → glue → eats → wings spread.
- **Spine:** the missing tip, as above. Each stage shows the same silhouette: shard (S1), hole (S2), mold cavity (S4), orange CAD section (S5), print (S6), fitted (S8), tearing fish (S9).
- **Secondary line / background:** none by design (client rule). The only background "life" is the story itself: the printer working, the screen, the eagle's breathing bob and head turns.
- **Escalation:** violence (1) → frustration, two failed bites (2) → hands-on care (3) → tech montage speed (4) → precision macros (5) → release into the eating payoff.
- **Reveals:** S3 pull-back reveals the rescuers; S5 the orange missing section appears on the CAD scan; S6 the printed piece grows and is recognisably "the tip from S1".
- **Anticipation threads:** fish chunk slipping (S2, two tries) → fish held (S9, payoff, rule of three: the third bite works, VI-003). Print height rising (S6, a countdown). Pin hole waiting (S7) → beak slides home (S8).
- **Callbacks:** S9 opens on the same profile angle as frame 1, now with a whole beak. S9 fish = the S2 fish, but it stays in.
- **Loop ending:** wings spread toward the camera on the sky gradient (42.0 s) → frame 1, wings spread on the same gradient. The pose and colour match; the beak state contrasts.
- **Camera route:** sky orbit → follow a falling feather down (whip hides the cut) → clinic profile macro → pull-back wide → macro putty → whip right to tray → tilt up to monitor → track right to printer → whip back to beak → glue arc → head-shake whip (cut) → outdoor profile → crane-down low as the wings open.

## Beat table (sentence → seconds → frames)
| # | Text | Start–end s | Frames |
|---|---|---|---|
| S1 | "A bullet shattered the front of an eagle's upper beak," / "leaving her unable to eat properly" / "because food kept slipping out of her mouth." (24 w) | 0.30–4.30 / 4.30–6.70 / 6.70–9.90 | 19–259 / 259–403 / 403–595 |
| S2 | "So rescuers first made a mold of what remained," / "giving them the exact shape they needed to rebuild." (18 w) | 10.40–14.00 / 14.00–17.60 | 625–841 / 841–1057 |
| S3 | "They designed the missing section," / "3D printed a replacement," / "and attached a small metal pin to the damaged beak." (19 w) | 18.10–20.10 / 20.10–21.70 / 21.70–25.70 | 1087–1207 / 1207–1303 / 1303–1543 |
| S4 | "The new piece was then slid into place" / "and secured with dental glue." (13 w) | 26.20–29.40 / 29.40–31.40 | 1573–1765 / 1765–1885 |
| S5 | "And after losing the part of her beak she needed most..." / "she was finally able to eat normally again." (19 w) | 31.90–36.30 / 36.80–40.00 | 1915–2179 / 2209–2401 |
| tail | wings spread, logo | 40.00–42.00 | 2401–2521 |
Write this to `blender/EagleBeak_v101/TIMING.md` for `retime_to_vo.py`.

## Phase D: shot plan
Caption band = y 55–72 % of the frame height. The eagle's head and all hand work sit at y 25–50 %. Logo: the DA KRAS FILMS badge on the printer's front frame (S6, 1.8 s) plus a wooden DA KRAS FILMS sign on the enclosure (S9, 39.5–42.0 s, upper third, 2.5 s).
Hand rule for every contact: one MPFB forearm+hand per rescuer, blue nitrile material, preset poses only (`hand_poses.apply_pose`), each finger bone set directly for close-ups, props Child Of the hand bone with no gap. The forearm always runs out of the frame edge on its owner's side (Mia right, Adam left), never across the eagle's head. Approve each hand only from a 1080×1920 crop of its first, middle and last frames.

### Shot 1 · 0.00–4.30 s (f1–259) · HOOK, bullet-time
1–3. S1 · "A bullet shattered the front of an eagle's upper beak,"
4. **Action:** the eagle soars in profile, facing frame left (spread-wing pose, body bob ±3 cm, slight bank). Slow motion at 0.1× until f61: the bullet (copper, motion streak) crosses from the right and clips the beak tip at f61. The tip mesh splits into the pre-cut tip + 6 small keratin shards + 4 feathers that spin away (keyed rigid rotations, no simulation). The time ramps to 1× by f121: the head jerks back 15°, wings flare, and she drops 1 m.
5. **Performance:** head recoil, a wing-beat flinch (wing bone rotation 20°), then the head shakes.
6–7. Secondary/background: none. 8. **Env:** sky gradient #5CCFF5 horizon → #0E8FCF top, no clouds, sun key from the upper left with glints on the beak and bullet.
9. **Framing:** the head at y 35 %, wings filling the width. 10. **Movement:** a slow 50° orbit around the head during bullet-time (f1–121), then a follow-tilt down as she drops.
11. **Focus:** f/8, the beak tip sharp. 12. **Retention:** bullet in frame at f1, impact at 1.0 s.
13. **Transition (f200–259):** the camera locks onto the largest white feather and follows it falling; a fast downward tilt (motion blur, 6 frames) hides a hard cut at f259. 14. **SFX:** low wind bed f1; slowed bullet whoosh f1–61; crack/snap f61; feather flutters f70, f90; wing flap f100; whoosh on tilt f230.
15. **Required:** eagle (rigged), bullet, tip + shards, feathers. 16. **Animation:** keyed transforms only; time ramp = keyframe spacing. 17. **Risk:** the shards must read as yellow keratin, never red; the eagle's eye stays open.

### Shot 2 · 4.30–10.40 s (f259–625) · food slips out
1–3. S1 · "leaving her unable to eat properly because food kept slipping out of her mouth."
4. **Action:** the feather lands on a steel tray (f265) next to two salmon fish chunks. Clinic exam table, the eagle standing on a towel-covered padded block. A blunt stub shows where the hooked tip is missing. Attempt 1 (f313–397): the head dips, the fish chunk (Child Of the lower mandible) lifts 6 cm and slips forward, dropping back onto the tray. Attempt 2 (f445–565): the camera moves closer and lower to a new 3/4 front angle. She tries again; the chunk slides out of the beak *toward the camera* in slow motion and lands at f540.
5. **Performance:** after attempt 2 she lifts her head, shakes it once and looks off frame (frustration via the head only).
8. **Env:** teal walls (#2FA7B5), white cabinets, a warm practical lamp over the table, glossy steel. 9. **Framing:** profile macro, head at y 35 %, tray at y 50 %. The caption band falls on the table front.
10. **Movement:** a slow push-in, then an arc to 3/4 for attempt 2 (no repeated angle). 11. **Focus:** f/8 on the beak.
12. **Retention:** a failed action every 2 s. 13. **Transition:** f595–625, a pull-back starts (S3).
14. **SFX:** feather tick on steel f265; beak click f330, f460; wet fish slap f380, f540; tray clink f382.
15. Eagle (stub state), tray, fish ×2, table, padded block, towel. 16. Head and neck bones keyed; the fish released by toggling Child Of, landing exactly on the tray. 17. **Risk:** the fish must not intersect the beak; check by ray test.

### Shot 3 · 10.40–13.00 s (f625–781) · rescuers reveal
1–3. S2 · "So rescuers first made a mold"
4. **Action:** the camera pulls back and up from the eagle's head to a medium-wide. Mia (right) and Adam (left) stand behind the table. Their static hands are hidden below the table top, with blue glove overlays as a precaution. Each leans in 6° (object rotation pivoting at the feet, offset by 10 frames). A putty jar and the tray sit on the table.
5. **Performance:** the lean-in gives them their attention; faces are at mid distance, so the fixed smile reads as calm care.
9. **Framing:** eye level at table height, the eagle centred at y 40 %, the faces at y 18–25 %. 10. **Movement:** a continuous pull-back + rise (f625–720), then a push back in toward the beak (f720–781).
13. **Transition:** the push continues into the S4 macro (no cut). 14. **SFX:** room tone, cloth rustle at each lean f640/f650; whoosh on the push-in f720.
15. Adam, Mia, gloves, putty jar. 17. **Risk:** mannequin arms. The table edge must hide both hands in every frame; check the first and last frames.

### Shot 4 · 13.00–17.60 s (f781–1057) · the mold
1–3. S2 · "of what remained, giving them the exact shape they needed to rebuild."
4. **Action:** the beak in 3/4 macro. **Adam hand** (from frame left) rests flat on the folded wing: relaxed_even pose, fingertips on the feathers, a slight press (2 mm) at f790, still after that (the contact on the wing). **Mia hand** (from frame right, pinch pose) brings a grey putty ball (Child Of) onto the stub f800–877, presses with the thumb f877–900, and withdraws f900–940. The putty morphs ball → cap on the stub (shape key on the PUTTY only, f877–937).
At "exact shape" (f841–960) a thin orange outline traces the missing-tip silhouette in front of the cap, a surface line only (no x-ray). At f985 a fast whip right (6 frames) crosses empty space to the tray, where the cured mold now sits, cavity up. The putty cap is hidden on the beak at the frame when the beak leaves the shot (one instance rule). The camera settles on the mold with a slow 20° turntable rise to f1057.
9. **Framing:** beak at y 35 %, hands in the upper half. 11. f/8. 12. Contact + morph + whip, every ≤2 s.
13. **Transition:** a tilt up from the tray to the monitor beside it. 14. **SFX:** glove rubber squeak f800, putty squish f880–900, whip whoosh f985 (the mold is already resting on the tray, so it gets no SFX).
15. Hands A+B, putty (ball + cap shape key), cured mold mesh (an inverted tip shape), tray. 16. Hand bones keyed from presets.
17. **Risk:** hand contact (the highest risk). **Fallback:** Mia's hand leaves the frame; the putty cap is already on, with a push-in only.

### Shot 5 · 17.60–20.10 s (f1057–1207) · CAD
1–3. Break + S3 · "They designed the missing section,"
4. **Action:** the monitor (on the counter behind the tray) shows a CAD view: a teal wireframe scan of the stub rotating; at f1100 the missing tip is drawn as an orange solid that extrudes and snaps into place at f1180 (the same silhouette as S1 and the mold).
Screen = a pre-rendered image sequence (Cycles, 8 samples, emission wireframe) on an emissive plane, bright and crisp.
9. **Framing:** the screen fills 70 % of the frame width, centred at y 35 %. 10. **Movement:** tilt up + push-in toward the screen (stops 0.4 m short; never enters the mesh). 12. Building motion on screen + push-in.
13. **Transition:** a lateral track right along the counter to the printer. 14. **SFX:** soft UI ticks f1100, f1140 (tied to an on-screen cursor; no mouse clicks, since no hand is visible), CAD snap f1180, whoosh on the track f1195.
15. Monitor (free model), CAD sequence. 17. **Risk:** the screen must not look cheap (KidHacker lesson): clean, high contrast UI, no fake text clutter.

### Shot 6 · 20.10–21.90 s (f1207–1315) · 3D print
1–3. S3 · "3D printed a replacement,"
4. **Action:** an open-frame printer; the beak tip grows layer by layer (GN delete geometry above a height h, h keyed 0 → full in 90 frames). The **nozzle tip sits exactly on the top layer** every frame (nozzle Z = h + 0.2 mm, XY traced along that slice's outline), glowing orange. At f1300 the print is complete; the head lifts 2 cm and parks.
8. Pale-yellow polymer with layer-line bump; the DA KRAS FILMS badge on the printer frame is readable f1207–1315 (1.8 s). 9. 3/4 high angle, print at y 35 %.
10. A slow arc 25° around the print. 13. **Transition:** a whip left back to the eagle (f1305–1315, 6 frames, across empty space).
14. **SFX:** stepper-motor whir bed f1207–1300 (rising pitch), head-park click f1300, whoosh f1308.
15. Printer (free CC-BY model), tip mesh with print material. 17. **Risk:** a floating nozzle (past fault). Check XY every 10 frames.

### Shot 7 · 21.90–26.20 s (f1315–1573) · the pin
1–3. S3 · "and attached a small metal pin to the damaged beak."
4. **Action:** a beak macro, 3/4 from the front; the stub shows a small pre-drilled hole. The Mia hand (right) holds straight tweezers (pinch pose) with a 12 mm steel pin. It pushes the pin into the hole f1357–1453 (the pin slides along its axis; the tweezer tips touch only the pin), releases, and withdraws f1465–1501. The camera then pushes in to the pin (fills about 1/3 of the frame) with a sun glint f1501–1573. The eagle blinks/turns 5° at f1520.
9. Beak at y 38 %. 11. f/11 macro. 14. **SFX:** tweezer tick f1357, metal slide f1400–1453, seat click f1453, glint (no SFX).
15. Tweezers, pin. 17. **Risk:** the tweezers must stay in the fingers. **Fallback:** the pin is already seated, with only a push-in + glint.

### Shot 8 · 26.20–31.90 s (f1573–1915) · slide + glue
1–3. S4 · "The new piece was then slid into place and secured with dental glue."
4. **Action:** the Mia hand (pinch) brings the printed tip in from the right, aligns it on the pin f1573–1645, slides it home along the pin axis f1669–1717 (a hard stop + a 2 mm settle), releases f1729, and exits right by f1765. The Adam hand (from left, wrap_grip) holds a dental glue syringe (opaque white barrel, blue plunger). Its tip touches the seam f1777, and a glossy glue bead grows along the seam (GN curve trim) f1777–1885; it exits by f1900.
9. 3/4 front, then a slow 35° orbit to profile so the seam reads. 12. Two contacts + an orbit.
13. **Transition:** at f1900 the eagle shakes her head (the glue is set); the camera whips with the head (6 frames) and hides the hard cut to outdoors at f1915.
14. **SFX:** plastic click on seat f1717, glove squeak f1729, syringe plunger squeeze f1780, glue bead (soft wet tick) f1800, head-shake feather rustle f1900, whoosh f1908.
15. Printed tip (glossy print material), syringe, glue curve. 17. **Risk:** the arms must not cross. Mia's hand must be fully out before Adam's enters (a 0.2 s gap).

### Shot 9 · 31.90–42.00 s (f1915–2521) · payoff + loop
1–3. S5 · "And after losing the part of her beak she needed most... she was finally able to eat normally again."
4. **Action:** outdoors in a bright rehab enclosure: the eagle on a perch log, grass, a wooden fence and the DA KRAS FILMS sign (upper frame), sky gradient. 1915–2179: a slow profile arc along the new beak, ending at the S1 hook angle (callback), with head turns to the fish under her talon. 2179–2209 (the pause): the head rises (anticipation). 2209–2401: she tears into the fish. Bite 1 pulls a chunk up (Child Of the beak) and it STAYS in; bite 2 follows, then a swallow (the chunk scales into the beak over 10 frames). 2401–2521: she spreads her wings toward the camera (wing bones open over 40 frames, a slight forward lean) and the camera cranes down and back to a low angle; the final frame matches frame 1's spread-wing silhouette on the gradient.
9. The head at y 30–40 %; wings framing the sign in the last 1.5 s. 10. Arc → anticipation push → crane-down/back. 12. Callback + payoff + a big final shape.
14. **SFX:** outdoor breeze bed f1915; feather rustle at the head turns f2050, f2150; tear (wet rip) f2230, f2320; beak clack f2260; swallow gulp f2360; wing whoosh + flap f2401–2440.
15. Perch log, grass, fence, fish, sign. 17. **Risk:** the wing rig. **Fallback:** a 3-bone wing armature with auto weights added to the static model; if it deforms badly, a partial 60° lift framed tighter.

## Assets
| Item | Source |
|---|---|
| Bald eagle | Sketchfab, downloadable, CC-BY/CC0, "bald eagle rigged" (needs wing, neck and head bones); credit in CREDITS.md. Fallback: a static model + a hand-built armature (2 neck, head, jaw, 3 bones per wing). Cut the beak tip with a plane: tip mesh = shards source + CAD + print + prosthetic. |
| Adam, Mia | Cast Tripo GLBs (`blender/characters/cast/models/`). No new Tripo. |
| Gloved hands | MPFB forearm + hand ×2, blue nitrile (#2E6FE0, roughness 0.35). |
| Table, cabinets, monitor, printer, tray, tweezers, syringe, fish, feathers | Sketchfab CC0/CC-BY (named in CREDITS.md at build time); Poly Haven textures (metal, plaster painted teal). |
| Perch log, grass, fence | Poly Haven (dead tree trunk/log, grass, wooden fence models). |
| Bullet, pin, putty, glue bead, CAD screen | Procedural (lathe bullet with copper PBR; pin = steel cylinder with a chamfer; sculpted putty with a shape key; GN curve; pre-rendered sequence). |
**Tripo list:** none.

## Phase E: audit
### Pass 1 (as a first-time viewer on a phone)
| Test | Result |
|---|---|
| Nine-layer per shot | S1–S9 primary clear; layers 4–5 skipped by client rule. **FAIL S3:** the static cast risks a mannequin read. **FAIL S2:** attempt 2 repeated attempt 1's angle in the draft. |
| MUTE | PASS: a bullet, a failed bite, hands, a print, a fit, eating. Readable without VO. |
| CLARITY | PASS, no side action. |
| PREDICTABILITY | **FAIL S5–S6:** CAD + print read as a generic montage. |
| CONTINUITY | **FAIL S4:** the mold was on the beak and on the tray in the same frame (draft used a rack focus). |
| PERFORMANCE | S3 as above. The eagle is alive (bob, head turns, blinks). |
| PAYOFF | PASS: slipping fish → held fish; missing tip → filled. |
| REWATCH | PASS: (1) the print is the exact S1 shard silhouette; (2) S9 opens on the frame-1 angle; (3) the loop wing shape. |
| PRODUCTION | Hands ×5 contacts (S4 ×2, S7, S8 ×2) = HIGH risk; fallbacks given. No camera through meshes. ≤120 s/frame is realistic (one eagle, small sets). |
| Logo / SFX / gore / accuracy | Logo 1.8 s + 2.5 s PASS. Draft S3 jar-lid SFX had no visible source **FAIL**; S5 mouse clicks without a hand **FAIL**. No blood PASS. Release flight removed PASS. |
### Revisions
- S2: attempt 2 moved to a closer 3/4 front angle, with the fish sliding toward the camera (slow).
- S3: shortened to 2.6 s, a continuous camera move with offset leans; the hands hidden by the table edge; no face close-up.
- S4: the rack focus replaced by a whip that clears the beak from the frame before the tray mold appears; the putty cap is hidden at that frame.
- S5–S6: the orange CAD section is the same silhouette as the S1 shard (spine); the print has a countdown-height feel with a rising stepper pitch.
- SFX: the jar-lid SFX removed; the CAD ticks tied to a drawn on-screen cursor.
### Pass 2
Nine-layer PASS all shots · MUTE PASS · CLARITY PASS · PREDICTABILITY PASS · CONTINUITY PASS (one instance of tip/putty/mold per frame; swaps keyed with hide_viewport + hide_render) · PERFORMANCE PASS (risk noted for S3) · PAYOFF PASS · REWATCH PASS · PRODUCTION PASS with flags · bright frame 1 PASS · no hold >2 s PASS · caption band clear PASS.
**Verdict: PASS. Build may start.** Flagged risks: (1) the 5 hand contacts (S4, S7, S8): approve from full-res crops, use the fallbacks after one failed retry; (2) the eagle wing/neck rig quality; (3) the static cast in S3. Run style_check on the first lit frames (teal clinic + warm eagle/fish/printer glow should pass).
