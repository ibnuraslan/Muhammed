# FIC-005 "The Museum That Displays Things Before They Exist": Final Animation Production Plan
VO: none yet. Timed from the script at 2.7 words/s + 0.4 s per sentence break, with VO starting at 0.30 s (frame 19). VO ends 58.24 s; tail to 59.50 s.
Frames 1–3570 @60 fps · 1080×1920 · Plan v1 (FAST) · **Status: AUDITED (pass 2), pending VO → retime with blender/pipeline/retime_to_vo.py**
Script: blender/briefs/sheet_dec23/SCRIPTS.md §FIC-005 (137 words, verbatim). Briefs: sheet_dec23/BRIEF.md, batch3_nl/CAST_AND_BRIEF.md.
Folder blender/FIC-005_v201, branch claude/fic-005-v201.

## Phase A: research & comprehension (fast, no web research; fiction)
- **Facts that must be right (general knowledge):** paramedics routinely cut clothing off with trauma shears instead of pulling it over the head.
  A building fire alarm shows red/white strobes and a wall sounder. A metal burn barrel burns paper and cloth with an open top and vent holes. E-ink shelf labels can change remotely, which makes "the label automatically changes" plausible.
- **Accuracy and taste rules:** the newspaper war is fictional (no real country, flag or leader). The trophy has no team or league marks. "Blood" is one small, clean,
  stylised red patch on the lower left of the tee (no drips, no wound, no skin shown). The cut reads from the stain blooming on the tee plus his reaction only.
- **Needed:** MAIN (employee, lead). OLDER (curator). Gloved paramedic hands (hands-only rig or SECOND in a teal overlay at distance). 2 sets: **A** a bright skylit
  gallery hall, **B** a bright daytime back-lot outside the hall's side door with a burn barrel. Hero props: the phone, newspaper, trophy, the sealed case, the folded shirt,
  the empty case, e-ink labels, a lighter, a toppling display tower, a stretcher and shears.
- **Uniform logic (makes the twist work):** the museum staff uniform IS MAIN's mustard tee with his name stitched on the chest in red thread. Placeholder name **"SAM"**
  (director to confirm; 3 letters reads at phone size). So the shirt he burns on Tuesday is the same as the one he is wearing on Thursday. The exhibit stain and the cut are both at the same spot, his **lower-left torso**.
- **Emotional beats:** wonder (0–17 s) → temptation (17–25) → horror (25–30) → panic + burn (30–33) → relief and smugness (33–38) → dread (38–44) →
  heroism + injury (44–50) → quiet chill (50–59.5).
- **Visually hard:** the fire (keep it to a procedural volume + cards, no Mantaflow), glass shatter (pre-fractured and baked), the shirt cut and removal (hands, cloth). See the fallbacks below.
- **Tone:** eerie fiction, light-touch dread. No side gags. No comedy beyond MAIN's smug laugh (which is narrated).
- **Beyond the VO (allowed because it IS the narrated story):** the empty case and the curator are planted in the first 17 s, so the ending has no pop-ins.

## Phase B: creative exploration
| Approach | Idea | Orig. | Clarity | Ent. | Ret. | Emo. | Feas. | 2nd-story |
|---|---|---|---|---|---|---|---|---|
| 1 Museum tour + back-lot | One camera roams the hall, follows MAIN out of the side door to the barrel, a time-lapse to Thursday, back inside | 4 | 5 | 4 | 4 | 4 | 5 | n/a (banned) |
| 2 Through-the-glass | Every beat seen through or reflected in a vitrine pane; the camera "enters" cases | 5 | 3 | 4 | 4 | 4 | 3 | n/a |
| 3 Label-driven | E-ink labels narrate (each beat starts on a label close-up, then reveals the action) | 4 | 4 | 3 | 3 | 3 | 5 | n/a |
**Chosen: 1 as the spine, with spice from 2 and 3.** Push-through the broken pane (2), a stitch-to-stitch match-whip (2), and e-ink labels as the
recurring device: the DO NOT OPEN label, the TODAY strip and EXHIBIT ACQUIRED (3). Two sets only, so it is buildable in one session.

## Phase C: visual narrative architecture
- **Hook (0–1.5 s):** frame 1 is a bright, close 3/4 shot of MAIN's face, mid-gasp, leaning toward a vitrine. A cyan glow plays on his face, his breath fogs the glass and the "2041" phone
  glows sharp in the foreground. By 1.0 s the camera racks past him and starts pulling back. The question: *what is he staring at?*
- **Primary line:** the famous museum → 3 future exhibits → mystery origin → the sealed case → the break → the shirt with his name → the burn → Thursday is calm → laugh → alarm → the fire at the barrel →
  he runs in → the cut → the paramedics take the shirt → the curator displays it → EXHIBIT ACQUIRED.
- **Secondary line / background / DCU:** NONE (client rule). Background life only where it IS the beat: visitors crowd (famous), visitors evacuate (alarm), strobes, smoke.
- **Escalation:** curiosity → transgression (glass break) → personal horror (his name) → false relief → fire → injury → the cold institutional ending.
- **Reveals:** the shirt inside the case (25.4 s). The name matches his chest (27.6 s). The fire is at the barrel (41.5 s). The stain blooms in the same spot (48.6 s). The label changes (57.5 s).
- **Anticipation threads:** "what's in the sealed case?" 18.6 → 25.4 s. "Will the burn change the future?" 32.8 → 41.5 s (no). The empty case with a blank label (planted 2.2 s, glimpsed again 16 s) → 53.8 s.
  The curator's knowing look (16.0 s) → 51.9 s. The stain position (25.4 s) → 48.6 s.
- **Callbacks:** the stain shape on the exhibit = the stain bloom after the cut (same decal, same UV spot). The fog breath on the glass (frame 1) returns on the final pane, in his reflection.
  The e-ink label style matches across all three labels. The TUE/THU day board on the back-lot wall.
