# FIC-003 The Astronaut Who Found a Suburb Floating in Space: Final Animation Production Plan
VO: not recorded yet. Timed from the script at 2.7 words/s plus 0.4 s per sentence break, with 0.5 s lead-in and a 3.1 s tail.
Target **55.5 s · frames 1–3331 @60 fps** (frame = 1 + round(s×60)). Plan v1 · **Status: AUDITED (pass 2), pending VO**. When
`blender/director/vo/FIC-003_VO.mp3` lands, retime with `pipeline/retime_to_vo.py` and run `fix_scene_time.py`.
Folder `blender/FIC-003_v201`, branch `claude/fic-003-v201`. Script source: `blender/briefs/sheet_dec23/SCRIPTS.md` (122 words counted, the sheet says 123).

## Phase A: research & comprehension (kept light, as briefed)
- **Genre:** fiction / uncanny twist. There are no real-world facts to verify, but the real-space details must read correctly:
  - EVA suits carry helmet lights and a wrist-cuff checklist. The SAFER jet pack moves an astronaut with small nitrogen puffs ([NASA SAFER](https://www.nasa.gov/reference/simplified-aid-for-eva-rescue-safer/)).
  - Earth textures: NASA Blue Marble, public domain ([NASA Visible Earth](https://visibleearth.nasa.gov/collection/1484/blue-marble)). ISS module meshes: NASA 3D Resources ([github.com/nasa/NASA-3D-Resources](https://github.com/nasa/NASA-3D-Resources)), free under the NASA media guidelines.
  - Sound does not travel through vacuum. Exterior events stay silent (the VO itself says "silently"). See the SFX policy.
- **Needed:** MAIN in an EVA suit, the station module and truss, Earth, 8–10 floating house lots (lawn slab, house, fence, car, mailbox), one interior (dining room + living room: dinner, CRT TV, sideboard photos, wall photo, picture window), the childhood home with a porch and a teal door, and WOMAN as the mother.
- **Beats:** routine → impossible house → a whole suburb → inside, warm dinner (still lived in) → 1997 TV → missing people → his own family, dated TOMORROW → the station vanishes → his childhood home → his dead mother: "You took longer than the others."
- **Tone:** eerie, quiet, wondrous. No comedy, no side gags (client rule). Bright sunlit space, never horror-dark.
- **Visually hard:** suit and visor on the rig, the dissolve and materialise effects, the mother's step and line, density in orbit without a toy-diorama read.

### Key decisions
1. **Helmet on for the whole film, with a clear visor.** The visor is a Transparent BSDF mixed with a weak (0.04) fresnel glossy that catches the rim only. Its shadow and transmission rays are off. A visible LED strip inside the helmet rim keys his face warm. Reason: his face reads on every beat with zero hand contacts (taking the helmet off would add a two-hand grip and a costume swap), and suit continuity stays simple.
2. **Zero-g inside the house, but the house behaves as if it were on Earth:** plates sit, steam rises straight up and the TV plays while he floats. That contradiction is the eerie cue (and a rewatch detail), and it removes every walk cycle for MAIN.
3. **Spine prop = the date** (VI-100). His wrist cuff shows **JUL 14** in Shot 1, and the family photo's stamp reads **JUL 15** in Shot 11, framed side by side. "Taken tomorrow" passes the MUTE test. Use no year, so the film never dates.
4. **His family photo = MAIN (mustard tee, civilian) + YOUNG as his teenage son**, shoulders touching with no hands, posed in front of the **yellow house with the teal door**. That house later materialises as his childhood home (a planted callback). WOMAN is NOT used in the photo, so she reads only as the mother.
5. **The mother = WOMAN** with grey-streaked hair (a hair material tint) and her rugby shirt recoloured to a soft rose cardigan texture. No cloth sim.

## Phase B: creative exploration
| # | Idea | Orig. | Clarity | Ent. | Ret. | Emo. | Feas. |
|---|---|---|---|---|---|---|---|
| 1 | Literal EVA chronicle: follow MAIN outside → inside → window → porch | 3 | 5 | 3 | 3 | 4 | 5 |
| 2 | World seen in his visor reflection | 4 | 2 | 3 | 3 | 3 | 2 (blocks the face, a studio fault) |
| 3 | Date-spine + "Earth physics" contradiction + loop ending: the suburb is a collection, and his house joins it | 4 | 5 | 4 | 5 | 5 | 4 |
**Chosen:** 1 + 3. The literal route keeps every VO phrase readable, and approach 3 adds the date spine, the uncanny physics and a bookend loop (VI-113).

## Phase C: visual narrative architecture
- **Hook (frame 1):** MCU of MAIN's sunlit face through the clear visor, mid-action (wrist raised, reading the cuff). Behind him the bright Earth limb fills the lower 60% of the frame, a white station module sits on the right, and a tiny house tumbles out of focus at top right. The image is bright, warm on cool, and already impossible.
- **Primary line:** the narrated story only. MAIN is on screen about **73%** of the runtime (lead, astronaut) and WOMAN about 13% (mother). Close-ups (face, wrist, palm, dinner, TV, photos, door) ≈ **56%**.
- **Secondary line / background / DCU:** none (client rule). The only "background" is the suburb drifting on the narrated beats.
- **Escalation:** one house → many → lived-in → wrong time (1997) → missing people → him (tomorrow) → his way home erased → his dead mother.
- **Anticipation threads:** wrist date (Sh1) → photo stamp (Sh11). Yellow house in the photo (Sh10) → materialises (Sh14–15). "The others" (Sh18) → the missing faces (Sh8) and the suburb (Sh19).
- **Loop ending:** a pull-out from the porch reveals the childhood home now drifting among the neighbourhood, where the station used to be. MAIN is a small lit figure in the mint house's window, and the composition rhymes with frame 1 (Earth limb, house at top right).
- **Camera route:** exterior truss → over the module to the suburb → glide down the floating street → through the mint house door → dining room → living room → photo wall → picture window → (through the window opening, or a path-jump fallback) → childhood porch → pull-out to orbit.

## Beat table (estimated; retime to the VO)
| # | VO | Start–end s | Frames |
|---|---|---|---|
| B01 | During a routine space mission, an astronaut sees something impossible drifting beyond the station. | 0.50–5.69 | 31–342 |
| B02 | A suburban house. | 6.09–7.20 | 366–433 |
| B03 | Then another. | 7.60–8.34 | 457–501 |
| B04 | Soon an entire neighborhood floats silently in orbit — lawns, cars, mailboxes, everything perfectly intact. | 8.74–13.92 | 525–836 |
| B05 | He enters one house. | 14.32–15.80 | 860–949 |
| B06 | Dinner is still warm. | 16.20–17.69 | 973–1062 |
| B07 | A television is playing a news broadcast from 1997. | 18.09–21.42 | 1086–1286 |
| B08 | Family photos show people reported missing decades ago. | 21.82–24.78 | 1310–1488 |
| B09 | Then he notices something worse. | 25.18–27.03 | 1512–1623 |
| B10 | On the wall is a framed photograph of his own family. | 27.43–31.51 | 1647–1891 |
| B11 | Taken tomorrow. | 31.91–32.65 | 1915–1960 |
| B12 | He rushes back toward the station. | 33.05–35.27 | 1984–2117 |
| B13 | But through the window, he watches the station disappear. | 35.67–39.00 | 2141–2341 |
| B14 | In its place, another house slowly materializes. | 39.40–42.00 | 2365–2521 |
| B15 | His childhood home. | 42.40–43.51 | 2545–2611 |
| B16 | The front door opens. | 43.91–45.39 | 2635–2724 |
| B17 | And his mother, who died years ago, steps outside and says: | 45.79–49.86 | 2748–2993 |
| B18 | "You took longer than the others." | 50.11–52.34 | 3008–3141 |
| tail | (pull-out, logo 53.5–55.5 s) | 52.34–55.50 | 3141–3331 |

## Phase D: shot plan
Common to all shots. **Fields 6–8:** no secondary or background characters. Environmental motion = slow drift or rotation of the narrated objects only. **Field 13:** the camera never holds still more than 0.5 s, with a new framing every 0.6–0.9 s (VI-129). **Field 17:** suit, visor and lighting are continuous, the sun is fixed top-left in orbit, and the interior has warm practicals and teal walls. Highlight = neon rim outline (VI-131) on the noun, 12 frames in and out, one object at a time. Captions sit in the mid-lower band, so key action stays in the upper 55%.

**Sh1 · 0.00–5.90 s (f1–354) · B01.** (1–3) Opening. (4) MAIN floats beside the module, reads his wrist cuff, then sees the house. (5) Calm and routine → eyes narrow → eyes widen, brows up, jaw drops (VI-138 peak on "impossible", f~250). The eyes lead the head-turn screen-right. (9) MCU visor, 24 mm, low angle with Earth behind. (10) f1–110: slow 15° orbit. f110–150: push to an ECU of the cuff display "EVA 3 · JUL 14" (on "routine space mission"). f150–230: tilt back up to the face. f260–354: whip over his right shoulder past the module edge (≥0.3 m clearance) to an over-shoulder; the house goes from soft to sharp (rack focus) on "drifting beyond the station". (11) Face → cuff → house. (12) Hook image plus a rack-focus reveal. (14) Helmet-internal breath bed (soft, steady); suit fabric creak f40 (arm raise) and f230 (arm drop); cuff display beep f120 (the display visibly lights); whoosh f262 (whip). (15) MAIN (EVA suit overlay), module + truss, Earth, house A (pastel blue). (16) Float pose: knees softly bent, elbows 90–100°, small 2-second breathing drift. Left forearm raised to the cuff, no contact. Two tiny SAFER puffs (sprite cones) f300 for a slight yaw.

**Sh2 · 5.90–7.40 s (f355–444) · B02.** (4) House A tumbles slowly in sunlight on its lawn slab: picket fence, porch, curtains. (5) Foreground left: MAIN's helmet edge and visor profile, eyes tracking. (9–10) Over-shoulder push-in toward the house, which grows from 30% to 60% of the frame. Earth fills the bottom. (11–12) Outline on the house at "house" (f~400). (14) Whoosh-lite f356 (push start); breath continues. No exterior sound. (16) The house rotates 8°/s on two axes; the soil underside is a clean, rounded, stylised slab.

**Sh3 · 7.40–8.55 s (f445–513) · B03.** (4) House B (yellow-orange) slides out from behind house A. (5) MAIN's head turns a beat behind it (VI-021); small headshake. (9–10) Truck right 1.5 m with a slight roll. (12) Pattern of two. Outline on house B at "another" (f~470). (14) Suit creak f460 (head turn).

**Sh4 · 8.55–14.10 s (f514–846) · B04.** (4) Pull up and out: 8–10 lots in a loose ring over Earth, then a glide down the "street". (9–10) f514–600: crane up to a high wide, MAIN as a small figure lower-left for scale (never a miniature read). f600–846: dolly glide between the lots, one noun per beat. Outlines in order: **lawns** f~720 (CU of a lawn edge with a sprinkler head, no water); **cars** f~760 (a red hatchback drifts past the lens, wheels on its driveway slab); **mailboxes** f~790 (a blue mailbox with its flag up passes close); **intact** f~820 (a porch light glowing, a window with curtains). The glide ends on the mint house's porch. (12) A new object every 0.6 s. Earth stays ≥40% of the frame, so it is never black-dominant. (13) The glide hands off to MAIN arriving into frame right on jet puffs. (14) Whoosh f600 (glide start); soft whoosh-bys f755 (car) and f785 (mailbox), which count as camera-move whooshes, not object sounds; SAFER hiss f830 (puff visible). (16) Instanced lots with LODs, each rotating 2–5°/s.

**Sh5 · 14.10–16.00 s (f847–960) · B05.** (4) MAIN drifts to the mint house's front door and lays his **right palm flat** on it. The door swings inward and warm light spills out. (5) Hesitation (2-frame stop), then resolve: a small exhale, chin down. (9–10) Camera on the hand side, over his right shoulder. Push with him through the doorway, keeping ≥0.3 m from the frame and jamb. (16) Palm contact: fingers together, slightly curled, fingertips on the door surface (±1 cm), wrist neutral. Door hinge 0→85° over 40 frames from f880. (14) Glove-on-wood thud f878 (muffled, contact-conducted); door hinge creak f885 (muffled); suit creak f900.

**Sh6 · 16.00–17.90 s (f961–1074) · B06.** (4) Dining room in teal paint, a table laid for four, a roast dinner with steam rising straight up. (5) MAIN's visor enters the top of the frame leaning in; eyes on the plate, brows knit. (9–10) CU of the plate from table height; a slow arc around it brings his face into the background. (11–12) Outline on the dinner at "dinner" f~975. The steam column reads as warm (it gently wavers). The upright steam and settled plates against his floating body is the rewatch contradiction. (14) Room tone bed starts (house interior); faint plate clink f1000 (MAIN's floating knee nudges the table edge visibly: a 1 cm plate shift). (16) Steam = 3 noise-alpha cards, no particles.

**Sh7 · 17.90–21.60 s (f1075–1296) · B07.** (4) Camera tracks from the dinner to the living room: a CRT TV playing a news broadcast. Lower third "NEWS · MARCH 14 1997" with a scrolling ticker and a scanline roll; a 2D anchor box showing an OLDER portrait (optional, see risks). (5) MAIN floats into foreground left, his face lit by the TV glow. Squint, then a slow lean back. (9–10) Lateral track 2 m, then a push into the screen until it fills 70% of the frame (no push-through). (11–12) Outline on the TV at "television" f~1100; the "1997" text pulses and gets its own outline at "1997" f~1270. (14) TV audio: muffled news murmur, no intelligible words, −24 dB under the VO, from f1080; CRT hum. (15) Poly Haven retro TV, sofa, lamp, rug, 25+ props.

**Sh8 · 21.60–25.00 s (f1297–1500) · B08.** (4) Pan along the sideboard: three framed photos (portraits of YOUNG, OLDER, SECOND). As the camera passes, each gets a red diegetic tag: "MISSING 1979", "MISSING 1986", "MISSING 1992" (VI-134). (5) MAIN's gloved right hand hovers and points at the second frame, never touching; eyes flick frame to frame. (9–10) Slow truck left 1.2 m at sideboard height, rack focus frame to frame (f/2.8 per frame, never blurry overall). (12) Three-beat stagger: tags pop with overshoot at f1330, f1380 and f1430. (14) Tag pops are UI, so no SFX; suit creak f1340 (point).

**Sh9 · 25.00–27.25 s (f1501–1635) · B09.** (4) MAIN freezes. His eyes slide screen-left, then his head turns slowly (eyes → head → shoulders). (5) Blink, then a fixed stare, breath quickening. (9–10) ECU of the visor; the camera orbits 60° around the helmet to follow his eyeline, ending as an over-shoulder on a wall. (12) Open question: worse than what? (14) Breath (slightly faster, NOT a gasp); suit creak f1560.

**Sh10 · 27.25–31.75 s (f1636–1905) · B10.** (4) A large gilded frame on the teal wall: MAIN (mustard tee) and YOUNG (son), shoulders touching, in front of a yellow house with a teal door. (5) MAIN drifts closer. His face moves from disbelief to a slow head shake, mouth slightly open. (9–10) Over-shoulder push to the frame; at "his own family" (f~1850) the camera slides so his real visor face sits beside his face in the photo (a face match). (11–12) Outline on the frame at "photograph" f~1760. (14) Suit creak f1700; soft SAFER hiss f1660.

**Sh11 · 31.75–32.90 s (f1906–1974) · B11.** (4) Macro on the photo's corner date stamp **JUL 15** (orange digital font). His raised left wrist cuff **JUL 14** enters the bottom of the frame beside it, both in focus, without touching. (11–12) "15" outline pulse on "tomorrow" f~1940. Snap zoom-in 10%. (14) Cuff beep f1915 (display lights up); suit creak f1910.

**Sh12 · 32.90–35.50 s (f1975–2130) · B12.** (4) MAIN spins 180° on two SAFER puffs and jets head-first across the living room toward the front picture window, where the station shines in the distance. (5) Panic: eyes wide, mouth set. (9–10) Whip-follow from a side-rear 3/4, then a chase dolly behind, keeping ≥0.4 m from the sofa and lamp. (12) The first fast move since Sh4 is the energy spike. (14) Whoosh f1980; SAFER hiss f1985 and f2000; suit creak f1990. (16) Arms forward, elbows bent, legs trailing slightly. Motion blur on.

**Sh13 · 35.50–39.20 s (f2131–2352) · B13.** (4) He stops at the window and lays his right palm flat on the glass. Outside, the station dissolves upward from the bottom (noise mask with a bright cyan edge, VI-130 style, no particles). (5) Disbelief → a small head shake → his mouth forms "no". (9–10) Over the right shoulder (the hand side) through the window; at "disappear" (f~2320) the camera slides to his profile CU, his face lit cyan by the dissolve edge. (11–12) Outline on the station at "station" f~2290, then it dissolves. (14) Glove-on-glass thump f2145 (contact, he is inside the air-filled house); breath bed. The dissolve itself is silent (vacuum, deliberate). (16) Palm 1 cm off the glass surface, fingers together, wrist neutral. Dissolve 0→1 over f2250–2350, keyed (not Scene Time).

**Sh14 · 39.20–42.20 s (f2353–2532) · B14.** (4) Where the station was, a house materialises: its lawn slab first, then walls and roof assemble bottom-up with a warm gold edge. (5) MAIN's profile stays in the frame edge, eyes tracking upward. (9–10) Slow push past his shoulder toward the glass, stopping 0.5 m short. (11–12) Outline on the house at "house" f~2410. (14) Breath; suit creak f2380. No exterior SFX.

**Sh15 · 42.20–43.75 s (f2533–2625) · B15.** (4) The camera leaves through the window opening (the pane is hidden by keyed `hide_render` + `hide_viewport` f2535–2560) and glides to the childhood home: yellow siding, teal door, porch light, the same house as the family photo. (9–10) Fast push-through, then decelerating to a porch MCU. (12) Callback recognition. Outline on the house at "home" f~2590. (14) Whoosh f2536. (**Fallback:** a hard cut via a camera path jump at f2533.)

**Sh16 · 43.75–45.60 s (f2626–2736) · B16.** (4) CU of the teal door. The brass knob turns by itself (no hand) and the door swings inward, a bright warm hall glowing behind it. (9–10) Slow push with a slight low angle. (12) Outline on the door at "door" f~2650. (14) Latch click f2640; hinge creak f2650 (the porch is an Earth pocket: camera at the source, low level).

**Sh17 · 45.60–49.95 s (f2737–2997) · B17.** (4) The mother (WOMAN) steps over the threshold onto the porch, two steps, warm and calm, in the porch light. f2840–2900 insert: MAIN's visor CU at the window (path jump), eyes glistening, lips form "Mom?". Back to her at f2900. (5) Mother: soft smile, head tilt, hands relaxed at her sides. MAIN: shock dissolving into grief. (9–10) Medium-full of her, then a slow push to MCU. (11–12) On "who died years ago" her silhouette carries a pale cyan rim glow for 0.5 s (VI-130, the ghost cue) without fading. (14) Footsteps on porch boards f2760 and f2790; cardigan rustle f2770; MAIN's breath during the insert. (16) Mocap step with foot lock (CMU walk start), arms swinging gently with bent elbows. Lip sync starts at "says" (it is the VO's line).

**Sh18 · 49.95–52.60 s (f2998–3156) · B18.** (4) MCU of the mother speaking "You took longer than the others" with a gentle, knowing smile. (5) Jaw and viseme keys per syllable. Brows lift on "longer"; on "others" her eyes glance off-left toward the suburb. (9–10) Slow push-in, 35 mm, warm porch light and Earth glow rimming her. (12) The twist line on a face. (14) No SFX (the VO carries it); faint porch room tone only.

**Sh19 · 52.60–55.50 s (f3157–3331) · tail.** (4) Pull-out from the porch: the childhood home sits among the floating suburb, where the station used to be, and MAIN is a lit figure in the mint house's window. (5) The mother stays in the doorway (idle breathing, slight sway); MAIN's palm is still on the glass. (9–10) Continuous pull-back and rise. It ends composed like frame 1: Earth limb bright at the bottom, a house at top right, sun glint. (12) Loop and bookend. **DA KRAS FILMS logo** in the top band, 53.5–55.5 s (2.0 s). (14) Whoosh f3160 (pull start); room tone fades to the suit bed.

## Caption plan
Mid-lower band (centre about 66% of the height, from HQ_V2 caption style), 1–4 words per chunk, each leading its picture by 6–12 frames (VI-135). Highlighted words (colour pop matching the outline): *impossible, station, house, another, neighborhood, lawns, cars, mailboxes, intact, enters, dinner, warm, television, 1997, missing, worse, photograph, family, tomorrow, rushes, disappear, materializes, childhood home, door, mother, died, others*. The quote is set in italic quotation marks. Captions are off during the logo. The CC-BY credit line runs 45.5–50.5 s, small, under the captions.

## SFX policy (flagged for client sign-off)
- In vacuum, distant objects (houses, cars, the station dissolve and materialise) make **no sound**. That silence is literal ("floats silently").
- **Visible-source sounds that are allowed:** soft helmet-internal breathing and suit creak **only while his helmet is on screen** (no gasps); SAFER hiss only when a puff is visible; contact sounds (glove on door or glass) conducted through his body; inside the house, room tone, the TV murmur and a plate clink; at the porch (an Earth pocket), the latch, hinge and footsteps; whooshes on fast camera moves (studio rule).
- Never total silence: the suit-interior hum bed runs outside, room tone inside. No bells, clocks, heartbeats, stingers or phone sounds.

## Phase E: audit
**Pass 1 failures:**
1. **MUTE.** "Taken tomorrow" could not be read without the VO. Fix: the cuff date is set up in Sh1 and shown beside the stamp in Sh11.
2. **NEG / static.** Sh4's wide could show long stretches of black space. Fix: Earth fills ≥40% of every exterior frame, with one noun every 0.6 s.
3. **Literal.** "Who died years ago" had no picture. Fix: the 0.5 s ghost rim plus MAIN's grief insert.
4. **CLARITY.** WOMAN as the wife in the family photo would collide with the mother reveal. Fix: MAIN + YOUNG as father and son.
5. **PRODUCTION.** The original plan had MAIN take his helmet off inside (two-hand grip, costume swap). Fix: helmet on throughout with the clear visor.
6. **PRODUCTION.** The camera crossed the window glass. Fix: a keyed pane hide, with a hard-cut fallback.
7. **PAYOFF.** "The others" was unresolved. Fix: Sh19 reveals the suburb and Sh8 had planted the missing faces.

**Pass 2:** MUTE PASS (dates, tags and faces carry the story) · CLARITY PASS (one subject per beat, no side action) · PREDICTABILITY PASS (each beat escalates; the twist line is earned but not telegraphed) · CONTINUITY PASS (fixed sun, suit, date spine, yellow house matches the photo) · PERFORMANCE PASS (eyes-lead turns, VI-138 peaks on impossible, worse, tomorrow and mother; no A-pose float) · PAYOFF PASS (all threads close; the reason for the collection stays a deliberate mystery inside the film, not a DCU entry) · REWATCH PASS (1. steam rises and plates sit in zero-g; 2. the photo's background house is the childhood home; 3. the missing faces' years step toward the present, implying a collector) · PRODUCTION PASS with the risks below · ORIGINALITY PASS (date-spine side-by-side; no reference shots copied) · Fault gates: 2 flat-palm contacts only and no grips; frame 1 bright; logo 2.0 s; visible-source SFX; no dark stretches (the interior is bright teal, the exterior sunlit Earth) · NEG PASS (moving camera, no particle clutter, outlines on every named object, moving ending).

## Production notes for the build session
| Need | Source (free first) |
|---|---|
| MAIN, YOUNG, OLDER, SECOND, WOMAN | our cast rigs (cast_nl). No Tripo spend. |
| EVA suit | Shrinkwrap + Solidify shell from MAIN's body, white with panel and fold normals; PLSS backpack, SAFER and helmet ring from NASA 3D Resources (EMU parts if present) or simple modelled forms; gloves = hand mesh with a white glove material (fingers kept) |
| Station module + truss | NASA 3D Resources ISS parts (public domain) |
| Earth | NASA Blue Marble + cloud layer (PD), fresnel atmosphere shell; sun = sun lamp |
| Houses (8–10 variants) | Sketchfab CC0/CC-BY "suburban house" (licence filter on); fallback Kenney City Kit Suburban (CC0), restyled with PBR |
| Cars, mailboxes, fences, lawn | Quaternius Cars (CC0) / Kenney Car Kit; Sketchfab CC0 mailbox; Poly Haven grass and soil textures; procedural picket fence |
| Interior | Poly Haven furniture, retro TV, picture frames, lamps, rug; Sketchfab CC0 roast dinner + plates; teal wall paint |
| Photos and TV | Render cast portraits (YOUNG, OLDER, SECOND; MAIN + YOUNG on the yellow porch); 2D news layout as an image sequence |
Grade: AgX Medium-High contrast, warm subjects on cool Earth and teal interiors; style_check must PASS on test frames. Credits go in CREDITS.md (NASA and every CC-BY creator).

### Build risks (simplify these first)
1. **Suit overlay + clear visor (all MAIN shots).** Risks: skin poking through the shell, and visor glass darkening or reflecting over the face. Fix: Solidify offset ≥8 mm with weight-transfer; visor Transparent BSDF with shadow rays off; check a 1080×1920 face crop early.
2. **Mother's step + lip sync (Sh17–18).** Risks: foot slide, a dead mouth. Fallback: she is already in the doorway and takes one step; frame chest-up; jaw/viseme keys from the VO words.json.
3. **Station dissolve / house materialise (Sh13–14).** Risk: the NEG test (no particle debris). Fallback: a plain bottom-up alpha wipe with an emissive edge.
4. **Floating suburb density and render time (Sh2–4, Sh19).** Risks: >120 s/frame, a toy-scale read. Fix: instanced lots with LODs, MAIN in frame for scale, low-res Earth clouds. Fallback: 6 lots.
5. **Camera through door and window (Sh5, Sh15).** Risk: a camera-in-mesh black frame. Fix: ≥0.3 m clearance, keyed pane hide. Fallback: a hard cut by camera path jump.
Also: zero-g float poses must have bent elbows and knees and breathe (no A-pose); render the portrait textures first; Sh7's TV anchor portrait is optional (drop it if it looks cheap and keep the news graphic + date).
