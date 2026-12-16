# The Real Bear Behind Winnie The Pooh (C28): Final Animation Production Plan (FAST)
No VO yet. Timed at 2.5 words/s + 0.5 s per sentence break, 60 fps, frame 1 start (frame = round(t×60)+1).
141 words → 56.4 s + 9 breaks (4.5 s) = 60.9 s, + 1.5 s logo tail = **62.4 s, f1–3744**. Plan v1 (fast, 20-min cap) · Status: **AUDITED (pass 2)**.
Folder: `blender/RealWinnie_v101/` · DCU: **not used (on hold)** · Side gags: **none** · IP: real black bear + plain generic teddy, NO Disney Pooh design (no red shirt, no cartoon bear, no honey pot).

## Timing table (copy to `blender/RealWinnie_v101/TIMING.md`)
| # | Sentence (first words) | Words | VO s | VO frames | Shot range (incl. following break) |
|---|---|---|---|---|---|
| 1 | A hunter shot a bear… | 14 | 0.0–5.6 | 1–336 | **Sh1 f1–366** |
| 2 | Feeling guilty, he took… | 15 | 6.1–12.1 | 367–726 | **Sh2 f367–756** |
| 3 | The cub was eventually sold… | 21 | 12.6–21.0 | 757–1260 | **Sh3 f757–1290** |
| 4 | But when the soldiers… | 14 | 21.5–27.1 | 1291–1626 | **Sh4 f1291–1656** |
| 5 | So he left her at a zoo… | 18 | 27.6–34.8 | 1657–2088 | **Sh5 f1657–2118** |
| 6 | Children could even get… | 11 | 35.3–39.7 | 2119–2382 | **Sh6 f2119–2412** |
| 7 | One of those children… | 9 | 40.2–43.8 | 2413–2628 | **Sh7 f2413–2658** |
| 8 | He became so fascinated… | 15 | 44.3–50.3 | 2659–3018 | **Sh8 f2659–3048** |
| 9 | Then his father began… | 11 | 50.8–55.2 | 3049–3312 | **Sh9 f3049–3342** |
| 10 | And that real zoo animal… | 13 | 55.7–60.9 | 3343–3654 | **Sh10 f3343–3744** (logo f3600–3744 = 2.4 s) |