- **Loop ending:** the last frame is a close 3/4 through glass on the displayed shirt, with MAIN's face faintly reflected in the pane, staring (on the stretcher behind the camera). This mirrors frame 1 (face + glass + cyan glow),
  so the loop reads as him staring at an exhibit again.
- **Camera route (one continuous camera):** A-hall vitrine row (phone → newspaper → trophy) → the crate corner → the sealed case corner → push through the broken pane →
  match-whip to MAIN's chest → follow him through the propped side door (a sun flare wipes the lens) → B-back-lot barrel → time-lapse orbit → whip to the door sounder → whip to the barrel fire →
  follow him back in (a smoke wipe) → A-hall corridor end (collapse) → the smoke clears → the stretcher → the empty case → label macro.

## Global build spec
- 1080×1920, 60 fps, Cycles CPU, 96–128 spp + OIDN, adaptive 0.02, light paths 6/3/0, motion blur 0.5. Grade per VI-128 (AgX Medium High Contrast, exposure −0.3 to −0.5).
  style_check must PASS. Preview 540×960 30 fps, 32 spp. Budget ≤120 s/frame (the fire shots are the risk: volume step 0.1, max 2 volume bounces, flames on emissive cards wherever possible).
- **Palette:** Set A has white plaster walls, a pale grey terrazzo floor, teal/cyan vitrine plinths and cyan accent strips, and a big daylight skylight (cool). Warm subjects: mustard tee, gold trophy, OLDER's mustard trousers.
  Set B has a pale painted brick wall (light teal-grey door and trim), warm sun, a blue sky HDRI, a rusty-orange barrel, and cardboard boxes.
- **Caption band:** y = 1050–1400 px (mid-lower). Labels, faces, the stitch and contact points sit above y = 1000 or below y = 1450.
- **Logo:** an in-scene museum banner "DA KRAS FILMS" hung under the skylight in Set A, fully legible 1.95–3.75 s (1.8 s) while the camera pulls back. It is seen again, hazy, at 45–46 s.
- **Allowed text only:** "2041" (phone screen), "DO NOT OPEN UNTIL THURSDAY", "TODAY: TUESDAY" (e-ink strip), "EXHIBIT ACQUIRED", the trophy plaque "CHAMPIONS 2034",
  the newspaper headline "WAR" + a date "2039" (fictional, no masthead brand), the day board "TUE"/"THU", the banner, and the name stitch "SAM". **Flag:** the trophy plaque, newspaper, day board and stitch go beyond the caller's list,
  are brand-free, and are needed for the literal read. The director can strip any of them (fallback: a blank plaque, an e-ink TODAY strip only).
- **Hand contacts (only 4, all palms-under or single-fist):** C1 MAIN palms-under scoop of the folded shirt (Child Of to the right hand, left palm flat under). C2 MAIN fist on the lighter (camera on the right-hand side).
  C3 paramedic gloved fist on the shears + a pinch-free lift with a flat palm under the cloth. C4 OLDER palms-under carry of the display board + a one-fingertip push on the case door. The glass break is an ELBOW (no hand).
  The door is propped open with a wedge (no push). No crossed arms, no hands to the face or body (the injury reaction is a recoil and his eyes going down).

