# C24 He Used Logic To Prove He Couldn't Be Executed: Production Plan (FAST)
Folder: `blender/SurpriseExecution_v101/` · No VO yet: timing = 2.5 words/s + 0.5 s per sentence break · 60 fps (frame = round(t×60)+1)
Length **68.0 s = 4080 frames** (66.5 s narration + 1.5 s logo tail) · 8 shots, one camera · Plan v1 · Status: **AUDITED (pass 2)**
DCU: none (client rule: no side gags, no secondary stories, no recurring background characters).

## Phase A: research and comprehension
- **Subject:** the *unexpected hanging paradox* (the "surprise examination" paradox). It was first published by D. J. O'Connor (Mind, 1948), and Quine discussed it in 1953. It is a logic puzzle, **not a real case**, so the film shows no real names, dates or places. [Wikipedia: Unexpected hanging paradox](https://en.wikipedia.org/wiki/Unexpected_hanging_paradox)
- **The logic as the VO gives it:** Friday is ruled out first (he would know it on Thursday night). Then Thursday, then the rest in turn back to Monday. He concludes that it is impossible, so a Wednesday hanging really does surprise him. The calendar cards must burn in exactly this order: **FRI → THU → WED → TUE → MON**.
- **PG:** no gallows, noose, chair, weapon or execution. The film ends on him being led away (client direction). The guard holds no weapon.
- **Cast:** Leo Hartley as the prisoner (base tee and chinos recoloured prison orange, which is the warm subject). Harold Pickett as the judge (shirt recoloured black, so it reads as a robe, and seen only from the chest up behind the bench). Benny Walsh as the guard (navy suit). All are Tripo GLBs with one fixed mild smile.
- **Fixed-smile strategy:** the smile fits the "convinced" beat (S6). The shock (S7) is shown only through body recoil in a medium or wider shot. There are no face close-ups anywhere.
- **VO vs cast mismatch:** the VO says "guard**s**", but the film shows one guard (builder constraint). Benny's shadow, cast long through the door by the dawn light, carries the plural without needing a second body. This is an accepted risk.
- **Needed (free sources, no Tripo beyond the cast):**
  - Judge's bench: Sketchfab CC0/CC-BY "judge bench" / "courtroom desk", or Poly Haven wood-panel textures on a modelled bench (real moulding, not a box).
  - Gavel and sound block: Sketchfab CC "gavel".
  - Bunk: Sketchfab "prison bed" / "metal bunk bed".
  - Cell door: Sketchfab "prison cell door" (steel with a barred window).
  - Window bars: procedural cylinders.
  - Walls: Poly Haven `painted_concrete` or `plaster` textures, tinted teal.
  - Calendar cards: procedural (rounded planes, emission, text objects, burn shader).
  - Credits go in `CREDITS.md`.

## Phase B: creative exploration
| Approach | Idea | Orig | Clarity | Ret | Emo | Feas | Total |
|---|---|---|---|---|---|---|---|
| 1 Literal brief | Gavel, cell, wall calendar burns, door bang, stamp | 3 | 5 | 4 | 3 | 5 | 20 |
| 2 "The week follows him" | The 5 cards are **born in the courtroom** on "following week". The camera whip-follows them across the sky-blue void, and they slot onto the cell wall. The calendar is the spine prop from start to finish. | 4 | 5 | 5 | 4 | 4 | **22** |
| 3 Logic-tree hologram | Branching glowing diagram over his head | 4 | 2 | 3 | 2 | 2 | 13 |

**Chosen: 2 (built on 1).** The cards make the one-camera transition motivated (we follow an object), they set up the spine at 4 s, and they need no extra set.

