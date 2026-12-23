# C28 The Real Bear Behind Winnie the Pooh: v201 production plan (Batch 3 next-level, FAST)
Folder: `blender/RealWinnie_v201/` · Branch: `claude/real-winnie-v201` · Plan date: Dec 23 2026 · Status: **AUDITED (pass 2): PASS**
VO: `blender/briefs/batch3/vo/C28_VO.mp3`, measured words `C28_VO.words.json` (VO 0.00–44.28 s). Frame = 1 + round(s × 60).
**Film length: 46.00 s = f1–2760** (VO ends f2658, 1.7 s loop tail). 1080×1920, 60 fps, Cycles, one continuous camera.
Side gags / secondary stories / recurring background characters: **none** (client final word). DCU: not used.
IP: real black bear plus a plain beige teddy. **No Disney Pooh design**: no red shirt, no cartoon bear, no honey pot, no Disney or Shepard title lettering.
Built on the earlier plan (`claude/b3v2-c28-real-winnie`: research, the brass-tag thread, the ink-pines loop). Changed here: **MAIN is now the soldier**, OLDER is the hunter, there is no keeper, and the zoo-visit beat is new.

## Cast and roles
| Role | Asset | Costume (overlay/texture only, never cloth sim) | On screen |
|---|---|---|---|
| **Soldier (lead)** = Lt. Harry Colebourn (not named on screen) | **MAIN** rig (c27 v201 + c32 hair/skin fix) | 1914 Canadian khaki tunic overlay (stand collar, 4 pockets, brass buttons), khaki breeches recolour of the chinos, puttees + brown ankle boots replacing the slides, **peaked service cap** (no Brodie helmet: that came in 1916) | B3–B10, B14 ghost |
| Hunter / trapper | **OLDER** rig | keep the flat cap and glasses; red-brown check mackinaw coat overlay with a front bulge for the cub; dark trousers | B1, B3, B4 |
| Winnie (adult mother + cub) | free rigged **American black bear**: Sketchfab CC-BY/CC0 search "black bear rigged animated" (needs idle, walk, sit, stand-up). Cub = the same model at 0.35× (head 1.15×). Mother = the same model, static lying pose | brass collar tag "WINNIE" from B5 on; leather leash (curve) | all beats |
| Soldiers on the gangway / marching rank | YOUNG + SECOND with the khaki tunic overlay | **back views and legs only**, never faces | B6 (legs), B7 (3 backs) |
| Zoo visitors | YOUNG, WOMAN, SECOND with period hat overlays (boater, cloche, flat cap) | **back of head and shoulders only**, foreground | B10 (3 figures) |
| Child rider = Christopher | one free child asset (Sketchfab CC-BY "child rigged" / Quaternius-style kid), 1920s jumper + shorts recolour | **back and three-quarter back only**, face never in close-up | B11, B12 |
| Christopher's father (A. A. Milne, not named) | **hands + cuffs + desk only**: MAIN's hand mesh with a navy suit-cuff overlay, arm leaving the frame edge | | B13 |

