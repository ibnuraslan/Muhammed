# WTF-011 "He Built a Secret Apartment Under Their House": production plan (FAST, 4-hour build)

Director: Visual Storytelling & Retention Director. Date: Dec 23 2026. Status: **PLAN PASSED AUDIT (pass 2)**, so the build can start.
Format: 1080x1920, 60 fps, Cycles, one continuous camera, length **36.0 s = 2160 frames** (VO speech 0.00–34.18 s, then a 1.8 s logo tail).

## VO file note (read before building)
The committed `blender/director/vo/WTF-011_VO.mp3` (git HEAD) held the **WTF-012 brain-cells script**; the apartment VO was in `WTF-010_VO.mp3` (the files are shifted by one).
At 23:34 UTC today the working-tree `WTF-011_VO.mp3` was replaced (by another session) with a byte-identical copy of WTF-010_VO.mp3 (md5 ed8b3aca..., 34.69 s). That is the correct WTF-011 VO, but the change is **uncommitted**.
Before building, check that `md5sum` of the VO you use = ed8b3aca2b9b8dc3064c1f3a1af1f4e3 and that its first words are "A neighbor spotted a man...". Flag the shift in STATUS.md (WTF-010 itself may also be wrong).
All times below are faster-whisper word starts measured on this file (frame = s x 60). Re-run `blender/pipeline/transcribe.py` in the build session for the words.json.