## Phase C: visual narrative architecture
- **Hook (0–1.5 s):** frame 1 is bright. The gavel is already raised in the judge's fist against a teal courtroom wall with a warm wood bench. It slams at f 25, and the camera whips to Leo in orange. The open question: what did he just get sentenced to?
- **Primary line:** sentence → the week appears → condition ("surprise") → he reasons → the cards burn FRI→MON → he relaxes, convinced → Wednesday dawn, door bangs → led away, shocked → WED card re-forms with a SURPRISE stamp.
- **Secondary line / background events:** none (client rule). The only "background" is narrative: the window light shows the time of day (night for "Thursday night", dawn for "Wednesday morning").
- **Escalation:** calm verdict (2) → card-burn mechanic learned on FRI (3) → THU (3) → cascade of 3 burns speeding up (4) → false calm (dip) → door BANG (5) → stamp payoff (peak).
- **Reveals:** 4.0 s the cards appear; 23.3 s the first burn; 49.0 s the door; 57.0 s WED re-forms.
- **Anticipation:** each card glows amber for about 1 s before it burns. The dawn shaft creeps toward the door before it bangs (47.7–49.0 s).
- **Callbacks / loop:** the stamp's impact (59.2 s) repeats the gavel slam (same camera snap and the same thud family). The final frame shows the empty wall with only the red-stamped WED card, which rhymes with frame 1 (a raised verdict). Rewatch reward: the "?" flicker on WED at 10 s.
- **Camera route:** courtroom bench (judge) → whip to Leo → follow the cards in a whip across the sky-blue gradient void → cell (wall plus bunk) → lateral dollies and arcs along the wall → crane down over the bunk → snap push on the door → hold inside the cell as they leave → turn to the wall → push to the stamped card → logo.
- **Layout:** the courtroom and the cell sit in one scene, about 12 m apart, with a gradient void (#5CCFF5 → #0E8FCF) between them. The whip crosses the void in about 0.5 s and never passes through a mesh.

## Beat table (sentence → seconds)
| # | Sentence | Words | Start | End | Frames |
|---|---|---|---|---|---|
| 1 | The judge told him he would be executed sometime the following week, but there was one condition. | 17 | 0.0 | 6.8 | 1–409 |
| 2 | The day had to be a complete surprise. | 8 | 7.3 | 10.5 | 439–631 |
| 3 | So the prisoner started thinking. | 5 | 11.0 | 13.0 | 661–781 |
| 4 | If he survived until Thursday night, then Friday would be the only day left, which meant he would know the execution was coming. | 23 | 13.5 | 22.7 | 811–1363 |
| 5 | So Friday couldn't be the day. | 6 | 23.2 | 25.6 | 1393–1537 |
| 6 | But once Friday was impossible, surviving until Wednesday night would mean Thursday was the only option. | 16 | 26.1 | 32.5 | 1567–1951 |
| 7 | That meant Thursday was impossible too. | 6 | 33.0 | 35.4 | 1981–2125 |
| 8 | Using the same logic, he worked backward through the entire week until there were no possible days left. | 18 | 35.9 | 43.1 | 2155–2587 |
| 9 | He became completely convinced that the execution couldn't happen. | 9 | 43.6 | 47.2 | 2617–2833 |
| 10 | Then on Wednesday morning, guards suddenly entered his cell and took him away. | 13 | 47.7 | 52.9 | 2863–3175 |
| 11 | He was genuinely shocked. | 4 | 53.4 | 55.0 | 3205–3301 |
| 12 | And that was exactly why the judge's condition still worked. | 10 | 55.5 | 59.5 | 3331–3571 |
| 13 | By proving to himself that the execution was impossible... he had made it surprising again. | 15 | 60.0 | 66.5 | 3601–3991 (incl. 0.5 s "..." pause at ~63.6) |
| – | Logo tail | – | 66.5 | 68.0 | 3991–4080 |

## Phase D: shot plan
Caption band = y 55–72 % of the frame. Keep faces, cards and contacts in the top 55 %, or put the band over floor or bench front.
Logo: a brass "DA KRAS FILMS" plate on the bench front (S1–S2, readable from 1.5 to 6.0 s), and the end card at 66.5–68.0 s.
Lighting: teal walls, warm key on faces (skin as in the cast images), cool rim, AgX Punchy. Every set is bright, including "night".

### S1 · 0.0–3.4 s (f 1–205) · HOOK: gavel → Leo · Set: courtroom
- **Camera:** opens on a 35 mm medium of the judge (bench and gavel in the upper half). It slams at f 25, then snaps 2° on the impact. At f 45–80 it whip-pans down and right (motion blur) and settles at 50 mm on Leo, medium (knees up), as a slow push-in.
- **Action:** Harold's fist is wrapped round the gavel handle (camera on the hand side; the head stays clear of his fingers). It strikes the sound block at f 25. Leo stands at the courtroom rail with his hands resting apart on the rail top (they rest, they don't grip). On the slam his body jolts: shoulders up, head back 5°.
- **SFX:** gavel crack f 25; wood ring-out f 26–60; whip whoosh f 45–80; Leo's shoe scuff f 34; rail creak f 36.