## Beat table (phrase timing from the script rule; f = frame @60 fps)
| # | Start s | End s | Frames | Phrase (VO) | Shown literally | MAIN role / on screen |
|---|---|---|---|---|---|---|
| 1 | 0.30 | 2.15 | 19–129 | A new museum becomes famous | Frame 1: MAIN's face close at the glass, gasping; pull back to a crowded skylit hall, visitors pointing, rope queue | employee in awe · yes |
| 2 | 2.15 | 3.26 | 130–196 | because every exhibit | DA KRAS FILMS banner overhead; a row of vitrines, each pops a staggered cyan neon outline | yes (mid-ground) |
| 3 | 3.26 | 5.11 | 197–307 | is supposedly from the future. | Cyan holographic shimmer sweeps up the cases; the empty case with a blank label is glimpsed at the row's end | yes (soft) |
| 4 | 5.51 | 7.00 | 332–420 | A phone from 2041. | Whip to vitrine 1: a sleek phone, screen wakes "2041", neon outline | MAIN's hand-free lean behind the case, soft · yes |
| 5 | 7.40 | 9.25 | 445–555 | A newspaper describing a war | Track to vitrine 2: a folded newspaper, headline "WAR" inks in letter by letter | no (visitor YOUNG leans in, jaw drop) |
| 6 | 9.25 | 10.36 | 556–622 | that hasn't happened. | Date "2039" glows and outlines; YOUNG's double take | no |
| 7 | 10.76 | 11.87 | 647–712 | A championship trophy | Crane up to vitrine 3: a gold trophy spinning on a turntable, specular glints | no (pure prop insert) |
| 8 | 11.87 | 14.09 | 713–846 | from a game still years away. | Orbit to the plaque "CHAMPIONS 2034", year outline pulses; a visitor's head shake (WOMAN) | no |
| 9 | 14.49 | 15.23 | 871–914 | Nobody knows | MAIN beside an unmarked crate on a dolly, does a big shrug | yes, close |
| 10 | 15.23 | 17.09 | 915–1025 | where the objects come from. | Blank shipping label with a "?"-shaped outline; OLDER curator behind, still, a faint knowing look; the empty case behind him | yes |
| 11 | 17.49 | 18.60 | 1050–1116 | One employee notices | MAIN walking (mocap), stops, double take (head snap) | yes, MCU |
| 12 | 18.60 | 20.08 | 1117–1205 | a locked exhibit labeled: | OTS push to a corner case: frosted glass, chain + brass padlock | yes (shoulder) |
| 13 | 20.08 | 21.93 | 1206–1316 | DO NOT OPEN UNTIL THURSDAY. | Red e-ink label lights word by word with the VO | yes (reflection) |
| 14 | 22.33 | 23.07 | 1341–1384 | It's Tuesday. | E-ink strip "TODAY: TUESDAY" blinks, rack focus to MAIN's narrowing eyes | yes, face |
| 15 | 23.47 | 24.95 | 1409–1497 | He breaks the glass. | Glance L/R, wind-up, elbow strike, the frosted pane shatters outward/down | yes, full action |
| 16 | 25.35 | 27.20 | 1522–1632 | Inside is a blood-covered shirt | Push through the hole: folded mustard tee, small clean red patch lower left, red outline on the patch | no (prop macro) |
| 17 | 27.20 | 29.43 | 1633–1766 | with his name stitched into it. | Pan to "SAM" stitch → match-whip to the SAME stitch on MAIN's chest → tilt up to his horrified face | yes, chest → face |
| 18 | 29.83 | 31.68 | 1791–1901 | Terrified, he steals the shirt | Palms-under scoop, clutches it to his chest, dashes through the propped side door (a sun flare wipes) | yes, full |
| 19 | 31.68 | 32.79 | 1902–1967 | and burns it. | Back-lot: drops the shirt in the barrel, lighter flick, drops it, flames whoomph up; day board reads "TUE" | yes |
| 20 | 33.19 | 33.93 | 1992–2036 | Thursday arrives. | Time-lapse: shadows and clouds sweep (stays bright), barrel smoke dies, day board flips TUE→WED→THU | MAIN steps back out of the door · yes |
| 21 | 34.33 | 35.07 | 2061–2104 | Nothing happens. | MAIN looks around a calm yard, cold barrel, a single ash flake drifts | yes, MS |
| 22 | 35.47 | 36.21 | 2129–2173 | He laughs, | Head back, big caricature laugh, open palms | yes, low hero angle |
| 23 | 36.21 | 38.06 | 2174–2284 | convinced he changed the future. | Points at the barrel, smug fist pump (no contact), struts | yes |
| 24 | 38.46 | 39.94 | 2309–2397 | Then alarms suddenly erupt | Wall sounder by the door rattles, red strobe flashes; his laugh freezes, head snaps | yes |
| 25 | 39.94 | 41.06 | 2398–2463 | inside the museum. | Through the door's glass panel: strobes flashing, visitors' backs hurrying inside | yes (fg, soft) |
| 26 | 41.46 | 42.57 | 2488–2554 | A fire starts | Whip back to the barrel: flames burst up out of the ash | yes, recoils, arm up shielding (no contact) |
| 27 | 42.57 | 44.42 | 2555–2665 | where he burned the shirt. | A ghost outline of the shirt glows in the flames (VI-130); fire climbs the boxes to the wall vent, smoke curls in | yes |
| 28 | 44.82 | 47.04 | 2690–2822 | He runs back inside to help. | MAIN sprints into the smoke door (smoke wipe); inside, orange glow + strobes, he waves visitors toward the bright exit | yes, follow |
| 29 | 47.44 | 48.55 | 2847–2913 | A collapsing display | A tall glass display tower tips toward him; he turns | yes |
| 30 | 48.55 | 49.66 | 2914–2980 | cuts him badly. | A glass edge sweeps past his lower-left side, shatter; he staggers to one knee; the red patch blooms on his tee = the exhibit shape | yes, close |
| 31 | 50.06 | 51.91 | 3005–3115 | When paramedics remove his shirt, | Smoke clears to a bright calm hall: MAIN on the stretcher, foil blanket; blue-gloved hands snip the tee with shears and draw it out | yes |
| 32 | 51.91 | 53.77 | 3116–3226 | a curator quietly places it | OLDER carries the shirt laid on a display board (palms under), calm, a slight smile | MAIN in bg, soft · yes |
| 33 | 53.77 | 55.62 | 3227–3337 | inside an empty glass case. | Slides the board into the empty case planted at 2.2 s, fingertip closes the door | no (bg blur) |
| 34 | 56.02 | 57.50 | 3362–3450 | The label automatically changes: | Macro on the blank e-ink label, it flickers and refreshes by itself | no |
| 35 | 57.50 | 58.24 | 3451–3494 | EXHIBIT ACQUIRED. | "EXHIBIT ACQUIRED" snaps in, cyan outline; the shirt behind the glass | MAIN's face reflected in the pane · yes |
| tail | 58.24 | 59.50 | 3495–3570 | (silence) | Slow drift that ends on a framing matching frame 1 (face + glass), for the loop | reflection · yes |