## Phase A: research (facts locked)
- The real case is Happy Valley, Oregon (Clackamas County). Beniamin Bucur, 41, lived for nearly three months in the crawl space under a family's townhouse.
  He fitted it with lights, a makeshift kitchen, several TVs and gaming consoles, all running on the family's electricity. The family was a married couple and their young daughter.
  A neighbour saw him go into the crawl space and called police. He was convicted of first-degree burglary and got 3 years.
  Sources: [WAFB/Gray, May 29 2026](https://www.wafb.com/2026/05/29/man-receives-prison-sentence-living-familys-crawl-space-3-months-without-them-knowing/), [Newser](https://www.newser.com/story/390106/oregon-man-gets-prison-for-hiding-in-familys-crawl-space.html).
- Accuracy rules: this is a US suburb, so the police car is a US-style black-and-white cruiser. Leave out the weapons and drugs police also found (they are not in the script, and the film is not about them).
  The space is a crawl space, so the ceiling is low: MAIN stands slightly stooped, with his head just under the joists. Show no break-in damage beyond the forced hatch.
- The film needs: a suburban house with a crawl-space hatch, a neighbour, a police presence, the warm under-house den, 3 TVs, 2 consoles, a kitchenette, hanging lights, a tapped power cable plus meter, the family's living room directly above, the daughter implied, and a 3-month calendar.

## Phase B: approaches (scored /10 on hook, clarity, feasibility in 4 h)
1. **Dollhouse cross-section (chosen):** one house set whose east side is cut away, so the camera can rise and fall between the den and the living room. "Directly above" and "through the floor" read literally. Hook 8, clarity 10, feasibility 8 = **26**.
2. Neighbour POV all the way (binoculars and phone): good hook, but we never see the den close up. 8/5/9 = 22.
3. Police body-cam style, flashlight in the dark: breaks the never-dark rule and needs officer rigs. 7/7/4 = 18.
Chosen: 1, with 2's bright neighbour opening as the hook.

## Phase C: architecture
- **Hook (frame 1):** a bright day. A close-up of OLDER's face over a white picket fence, glasses on, hose spraying in his hand. He freezes mid-spray, eyes widen and he leans in. The open question is what he saw.
- **Primary line:** sighting, then the call, then police at the hatch, the hatch forced, MAIN caught, the den tour, the stolen power, the den cut away under the family, the floor so thin he hears them, the discovery replayed in the wide, and three months on the calendar.
- **Secondary line, background events and side gags:** NONE (client rule). The only extra detail is story-supporting: the daughter's pink bike on the porch, the drawing and the small shoes.
- **Escalation:** the den gets bigger in each beat (one man, then TVs, consoles, kitchen, lights), then the cost (the family pays), then the intrusion (he hears them), then the scale (3 months).
- **Reveals:** R1 the den behind the hatch (8–11 s). R2 the power cable runs to the family's meter (18–20 s). R3 pull-out to the dollhouse, with the family right above (19.4 s, completed at 31.3 s).
- **Callback:** the hatch bursting open with flashlight beams (B4) plays again in the cross-section wide at "by the time police discovered him" (B12). MAIN raises his hands in the same pose both times.
- **Time device:** B11 shows his life before the police came. When the camera leaves the den at 17.8 s, the hatch is closed and the beams are hidden; the replay of the bust at 26.9 s brings the story back to the present. This is staged plainly with no flashback effects.
- **Loop ending:** the last wide shows the whole house in bright daylight, the same house and sky as frame 2, so the loop back to OLDER's fence feels natural.

## Cast (3 rigs maximum, all existing)
| Rig | Role | Screen share | Notes |
|---|---|---|---|
| **MAIN** (moustache, mustard tee) | **The man under the house: the LEAD** | **about 60%** (1.2–3.0, 7.8–17.8 in most frames, 22.4–29.2, 31.3–34.2) | Stands slightly stooped (spine flex, knees soft). No kneeling, crawling or sitting. Hands apart; half-raised palms when caught. |
| OLDER (flat cap, glasses) | The neighbour who spots him and calls | about 12% (0–5.4) | Hose in his right hand (Child Of), phone in his left (Child Of from the pocket pull at 3.0 s). Standing only. |
| WOMAN | The mother upstairs | about 20% (19.4–34) | Standing at the counter or walking. Two-hand hold on a paper bill. No seating. |
| (no rig) Police | The cruiser (free model) parks at the kerb; flashlight beams (spot lights) pour through the hatch | n/a | No officer bodies on screen. No siren SFX: the lightbar flashes silently. |
| (no rig) Father and daughter | Implied: crayon drawing "MOM DAD ME" (3 figures) on the fridge, small pink sneakers, a teddy, the pink bike on the porch, a man's jacket on a hook | n/a | All text faces the camera unmirrored. |

## Sets (free first; see CREDITS)
1. **Exterior street, bright day:** a two-storey suburban house (pale-yellow siding, white trim) on a raised foundation, with a white lattice skirt and a **small hinged crawl-space hatch** (0.9 m wide x 1.1 m high, brass latch).
   Neighbour's white picket fence and roses in the foreground, green lawn, a mailbox, a pink kid's bike on the porch, a cyan sky HDRI (Poly Haven, e.g. `kloofendal_48d_partly_cloudy` or similar bright sky).
   Sources: a Sketchfab CC0/CC-BY suburban house, or a procedural box-house with a siding texture (Poly Haven `wood_planks`/painted), plus Poly Haven fence, plants and rose models. US police cruiser: a Sketchfab CC0/CC-BY "police car" or a Quaternius car recoloured black and white with a lightbar.
   **Cut-away rule:** the east side wall, the east foundation and the east soil are omitted. Exterior beats are framed from the front-west 3/4 so the cut never shows.
2. **Den (crawl space), interior cross-section:** about 6 m wide x 4 m deep, ceiling joists 1.85 m from the dirt floor, so MAIN's head is about 5 cm under them.
   Painted teal cinder-block walls (cool tone for the style gate), a warm rug over plywood flooring, a sagging mattress against the back wall (props only, nobody sits).
   **3 mismatched TVs** stacked on crates (cyan screens), **2 consoles** with blinking LEDs and controllers on the rug, a **kitchenette** (hot plate with a pan, kettle, mini-fridge, microwave on a crate), **string fairy lights plus one bare pendant bulb** hanging between the joists.
   An **orange extension cable** runs along the joists to a **grey meter/junction box** on the foundation wall, and a **wall calendar** hangs by the TVs. The interior is bright and warm (string lights + TV glow + a soft warm key); it is never a dark hole.
3. **Living room above (same house):** cream floorboards (cross-section shows boards, subfloor and joists, about 30 cm in total), a teal feature wall, a kitchen counter, a fridge with the crayon drawing, small pink sneakers by the door, a teddy and toy blocks, a window with the cyan sky.
   Sets 2 and 3 are the same model stacked. The cross-section wide (B14) shows the roof, the living room, the floor slab, the den and the stylised orange-brown soil, all under a bright sky.

## Phase D: beat table (VO phrase, then screen, cast, camera, animation, SFX with visible source)
Camera: one continuous path. A new framing about every 1 s (push, arc, tilt or rack) and no hold over 1 s. Captions sit mid-lower (about 62–72% height); key action stays in the top 55%.
Highlight device: a 2-frame white-cyan outline pulse plus a glow on each named object on its word (NL-K pipeline from C27).

| # | VO (start s, frame) | On screen | Cast | Camera | Key animation | SFX (visible source, frame) |
|---|---|---|---|---|---|---|
| B1 | "A neighbor spotted" 0.00 (f1) | Bright day. Close-up of OLDER's face and glasses over the picket fence, hose spraying roses | OLDER | 50 mm close-up, slow push; he is in the top half | Spray on, f1. Eyes widen at f12, brows up, the hose arm lowers so the spray dips, he leans forward | Hose spray f1 (fades at f40); cloth rustle f20 |
| B2 | "a man sneaking underneath" 0.96 (f58) | Whip-pan along his eyeline to the yellow house. MAIN crouch-walks (stooped, bent knees) to the lattice hatch, looks over his shoulder, opens the hatch with his right hand and ducks in | MAIN | Whip (f58–f72), then a low 3/4 tracking shot from the front-west; the hand side faces camera | Mocap sneak-walk with foot lock. Look-back at f95 (alert face). Right hand grips the latch (fist round it, Child Of) at f118; hatch swings open f122. He steps in head-first and stoops through by f170; the hatch swings shut f178. **Outline the hatch at "underneath" (f95)** | Footsteps on grass f75–f115 (each foot-plant); latch click f118; hinge creak f122; whoosh on the whip f60; hatch tap shut f178 |
| B3 | "a family's house" 2.08 (f125) | The camera rises to show the whole house facade: pink bike on the porch, mailbox | none | Crane up, f125–f180 | Pink bike highlight at "family's" (f137); hatch settles shut | (none beyond B2's hatch) |
| B4 | "and immediately called the police." 3.00 (f180) | Rack back to OLDER (fence foreground): he pulls a phone from his shirt pocket and lifts it to his ear. Insert-style push onto the screen, which reads "Calling 911". The police cruiser rolls in at the kerb behind him | OLDER | Arc right to OLDER at f180–f215, push to phone f215–f250, pull back to reveal the cruiser f250–f320 | Phone Child Of his left hand from f190 (thumb on the screen; the screen faces camera, unmirrored). Cruiser drives in f255–f310 with the lightbar flashing silently. **Highlight the phone (f205) and the cruiser (f262, "police")** | Cloth/pocket f188; phone tap f215; tyres on asphalt f255–f310; car-door thunk f318 (door opening visible) |
| B5 | "When officers forced open the door beneath the house," 5.40 (f324) | Low push across the lawn to the hatch. Two flashlight beams (spot lights from off-frame left) hit it. The hatch shudders twice, then bursts inward and the latch flies off | none visible (beams = officers) | Ground-level push f324–f440. **Push-through transition:** the camera passes through the open 0.9 m hatch at f440–f470 (keep 15 cm clearance; no clipping) | Beams sweep on at f330. Thump-shakes at f368 and f385 ("forced"). Burst open at f400 ("open"); hatch swings 100° inward. **Highlight the hatch at "door" (f407)** | Two wood thumps f368, f385 (hatch shaking); crack + hinge slam f400; latch tinkle f410; whoosh on the push-through f445 |
| B6 | "they found a man standing inside" 8.12 (f487) | Inside the den: MAIN stands frozen in the beams, stooped under the joists, squinting, half-raised open palms (hands apart), eyes wide | MAIN | Medium shot to close-up on his face f487–f550 (head clear, never cropped) | Startle at f490 (shoulders up). Hands rise to chest height, palms out, f495–f520. Squint, then a sheepish grimace at f540. Weight shifts so he never freezes | Cloth rustle f495; shoe scuff on the plywood f520 |
| B7 | "what looked like a small apartment." 9.64 (f578) | Reveal: the camera arcs back and up, and the warm den opens up (string lights, rug, mattress, crates). MAIN stays in the left third | MAIN | Arc and pull-back f578–f700 (stay inside the room; the east side is open, so there is room to pull) | Fairy lights twinkle. MAIN's eyes follow the beams. **Outline sweep around the room at "apartment" (f653)** | Soft whoosh on the arc f580 |
| B8 | "He had multiple televisions," 11.92 (f715) | 3 stacked TVs blink on one after another, cyan glow | MAIN (edge of frame, glancing) | Whip-pan right to the TV stack f715–f740, then a slow rise past screens 1, 2 and 3 | TV on at f737, f752, f767 (staggered). **Highlight each TV as it powers on** | Whoosh f716; CRT/TV power-on clicks f737, f752, f767 |
| B9 | "gaming consoles," 13.60 (f816) | Tilt down to 2 consoles under the TVs, LEDs lighting, controllers on the rug | none | Tilt down plus push f816–f880 | Console LEDs on at f830 and f838. **Highlight both** | Console power beeps f830, f838 (small, clean) |
| B10 | "a kitchen," 14.78 (f887) | Pan left past MAIN to the kitchenette: the pan sizzles on the hot plate, the kettle puffs steam, the mini-fridge light glows | MAIN (passes in foreground; nervous glance at the kitchen) | Lateral truck left f887–f930 | Steam puffs (low-res smoke or alpha cards). **Highlight the kitchenette at f890** | Sizzle f890–f930 (pan visible); kettle hiss f900 |
| B11 | "and even lights hanging from the ceiling," 15.54 (f932) | Tilt up to the joists: fairy-light strings and the bare pendant bulb sway gently | none (MAIN's head top in the bottom of frame at f1000+) | Tilt up plus rise f932–f1060 | Lights pulse brighter at "lights" (f952); the pendant sways ±6°. **Highlight the string lights and bulb (f952)** | Faint cable creak with the sway f960 (subtle) |
| B12 | "all powered by electricity" 17.82 (f1069) | Follow the orange cable along the joists to the grey meter box on the foundation wall; the cable is spliced in with tape. The meter wheel spins fast and the digits roll | none | Track along the cable f1069–f1140, push to the meter f1140–f1165 | **Energy pulse:** glowing cyan dashes run along the cable from meter to TVs (shader offset animation). Meter wheel at 6 rev/s. **Highlight the cable (f1069) and meter (f1143, "electricity")** | Meter whir f1145–f1165 (wheel visible) |
| B13 | "the family upstairs was unknowingly paying for." 19.38 (f1163) | **Reveal R3:** the camera pulls out of the den's open east side, rises past the floor section and frames the living room above. WOMAN at the counter opens an electricity bill and frowns at the big total. She shrugs and puts it down, unaware | WOMAN, with MAIN's den visible below the frame edge | Pull out plus crane up f1163–f1240, then a medium on WOMAN f1240–f1300 (camera stays outside the cut plane; it never passes through the floor mesh) | Hold on bill: two hands at the sheet edges (Child Of the right hand, left hand pinching, fingers posed per bone). Frown at "paying" (f1293). The bill's total, e.g. "$384.20", faces camera. **Highlight the bill (f1293)** | Paper crinkle f1250; paper slap on the counter f1310 |
| B14 | "He was living so close to them" 22.42 (f1345) | Vertical cross-section framing: WOMAN's feet walking on the boards above, MAIN's head just under the joists below, the thin floor between them. The hatch is shut and there are no beams (life before the bust) | WOMAN + MAIN | Slow crane down f1345–f1430, framing both floors | WOMAN walks 3 steps (foot lock). MAIN, stooped, tilts his face upward and his eyes track her steps. **Outline pulse on the floor slab at "close" (f1400)** | Footsteps on the floorboards f1350, f1380, f1410 (her feet visible); dust trickle from the joists f1385 |
| B15 | "that he could hear their private conversations through the floor." 24.00 (f1440) | WOMAN talks toward off-screen right (dad), gesturing. Below, MAIN holds his cupped right hand near his ear (about 3 cm gap, never touching) and leans up toward the joists. Cyan sound-ring ripples travel down through the boards to his ear | WOMAN + MAIN | Push in to the floor section f1440–f1560; the last 0.5 s is a close-up of the boards with MAIN's ear just below | Her mouth moves and her hands gesture (apart). His eyebrows rise and he gives a sly half-smile at "private" (f1500). The rings pulse at f1450, f1500 and f1560. **Highlight the floor at "floor" (f1590)** | No voices (the VO carries it). Floor creak f1470 (her weight shift visible) |
| B16 | "And by the time police discovered him," 26.86 (f1612) | **Callback:** pull back to the den floor. The hatch bursts open again, the beams flood in, and MAIN spins round and raises his hands (the B6 pose) | MAIN | Pull back plus drop f1612–f1700 | Hatch bursts at f1650 ("time"). Turn f1660–f1690. Hands up f1700 ("discovered"). **Highlight the beams/hatch at "police" (f1680)** | Hatch crack and slam f1650; shoe scuff on the turn f1670; whoosh on the pull f1615 |
| B17 | "the parents and their little daughter" 29.34 (f1760) | Crane up to the living room: the fridge drawing "MOM DAD ME" (3 crayon figures), the small pink sneakers by the door, the teddy. WOMAN is in the frame edge | WOMAN | Crane up to the fridge f1760–f1810, then slide to the sneakers f1810–f1870 | **Highlight the drawing at "parents" (f1763) and the sneakers at "daughter" (f1816)**. WOMAN moves around the kitchen | Soft whoosh on the crane f1762 |
| B18 | "had been living directly above this stranger" 30.62 (f1837) | **Full dollhouse wide:** roof, living room with WOMAN, floor slab, den with MAIN hands-up in the beams, soil, cyan sky | WOMAN + MAIN | Big pull-out f1870–f1960 (from 0.5 m to about 9 m; the camera stays east of the cut plane) | A glowing vertical dashed line drops from WOMAN's feet to MAIN's head at "directly above" (f1880–f1910). **Outline MAIN at "stranger" (f1943)** | Whoosh on the pull-out f1872 |
| B19 | "for nearly three months." 32.82 (f1969) | Push into the den to MAIN's wall calendar: three month pages with red Xs; the third is nearly full. The pages flip MONTH 1, 2, 3 and the last Xs stamp in | MAIN (shoulder foreground) | Fast push f1969–f2030 to a calendar close-up, then a slow drift | The pages flip at f1985, f2005, f2025 ("three months" lands at f2030). **Highlight the calendar at "three" (f2004)** | Page flips f1985, f2005, f2025; marker squeak f2040 |
| B20 | Tail and logo 34.30–36.00 (f2058–f2160) | Pull back to the bright full-house cross-section; the **DA KRAS FILMS logo** sits in the top-centre band for 1.7 s | MAIN + WOMAN (idle, alive) | Slow pull-back with no hold (keeps drifting) | Lights twinkle; MAIN lowers his hands sheepishly | None (bed only) |

The CC-BY credit line shows from 26.0 s to 31.0 s (end minus 10 s to end minus 5 s), small, under the captions.

## Build notes (practical for CPU, ≤120 s/frame target, aim for 40–70 s at full resolution)
- One house model. Exterior beats (0–7.4 s) hide the den interior lights; the den beats hide the street props that can't be seen (use keyframed hide_render, not deletion).
- Beams: 2 spot lights with gobo-free cones plus a little volumetric-free glow (emissive cone mesh, alpha 0.1). No volumetrics.
- Steam and dust: alpha-card sprites, not a fluid sim. Sound rings: animated emissive torus meshes scaled down through the floor.
- TV screens: emission images (cyan UI or game-like abstract shapes, no real-game IP). Calendar, bill, drawing and phone: image textures with readable unmirrored text.
- Seats: none used. Low poses: MAIN stooped only (spine 15–25° forward, knees bent 10°). Check from front, side and 3/4.
- Hand contacts (only 4): the hatch latch (MAIN, B2), the hose and phone (OLDER, B1/B4), the bill (WOMAN, B13). Each needs a 1080x1920 hand-crop check. Fallback: frame the hand out.
- Cut-away camera rule: from f1163 the camera stays on the open (east) side of the house; never pass through the floor, walls or soil.
- Grade: the exterior is cyan sky + yellow house + green lawn; the den is teal walls + warm lights + cyan TVs. style_check.py must pass on test frames.

## Phase E: audit (AUDIT_CHECKLIST.md)
### Pass 1
| Test | Result | Note |
|---|---|---|
| Nine-layer per shot (1–3, 6–9; 4–5 skipped by rule) | PASS with 3 fixes | see fixes |
| MUTE | PASS | Neighbour, hatch, den tour, cable to meter, bill, ear to floor, dollhouse wide and calendar read without the VO |
| CLARITY | PASS | One subject per beat, no side action |
| PREDICTABILITY | FAIL | Draft had B12 to B13 as a straight cut-like pan with no surprise → **fix: the energy-pulse cable plus the pull-out reveal of the family above (R3)** |
| CONTINUITY | FAIL | Draft kept the police beams on during "hear their conversations" (the bust and the eavesdropping at the same time) → **fix: the hatch is shut and the beams are off from f1069; the bust replays at B16 as a callback** |
| PERFORMANCE | PASS | Expression changes are listed per beat; MAIN shifts weight while caught |
| PAYOFF | PASS | "What did he see?" is answered at B2; the hatch bust pays off twice; "directly above" pays off in the B18 wide |
| REWATCH | PASS | (1) the pink bike on the porch at 2 s sets up the daughter; (2) the energy dashes on the cable still flow in the B18 wide; (3) the calendar is visible by the TVs from B8 |
| PRODUCTION | FAIL | Draft had two officer rigs forcing the hatch (5 rigs) → **fix: no officer bodies; beams plus the cruiser; 3 rigs only.** The push-through hatch is flagged: the fallback is a whip past the hatch frame edge, then a 0.2 s rack into the den |
| ORIGINALITY | PASS | Own house design, colours and devices; no reference shots copied. No DCU recurring characters (client rule) |
| Fault gates | PASS | Never dark (frame 1 is daylight; the den is warm and bright); no holds over 1 s; logo 1.7 s; SFX all visible (no siren, phone ring or voices); no gore; facts sourced |
| NEG test | PASS | Every named object has an outline on its word (TVs, consoles, kitchen, lights, cable, meter, bill, floor, drawing, sneakers, calendar); no particle clutter; no static texture ending (B20 keeps drifting) |

### Pass 2 (after the fixes)
All tests PASS. Remaining risks:
1. The VO file shift (above): use the md5 ed8b3aca... file.
2. The push-through of the 0.9 m hatch (B5): check the camera clearance per frame; the fallback is described above.
3. WOMAN's bill hold (B13): close-up fingers. Fallback: the bill lies on the counter and she leans over it with her hands on the counter edge.
4. The phone screen text "Calling 911" and the bill must read unmirrored. Check in a 1080 still.
5. Cross-section framing: keep the cut faces capped (solid soil, wall and floor section caps) so no hollow mesh shows in the B18 wide.