### MAIN screen share (frames in which he is readable: face, or upper body in focus)
B3b 96 + B4 116 + B5 102 + B6 151 + B7 153 + B8 102 + B9 93 + B10 240 = **1053 of 2760 frames = 38.2 %** (target ≥35 %: PASS).
Not counted: the B14 cyan ghost (≈90 f, which would bring it to 41 %) and his hand in B4.
Fact basis for B10: Colebourn visited Winnie at London Zoo whenever he was on leave from France ([ZSL](https://www.zsl.org/History/real-story-behind-winnie-the-pooh), [Canadian Encyclopedia](https://www.thecanadianencyclopedia.ca/article/the-real-winnie-the-pooh)).

## Phase A: research (checked) and needs
- In Aug 1914 the Canadian army veterinarian Lt. Harry Colebourn bought a female black bear cub for **$20** at **White River, Ontario** station from a trapper who had shot her mother. He named her **Winnie** after Winnipeg, and she became the mascot of the 2nd Canadian Infantry Brigade (camp at Valcartier, then Salisbury Plain, England). [Wikipedia: Winnipeg (bear)](https://en.wikipedia.org/wiki/Winnipeg_(bear)), [Wikipedia: Harry Colebourn](https://en.wikipedia.org/wiki/Harry_Colebourn)
- Before his unit went to France he left her at **London Zoo on 9 Dec 1914**, and he donated her in Dec 1919. She was so gentle that children were allowed into the enclosure and rode on her back. [Canadian Encyclopedia](https://www.thecanadianencyclopedia.ca/article/the-real-winnie-the-pooh), [CBC archives](https://amp.cbc.ca/archives/winnie-the-pooh-s-canadian-connection-1.4771902)
- Christopher Robin Milne renamed his teddy (first called "Edward") after her. His father A. A. Milne published *Winnie-the-Pooh* in 1926. [History.com](https://www.history.com/.amp/news/the-true-story-of-the-real-life-winnie-the-pooh)
- **Accuracy rules:** peaked service cap only (no steel helmet); station sign "WHITE RIVER"; zoo sign "ZOOLOGICAL GARDENS · REGENT'S PARK"; teddy tag "Edward" crossed out, then "Winnie"; 1920s clothes for the boy. The only name shown on screen is "Winnie" (and the handwritten "Christopher", which the VO says).
- **Season:** the purchase was in August. The client wants a snowy forest for the shooting (undated), so we stage it as late lying snow in a northern pine forest at golden hour. The **station, camp and dock are summer/autumn** (no snow), and the steam wipe hides the season change. The zoo is a crisp, sunny December day with no snow.
- **Tone:** warm, gentle and bloodless. The mother is a dark flank behind a log, partly out of frame and defocused. No comedy.

### Sets (all free; ≥3 depth layers each; Poly Haven HDRIs for every sky, no flat gradients)
| Set | Beats | Free sources |
|---|---|---|
| S1 snowy pine forest, golden hour | B1–B3a | Poly Haven `snow_02`/`snow_field` textures, HDRI `snowy_forest_path_01` (or a sunny snowy-field HDRI); Sketchfab CC0 conifers / Quaternius pines with a snow material; fallen log (Poly Haven `dead_tree_trunk`) |
| S2 rail platform + steam train | B3b–B5 | Sketchfab CC-BY "steam locomotive" + "railway platform", Poly Haven `wooden_crate_01/02`, bench, sign text "WHITE RIVER"; steam = animated alpha cards |
| S3 camp road (marching) | B6 | dirt road (Poly Haven `brown_mud`/`aerial_ground_rock`), Sketchfab CC "bell tent" ×6, flag on pole, fence posts; HDRI sunny meadow |
| S4 dockside + troopship | B7–B8 | Sketchfab CC-BY ship hull/"steamship", Poly Haven bollard/crates/barrels, gangway (bevelled boards + rope rail curve), water plane with ocean normal map; **logo crate** |
| S5 zoo gate + enclosure | B9–B11 | Poly Haven iron fence / brick wall, rock pile, grass scatter (real grass, no low-poly grass in close shots), sign board; HDRI `kloofendal`-type clear-sky park |
| S6 child's bedroom | B12 | Poly Haven bed/quilt/side table/window/curtain, plain teddy (Sketchfab CC0 "teddy bear", undressed, beige), crayon drawing texture (made by us) |
| S7 writing desk (warm, sunlit) | B13–B14 | Poly Haven `wooden_table`, desk lamp, books, inkwell, fountain pen (Sketchfab CC0), paper stack, window with daylight |

## Phase B: approaches (fast, scored 1–5)
| Approach | Idea | MAIN share | Clarity | Buildable | Total |
|---|---|---|---|---|---|
| A. Literal travelogue | one set per sentence, figures stand still | 2 | 5 | 5 | 12 |
| B. Storybook pop-up | everything happens on the father's pages | 1 | 3 | 2 | 6 |
| **C. "His bear" (pick)** | literal sets told through the soldier's eyes: he spots the cub, buys her, names her, leads the parade, leaves her, visits her. The brass WINNIE tag runs through every set and returns as the teddy's paper tag. The final push into the ink lands on a sketch that matches frame 1 (loop) | 5 | 5 | 4 | **14** |

## Phase C: narrative architecture
- **Hook (f1):** a close-up of the hunter's face, cheek on the rifle stock and one eye squinting, in a bright golden snowy forest. At f8 the recoil hits, snow falls off a branch and birds burst up. The face is mid-action in frame 1.
- **Primary line:** cub orphaned, carried out, spotted and bought by the soldier, licks him and gets her name, mascot on parade, left on the dock, delivered to the zoo, visited and famous, ridden by children, Christopher, the teddy renamed, the father writes, back to the real bear.
- **Secondary line:** none (client rule). The only thread is the **WINNIE tag** prop (primary story): blank tag, flips to WINNIE (B5), glints on the dock (B8) and at the zoo (B10), returns as the paper teddy tag (B12) and as the word on the page (B14).
- **Escalation:** fragile cub, then a bigger world (train, parade, ship), the separation, the spotlight (zoo fame), intimacy (bedroom, desk), and the reveal (it was a real bear).
- **Reveals:** the cub's head over the mother's flank (f191); MAIN's face on "soldier" (f620); the tag reads WINNIE (f696); "Edward" crossed out to "Winnie" (f2005); the sketch colours into frame 1 (f2700+).
- **Anticipation:** steam plume on the horizon (B3a) → the station; MAIN's head turns toward the cub in the coat (B3b) → the sale; the leash looped on the bollard (B8) → the zoo gate.
- **Callbacks / loop:** the snowy pines sketch on the page = frame 1. The last frame cross-blends into the frame-1 composition, so the loop is seamless.
- **Camera route:** one camera rig. The seven sets sit side by side in one .blend. Set changes are hidden inside motivated wipes (snow, steam, whip blur, sky tilt, page lift) and logged per beat. A new framing about every 0.6–1.0 s; never still for more than 0.5 s; no framing over 2.5 s.

## Caption plan (HQ_V2 caption style, mid-lower band ≈58–75 % of frame height; key action stays above 55 %)
Bold 2–3 word chunks on the VO. The **key word** pops (scale 1.15, accent colour) on its word frame:
HUNTER f9 · SHOT f23 · CUB f191 · GUILTY f269 · YOUNG BEAR f347 · ALONE f463 · SOLD f577 · SOLDIER f620 · **WINNIE** f696 · MASCOT f769 · OVERSEAS f967 · FIGHT f1005 · COULDN'T GO f1067 · ZOO f1201 · FAMOUS f1293 · FRIENDLY f1374 · CLIMB f1578 · BACK f1619 · **CHRISTOPHER** f1781 · FASCINATED f1897 · RENAMED f2005 · TEDDY BEAR f2060 · FATHER f2216 · STORIES f2252 · REAL f2412 · **WINNIE THE POOH** f2615.
**Logo:** "DA KRAS FILMS" stencilled in white paint on a wooden cargo crate on the dock (S4), in the upper-left half of the frame, sharp and readable **f900–1015 (1.9 s)**, clear of the caption band. Secondary: a small ink stamp in the top-right corner of the page in B14, f2640–2760 (2.0 s).

## Phase D: beat plan (13 beats). Fields 1–17 condensed per beat
Legend: **Cam** = camera (fields 9–10, 13 transition) · **Act** = acting (5) · **SFX** (14, visible source only, frame) · **Dev** = highlight device (§4 catalogue, on the word ±6 f) · **Risk** = risks and simplifications (16) · **CU** = close-up frames.

### B1 · 0.00–1.56 s · f1–94 · S1 · "A hunter shot a bear" · HOOK · on screen: OLDER (hunter)
- **Show:** extreme close-up, 50 mm, f/2: the hunter's face in right profile, cheek on the rifle stock, right eye squinting along the barrel, breath vapour, golden backlight on the snowy pines. f8 recoil: head jolts, glasses glint, muzzle puff. f10–60 a snow clump falls off the branch overhead, and 12 birds burst up and right out of the pines.
- **Cam:** f1–8 slow push 0.8 log/s; f8–14 recoil shake (3 frames, 0.6°); f14–60 tilt up with the birds; f60–94 **whip down the barrel line** (10 f, motion blur) toward the log.
- **Act:** squint → flinch on recoil → eyes widen → brows lower, mouth tight (4 changes in 1.5 s); blink at f50.
- **SFX:** rifle crack f8 · snow clump thump f30 · wing flurry f12–70 · whoosh on the whip f62.
- **Dev:** none (the hook itself). **CU:** 94.
- **Risk:** the rifle is Child Of the right-hand bone, fist closed; the camera is on the right, so the left hand stays out of frame (no second grip). The birds are 12 instanced flapping cards on a curve path, not a particle cloud.

### B2 · 1.56–4.00 s · f95–240 · S1 · "and then discovered she had left behind a cub" · on screen: mother (partly), cub, OLDER (soft, background)
- **Show:** the whip lands low behind a snow-covered log. A large dark furry flank lies behind it, ≥60 % hidden by the log and the frame edge, defocused, no wound. At f185 the **cub's head pops up over the flank**: ears up, nose twitching, looking left and right. The hunter is a soft silhouette standing up behind.
- **Cam:** f95–170 slow orbit 15° along the log at snow level (28 mm); f170–200 push in to 50 mm on the cub, rack focus f180–196 (f/2.8); f200–240 slow arc keeps the cub's eyes in the upper third.
- **Act:** cub: head pop with overshoot, ears flick, head tilt f215, sniff f230.
- **SFX:** snow crunch under the cub's paws f186 · soft sniff f230.
- **Dev:** **D8 lime ring** around the cub's head on "cub" f191 (scale 0→1 in 6 f, out at f235). **CU:** 100.
- **Risk:** the mother is static, out of focus and never shown whole. A no-gore check on every frame.

### B3 · 4.00–8.75 s · f241–525 · S1 → S2 · "Feeling guilty, he took the young bear back with him instead of leaving her alone." · on screen: OLDER, cub, **MAIN from f430**
- **B3a f241–414 (forest):** a close of the hunter's face from three-quarter front, kneeling. On "guilty" f269 there is a caricature peak (brows up and knitted, lips pressed, eyes glisten, 18 f hold). Then he rises (hip-only keys, 60 f). **The cub's head and front paws peek out of the front of his coat** (no hand contact). He turns away (root rotation 110°, feet hidden in deep snow). Camera f241–300 slow push on the face; f300–380 crane up with the rise and arc to the coat front (cub peeking, on "young bear" f347–372); f380–414 tilt up past his shoulder to a **train steam plume** on the horizon, which grows to fill the lens (steam wipe f400–414).
- **B3b f415–525 (platform):** the steam clears on the summer platform. **MAIN, foreground right, in sharp focus**, cap and khaki tunic, turns his head over his shoulder (eyes lead the head by 6 f) and sees the hunter on the platform with the cub's head peeking from the coat. His face goes from curiosity to a soft smile (brows up), with a blink f470 and a head tilt on "alone" f463. Camera: slow arc from behind MAIN's ear past his profile (35 mm), rack focus MAIN → cub f480 → back to MAIN f505.
- **SFX:** knee into snow f245 · coat rustle f310 · cub squeak f350 · boot crunch on the turn f385 · steam hiss (visible plume) f400 · locomotive steam puff f430 · MAIN's tunic rustle on the head turn f440.
- **Dev:** **D2 cyan rim outline** on the cub's head in the coat, f347–372 ("young bear"). **CU:** 140.
- **Risk:** the cub is parented to the hunter's chest bone with its lower body hidden (render-disabled). The hunter's right forearm is horizontal under the coat bulge with no fingers visible. MAIN does not walk (head and torso turn only).

### B4 · 8.75–10.68 s · f526–641 · S2 · "The cub was eventually sold to a soldier" · on screen: MAIN (hand, then face), OLDER (palm, chest), cub on a crate
- **Show:** f526–536 whip down to the crate top (the cub now sits on a luggage crate between them, with a rope leash and a blank brass tag). f540–590 close: **MAIN's right hand lays a folded $20 note onto the hunter's flat, upturned palm**, then withdraws. f590–641 the camera tilts up the khaki sleeve to **MAIN's face on "soldier" f620**: a wide grin and eyebrow flash.
- **Cam:** whip 10 f → slow push to the hands (35 mm) → tilt-and-rise to a medium close-up of the face, landing f615.
- **Act:** MAIN: concentration on the pay, then a grin f620 and a blink f635. Hunter (chest and chin only): a small nod f600.
- **SFX:** whoosh f528 · paper crinkle on the placement f562 · hunter's fingers close over the note (cloth/paper) f575 · MAIN's tunic rustle on the rise f600.
- **Dev:** **D6 floating readout "$20"** (cream emissive, 3D, above the palm) on "sold" f577–610. **CU:** 116.
- **Risk:** one contact. The note is Child Of MAIN's right hand (thumb over the note, fist half-closed) until f562, then Child Of the hunter's palm (fingers curl 2 frames later). Both hands stay in view with arms running off the frame edge into the bodies. **Fallback:** the note is pre-placed on the crate lid and MAIN's flat hand lifts off it.

### B5 · 10.68–12.38 s · f642–743 · S2 · "who named her Winnie" · on screen: MAIN, cub
- **Show:** MAIN crouches to the crate (head level with the cub). The cub stands up on her hind legs and **nuzzles and licks his cheek** f660–690. He laughs, eyes squeezed shut. On "Winnie" f696 the **brass tag swings round and reads WINNIE**, and MAIN says the name (mouth shape keys "Win-nie").
- **Cam:** f642–675 orbit 25° into a two-shot close-up (50 mm); f675–700 push in to an 85 mm macro on the tag; f700–743 pull back to MAIN's laughing face.
- **Act:** surprise (eyes wide) → laugh peak f670 (1.3× smile, 20 f) → speaking "Winnie" f690–710 → proud smile; 5 changes.
- **SFX:** cub snuffle f658 · lick f672 · MAIN's breath laugh (visible) f675 · tag clink f696.
- **Dev:** **D2 lime outline** on the tag f690–725. **CU:** 102.
- **Risk:** the cub's muzzle contact with the cheek is keyed by the head bone; a penetration check at 85 mm (fallback: stop 1 cm off and let the laugh sell it). MAIN's hands rest on his knees (no contact).

### B6 · 12.38–14.90 s · f744–894 · S3 · "and made her the mascot of his military unit" · on screen: MAIN, Winnie, rank of soldiers (legs only)
- **Show:** f744–830 a camp road lined with bell tents and a flag. A close-up from chest height: **MAIN marching at the head of the column**, chin up, proud. His right fist holds the leash loop and Winnie trots at his heel, looking up at him. f830–894 the camera drops to knee height and tracks along **marching boots** (the rank, legs only) with Winnie trotting among them.
- **Cam:** f744–790 backward tracking in front of MAIN (24 mm) with a slight arc; f790–830 push in on "mascot"; f830–846 fast crane down (whip feel); f846–894 lateral track at knee height.
- **Act:** MAIN: proud smile → glance down at Winnie f800 → a small laugh → eyes ahead (4 changes); a march bob with arm swing on the left arm only.
- **SFX:** boots on the dirt road in rhythm (visible feet only, from f830) · leash leather creak f760 · flag flap f780 · whoosh on the crane f832 · cub paws on dirt f850–894.
- **Dev:** **D2 lime outline** on Winnie on "mascot" f769–800. **CU:** 139.
- **Risk:** MAIN is framed chest-up, so a torso bob plus arm swing reads as a march (no foot slide visible). The leg-only rank uses a proper walk cycle with stride-matched root motion, checked for foot slide. The leash loop is Child Of MAIN's right fist; the leash curve hooks to the collar.

### B7 · 14.90–17.45 s · f895–1047 · S4 · "But when the soldiers were sent overseas to fight" · on screen: MAIN, Winnie, 3 soldiers (backs) · **LOGO**
- **Show:** the dock. In the foreground upper-left a crate stencilled **DA KRAS FILMS** (sharp, f900–1015). Beyond it a troopship hull with a red waterline; 3 soldiers (backs) climb the gangway. MAIN stands at the foot of the gangway with Winnie on the leash, looks up at the ship, then down at her.
- **Cam:** f895–1000 slow lateral slide past the crate (the logo stays readable, parallax), racking to MAIN f990; f1000–1047 crane up the hull to the funnel.
- **Act:** MAIN: looks up (resolve, jaw set) → swallows → looks down at Winnie, brows up (worry). 3 changes in his face close-up (f990–1047).
- **SFX:** water lapping on the hull (visible ripples) bed · gangway boards creak under the boarding soldiers f920, f950 · gull-free · **ship horn + steam blast from the funnel on "fight" f1005** · whoosh on the crane f1000.
- **Dev:** **D7 dotted cyan route arc** from the ship's bow across the sea to the horizon on "overseas" f967–1000. **CU:** 50.
- **Risk:** the soldiers are back views only, placed on the gangway with feet planted (keyed steps, checked against the boards). The logo crate must not mirror its text (check in render).

### B8 · 17.45–19.15 s · f1048–1149 · S4 · "Winnie couldn't go with them" · on screen: MAIN, Winnie
- **Show:** a close-up of MAIN crouched at a bollard. Winnie's leash is **already looped over the bollard** (pre-placed). On "couldn't" f1067 his fist **opens and releases the leash** (the leash stays on the bollard). Winnie tilts her head up at him, lifts one paw and whines. The tag glints.
- **Cam:** f1048–1100 slow orbit from MAIN's face to Winnie's face (50 mm, f/2.8); f1100–1149 the camera rises and pulls back, so Winnie shrinks at the bottom of the frame as MAIN stands up and turns toward the gangway (separation by scale).
- **Act:** caricature peak (sad) on "couldn't" f1067: brows knitted 1.3×, lip press, wet eyes, 20 f hold → forced small smile → turns away. Winnie: head tilt, paw lift.
- **SFX:** rope creak on the bollard f1070 · Winnie's soft whine f1090 (visible head tilt) · MAIN's boot scrape on the stand-up f1115.
- **Dev:** none (emotional beat; the B7 device was 4 s earlier). **CU:** 102.
- **Risk:** releasing is an *opening* fist, with no grasp keyed. **Transition:** the funnel steam rolls across the lens f1135–1149 (wipe to S5).

### B9 · 19.15–20.70 s · f1150–1242 · S5 · "So he left her at a zoo" · on screen: MAIN, Winnie
- **Show:** the steam clears on a sunny zoo gate with the sign **ZOOLOGICAL GARDENS · REGENT'S PARK**. Winnie trots in through the open iron gate. MAIN, outside, pushes the gate shut with a **flat palm** on the bar, then rests his hand there. Winnie stops and looks back at him through the bars.
- **Cam:** f1150–1200 tilt down from the sign to the gate; f1200–1242 slow arc on the outside to a close-up of his face between two bars (the camera never passes the bars).
- **Act:** MAIN: a wistful smile → a long blink → a brave nod (3 changes).
- **SFX:** gate hinge squeak f1180 · iron latch clank f1200 · Winnie's paws on gravel f1150–1190.
- **Dev:** **D2 lime outline** on the zoo sign on "zoo" f1195–1225. **CU:** 40.
- **Risk:** a flat-palm push, not a grip (IK target on the bar, palm within 1 cm). Gate rotation is keyed to the palm.

### B10 · 20.70–24.70 s · f1243–1482 · S5 · "where she quickly became famous for being unusually friendly with visitors" · on screen: MAIN (on leave), Winnie, 3 visitors (backs)
- **Show:** the low enclosure rail. Three visitors (boater, cloche, flat cap; backs, foreground, nodding) frame **Winnie, now bigger, standing up on her hind legs with her front paws on the rail**. MAIN (same tunic and cap, *on leave*) kneels at the rail and holds out a flat, upturned palm. Winnie nuzzles it on "friendly" f1374. He laughs, and a visitor's head turns to him.
- **Cam:** f1243–1300 push between two hats toward Winnie (35 mm); f1300–1320 whip right 12 f to MAIN's face; f1320–1420 slow orbit across the palm nuzzle (50 mm); f1420–1482 pull back to show the visitors around them (reveal), with a small rise for the next beat.
- **Act:** MAIN: delighted grin → laugh peak f1380 (1.3×) → tender smile → blink f1440 (≥3 changes/s across his face time).
- **SFX:** paws on the wooden rail f1290 · whoosh on the whip f1302 · snuffle on the palm f1374 · hat brim and coat rustle on the visitor's head turn f1395 · a soft murmur from the visible visitors, low under the VO, f1420–1482.
- **Dev:** **D2 lime outline** on Winnie on "famous" f1290–1320. **CU:** 120.
- **Risk:** the palm stays flat and open; the muzzle touch is checked for penetration. Visitors: only 3, never faces. Winnie at 0.8× adult scale (grown) keeps her collar tag.

### B11 · 24.70–30.75 s · f1483–1845 · S5 (inside the enclosure) · "Children could even get close enough to climb onto her back. One of those children was a boy named Christopher." · on screen: Winnie, child (= Christopher)
- **Show:** f1483–1578 low inside the enclosure. A boy (back three-quarter) **has just settled astride Winnie's back**, hands flat on her shoulders. On "climb" f1578 he shuffles forward. On "back" f1619 Winnie starts a slow walk and he bobs with her gait. f1666–1845 the camera arcs behind him. He leans forward and **hugs her neck**, and Winnie turns her head toward him. On "Christopher" f1781 the camera settles over his shoulder onto Winnie's eye.
- **Cam:** f1483–1560 slow push at shoulder height (35 mm); f1560–1666 tracking alongside her walk (camera does the travel); f1666–1760 arc 70° behind the boy; f1760–1810 push to Winnie's eye (85 mm); f1810–1845 **tilt up into the bright sky** (HDRI sun-dappled tree canopy, match wipe).
- **Act:** the boy: excited bounce, head tilt onto her fur on the hug (body acting, no face). Winnie: calm, slow blinks, head turn 30° at f1770.
- **SFX:** heavy soft footfalls synced to her walk f1620–1700 · grass swish f1640 · fur rustle on the hug f1700 · Winnie's content huff f1790 · leaves rustle (visible canopy) f1830.
- **Dev:** **D8 lime ring** around the boy on "Christopher" f1776–1810. **CU:** 140.
- **Risk:** the child is parented to Winnie's spine bone in a seated pose; hands flat with ≤2 mm sink. The hug: forearms over the top of her neck, hands hidden behind it from this angle. The face is never toward camera (child-asset faces are weak). No keeper.

### B12 · 30.75–35.95 s · f1846–2157 · S6 · "He became so fascinated by Winnie that he renamed his own teddy bear after her." · on screen: Christopher (back), plain teddy
- **Show:** a tilt down from a sunny bedroom window (match from the sky). Christopher sits on his bed from behind, facing a **crayon drawing of a black bear** pinned to the teal wall ("fascinated" f1897: he leans toward it). He hugs a **plain beige teddy** whose head peeks over his shoulder at camera. The paper tag on a ribbon reads "Edward". On "renamed" f2005 a crayon line strikes through it and **"Winnie" writes on** below (animated stroke reveal, no floating crayon; the reveal happens while the tag swings into view). On "teddy bear" f2060 the teddy is outlined.
- **Cam:** f1846–1890 tilt down; f1890–1950 push toward the drawing over his shoulder; f1950–2000 orbit 40° to the teddy's face; f2000–2060 85 mm macro on the tag (rack); f2060–2157 pull back to the hug, with a slow slide left toward the door frame (foreground wipe f2140–2157).
- **Act:** the boy: lean-in, rock in the hug, head tilts onto the teddy. Teddy: static.
- **SFX:** bed-spring creak f1900 · quilt rustle f1960 · paper tag flutter (visible curtain breeze) f2010 · fabric squeeze on the hug f2080.
- **Dev:** **D2 lime outline** on the teddy on "teddy" f2058–2090 (the tag reveal is the "renamed" moment, no second device). **CU:** 200.
- **Risk:** the teddy is parented to the boy's chest, with hands hidden behind it. The text on the tag and drawing must not be mirrored. **IP:** no clothes on the teddy, no red shirt.

### B13 · 35.95–39.85 s · f2158–2391 · S7 · "Then his father began writing stories about Christopher and his bear." · on screen: the father's hands (navy cuffs), pen, pages, the teddy on the desk
- **Show:** a warm, sunlit desk by a bright window (a daylight key plus a warm lamp glow; not night). **Hands only**: the right hand writes with a fountain pen and the left hand rests flat on the page. The ink line forms in sync with the nib. "Christopher" appears handwritten f2297–2330, then a small ink sketch of a boy and a bear f2335–2391. The same teddy sits on the desk corner.
- **Cam:** f2158–2216 slide in through the door-frame wipe to an over-the-hands close-up (50 mm); f2216–2270 push to the nib on "writing" (85 mm, f/2.8); f2270–2330 pan along the line of writing; f2330–2391 arc to include the teddy, soft in the background.
- **Act:** hand: small wrist loops for writing, a pause and pen lift f2280, resume (no face).
- **SFX:** chair creak (visible chair back edge) f2165 · nib scratch in sync with the strokes f2216–2275 and f2290–2385 · page slide under the left hand f2280.
- **Dev:** **D2 lime outline** on the page stack on "stories" f2250–2280. **CU:** 234.
- **Risk:** the pen is Child Of the right-hand bone, closed grip, no offset. Arms leave the frame edge in navy cuffs. The ink reveal is a curve bevel build (or Grease Pencil) driven by the nib position: the line only grows where the nib is. Text not mirrored.

### B14 · 39.85–46.00 s · f2392–2760 · S7 · "And that real zoo animal eventually became the inspiration for Winnie the Pooh." · on screen: pages, ink sketch, **cyan ghost of MAIN + Winnie**, then the frame-1 forest
- **Show:** a breeze through the open window (the curtain moves) makes the pages flutter f2392–2440 and settle on a page with an ink sketch of a **real black bear among snowy pines** (real proportions, not Pooh). On "real zoo animal" f2412–2470 a **cyan ghost silhouette of MAIN kneeling beside the real Winnie** rises from the page and dissolves upward by f2550 (the past, absent people). On "Winnie the Pooh" f2615 the word **"Winnie"** is underlined in fresh ink (handwriting, not a title logo). f2620–2760 the camera pushes into the wet ink of the pines sketch. The ink blooms into colour and cross-dissolves into **the frame-1 composition of the golden snowy forest** (loop). A small DA KRAS FILMS ink stamp sits in the page's top-right corner f2640–2760.
- **Cam:** f2392–2440 rise with the fluttering pages; f2440–2550 slow arc down to a top-down 30° view; f2550–2620 push 0.9 log/s; f2620–2760 continuous macro push (never static).
- **Act:** the ghost: MAIN smiling and kneeling, palm on Winnie's neck (both translucent; a fixed pose with no contact risk, rendered from the B10 pose).
- **SFX:** paper flutter f2395–2440 · curtain cloth swish f2400 · nib tap on the underline f2615 · soft wet-ink glisten (subtle) f2650 · birds (visible in the blended forest) f2740.
- **Dev:** **D1 ghost silhouette** f2412–2550 (the only device in this beat). **CU:** 300.
- **Risk:** a bright, warm grade to the end (NL-K luma 90–120; no dim ending). The last frame must match frame 1 within a few pixels of composition. Not a static texture close-up: the push plus ink bloom keep it moving.

### Beat table summary
| Beat | Frames | Set | On screen |
|---|---|---|---|
| B1 | 1–94 | forest | OLDER (hunter) |
| B2 | 95–240 | forest | mother (partial), cub, OLDER soft |
| B3 | 241–525 | forest → platform | OLDER + cub in coat, **MAIN** from 415 |
| B4 | 526–641 | platform | **MAIN**, OLDER (palm), cub |
| B5 | 642–743 | platform | **MAIN**, cub |
| B6 | 744–894 | camp road | **MAIN**, Winnie, rank legs |
| B7 | 895–1047 | dock (logo) | **MAIN**, Winnie, 3 soldier backs |
| B8 | 1048–1149 | dock | **MAIN**, Winnie |
| B9 | 1150–1242 | zoo gate | **MAIN**, Winnie |
| B10 | 1243–1482 | zoo rail | **MAIN** (on leave), Winnie, 3 visitor backs |
| B11 | 1483–1845 | enclosure | Winnie, boy (back) |
| B12 | 1846–2157 | bedroom | boy (back), teddy |
| B13 | 2158–2391 | desk | father's hands, pen, pages, teddy |
| B14 | 2392–2760 | desk → loop | pages, cyan ghost of MAIN + Winnie, frame-1 forest |

**Close-ups:** about 1877 of 2760 frames = **68 %** (≥45 %). **Devices:** f191, 347, 577, 690, 769, 967, 1195, 1290, 1776, 2058, 2250, 2412. The longest gap is 4.7 s (f1290 → f1776, filled by the B11 ride action). **Grade:** NL-K mid-key with real blacks; cool teal/cyan environments (snow shadows, station paint, ship hull, bedroom wall) against warm subjects (khaki, the hunter's red-brown coat, bear fur, the golden key light).

## Phase E: audit
### Pass 1 (as a first-time viewer on a phone)
| Test | Result | Note |
|---|---|---|
| MAIN rule (≥35 % share, real role) | PASS | 38.2 %, lead role from B3b to B10 |
| Hook / bright f1 | PASS | face mid-action in golden snow |
| MUTE | PASS | the story reads from the visuals: shot, cub, coat, money, lick + tag, parade, ship, gate, rail, ride, teddy tag, writing |
| CLARITY | PASS | one subject per framing, no side action |
| PREDICTABILITY | **FAIL** | B11 (6.1 s, the longest beat) risks feeling long: a ride then a hug in the same set |
| CONTINUITY | **FAIL** | B4: the cub jumps from the coat to the crate during the whip with no cause shown |
| PERFORMANCE | PASS | MAIN has 3–5 expression changes per beat; OLDER has a guilt peak; the bear has head and ear acting |
| PAYOFF | PASS | tag thread closed (B12), loop to frame 1, ghost resolves the soldier |
| REWATCH | PASS | (1) the tag flips blank → WINNIE → "Edward/Winnie" paper tag; (2) the ink pines sketch = the opening forest; (3) the crayon drawing on the boy's wall is drawn from B10's rail pose |
| PRODUCTION | PASS (flagged) | the riskiest contacts are the note hand-over (fallback given), the cub lick and the palm nuzzle (penetration checks); bear walk cycle needs a rigged free asset (fallback: camera-only travel with idle loops) |
| ORIGINALITY | PASS | no reference characters or gags copied; no Pooh design |
| Fault gates (hands, no camera in mesh, no hold >2 s, logo ≥1.5 s, SFX visible only, no gore, facts) | PASS | logo 1.9 s on the dock crate; every SFX tied to an on-screen source; no bells, heartbeats or music stings |
| NEG test | PASS | the camera changes every 0.6–1.0 s; no particle clutter; named objects outlined; the ending keeps moving |

### Revisions after pass 1
1. **B4 continuity (no new hand contact):** in B3b f505–525 the hunter, still soft in the background, crouches beside a luggage crate. The B4 whip (f526–536) passes him in focus for 6 frames: his coat now hangs **open and empty** and the cub sits on the crate in front of it, so the cause reads. Optional upgrade, only if the hands check passes: show the lift itself (forearms under the cub's chest, hands hidden in the fur).
2. **B11 pacing:** split into 4 framings with a new move every ≤1.0 s (push → track → arc → 85 mm eye → sky tilt), plus the boy's shuffle on "climb" and Winnie's head turn on "Christopher" as fresh action. The D8 ring on "Christopher" adds a beat accent. The longest single framing is now ≤1.6 s.

### Pass 2
| Test | Result |
|---|---|
| PREDICTABILITY | PASS: no stretch over 1 s without a new framing or a new action |
| CONTINUITY | PASS: the cub's move from the coat to the crate is explained (open, empty coat beside the crate); tunic, cap, collar tag and bear scale (cub 0.35× → 0.55× by the dock → 0.8× at the zoo) all logged; the hunter's coat is flat after B3b |
| All other tests | PASS (unchanged) |

**AUDIT VERDICT: PASS.** Production may start.

**Open risks for the build session:** (1) a free rigged black bear with walk + stand-up animation: secure it first, and if it has no walk, keep travel camera-driven; (2) MAIN's khaki tunic overlay must hide the mustard tee everywhere (check collar and cuffs); (3) the child asset's quality, so keep him back-facing; (4) the note hand-over parent switch (fallback in B4); (5) the B14 cross-dissolve to frame 1 must be built as an image texture of the rendered frame 1 on the page plane, not as a compositor cut.