**MAIN screen share:** visible in ≈ 44 of 59.5 s (≈74%), clearly readable in ≈ 38 s (64%). He is the lead (the script's "he").
OLDER ≈ 6 s (planted 15.2–17.1, ending 51.9–55.6). Visitors (YOUNG/WOMAN/SECOND, optional) ≈ 10 s, only in beats 1–8 and 25/28.

## Camera framing per ~1 s (one camera, never still >0.5 s; new framing every 0.6–0.9 s)
| s | Framing / move |
|---|---|
| 0–1 | Close 3/4 MAIN face (left third) + the "2041" vitrine edge sharp in the foreground; drift-in 3 cm, breath fog on the glass |
| 1–2 | Rack focus off him; dolly back + rise, the hall opens (visitors at mid-depth, rope queue) |
| 2–3 | Continue pull-back/tilt up: the DA KRAS FILMS banner top-centre (y ≈ 300–520) under the skylight; vitrine row below |
| 3–4 | Banner still legible (to 3.75), tilt down along the row; neon outlines stagger along the cases |
| 4–5 | Lateral truck along the row, shimmer sweep; the empty case + blank label at the row's end (plant) |
| 5–6 | Whip pan right (motion blur) onto vitrine 1 |
| 6–7 | Macro push on the phone, screen "2041", MAIN soft behind the glass, leaning |
| 7–8 | Lateral slide to vitrine 2, the newspaper at a high 3/4 |
| 8–9 | Push in on the headline inking "WAR" |
| 9–10 | Rack to the date "2039"; YOUNG's face soft in the bg, double take |
| 10–11 | Crane up the tall vitrine 3 |
| 11–12 | Trophy hero, low angle, spinning, glints |
| 12–13 | Orbit 30° around to the plaque |
| 13–14 | Plaque CU "CHAMPIONS 2034", WOMAN's head shake soft in the bg |
| 14–15 | Drop-and-swing to the crate corner, MAIN MS, shrug peak |
| 15–16 | Push toward the blank crate label, "?" outline |
| 16–17 | Rack to the bg: OLDER curator still, knowing look; the empty case behind him |
| 17–18 | Follow-truck with MAIN walking (MS, profile) |
| 18–19 | He stops; double-take snap; camera swings over his shoulder |
| 19–20 | OTS push to the frosted case, the chain/padlock |
| 20–21 | Label CU (upper half of the frame), words light up |
| 21–22 | Slow arc across the label, his face reflected in the frosted glass |
| 22–23 | Tilt down to the "TODAY: TUESDAY" strip, rack to his eyes (MCU) |
| 23–24 | Pull back to a medium full shot at a low 45° front-left: glance L/R, wind-up |
| 24–25 | Elbow strike, the shatter fan (camera tilts with the shards), a small shake |
| 25–26 | Push through the hole in the pane (frame edge clear of shards) into the case |
| 26–27 | Macro top-down 3/4 on the folded tee, stain outline |
| 27–28 | Pan to the "SAM" stitch, then a fast whip right (blur) |
| 28–29 | Match-frame: the same stitch on MAIN's chest; tilt up to his horrified face (MCU) |
| 29–30 | Pull back to MS as he scoops the shirt |
| 30–31 | Whip-follow as he spins to the side door (handheld-feel trail) |
| 31–32 | Through the propped door: a sun flare wipes the lens → Set B, wide-ish MS, barrel + day board "TUE" |
| 32–33 | Low angle on the barrel rim: shirt drops, lighter flick, flame burst toward the lens |
| 33–34 | Rise + slow orbit; time-lapse shadows sweep across the wall, day board flips to THU |
| 34–35 | Settle into MS of MAIN by the cold barrel, slow push, ash flake |
| 35–36 | Low hero angle push-in, laugh peak |
| 36–37 | Arc left as he points at the barrel |
| 37–38 | Pull back with his strut, the fist pump |
| 38–39 | Whip to the door: wall sounder + strobe CU (upper frame) |
| 39–40 | Rack to MAIN's frozen face in the fg |
| 40–41 | Push toward the door's glass panel: strobes and visitors' backs inside |
| 41–42 | Whip back to the barrel: flame burst (the brightest moment) |
| 42–43 | Tilt up the flames; the ghost shirt outline glows in the fire |
| 43–44 | Follow the fire up the boxes to the vent; smoke curling in; MAIN shielding in the fg |
| 44–45 | MAIN sprints past the lens into the door; smoke wipe |
| 45–46 | Inside Set A, hazy: the banner soft in the bg, strobes, orange glow from the corridor |
| 46–47 | Tracking MS: he waves visitors out toward the bright entrance |
| 47–48 | Low angle: the display tower tips into frame top-left |
| 48–49 | Close 3/4 on his left side: the glass edge passes, shatter, stagger |
| 49–50 | Drop with him to one knee; tilt to the blooming red patch, then his face |
| 50–51 | Smoke wipe clears → bright calm hall, MS: MAIN on the stretcher, foil blanket |
| 51–52 | Insert: gloved hands, shears snip the hem; the tee is drawn out from under the blanket (hands only) |
| 52–53 | Follow the cloth to the display board; OLDER's hands slide in, palms under |
| 53–54 | Track with OLDER (MS, profile) walking with the board, MAIN soft behind |
| 54–55 | The empty case: he slides the board in; slow push |
| 55–56 | Fingertip closes the door; tilt down to the blank label |
| 56–57 | Label macro: flicker refresh |
| 57–58 | "EXHIBIT ACQUIRED" snaps in, cyan outline; the shirt sharp behind |
| 58–59.5 | Slow arc up to a close 3/4 through glass on the shirt, MAIN's face reflected faintly (mirrors frame 1), breath-fog echo; ends moving |

## Phase D: shot plan (17 fields, compact)
### Shot 1 · 0.00–5.11 s (f1–307) · Famous museum
1 S1 · 2 0–5.11 · 3 "A new museum becomes famous because every exhibit is supposedly from the future." · 4 MAIN's face at the glass → reveal of the crowded hall, banner, vitrine row with staggered outlines ·
5 MAIN: awe, mouth open (0–0.8), a small smile (0.8–1.4); visitors: point, lean in, nudge-free (no contact) · 6 none · 7 3–6 visitors (cast rigs, simple loops, DOF-soft) or the fallback (rope queue + DOF silhouettes) ·
8 skylight sun shafts, cyan accent strips pulse once on "future" · 9 close 3/4 → wide high · 10 dolly back + crane up + tilt · 11 face → banner → row · 12 a hook face mid-action, a reveal of scale, a logo inside the move ·
13 continuous truck into the whip of Shot 2 · 14 f1 soft glass-fog breath (MAIN, visible); f60 crowd murmur bed (visible visitors, low); f150–190 ×5 soft "tink" outline pops (one per case); f240 shimmer whoosh on the sweep ·
15 MAIN, visitors, Set A, banner, 6 vitrines (incl. the empty case) · 16 MAIN idle-lean mocap, no hand on the glass (hands at his sides, 10 cm off the glass) · 17 the empty case at the row's end with a blank label; daylight constant.

### Shot 2 · 5.11–10.56 s (f308–633) · Phone + newspaper
1 S2 · 2 5.11–10.56 · 3 "A phone from 2041. A newspaper describing a war that hasn't happened." · 4 the phone screen wakes "2041"; the newspaper headline inks in; the date glows ·
5 MAIN behind case 1 leans, eyebrows up; YOUNG double take at case 2 · 6 none · 7 YOUNG only (or the fallback: no visitor, a glass reflection) · 8 a cool screen glow on the glass · 9 macro 3/4 → high 3/4 · 10 whip pan, push, lateral slide, rack ·
11 the screen, then the headline, then the date · 12 one picture per phrase, text appearing · 13 crane up into Shot 3 · 14 f320 whoosh (whip); f345 phone wake "blip" from the phone (visible, low); f460 soft pen-scratch ink tick ×3 on the letters inking; f590 outline pop ·
15 phone (procedural), newspaper (procedural card + texture), 2 vitrines · 16 headline letter reveal by an animated mask, 8 frames per letter · 17 phone screen-on stays lit to the end of the film (continuity).

### Shot 3 · 10.56–14.29 s (f634–857) · Trophy
1 S3 · 2 10.56–14.29 · 3 "A championship trophy from a game still years away." · 4 the trophy spins on a turntable; plaque "CHAMPIONS 2034" outlines · 5 WOMAN head shake, soft (optional) · 6 none · 7 WOMAN · 8 caustic glints on the floor ·
9 low hero → plaque CU · 10 crane up, 30° orbit · 11 trophy → year · 12 specular movement, scale · 13 drop-swing to the crate corner · 14 f650 crane whoosh; f660 turntable hum (visible motor base, very low); f760 outline pop ·
15 trophy (Sketchfab CC0 "trophy cup" or a procedural lathe), turntable plinth · 16 turntable 0.25 rev/s · 17 gold reads warm against the teal plinth.

### Shot 4 · 14.29–17.29 s (f858–1037) · Nobody knows
1 S4 · 2 14.29–17.29 · 3 "Nobody knows where the objects come from." · 4 MAIN shrug by the unmarked crate; blank label with a "?" outline · 5 MAIN exaggerated shrug (1.3×), brows up; OLDER still, a 2-frame eye-glint, faint smile ·
6 none · 7 OLDER planted · 8 dust motes in the light · 9 MS → label CU → rack to OLDER · 10 push, rack · 11 shrug → label → curator · 12 a planted mystery figure · 13 follow-truck with MAIN walking · 14 f880 cloth rustle (shrug); f950 outline pop on the label ·
15 crate + dolly (Poly Haven / Quaternius crate), OLDER · 16 no contacts; OLDER hands apart at his sides · 17 OLDER at the empty case's side; the same cardigan/glasses at the end.

### Shot 5 · 17.29–23.27 s (f1038–1396) · The locked exhibit, Tuesday
1 S5 · 2 17.29–23.27 · 3 "One employee notices a locked exhibit labeled: DO NOT OPEN UNTIL THURSDAY. It's Tuesday." · 4 walk → double take → sealed frosted case with chain + padlock → red e-ink label lights word by word → "TODAY: TUESDAY" strip ·
5 double-take snap (0.2 s), eyes widen, then narrow (temptation), a tiny lip bite at 22.8 · 6 none · 7 none · 8 the label glow pulses · 9 MS profile → OTS → label CU (upper frame) → strip CU → MCU eyes · 10 truck, swing, push, arc, tilt + rack ·
11 the label always above the caption band · 12 text reveal synced to the VO, a temptation face · 13 pull back to the strike set-up · 14 footsteps on terrazzo (slides) f1040–1100 synced to the foot plants; f1110 head-turn cloth flick; f1210/1235/1260/1290 e-ink "tick" per word; f1345 strip blink tick ·
15 sealed case, chain, padlock, e-ink labels · 16 walk mocap with foot locking; the double take as an additive head key · 17 the case sits in the hall's corner, 3 m from the side door (needed for Shot 7).

### Shot 6 · 23.27–25.15 s (f1397–1509) · Breaks the glass
1 S6 · 2 23.27–25.15 · 3 "He breaks the glass." · 4 glance L/R, elbow wind-up, strike, the pane shatters outward and down · 5 jaw set, wince on impact · 6 none · 7 none · 8 shard sparkle · 9 medium full, low 45° front-left (his strike side away from the lens) ·
10 a small push + 4-frame shake on impact · 11 elbow → shards · 12 an anticipation beat, then release · 13 push through the hole · 14 f1415 / f1435 cloth whisks (glances); f1462 elbow impact + glass shatter (pane, visible); f1475–1500 shard tinkles on the floor (3–4 hits) ·
15 a pre-fractured pane (Cell Fracture, ~80 shards, rigid-body baked) · 16 elbow contact at f1462 exactly on the pane surface; shards fly away from his body; no hand on the glass · 17 he is unhurt here; the pane hole is big enough for the camera.

### Shot 7 · 25.15–29.63 s (f1510–1778) · The shirt with his name
1 S7 · 2 25.15–29.63 · 3 "Inside is a blood-covered shirt with his name stitched into it." · 4 folded mustard tee, small clean red patch (lower left), red outline; pan to the "SAM" stitch; match-whip to MAIN's chest stitch; tilt to his face ·
5 horror: eyes huge, mouth drop, a recoil of the head (1.3× peak, 18 frames) · 6 none · 7 none · 8 floating dust in the case light · 9 macro top-down 3/4 → stitch CU → chest CU → MCU · 10 push-through, pan, whip, tilt ·
11 patch → stitch → stitch → face · 12 the match-whip makes the twist visible (VI-141) · 13 pull back as he scoops · 14 f1515 a soft air "hush" as the camera passes the pane (camera move); f1560 outline pop on the patch; f1650 pop on the stitch; f1680 whoosh (whip); f1730 a sharp cloth flinch (his recoil) ·
15 the folded tee prop (MAIN's tee material, folded mesh), a stain decal, a stitch decal · 16 the stain decal and the chest stitch use the SAME texture as the worn tee · 17 the stain is lower-left torso (when worn) = where the cut lands in Shot 12.

### Shot 8 · 29.63–32.99 s (f1779–1980) · Steals and burns it
1 S8 · 2 29.63–32.99 · 3 "Terrified, he steals the shirt and burns it." · 4 palms-under scoop, clutch to his chest, dash through the propped door → back-lot → drop into the barrel, lighter flick, drop, flame burst ·
5 panicked breathing, eyes darting; at the burn, a grim jaw · 6 none · 7 none · 8 sun, a light breeze in a paper scrap by the boxes · 9 MS → whip-follow → MS outside → low barrel-rim angle · 10 whip, follow, flare wipe, drop to low ·
11 hands with the shirt (clean palms-under, camera on the right side) → flame · 12 urgency, a fire burst · 13 time-lapse orbit · 14 f1800 cloth grab (shirt lift); f1830–1880 running footsteps (slides, 6 plants); f1885 flare whoosh (camera through the door); f1915 cloth drop into the barrel (soft thump); f1930 lighter flick (visible lighter); f1945 flame whoomph (barrel) ·
15 Set B: barrel, day board "TUE", door wedge, boxes, a plain chrome lighter · 16 C1 and C2 contacts; the lighter is Child Of the right hand; the shirt is Child Of the right hand with the left palm flat under, released at f1915 · 17 the door stays wedged open; the barrel is 2 m from the door, against the wall beside the boxes and the vent.

### Shot 9 · 32.99–38.26 s (f1981–2296) · Thursday, nothing, laugh
1 S9 · 2 32.99–38.26 · 3 "Thursday arrives. Nothing happens. He laughs, convinced he changed the future." · 4 time-lapse shadow/cloud sweep (kept bright; no night), smoke dies, day board flips TUE→WED→THU; MAIN steps out of the door, looks around, laughs, points at the barrel, fist pump, struts ·
5 wary → relieved exhale → big caricature laugh (head back, 1.4×) → smug grin · 6 none · 7 none · 8 clouds race, ash flake · 9 orbit wide-MS → MS push → low hero → arc · 10 continuous orbit, push, arc, pull · 11 day board → MAIN · 12 a time device, then a caricature peak ·
13 whip to the sounder · 14 f2000 / f2015 / f2030 day-board flip clacks ×3 (visible); f2045–2075 footsteps (him exiting the door); f2130 laugh breath is VO-free (MAIN's laugh voice, low, visible mouth); f2200 cloth swish (point); f2240 fist-pump whoosh, soft ·
15 Set B · 16 laugh mocap (or keyed), arms open palms up, no clapping (no hand-hand contact) · 17 MAIN is wearing an identical, unstained uniform tee with the "SAM" stitch.

### Shot 10 · 38.26–44.62 s (f2297–2677) · Alarm, fire at the barrel
1 S10 · 2 38.26–44.62 · 3 "Then alarms suddenly erupt inside the museum. A fire starts where he burned the shirt." · 4 wall sounder rattles + strobe; visitors' backs hurrying inside, seen through the door glass; whip to the barrel, flames burst, a ghost shirt outline in the flames, fire climbs the boxes to the vent, smoke enters ·
5 the laugh freezes mid-grin → dread; he recoils, forearm up (not touching his face) · 6 none · 7 visitors' backs through the glass (optional) · 8 red strobe spill on the brick, embers · 9 sounder CU → MAIN fg rack → door panel → barrel → tilt up the fire · 10 whip, rack, push, whip, tilt ·
11 sounder → fire → shirt ghost · 12 dread + the brightest event, a ghost reveal (VI-130) · 13 MAIN sprints into the door, smoke wipe · 14 f2310 alarm sounder ring (visible sounder, ducked under the VO); f2312 strobe has no sound; f2490 flame burst whoomph; f2500–2660 fire crackle bed (low); f2560 soft shimmer on the ghost outline; f2610 box flare-up puff ·
15 sounder + strobe units, fire (procedural volume + emissive cards), smoke volume · 16 fire stays daylight-readable; brightness up, not dark · 17 the alarm continues under 44–50 s at −18 dB.

### Shot 11 · 44.62–47.24 s (f2678–2834) · Runs back inside
1 S11 · 2 44.62–47.24 · 3 "He runs back inside to help." · 4 MAIN sprints past the lens through the door (smoke wipe); inside, an orange glow from the corridor, strobes, he waves visitors toward the bright entrance · 5 determined, brow down, an urgent wave ·
6 none · 7 visitors exit in the bg (backs, DOF), reinforcing "help" · 8 haze, strobes, the banner soft · 9 tracking MS · 10 follow through the smoke wipe · 11 MAIN · 12 motion, heroism · 13 the low angle catches the tipping tower · 14 f2690–2760 running footsteps; f2700 smoke-wipe whoosh (camera); f2790 cloth swish (wave) ·
15 Set A hazed, corridor glow · 16 the wave is open-palmed, arm forward (not flung sideways) · 17 the hall layout matches Shot 1.

### Shot 12 · 47.24–49.86 s (f2835–2992) · The collapsing display cuts him
1 S12 · 2 47.24–49.86 · 3 "A collapsing display cuts him badly." · 4 a tall glass display tower tips; a glass edge sweeps past his lower-left side; shatter; he staggers to one knee; the red patch blooms on his tee in the exhibit shape · 5 a turn of alarm → a pain wince (1.3×) → his eyes go down to the patch, shock ·
6 none · 7 none · 8 shards, haze · 9 low angle → close 3/4 on the left side → tilt patch → face · 10 low push, drop with him · 11 tower → side → patch → face · 12 an impact, the callback reveal of the stain · 13 a smoke wipe clears to the stretcher · 14 f2850 tower creak (visible tower); f2900 crash + glass shatter; f2915 cloth tear-swish (glass edge passes the tee); f2950 knee hits the floor (thud) ·
15 a display tower (glass shelves, Sketchfab CC-BY "display shelf"/procedural), shards · 16 the glass edge never intersects his body: it passes 2 cm clear and the stain decal blooms (a mask animated over 30 frames); no hand to the wound · 17 the stain decal = Shot 7's decal, same spot.

### Shot 13 · 49.86–51.91 s (f2993–3115) · Paramedics remove his shirt
1 S13 · 2 49.86–51.91 · 3 "When paramedics remove his shirt," · 4 bright calm hall; MAIN seated on the stretcher, foil blanket over his shoulders; blue-gloved hands snip the tee hem with shears and draw the cut tee out from under the blanket ·
5 MAIN dazed, a slow blink, breathing · 6 none · 7 paramedics = gloved forearms in teal sleeves entering frame (hands-only), or SECOND in a teal overlay with his back to camera · 8 the haze settles, the strobe off · 9 MS → hands insert (lower third clear of captions: keep the action at y > 1450 or < 1000; here upper) · 10 a slow push, then an insert push ·
11 shears → cloth · 12 a new state (calm), a literal action · 13 follow the cloth to the board · 14 f3000 smoke-clear whoosh (camera); f3040 shears snip ×2 (visible); f3070 cloth slide; f3090 foil crinkle ·
15 stretcher (Sketchfab CC-BY "stretcher"/procedural), foil blanket (shrink-wrap cloth, baked), shears, glove hands · 16 C3: shears Child Of the fist; the tee is drawn by a flat palm under it (no pinch); the blanket hides his torso (no bare skin, no wound) · 17 the drawn-out tee shows the stain + stitch.

### Shot 14 · 51.91–55.82 s (f3116–3349) · The curator places it in the empty case
1 S14 · 2 51.91–55.82 · 3 "a curator quietly places it inside an empty glass case." · 4 OLDER carries the shirt laid flat on a display board (palms under), walks calmly, slides it into the empty case (planted at 2.2 s), fingertip closes the glass door ·
5 OLDER serene, a faint smile, a slight nod (quietly) · 6 none · 7 MAIN soft in the bg on the stretcher · 8 the cyan case light flicks on as the door closes · 9 MS profile track → case push → door CU · 10 track, push, tilt · 11 board → case → label ·
12 the planted payoff (the empty case + the curator) · 13 tilt to the label · 14 f3130 cloth settle on the board; f3150–3260 soft loafer footsteps (6); f3290 board slides on glass (soft scrape); f3330 glass door click (visible); f3335 case light hum-on tick ·
15 OLDER, the empty case, the display board · 16 C4: the board is Child Of both palms (flat under); the fingertip contact on the door at f3325, 1 frame early, no penetration · 17 the shirt on the board is the cut tee (a small slit at the hem), the stain up.

### Shot 15 · 55.82–59.50 s (f3350–3570) · EXHIBIT ACQUIRED + loop
1 S15 · 2 55.82–59.50 · 3 "The label automatically changes: EXHIBIT ACQUIRED." · 4 the blank e-ink label flickers and refreshes to "EXHIBIT ACQUIRED", cyan outline; the shirt behind the glass; MAIN's face reflected in the pane ·
5 MAIN (reflection) stares, still-living eyes (blinks) · 6 none · 7 none · 8 the label refresh flicker · 9 label macro (upper half) → close 3/4 through the glass · 10 slow push, arc up · 11 label → shirt → reflection · 12 the twist landing + a loop match to frame 1 · 13 loop to frame 1 ·
14 f3370 e-ink refresh flicker tick ×2 (visible label); f3455 crisp "tick" as the text snaps (label); the tail is quiet, the alarm gone · 15 e-ink label, the case, the shirt, the reflection (MAIN on the stretcher, mirrored only by glass reflection, NOT mirrored text) ·
16 the reflection via a real glass pane (Fresnel), MAIN placed behind the camera; keep the label text un-mirrored (it's on the front) · 17 the last frame is bright, moving and readable (no dim ending).

## Phase E: audit
### Pass 1 (as a first-time viewer on a phone)
| Test | Result | Reason |
|---|---|---|
| MUTE | PASS | the labels, stitch match and fire carry the story without sound |
| CLARITY | FAIL | beats 5–8: 4–6 visitors in the frame competed with the newspaper/trophy reads |
| PREDICTABILITY | PASS | the stitch match and the stain bloom are surprises |
| CONTINUITY | FAIL | the Thursday time-lapse went through night (a dark frame); it was unclear why the barrel could reignite |
| PERFORMANCE | PASS | caricature peaks on the double take, horror, laugh, wince |
| PAYOFF | PASS | the sealed case, the burn and the empty case all resolve |
| REWATCH | PASS | the empty case visible at 4.5 s; the curator's look at 16 s; the stain spot = the cut spot; the phone stays lit |
| PRODUCTION | FAIL | the shirt pulled over his head by paramedics = cloth sim + a 4-hand contact; the steal + door + burn in 3.2 s needed a door push |
| ORIGINALITY | PASS | the e-ink label device + the stitch match-whip are our own |
| NEG | FAIL | "Nothing happens" (34.3–35.1) planned as a held static wide |
| Fault gates | FAIL | the plaque and newspaper text beyond the allowed list was not flagged; the hand-to-wound reaction was a contact risk |

### Fixes
1. Visitors cut to ≤1 per vitrine beat (YOUNG at case 2, WOMAN at case 3), DOF-soft, reactions only on the phrase end.
2. The time-lapse is a shadow/cloud sweep in daylight only; the smoke dies; the day board flips (TUE→WED→THU). The reignite reads as "the ash wakes up" + the ghost shirt outline (it's the story's supernatural beat, no physics claim).
3. The paramedics cut with shears (real EMS practice) and draw the tee out from under the foil blanket; hands-only fallback. The door is wedged open; the barrel is 2 m outside.
4. "Nothing happens" gets a slow push, drifting clouds, an ash flake, and MAIN's head turns (3 reframes in 0.75 s).
5. The extra text is flagged in the global spec with fallbacks; the injury reaction is eyes-down + a stagger, with no hand to his body.

### Pass 2
| Test | Result |
|---|---|
| MUTE | PASS |
| CLARITY | PASS (one subject per phrase; the key action is above the caption band) |
| PREDICTABILITY | PASS |
| CONTINUITY | PASS (bright day throughout; identical uniform tees; the stain spot locked; the hall layout reused) |
| PERFORMANCE | PASS |
| PAYOFF | PASS |
| REWATCH | PASS (4 details listed above) |
| PRODUCTION | PASS with risks (below) |
| ORIGINALITY | PASS |
| NEG | PASS (no framing still >0.5 s; outline on every named object: phone, newspaper/war, trophy, label, shirt, name, display, label) |
| Fault gates | PASS (4 clean contacts; logo 1.8 s; SFX all from visible sources; no gore; frame 1 bright face mid-action) |
| MAIN rule | PASS (lead, ≈74% on screen) |

## Production notes for the build session
### Sets / props (free first; verify each licence and record it in CREDITS.md)
| Item | Source suggestion | Notes |
|---|---|---|
| Hall shell, skylight, terrazzo floor | procedural walls + Poly Haven textures (search "terrazzo", "plaster"; e.g. `painted_plaster_wall`) | white walls, cyan accent strips, ≥25 props (benches, stanchions, wall frames, plants) |
| Interior light | Poly Haven HDRI (search "museum"/bright interior) + a sun through the skylight | cool teal fill, warm key on subjects |
| Vitrines ×7 (incl. the sealed + empty) | Sketchfab CC0/CC-BY "museum display case"/"vitrine"; fallback: modelled plinth + bevelled glass + brass trim | the sealed case gets frosted glass + chain + padlock (Sketchfab CC0 "padlock") |
| Phone | procedural (rounded slab, curved glass, emissive "2041" screen) | no brand |
| Newspaper | procedural folded card + generated texture ("WAR", "2039", lorem columns) | fictional |
| Trophy | Sketchfab CC0 "trophy cup" or a procedural lathe (Screw modifier), gold PBR | plaque "CHAMPIONS 2034" |
| Crate + dolly | Poly Haven wooden crate model / Quaternius CC0 crate; Sketchfab CC0 "hand truck" | blank label |
| Folded tee (exhibit + carried) | Sketchfab CC-BY "folded t-shirt", retextured with MAIN's tee material + stain + stitch decals | one prop, three states: clean exhibit, cut, displayed |
| Display tower | Sketchfab CC-BY "glass display shelf" or procedural | pre-fractured glass |
| Fire alarm sounder + strobes | procedural (red box, white lens) | strobe emission 1.5 Hz |
| Stretcher, foil blanket, shears | Sketchfab CC-BY "stretcher"/"gurney"; foil = a baked cloth sheet; shears procedural | blue nitrile glove material |
| Banner | procedural cloth plane (gentle sway, shape key) with the DA KRAS FILMS logo | legible 1.95–3.75 s |
| Back-lot (Set B) | Poly Haven brick/painted wall textures (e.g. `red_brick_03`, painted over in a light teal-grey), concrete ground; HDRI `kloofendal_48d_partly_cloudy_puresky` (verify) | bright sun, steel door, a wall vent, the day board |
| Burn barrel | Sketchfab CC0 "oil drum"/"burn barrel", rusty-orange PBR, punched vent holes | ash shape key |
| Cardboard boxes | Poly Haven "cardboard box" models (verify) / Quaternius CC0 | stacked against the wall by the vent |
| Fire / smoke | procedural: emissive flame cards + a low-density Principled Volume with noise; no Mantaflow | daylight-bright, budget-safe |
| Glass shatter | Cell Fracture add-on, rigid body baked | ~80 shards per pane |
### Characters
MAIN (rig: claude/c27-fortyfruit-v201 + the hair/skin fix from c32). The uniform = his own mustard tee + a "SAM" stitch decal (left chest) + a stain decal (lower left, mask-animated in Shot 12 only).
OLDER (cast_nl, curator). Paramedics: glove-hand rig (forearm + hand, teal sleeve) or SECOND with a teal overlay (back to camera). Visitors YOUNG/WOMAN optional (fallback: none).
No Tripo credits needed.
### Risky shots → fallbacks
- Shot 10 fire render time: if >120 s/f, swap the volume for emissive cards + a smoke sprite sheet on planes, and shrink the barrel flame.
- Shot 12 the tower tip: if contact/clipping fails, the tower falls behind him and one glass panel slides past in the fg; he flinches, and the stain still blooms.
- Shot 13 the shirt draw: fallback is the cut tee already lying on the stretcher tray, a gloved hand dropping the shears beside it (VO still literal enough: "remove").
- Shot 15 the reflection: if it reads as a ghost, drop it and end on the label + shirt with a slow arc (the loop still matches frame 1's glass/glow).
### SFX workflow
Per-action SFX at the listed frames (C27 workflow), visible sources only, ducked −12 to −18 dB under the VO. Total ≈ 70 cues. No music stings, no heartbeat, no clock.