## Phase A: research & comprehension
**Facts (checked):**
- In Aug 1914 Lt. Harry Colebourn, a Canadian army veterinarian (34th Fort Garry Horse, attached to the 2nd Canadian Infantry Brigade), bought a female black bear cub for **$20** at **White River, Ontario** railway station from a trapper/hunter who had killed her mother. He named her **Winnie** after his home town **Winnipeg**; she became the brigade's mascot. [Wikipedia: Winnie (bear)](https://en.wikipedia.org/wiki/Winnie_(bear)), [Canadian Encyclopedia](https://www.thecanadianencyclopedia.ca/en/article/winnie-the-bear)
- She sailed with the troops to England (Salisbury Plain training). In **Dec 1914**, before the unit went to the front in **France**, he left her at **London Zoo** (first as a loan, later donated). [Wikipedia](https://en.wikipedia.org/wiki/Winnie_(bear))
- She was famously gentle; keepers let children into her enclosure and **ride on her back**. Christopher Robin Milne visited her; he renamed his teddy (originally "**Edward**", bought 1921) "Winnie". His father **A. A. Milne** published *Winnie-the-Pooh* in **1926**. [Wikipedia: Christopher Robin Milne](https://en.wikipedia.org/wiki/Christopher_Robin_Milne), [Wikipedia: Winnie-the-Pooh](https://en.wikipedia.org/wiki/Winnie-the-Pooh)
- **Accuracy rules for the build:** soldier uniform = 1914 Canadian khaki with a **peaked service cap** (NO Brodie steel helmet, introduced 1916). Station sign "WHITE RIVER". Brass collar tag "WINNIE". Teddy tag shows "Edward" crossed out → "Winnie". Father's era = 1920s (Benny Walsh navy suit). The VO names nobody but Christopher, so no other on-screen names.
- **Season note:** the purchase was in August (summer platform, no snow). The client asked for a snowy forest for the shooting, which is undated. We stage it as an **early-spring northern pine forest with lying snow**, which fits a cub of a few months (cubs leave the den around April). Bright sunny daylight, not dusk (HQ v2 rule).
- **Ship beat:** the dock is an English port with a troopship bound for France. "Couldn't go" = left on the dock; the handover to the keeper is shown at the zoo gate (Sh5). That matches the record and the client's beats.

**Needed.** Characters: hunter = **Harold Pickett** (coat recolour dark red-brown + fur hat overlay, rifle prop); soldier = **Leo Hartley** (khaki recolour + service cap overlay); zookeeper = **Adam Shah** (bottle-green recolour + keeper's peaked cap); father = **Benny Walsh suit**. Animals: ONE free Sketchfab animated black bear (needs walk + idle + sit/head-turn; Sketchfab search "black bear animated" CC-BY/CC0, credit in CREDITS.md); cub = scaled copy (0.35×, head-scaled 1.15× if rig allows). Child/boy: ONE free child asset (Sketchfab CC "boy 1920s"/"child rigged"); **staged without visible face** (back / three-quarter back), flag. Props (free): rifle, plain teddy bear (no clothes), pine trees + snow (Poly Haven snow textures, Sketchfab conifers), log, steam locomotive or carriage side + platform bench + sign, troopship hull section + gangway + bollard, zoo railing + stone wall + gate + painted sign, bed + pillow, desk + green-shade banker's lamp + fountain pen + paper stack, leash/rope (curve), coins/$20 banknote, newspaper-free.
**Emotional beats:** shock (shot) → tenderness (cub) → joy (soldier + mascot) → separation (dock) → delight (zoo fame, ride) → wonder (boy + teddy) → creation (ink) → recognition (it was real).
**Visually hard:** marching without walk cycles; carrying the cub in a coat; child riding; hand-overs. Solutions below: humans never walk, the bear does.
**Tone:** warm and gentle. The mother's death is off-screen and bloodless (shape partly behind a snow-covered log, out of focus). No comedy.
**Opportunities beyond the VO:** the brass "WINNIE" tag as the spine prop (collar → keeper's hand → teddy tag echo); snow pines → ink pines (loop).

## Phase B: creative exploration (fast, 1–5)
| Approach | Idea | Orig. | Clarity | Buildable | Total |
|---|---|---|---|---|---|
| A. Literal travelogue | One set per sentence, characters stand, camera drifts | 2 | 5 | 5 | 12 |
| B. Storybook frame | Everything on pages of the father's book, pop-up sets | 4 | 3 | 2 | 9 |
| C. **"The tag" line** | Literal sets, but one prop (the WINNIE name tag) threads every set and returns as the teddy's tag; ink drawing at the end matches frame 1 → loop | 4 | 5 | 4 | **13** |
**Pick C**: literal, clear sets (buildable in 5 h) with one prop thread and a loop.

## Phase C: visual narrative architecture
- **Opening hook (first 1.5 s):** frame 1 is a bright sunlit snowy pine forest, sky gradient, hunter from behind with the rifle already raised. f12 recoil + muzzle puff, snow slides off a branch, a flock of birds bursts up across the sky. Motion and colour from frame 1.
- **Primary storyline:** cub orphaned → carried out → sold and named → mascot → left behind → zoo star → children ride → Christopher → teddy renamed → father writes → Pooh.
- **Secondary storyline:** none (client rule). The only thread is the **WINNIE tag** prop (part of the primary story).
- **Background events:** only story-serving: birds in Sh1, train steam in Sh3, ship funnel steam in Sh4, visitors' hats (foreground, from behind) in Sh5.
- **Escalation curve:** small and fragile (cub) → bigger world (train, regiment, ship) → spotlight (zoo fame) → intimate (bedroom, desk) → reveal (Pooh).
- **Major reveals:** cub's head over the log (Sh1, f250); "Edward" crossed out → "Winnie" (Sh8); ink pines = opening forest (Sh10).
- **Anticipation threads:** train steam on the horizon (Sh2) → station (Sh3); empty collar tag (Sh3 start, blank side) → flips to "WINNIE" (Sh3); leash tied to bollard (Sh4) → leash in keeper's hand (Sh5).
- **Callbacks:** brass tag (Sh3, 4, 5) → paper teddy tag (Sh8); teddy on the desk (Sh9); pine sketch = Sh1 (Sh10).
- **Final payoff / loop ending:** push into the wet ink of a sketch of a bear among snowy pines, composed exactly as frame 1; last frame matches frame 1 so the loop is seamless.
- **Camera route:** one camera rig. Six sets laid out side by side in one .blend; set changes are hard cuts hidden inside motivated wipes (steam, whip blur, foreground object) as listed per shot.

## Phase D: shot plan
Caption band = mid-lower (approx. 58–75% of frame height). Key action lives in the upper 55% or above the band. Every shot keeps the camera moving (min 2 cm/frame drift or a subject move every <2 s).

### Shot 1 · 0.00–6.10 s (f1–366) · HOOK: THE SHOT
1. Sh1 · 2. f1–366 · 3. "A hunter shot a bear and then discovered she had left behind a cub."
4. Hunter (Harold, back three-quarter, no face) fires; birds scatter; camera pushes over his shoulder down the line of fire to a snow-covered log; a dark furry flank lies behind it, mostly hidden and out of focus; f250 the cub's head pops up over the flank.
5. Hunter: recoil f12–24, then lowers the rifle slowly f90–150, head tilts down (regret by posture). Cub: ears up, head turns left/right (looking for mother).
6. none · 7. none · 8. snow drop from branch f14–40, birds f12–90, sun glints on snow.
9. Low, behind-right shoulder, 28 mm; hunter fills the left 40%, forest depth right. Ends on 50 mm close of the cub in the upper-centre.
10. f1–60 slight push; f60–240 dolly forward over shoulder 6 m toward the log (ease); f240–366 slow settle + 2° tilt.
11. Rifle → birds (up) → log (lead line of the barrel) → cub head (rack focus f230–260, DOF 50 mm f2.8).
12. Shock (crack, birds) then the question "what is behind the log?" → cute cub answer.
13. Cub ducks behind the log f350–366; the camera continues forward into the snowy log surface (fills frame white, wipe) → cut.
14. SFX: rifle crack f12, birds' wing flurry f14–80, snow slump f20, rifle lowered cloth rustle f100, boots crunch f150, cub soft sniff f260, snow crunch under cub paw f300.
15. Harold + fur hat + rifle; mother bear (static pose, lying, flank only); cub; pines, log, snow ground, sky gradient.
16. Harold: upper body only (rifle held in two fists, attached to right hand bone; left hand under the fore-end, camera on the right so the grip reads). No walking. Mother: static, no wound, ≥60% out of frame/behind log, defocused. Cub: idle + head-turn keys.
17. Bright midday sun, warm key from camera-left; sky #5CCFF5→#0E8FCF, no clouds. Snow slightly cool, hunter coat warm red-brown.

### Shot 2 · 6.10–12.60 s (f367–756) · THE COAT
3. "Feeling guilty, he took the young bear back with him instead of leaving her alone."
4. White wipe opens on the hunter kneeling by the log (from behind), then he stands with the cub tucked inside the front of his coat, only the cub's head and paws out; he turns away; a line of his boot prints leads toward a distant train steam plume.
5. Hunter head bowed (guilt), shoulders dropped; face never toward camera (back / profile-lost). Cub looks over his shoulder at the camera (warm contact for the viewer).
6–7. none · 8. snow sparkle; distant steam plume rising (anticipation).
9. f367–520 medium from behind, low; f520–756 rises to high three-quarter-back so the cub's head sits over his shoulder in the upper third.
10. Slow crane up 1.5 m + orbit 40° behind him; f640–756 tilt up and pan along the footprints to the steam plume.
11. Cub face → footprints → steam on the horizon.
12. Cub looking at us; "where is he taking her?" → steam answers.
13. Steam plume grows to fill the frame (wipe, f730–756) → cut to station in steam.
14. SFX: knee into snow f380, coat rustle f420, cub squeak-snuffle f470, boot crunch (turning in place) f560 + f600, distant steam puff (visible) f700.
15. Harold (same), cub, footprints (decal / displaced snow), steam (volume-free: animated alpha cards).
16. Cub parented to Harold's chest bone, body hidden inside coat (cub lower half disabled in render); Harold's right forearm posed horizontally under the coat bulge (arm under the cub, no fingers visible). Kneel → stand: hip-only keys, 90 frames, with weight. Turn = root rotation 120°, no stepping (feet hidden in deep snow).
17. Same light as Sh1. Mother no longer visible (camera framed away).

### Shot 3 · 12.60–21.50 s (f757–1290) · SOLD, NAMED, MASCOT
3. "The cub was eventually sold to a soldier, who named her Winnie and made her the mascot of his military unit."
4. Summer platform, sign "WHITE RIVER". (a) f757–900 close: Harold's open palm, a $20 bill resting in it, cub on a rope beside him. (b) f900–1080 Leo (khaki, service cap) crouches; the cub stands up on her hind legs and nuzzles/licks his cheek; Leo laughs (smile fits). (c) f1080–1140 brass collar tag swings round to read "WINNIE". (d) f1140–1290 low tracking shot along a still rank of khaki legs and boots; Winnie trots alongside them, leash taut to Leo at the end of the rank.
5. Leo: head tilts back with the lick, shoulders lift (laugh). Harold: small nod (in profile, cropped at the moustache).
6–7. none · 8. train steam drifting across the back, carriage windows glinting.
9. (a) 35 mm insert, palm in the upper half; (b) medium two-shot Leo + cub, Leo's face upper third; (c) 85 mm macro on the tag; (d) knee-height, 24 mm, boots passing right→left.
10. Continuous: (a)→(b) tilt up from the bill to Leo crouching; (b)→(c) push in to the collar; (c)→(d) drop to knee-height and track left 8 m along the rank (camera moves, soldiers stand still; the cub's walk cycle matches the camera speed).
11. Money → lick → name tag → bear among boots.
12. The lick (warm, surprising), the name reveal, then constant motion of the track.
13. The track ends at Leo's boots; steam blows across the lens (wipe f1270–1290) → cut to the dock.
14. SFX: banknote crinkle f770, coins none, Leo knee creak/cloth f905, cub snuffle + lick f960–1010, Leo short laugh-breath (visible) f1010, tag clink f1090, cub paws on platform boards f1150–1290 (trot rhythm), leash rope creak f1200, steam hiss f1270.
15. Harold, Leo (khaki + service cap), cub with collar + brass tag, rope leash, $20 bill, platform (boards, bench, sign, carriage side), 6–8 instanced copies of Leo (legs-down only, cropped at the belt).
16. Banknote is pre-placed on Harold's palm (no transfer animation). Leo's hands rest on his knees during the lick (no contact with the cub). Cub-to-cheek contact: cub head bone keyed to touch cheek, check no penetration at 85 mm. Rank: copies in attention pose, arms straight at the sides (no rifles, no crossed arms), cropped at the waist; never show their faces. Leash = curve from collar to Leo's fist (fist closed round the loop).
17. Summer daylight, sky gradient over the station roofline, blue-green station paint (teal), khaki warm-ish. Cub same scale as Sh1–2.

### Shot 4 · 21.50–27.60 s (f1291–1656) · LEFT ON THE DOCK
3. "But when the soldiers were sent overseas to fight, Winnie couldn't go with them."
4. A troopship's hull fills the frame (teal-grey, red waterline); the gangway is lined with still soldiers (instanced, cropped from behind); Winnie sits on the dock, her leash tied to a bollard; Leo, halfway up the gangway, turns back to look at her; funnel steam bursts.
5. Leo: head and shoulders turn back towards Winnie (no face close-up; medium-wide). Winnie: sits, head tilts up following him, one paw lifts.
6–7. none · 8. water glints, gulls none, funnel steam f1500, flag on the stern fluttering (Red Ensign era-accurate, small).
9. Low behind Winnie, 28 mm; her back in the foreground lower-left, gangway diagonal to the upper right.
10. f1291–1450 slow push past Winnie toward the gangway; f1450–1656 crane up the hull, keeping Winnie small at the bottom (separation by scale).
11. Winnie → Leo turning → steam → small Winnie.
12. Emotional gap between them; the rising camera makes her smaller.
13. Steam from the funnel rolls over the lens (wipe f1630–1656) → cut to the zoo gate.
14. SFX: water lap (visible ripples) bed, leash rope tug on the bollard f1320, gangway boards creak under Leo's turn f1400, ship horn + steam blast (visible funnel) f1500, Winnie soft whine f1560 (visible head tilt).
15. Ship hull section + gangway + bollard (free), Leo, soldier instances (back view, from the knees up only on the gangway rail line), Winnie (now 0.55× adult scale: she has grown), water plane.
16. Leo stands still on the gangway, upper-body turn 70° over 60 frames, hand resting on the gangway rope rail (fist round the rope). Leash: curve from collar to bollard ring (no hands).
17. Same uniform/cap; sky gradient; teal hull, warm khaki.

### Shot 5 · 27.60–35.30 s (f1657–2118) · ZOO, FAMOUS AND FRIENDLY
3. "So he left her at a zoo where she quickly became famous for being unusually friendly with visitors."
4. (a) f1657–1800 zoo gate: Leo hands the leash loop to the keeper (Adam, bottle-green + peaked cap); camera on the hand side. (b) f1800–1860 whip pan (motion blur) to the enclosure; a painted sign "WINNIE" on the railing. (c) f1860–2118 Winnie at the low rail, standing up on her hind legs with her front paws on the rail, nuzzling the keeper's open palm; a row of visitors' hats (bowler, boater, cloche) in the foreground, seen from behind, nodding.
5. Keeper: relaxed, smiling (fits). Leo: exits on the whip pan (salute-free, head nod only). Winnie: playful head bobs, sits back, rolls her head.
6–7. none besides visitors' heads (narrated "visitors").
8. Trees and lawn behind the enclosure, rich greens, teal-painted railing.
9. (a) medium on the two fists and the leash, faces cropped at the chin; (c) visitor eye-level from behind the hats, Winnie upper-centre.
10. (a) slow push in to the hands; (b) whip right 90° (12 frames, motivated by Winnie pulling toward the enclosure); (c) slow push between two hats toward Winnie.
11. Hand-over → whip → Winnie through the gap in the hats.
12. Whip energy; the crowd frames her as "famous".
13. Camera rises over the rail into the enclosure (f2090–2118) to continue directly into Sh6 (same set, no cut).
14. SFX: leash leather creak at the hand-over f1720, gate latch clank f1760 (visible), whoosh on the whip f1800–1812, paws on the wooden rail f1900, Winnie snuffle on the palm f1960, hats: soft cloth rustle f2000, small crowd murmur (visible heads) low under VO f1900–2100.
15. Leo, Adam (keeper), Winnie (adult scale 0.8×), zoo gate + sign, enclosure rail, 4–5 visitor heads from behind (hats only + shoulders; free low-poly heads or the cast with hats, back view).
16. Hand-over: leash loop parented to Leo's right fist until f1730, then to Adam's right fist (both fists closed around the loop, 1 cm apart at the switch frame; camera on the hand side). Palm-nuzzle: Adam's hand open, flat, palm up at the rail; Winnie's muzzle touches the palm, check no penetration.
17. Era shift fine (still WWI); same Winnie collar tag.

### Shot 6 · 35.30–40.20 s (f2119–2412) · THE RIDE
3. "Children could even get close enough to climb onto her back."
4. Inside the enclosure: a child sits astride Winnie's back as she walks slowly across the frame; the keeper stands nearby with open hands (spotting, no contact).
5. Child: seen from behind / three-quarter back, cap on, hands flat on Winnie's shoulders, slight bounce with her gait. Winnie: slow walk, head low and calm.
6–7. none · 8. grass, dappled sun, a second child waiting by the rail (from behind, optional).
9. Low side-tracking, 35 mm; Winnie + child fill the upper 60%.
10. Track alongside left→right with Winnie's walk (camera does the travel), slight arc toward the child's back at the end.
11. The child on the bear (the impossible image).
12. Sheer surprise of the image; continuous movement.
13. Arc behind the child continues into Sh7 (same set).
14. SFX: Winnie's heavy soft footfalls synced to the walk cycle, grass swish, child's giggle-breath (visible bounce) f2250, keeper's shoe scuff f2300.
15. Free child asset (seated pose), Winnie (walk cycle), Adam.
16. Child parented to Winnie's spine bone, seated pose; hands flat on fur (sink 2 mm max, never through). Face not visible (flag: child assets often have poor faces). Keeper: arms half-raised, open palms, no contact.
17. Same keeper outfit.

### Shot 7 · 40.20–44.30 s (f2413–2658) · CHRISTOPHER
3. "One of those children was a boy named Christopher."
4. The camera settles behind the rider: it is Christopher (1920s boy: shorts, knitted jumper). He leans forward and hugs Winnie's neck; she turns her head to him.
5. Boy: lean-in hug (from behind), head tilted onto her fur. Winnie: head turn 30° toward him.
6–7. none · 8. sun flare through trees, slow.
9. Over-the-back, close: boy's back and head lower-third-above-caption, Winnie's turning head upper frame.
10. Slow push 1 m + 10° orbit; f2620–2658 camera lifts to the sky gradient (sky wipe).
11. Boy's back → Winnie's eye.
12. Emotional bond.
13. Tilt up into the clean sky gradient (f2620–2658) → cut, tilt down from the sky gradient on the bedroom window (match).
14. SFX: fur rustle on the hug f2470, Winnie low content huff f2520, cloth f2560.
15. Same child asset (= Christopher), Winnie. Era: the zoo years overlap (she lived there until 1934); note "1920s" only in costume.
16. Hug: arms round the neck, forearms on top of the fur, hands hidden behind her neck from this angle (clean).
17. Same child as Sh6 (same clothes).

### Shot 8 · 44.30–50.80 s (f2659–3048) · THE TEDDY
3. "He became so fascinated by Winnie that he renamed his own teddy bear after her."
4. Teal-walled bedroom: the camera tilts down from the window sky to Christopher sitting on his bed (from behind), hugging a plain tan teddy whose head peeks over his shoulder toward the camera. A paper tag on a ribbon round the teddy's neck reads "Edward" crossed out, "Winnie" written below in crayon. On the wall: a child's crayon drawing of a black bear.
5. Boy: rocks gently in the hug, head tilts onto the teddy. Teddy: static, eyes to camera.
6–7. none · 8. warm sun patch moving slowly across the quilt, curtain sway.
9. Over-shoulder close; teddy's head and tag in the upper-centre (above the caption band); drawing soft in the background.
10. f2659–2760 tilt down from the window; f2760–3048 slow push to the tag (rack focus to the tag f2900).
11. Teddy face → tag → "Winnie" (rack).
12. The rename reveal ("Edward" → "Winnie") as a small reward.
13. Rack back to the drawing, then a gentle slide left past the wall edge (foreground door frame wipe f3020–3048) → cut to the study.
14. SFX: bed spring creak f2700, quilt rustle f2760, paper tag flutter f2900 (curtain breeze, visible), soft hug squeeze (fabric) f2960.
15. Child asset (same), plain teddy (free, no clothes), bed, quilt, window, tag (card + ribbon), crayon drawing (texture).
16. Teddy parented to the boy's chest; his arms wrap it, hands hidden behind the teddy's back from this angle. Tag swings with a damped rotation.
17. Bright day, teal walls, warm quilt/teddy.

### Shot 9 · 50.80–55.70 s (f3049–3342) · THE FATHER WRITES
3. "Then his father began writing stories about Christopher and his bear."
4. Study, teal walls, warm green-shade lamp: the father (Benny, navy suit) writes with a fountain pen, seen over his shoulder; the same teddy sits on the corner of the desk; the window behind shows the sky gradient (daylight + lamp).
5. Father: head slightly down, writing; pauses f3200 to glance at the teddy (head turn 25°), resumes. Three-quarter back so the smile is barely visible.
6–7. none · 8. lamp glow, curtain sway, a breeze lifts loose pages f3280.
9. Over-shoulder close, page in the upper-middle, teddy in the upper-right.
10. Slow arc 20° from behind to the side, then push toward the page.
11. Pen → teddy (glance) → page.
12. The connection (teddy → page) and the fluttering pages.
13. Pages lift (f3280–3342) and the push continues: no cut into Sh10.
14. SFX: pen nib scratch in sync with the hand strokes f3060–3190 + f3230–3320, chair creak on the head turn f3200, paper flutter f3280.
15. Benny Walsh suit, desk (free), banker's lamp (free), fountain pen, paper stack, teddy (same asset).
16. Pen in a closed right fist (pen bone-parented), writing = small wrist loops; left hand flat on the paper. Head turn only, no standing.
17. Teddy identical to Sh8 incl. tag.

### Shot 10 · 55.70–62.40 s (f3343–3744) · INK → THE REAL BEAR (loop + logo)
3. "And that real zoo animal eventually became the inspiration for Winnie the Pooh."
4. Pages settle; the camera pushes into the top page: a fresh ink sketch of a black bear standing among snowy pines (drawn line art, real-bear proportions, NOT Pooh). The wet ink glistens; the sketch fills the frame. f3600–3744: the "DA KRAS FILMS" logo appears as an ink stamp on the page, held readable; the final frame's sketch composition matches frame 1 (pines, log line, sky band).
5. none (objects).
6–7. none · 8. wet ink specular glints, a last page corner lifts.
9. Top-down to 30° tilt, macro 50 mm; sketch upper-centre, logo above the caption band.
10. Continuous push-in f3343–3600 (ease), then slow drift 1 cm/frame during the logo.
11. Ink lines → the bear → logo.
12. Recognition: the real bear became the drawing; loop to frame 1.
13. Last frame matches frame 1 composition (loop).
14. SFX: pages settle f3360, nib tap f3420, faint ink "stroke" sound as the last line draws on f3480–3560, stamp thump at the logo f3600.
15. Page with ink sketch (image texture, drawn line art; reveal via animated mask), logo stamp.
16. Line reveal: shader mask driven by a gradient f3400–3560.
17. Paper warm cream; lamp warm; sky window still teal-blue in the corner of the frame until the push excludes it.

## Phase E: audit
### Pass 1 (as a first-time viewer)
| Test | Result | Note |
|---|---|---|
| MUTE | PASS | Every beat is a clear picture (shot, coat, lick, dock, ride, teddy tag, ink). |
| CLARITY | PASS | One subject per shot; no side gags. |
| PREDICTABILITY | FAIL | Sh5 originally a static keeper + bear at the rail for 4 s: "famous" read weakly. |
| CONTINUITY | FAIL | Winnie's scale was constant across 1914→1920s; she must grow (cub → young → adult). |
| PERFORMANCE | FAIL | Sh3 rank of soldiers in attention pose with faces = identical Leos (mannequins). |
| PAYOFF | PASS | Steam → station, tag → teddy tag, pines → loop. |
| REWATCH | PASS | "Edward" crossed out; WHITE RIVER sign; frame-1-matching ink sketch; teddy on the desk. |
| PRODUCTION | FAIL | Child riding: seated free-asset child with hands on fur is risky. |
| ORIGINALITY | PASS | Tag thread + ink loop, no reference copied. |
| Fault gates | FAIL | Sh1 opened "at dusk" in the client direction (dark open). |
**Revisions:** Sh5 gained the whip pan + foreground hats + the "WINNIE" sign (fame), and the palm nuzzle. Winnie scale ramp set: cub 0.35× (Sh1–3), 0.55× (Sh4), 0.8× (Sh5–7). Rank of soldiers cropped at the waist, never faces. Sh1 switched to bright spring-snow midday. Child ride fallback added (below).

### Pass 2
| Test | Result |
|---|---|
| MUTE / CLARITY / PAYOFF / REWATCH / ORIGINALITY | PASS |
| PREDICTABILITY | PASS: each shot turns at least once (Sh3 has four mini-beats, Sh5 whip). |
| CONTINUITY | PASS: scale ramp, same collar tag, same teddy + tag in Sh8–9, same child Sh6–8. |
| PERFORMANCE | PASS: every human has a posture beat (lower rifle, bowed head, laugh, gangway turn, glance at teddy). |
| PRODUCTION | PASS with flags (risks below); no walk cycles, only the bear walks. |
| Fault gates | PASS: bright open, holds <2 s (camera always moving), logo 2.4 s, SFX all visible, no gore, captions clear (action above band), hands: 4 planned contacts (rifle, leash ×2, pen, + child hands) all on the camera side. |

## Production notes for the build session (risks + fallbacks)
1. **Bear asset is the critical path.** Download first. Needs walk + idle. If no head-turn clip, key the neck bone. Fallback for the lick: cub head touches Leo's cheek, no tongue.
2. **Child (Sh6–8):** free asset, posed seated/hugging, never face-on. Fallback if no usable rigged child: Sh6 shows Winnie walking with a child's legs + shorts + socks at her flanks (camera low, cropped at the waist); Sh8 teddy on the pillow with the boy's back in soft focus.
3. **Hunter coat carry (Sh2):** if the coat bulge reads badly, fallback: cub held against the chest in the crook of the right arm, shot from behind so the arm reads as a silhouette.
4. **Soldier rank (Sh3):** legs-only instanced copies; if Leo's trousers are not khaki-recolourable cleanly, use free WWI soldier legs or puttee boots from Sketchfab.
5. **Ship:** one hull wall + gangway is enough; do not model a full ship.
6. **Sets in one file, side by side:** forest | platform | dock | zoo (Sh5–7 share it) | bedroom | study (Sh9–10 share it). 6 sets, 5 hidden cuts, each behind a white/steam/sky/frame wipe.
7. **Render budget:** snow = displaced plane + Poly Haven snow material, conifers instanced (≤40); steam = alpha cards, no volumes. Target ≤60 s/frame full res.
8. Gates: style_check.py on first lit frames of the forest (snow can overexpose: keep snow ~0.85 luma, add teal sky + warm coat for saturation), clip_scan, limb_check, body_prop_cross.

## TRIPO GENERATION LIST
| Asset | Tripo? | Free source |
|---|---|---|
| Hunter, soldier, keeper, father | No (existing cast) | Harold / Leo / Adam / Benny suit |
| Black bear + cub | No | Sketchfab animated black bear (CC-BY/CC0), cub = scaled copy |
| Child / Christopher | No (brief forbids Tripo) | Sketchfab free rigged child; fallback per note 2 |
| Teddy | No | Sketchfab CC0 plain teddy bear |
| Pines, snow, log | No | Sketchfab conifers + Poly Haven snow/bark |
| Platform, carriage, sign | No | Sketchfab steam train carriage / station bench + text plane |
| Ship hull, gangway, bollard | No | Sketchfab ship/dock pieces |
| Zoo gate, rail, sign | No | Poly Haven fence/wood + text plane |
| Bed, desk, lamp, pen | No | Poly Haven furniture + Sketchfab banker's lamp |
| Hats (fur hat, service cap, keeper cap, visitor hats) | No | Sketchfab CC hats |