### S2 · 3.4–10.8 s (f 205–649) · "following week… one condition… complete surprise" · Set: courtroom
- **Camera:** 40 mm. A slow arc right behind Leo's shoulder, with the judge and the cards framed above (no hold longer than 2 s, the arc never stops).
- **Action:** on "following week" (3.6–5.0 s), five glowing cards (MON TUE WED THU FRI, warm white with amber edges) pop in one by one in a row above the bench (0.25 s apart, scale overshoot). On "one condition" (5.8 s) the judge leans forward and taps the gavel once. On "complete surprise" (9.6–10.5 s) a "?" flickers across each card in turn, and lingers a beat longer on **WED** (seed).
- **SFX:** 5 soft glass "tink" pops as the cards appear (f 217, 232, 247, 262, 277); gavel tap f 349; bench creak as the judge leans f 340; card flicker shimmer f 577–631.

### S3 · 10.8–13.5 s (f 649–811) · TRANSITION + "started thinking" · Sets: void → cell
- **Camera:** the cards streak off frame right in formation (10.8 s). The camera whip-follows them across the sky-blue gradient void (0.5 s, blur), decelerates into the cell, and lands as a 35 mm medium-wide. The cards slot onto the teal wall upper left (thud-settle 11.5 s), the bunk is right, and the barred window is top left with bright daylight.
- **Action:** the courtroom Leo is hidden once he is out of frame. The cell Leo is already seated on the bunk edge, elbows on knees, hands hanging apart (no hand-to-chin contact). On "thinking" he lifts his head toward the wall.
- **SFX:** whoosh f 649–679; 5 soft magnetic thunks as the cards land on the wall f 690–720; bunk spring creak as he shifts f 760.

### S4 · 13.5–25.6 s (f 811–1537) · Friday logic · Set: cell
- **Camera:** a 35 mm lateral dolly left along the wall (0.15 m/s) from Leo to the cards, then a slow push to FRI (50 mm equivalent by 22 s).
- **Action:** "Thursday night" (14.6 s): the window light shifts to a bright moonlit blue-teal (still well lit) and the THU card dims to grey (survived). "Friday… only day left" (17–19 s): FRI glows strong amber and pulses. "would know" (20.5 s): Leo stands (clean sit-to-stand) and turns his whole torso toward FRI. "So Friday couldn't be the day" (23.3 s): **FRI burns away** from its edges (emission burn mask plus about 40 small ember particles, done in 1.2 s). The window returns to day at 24.5 s.
- **SFX:** Leo stands with a bunk spring release f 1043 and cloth rustle; amber hum from FRI f 1020–1390; paper-fire crackle f 1399–1470; embers tick f 1470–1530.

### S5 · 26.1–35.4 s (f 1567–2125) · Thursday logic · Set: cell
- **Camera:** a 35 mm arc of 40° around Leo (from his left to 3/4 front), keeping THU and WED framed above his shoulder.
- **Action:** Leo takes 3 slow paced steps along the wall (CMU walk, foot-locked) and stops under the cards. "Wednesday night" (28.6 s): the window turns night-teal again and WED dims grey. "Thursday the only option" (30.5 s): THU glows amber. "impossible too" (33.2 s): **THU burns** (same shader, 1.0 s). Leo nods (head keys only).
- **SFX:** 3 footsteps on concrete f 1600, 1640, 1680; cloth swish on the turn f 1700; amber hum f 1830–1985; crackle f 1993–2055.

### S6 · 35.9–47.6 s (f 2155–2857) · Cascade + convinced · Set: cell
- **Camera:** a 28 mm pull-back to show the whole wall plus the bunk (36–40 s), then a crane down and over the bunk to a high 3/4 medium on Leo lying down (44–47 s), easing out.
- **Action:** the cascade speeds up. **WED burns at 37.0 s, TUE at 39.0 s, MON at 40.6 s** (each 0.8 s, each glowing amber for 0.5 s first). By 42.5 s the wall is empty, with only ash drifting. "Convinced" (43.6 s): Leo sits on the bunk and lies back. His hands rest apart on his stomach, the head is on the pillow, and one knee is raised. The fixed smile reads as content. From 45.5 to 47.6 s the window warms to dawn gold and a sun shaft crawls across the floor toward the door (anticipation).
- **SFX:** 3 crackles, faster each time (f 2215, 2335, 2431); ash hiss f 2500; bunk creak and cloth as he lies back f 2640–2700; no breaths or exhales.

### S7 · 47.7–55.0 s (f 2863–3301) · Door, guard, shock, led away · Set: cell
- **Camera:** a 28 mm medium from the bunk foot with the door in the background left. On the bang it snap-pushes 0.4 m (f 2941–2953, same snap as the gavel). It then tracks the pair to the door as a 35 mm medium-wide and stays inside the cell as they exit (PG).
- **Action:**
  - 49.0 s: the steel door **BANGS** open against the wall.
  - 49.2 s: Leo jerks bolt upright, head snapped back, both hands lifted open and apart at chest height (body recoil = shock, medium shot).
  - 49.8–50.6 s: Benny takes 2 steps in. Benny's long dawn shadow falls across the floor (the "guards" plural).
  - 50.8 s: Benny's right hand closes round Leo's **left upper arm**: one clean contact, a visible fist round the sleeve, camera on that side. Leo stands with the grip.
  - 51.3–55.0 s: they walk out (foot-locked walk, Benny half a step behind).
  - "Genuinely shocked" (53.4 s): at the threshold, Leo twists his head and shoulders back toward the empty wall and lifts his free hand open (recoil 2, medium-wide, never a face close-up).
  - Exit at 54.8 s.
- **SFX:** door latch clack f 2935; door bang plus wall impact f 2941; door rebound creak f 2960; bunk spring as he sits up f 2953; Benny's footsteps f 2990, 3030; sleeve grab cloth rustle f 3049; walk footsteps for both, every step f 3080–3290; door frame brush f 3280.

### S8 · 55.0–68.0 s (f 3301–4080) · Payoff + loop + logo · Set: cell
- **Camera:** a 35 mm slow pan off the empty doorway, round to the empty wall (55.0–56.5 s), then a slow push-in to WED (50 mm by 62 s), then a gentle continuous drift to the end.
- **Action:**
  - 55.8–58.0 s: ash swirls up and **WED re-forms** (the burn played in reverse).
  - 59.2 s: a red **"SURPRISE"** stamp slams onto the card (scale 1.4 → 1.0 with overshoot, ink edge). This is the gavel callback.
  - 60–66.5 s: WED glows steadily, the dawn shaft lands on it and the camera keeps drifting (no hold).
  - 66.5–68.0 s: the "DA KRAS FILMS" logo resolves on the wall beside the card (1.5 s, clear of the caption band).
  - The last frame is bright.
- **SFX:** ash swirl whoosh f 3349–3480; re-form shimmer f 3400–3481; stamp THUD f 3553 (same family as the gavel); soft ring-out f 3554–3600; logo resolve whoosh f 3991.

## Production notes (4-hour build)
- **Rigging:** decimate to about 180k verts, then hand armature plus computed weights. Leo's poses are stand, sit, lie, walk, recoil and look-back. Benny's are walk plus a one-arm reach. Harold's are lean plus gavel arm.
- **Burn shader:** one node group (noise-driven alpha with an emissive edge), keyed per card. The WED re-form is the same keys reversed.
- **Calendar cards:** planes with bevelled rounded corners plus Text objects, emission 4–6. The text is converted to mesh. They float 3 cm off the wall.
- **Checks:** style_check, clip_scan, limb_check, body_prop_cross on the preview. Pay particular attention to the bunk/body contact when lying (no sinking through the mattress) and to Benny's grip (fingers on the sleeve surface, not inside the arm).

## Phase E: audit
**Pass 1 (as a viewer):**
- **Hook:** pass.
- **Never dark:** FAIL. The "night" windows in S4 and S5 risked dark frames.
- **Static holds:** FAIL. S2 was originally a locked frame on the bench for 7 s.
- **Face close-ups:** FAIL. The brief's "shocked face close-up" contradicts the fixed smile.
- **Hand contacts:** pass. There are 3: gavel, rail rest, upper-arm grip. Hands behind the head were dropped.
- **SFX:** FAIL. A "contented exhale" and a "card hum" with no visible source were drafted.
- **Side gags:** none, pass.
- **Facts / logic order:** pass.
- **Caption band:** FAIL. The cards were at y 50–60 % in S3.
- **Transition:** pass. It is motivated by the cards and never passes through a mesh.

**Revisions:**
- Night is a bright moonlit teal that only shifts the window and card tones.
- S2 became a continuous arc, with the "?" flicker as a beat.
- Shock is staged by body recoil, twice, in medium and medium-wide shots.
- The exhale was cut. The hum comes only from a visibly glowing card.
- The cards were raised to y 18–40 %.

**Pass 2:** every test passes.

**Open risks:**
1. The VO says "guards" but only one guard is shown (covered by the shadow; flag to the client).
2. The lying-on-bunk deformation (no rig test yet).
3. A 1.2 s burn on a static card could read as flat. Keep the ember particles and the camera drift.
4. Retiming will be needed once the VO arrives (TIMING.md mirrors the beat table above).
