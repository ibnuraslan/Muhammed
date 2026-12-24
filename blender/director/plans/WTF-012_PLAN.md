# WTF-012 "Scientists Made Human Brain Cells Play a Video Game": Production Plan (FAST/lean)
Status: **AUDITED (pass 2 PASS)** · 1080×1920 · 60 fps · Cycles · one continuous camera · true story · no VO yet (timed from script)
Folder `blender/WTF-012_v201`, branch `claude/wtf-012-v201`. Client note: generic shooter-game look. **No real Doom imagery, logos or the word DOOM on screen**; the word appears only in the burned captions, because the VO says it.

## A. Research (facts to keep accurate)
- Cortical Labs (Melbourne) grew ~200,000 living human neurons on a silicon microelectrode chip (CL1 unit with a life-support housing) and connected them to the 1993 shooter Doom (demo video Feb/Mar 2026). Game state is encoded as electrical stimulation delivered to different electrode regions. The neurons' spikes are decoded into move, turn and fire. They play "like a beginner" but do find and shoot enemies. (The Register 2026-03-08; Tom's Hardware; Scientific American)
- The cells were never in a brain: they come from blood (or skin) cells reprogrammed into stem cells (iPSC) and then differentiated into neurons. (Scientific American, quoting Brett Kagan)
- CEO blood: Smithsonian, citing the Guardian, says most neurons came from the CEO **Hon Weng Chong**'s donated blood (white blood cells reprogrammed). Only one outlet has this, but it is the client's line, so we keep it. **On screen we never write his name.** The badge reads "CEO" only and the tube reads "DONOR 001".
- Precedent (not shown): the 2022 DishBrain Pong experiment used ~800k cells.
- Sources: https://theregister.com/2026/03/08/neurons_doom · https://www.scientificamerican.com/article/how-human-neurons-on-a-chip-learned-to-play-doom/ · https://www.smithsonianmag.com/smart-news/a-clump-of-human-brain-cells-on-a-computer-chip-learned-to-play-the-nostalgic-video-game-doom-180988447/ · https://www.tomshardware.com/tech-industry/artificial-intelligence/200-000-living-human-neurons-on-a-microchip-demonstrated-playing-doom-cortical-labs-cl1-video-shows-the-gameplay-and-explains-how-the-neurons-learn-the-game
- Accuracy guards: cells shown as a **flat neuron network on a microscope monitor** and as a thin translucent pink film in a dish on a gold electrode chip, never as a "brain in a jar". No real Cortical Labs logo or product look. The chip is a generic square board with a culture well.

## B. Approaches (scored /10: hook, clarity, buildability, retention)
1. **"Hands-off player"**: MAIN in a bright lab with a portrait-mounted game monitor. The proof that the cells are playing is that his hands stay **visibly raised off the keyboard** while the game moves. Hook 8 · clarity 9 · build 9 · retention 8 = **34**
2. Macro journey: the camera lives at cell scale, flies along a signal into the chip, then out into the game. Hook 9 · clarity 6 · build 4 (sim-heavy, x-ray risk) · retention 8 = 27
3. Split world: the game corridor as a full 3D set, intercut with the lab through one portal push. Hook 8 · clarity 7 · build 5 (two full sets) · retention 8 = 28
**Pick: 1**, borrowing from 2 the glowing signal pulse that travels along the ribbon cable (a surface emission strip, not x-ray).

## C. Architecture
- **Hook (frame 1, bright):** ECU of MAIN's face lit by the bright cyan-white glow of the microscope monitor, eyebrows shooting up mid-reaction, and his index finger entering frame to point at the screen (no contact). On screen, a magenta/orange neuron network pulses. The open question: what is he looking at?
- **Primary line:** cells → chip → cable → game → enemy appears → signal goes in → cells answer → character turns, moves, shoots → hit, with nobody touching the keys → "no eyes, ears, hands" → never in a brain → grown from the CEO's blood.
- **Secondary line / background:** none (client rule). The only "second track" is in-story: the game monitor keeps playing in the background of the lab shots, so the narrated fact stays alive.
- **Escalation:** passive (cells exist) → reactive (signals) → agentic (they aim and fire) → uncanny (no senses, never a brain) → twist (the CEO's blood).
- **Anticipation:** the crosshair drifts and searches (S4) before it locks. OLDER (the CEO) walks in through the glass door at 31.5 s, before he is named.
- **Payoff/loop:** the end pull-back passes the game monitor (the blob respawns) and settles on MAIN's face at the microscope monitor, matching frame 1's framing and his raised eyebrows. The DA KRAS FILMS logo reads for 1.7 s.

## Cast and MAIN screen share
| Key | Role | Why |
|---|---|---|
| **MAIN** | lead scientist, standing at the bench (mustard tee kept visible, small clip-on "LEAD SCIENTIST" badge as Child Of the chest bone; **no lab coat** to avoid an overlay clipping) | MAIN CHARACTER RULE: the lead. He is the viewer's proxy, and every reaction is his. |
| **OLDER** | the CEO (navy blazer recolour of the cardigan, "CEO · ID 001" lanyard badge, right sleeve rolled with a small round beige plaster at the inner elbow; **flat cap removed** because it reads wrong in a lab) | Factual accuracy: in reality the CEO and the scientists are different people. Making MAIN the CEO would state that the lead scientist donated his own blood, which is false. OLDER's age and bearing read "executive" at a glance, and his walk-in entrance at 31.5 s keeps the last beat from popping. |
MAIN on screen ≈ **74%** of runtime (face, hands or full body: S1, S3–S4, S7–S13, S15, tail). OLDER ≈ 18% (31.5–40.7 s).
Poses: standing only. **No stools** (seating risk), **no kneeling**, no crossed or clasped arms. Gestures come from the library: point, open-palm "hands off", single fist-pump, head-shake, present-to-lens, and OLDER's thumbs-up.
**Hand contacts in the whole film: 0.** Nobody touches a prop. Everything rests on benches and stands, and the cells play the game.

## Timing (2.7 words/s + 0.4 s per break; "200,000" = 3 spoken words; 99 words → 38.67 s speech + 2.0 s logo tail = **40.7 s ≈ frames 1–2442**)
| S | Line (verbatim) | Words | Start–end s | Frames |
|---|---|---|---|---|
| 1 | Scientists grew around 200,000 living human brain cells on a computer chip and connected them to a video game called Doom. | 23 | 0.00–8.52 | 1–511 |
| 2 | Whenever an enemy appeared on the screen, the computer sent electrical signals to different groups of brain cells. | 18 | 8.92–15.59 | 536–936 |
| 3 | Depending on how those cells responded, the character would turn, move forward, or shoot. | 14 | 15.99–21.17 | 960–1271 |
| 4 | The cells were actually able to find enemies and fire at them, despite having no eyes, ears, or hands. | 19 | 21.57–28.61 | 1295–1717 |
| 5 | And these cells had never even been inside a human brain. | 11 | 29.01–33.08 | 1741–1985 |
| 6 | Scientists had grown most of them using blood donated by the company's own CEO. | 14 | 33.48–38.67 | 2009–2320 |
| – | logo + loop tail | – | 38.67–40.70 | 2321–2442 |
Build the shots as beat-locked blocks that can stretch ±20%. Retime with `blender/pipeline/retime_to_vo.py` when `blender/director/vo/WTF-012_VO.mp3` lands. Action leads its word by 6–12 frames (VI-135).

## D. Beat / shot table (one continuous camera; every "→" is a motivated move, never a cut)
Highlight device = word-synced outline (VI-EAR-02) unless stated. Captions sit at mid-lower frame, so the key action stays in the upper 60%.

| Sh | s (frames) | VO phrase | Framing / camera | Action | Highlight | SFX (visible source @frame) |
|---|---|---|---|---|---|---|
| 1 | 0.00–3.33 (1–200) | "Scientists grew around 200,000 living human brain cells" | ECU MAIN face 3/4, monitor glow → slow push past his cheek onto the **microscope monitor** (portrait panel on an arm) | Eyebrows up at f1, finger points (no contact). Neuron network blooms; a UI counter ticks 0→200,000 on "200,000" (f60–120). Rack from face to screen at f130 | cyan outline on the network at "brain cells" (f165) | soft monitor hum swell f1; UI counter tick-roll f60–120; tiny UI blip f165 |
| 2 | 3.33–4.81 (201–289) | "on a computer chip" | pull-out from monitor, crane down 40 cm → **macro of the chip-in-dish** on its stand inside the open CL-style white unit (generic) | Gold electrode grid glints as a light sweep crosses it; the thin pink cell film in the well catches a highlight | yellow outline on the chip f230 | whoosh on crane f201; glass "ting" spec-glint f232 (visible glint on dish rim) |
| 3 | 4.81–8.52 (290–511) | "and connected them to a video game called Doom" | match-move: camera tracks along the ribbon cable from the chip to the **portrait game monitor**, rising to MAIN's eye level; MAIN enters frame right | Game boots: original pixel-corridor title flash (no text except "PRESS START"), then first-person corridor, crosshair. MAIN grins and leans in | outline on game monitor at "video game" (f420); nothing on "Doom" (caption only) | cable-track whoosh f290; monitor power-on blip f395; on-screen game start jingle f420 (screen = visible source, kept −14 dB under VO) |
| 4 | 8.92–11.51 (536–690) | "Whenever an enemy appeared on the screen" | over-MAIN's-shoulder (his ear, mustard shoulder soft FG) push-in to the game | **Original enemy**: a round lime-green slime blob, one big eye, two stubby horns, bobbing, slides out from a corridor corner at f560 | red pulse outline on the blob f575 | on-screen slime "blorp" f562; game alert beep f575 |
| 5 | 11.51–13.36 (691–801) | "the computer sent electrical signals" | whip-pan down the cable (motivated by the pulse) → follow a **cyan emission pulse** running along the cable's surface to the chip | 3 pulses chase each other; the chip edge LED blinks per pulse | pulse itself is the device | whip whoosh f691; 3× soft electric zip synced to pulses f720/f745/f770 |
| 6 | 13.36–15.59 (802–936) | "to different groups of brain cells" | rack focus from the dish (FG) to the microscope monitor (BG), slow arc left | The monitor shows the electrode grid in 4 coloured zones; zone A then zone C light up as rings and the neurons in them flash | ring outlines on the zones at "different groups" (f850, f880) | 2× UI zone blips f850/f880 |
| 7 | 15.99–18.21 (960–1092) | "Depending on how those cells responded" | microscope monitor close, MAIN's eye and moustache soft in the lower-left FG (above the caption band, his face at frame top) | The neurons spike back: bright flashes plus a scrolling spike-raster trace. MAIN's eyes flick from screen to screen (expression change every ~0.3 s) | spike raster flashes orange | crackle-ticks synced to spikes f975–1085 (sparse, monitor speaker) |
| 8 | 18.21–21.17 (1093–1271) | "the character would turn, move forward, or shoot" | camera glides right and pushes until the portrait game monitor fills ~85% of the 9:16 frame; MAIN's profile at the left edge | **Turn** (view pans 45°) f1170; **move forward** (head-bob, corridor slides) f1205–1240; **shoot** (blaster muzzle flash) f1250. Icon chips ↻ ↑ ✸ pop at the screen top on each word | each icon gets an outline on its word | on-screen turn swish f1170; 2 soft footsteps f1210/f1230; blaster shot f1250 |
| 9 | 21.57–24.53 (1295–1472) | "The cells were actually able to find enemies" | slow pull-back from the monitor to a medium shot: MAIN beside the screen, keyboard on the bench in the FG | **MAIN raises both open palms, apart, well clear of the keyboard** ("not me!"). Keys untouched. The crosshair drifts, searches, finds the blob and turns red at f1440 | outline on the crosshair at "find enemies" (f1440) | cloth rustle on hands-up f1310; crosshair lock beep f1440 |
| 10 | 24.53–26.01 (1473–1561) | "and fire at them" | quick push-in to MCU: MAIN in the FG half-frame, monitor behind | Fire at f1480: the blob pops into a clean pixel-sparkle burst (no gore). MAIN does a single fist-pump with his right hand, left hand open and apart | burst flash | blaster f1480; pixel pop f1486; cloth swish on the fist-pump f1500 |
| 11 | 26.01–28.61 (1562–1717) | "despite having no eyes, ears, or hands" | whip down and left to the **dish macro**, rack to the microscope monitor beside it | Three crossed-out icons (eye f1625, ear f1650, hand f1680) pop onto the monitor's side panel next to the live network. MAIN is a soft head-shake in the BG | outline per icon on its word | 3 UI pops f1625/f1650/f1680; whip whoosh f1562 |
| 12 | 29.01–33.08 (1741–1985) | "And these cells had never even been inside a human brain." | arc 90° around the dish, revealing a **brain model on a display stand** at the bench end and MAIN behind both | MAIN points from the dish to the brain model and shakes his head (f1850). A dotted path draws from the brain model to the dish and gets a red ✕ at "never" (f1800). OLDER enters through the glass door in the BG at f1890 (walk with foot lock; door is automatic, no hand contact) | outline on the brain model at "human brain" (f1950) | arc whoosh f1741; UI ✕ stamp f1800; auto-door slide f1890; OLDER's footsteps f1905… (every step synced) |
| 13 | 33.48–35.70 (2009–2142) | "Scientists had grown most of them" | dolly along the bench past an open culture incubator: rows of flasks with pink medium on shelves | The microscope monitor at the shelf end plays a 1.5 s time-lapse: round cells sprout branches. MAIN gestures present-to-lens toward the flasks | outline on the flasks at "grown" (f2040) | dolly whoosh f2009; incubator fan hum (visible open door) f2010–2140; time-lapse UI blip f2060 |
| 14 | 35.70–36.81 (2143–2209) | "using blood donated" | macro of a **sealed blood tube** upright in a rack (clean red, white label "DONOR 001", red cap) | Tube catches a highlight sweep. No needle, no drip | red outline on the tube at "blood" (f2150) | glass ting from the spec glint f2152 |
| 15 | 36.81–38.67 (2210–2320) | "by the company's own CEO" | rack focus/tilt up from the tube to **OLDER** standing behind the rack (MCU, head fully in frame), MAIN at his side | OLDER taps nothing. He turns to the lens, shows the plaster on his rolled sleeve (forearm angled, no contact) and gives a proud thumbs-up at "CEO" (f2290). MAIN's raised eyebrows swing to him | outline on the CEO badge at "CEO" (f2285) | tilt whoosh f2210; sleeve cloth rustle f2240; soft "pop" with the thumbs-up f2290 |
| tail | 38.67–40.70 (2321–2442) | (logo) | pull back and drift right past the game monitor (the blob respawns, bobbing) to MAIN's face at the microscope monitor, matching frame 1 | MAIN's eyebrows up again: the loop | DA KRAS FILMS logo f2330–2440 (1.8 s) | on-screen slime "blorp" f2340; monitor hum f2360 |
CC-BY credit line: 30.70–35.70 s (end −10 s to end −5 s), small, under the captions.

Close-up share (ECU/CU/macro/MCU of face, hands, props or screens): Sh1, 2, 5, 6, 7, 8, 10, 11, 14, 15 = 3.33+1.48+1.85+2.23+2.22+2.96+1.48+2.60+1.11+1.86 = **21.1 s of 40.7 s = 52%** (≥45% ✓).

## Sets and assets (1 physical set + 2 monitor-content renders)
**Set 1: bright modern neuroscience lab** (daytime, cool teal/cyan environment with warm subjects, per the STYLE_BIBLE). White epoxy benches, teal-lacquer cabinets, cyan glass partition with an automatic door, warm oak shelf accents, big daylight window band (no dark areas). ≥25 props within ~2 m of the camera path: pipette stands (resting), reagent bottles, flasks, tip boxes, sticky notes, plants, a second monitor.
**Monitor content A: neuron view** (2D/procedural shader on the screen plane): a branching neuron network (curve-based or a texture), magenta/orange on a **bright** pale-cyan field (never black), plus the spike raster, zone rings, counter and icons. No loose spheres (NEG: ball-pit).
**Monitor content B: game**: an original low-poly sci-fi corridor rendered to an image sequence (Eevee is allowed for screen content only) and mapped onto the portrait monitor. Chunky pixel HUD with a health bar and an original crosshair. No Doom textures, faces, fonts, weapons or logos.

| Item | Source (free first) | Licence |
|---|---|---|
| MAIN, OLDER | our cast (`blender/characters/cast_nl/`); OLDER cardigan recolour to navy, cap hidden | own |
| Game corridor | Quaternius "Ultimate Modular Sci-Fi Pack" (quaternius.com) | CC0 |
| Enemy blob | Quaternius "Ultimate Monsters" slime/blob, restyled lime with a single eye; fallback a procedural metaball blob + eye | CC0 |
| Game blaster view-model | Quaternius "Ultimate Guns Pack" sci-fi blaster, recoloured | CC0 |
| Microscope, flasks, test-tube rack, incubator, lab bottles | Sketchfab search with the licence filter set to CC0/CC-BY ("laboratory equipment", "microscope", "incubator"). Fallback: procedural (flasks = lathe + glass shader; rack = array) | CC0 / CC-BY → CREDITS.md |
| Human brain display model | Sketchfab CC0/CC-BY "human brain" anatomical model, restyled pink-matte on a chrome stand | CC0/CC-BY |
| Chip + dish (hero) | **procedural**: green-black PCB with gold electrode grid (array + emission sweep), glass culture well with a thin pink film plane (not a refractive volume) | own |
| Blood tube, labels, badges, plaster | procedural | own |
| Monitors, keyboard | Poly Haven / Sketchfab CC0 monitor; portrait-mount arm procedural | CC0 |
| Surfaces | Poly Haven textures (white plaster, laminate, oak) | CC0 |
| Lighting | Poly Haven bright interior HDRI (e.g. "photo_studio_loft_hall") + area key/rim + window sun | CC0 |

## Production notes
- Render budget: one interior, screens are emission planes, glass kept thin (no caustics), so ~60–90 s/frame CPU expected. The game and neuron content are pre-rendered image sequences, which costs nothing at render time.
- Camera always drifting or moving (NEG static >1 s): minimum 2 cm/s drift during the "holds" in Sh7 and Sh14.
- Screen text must not be mirrored. Check the monitor UVs on the first test frame.
- OLDER walk: mocap with foot locking (C32 lesson). Check his thumbs-up hand in a full-res 1080×1920 crop.
- Run style_check, clip_scan, limb_check (arms vs torso, both hands apart) and body_prop_cross (expected 0 contacts) before the preview.

---

## E. Audit, pass 1 (AUDIT_CHECKLIST.md, as a first-time phone viewer)
| Test | Result | Note |
|---|---|---|
| Nine-layer 1 primary | FAIL (Sh8) | The first draft put the turn/move/shoot icons over the screen centre, which collides with the caption band once the monitor fills the frame |
| 2 interpretation | PASS | The hands-off proof (Sh9) is the most engaging literal reading |
| 3 performance | FAIL (Sh13) | MAIN was only "standing by the incubator": idle, a mannequin |
| 4–5 secondary/background | N/A by client rule | No side gags; the game keeps running in the BG and reinforces the beat |
| 6 anticipation | PASS | Crosshair search, the CEO's entrance before he is named |
| 7 cinematography | FAIL (Sh11 vs Sh6) | Both were "rack dish → monitor" with the same composition: a repeat |
| 8 visual retention | PASS | Nothing static >2 s; the camera always drifts |
| 9 callbacks | PASS | Loop to frame 1; the game's blob respawns in the tail |
| MUTE | PASS | Readable without sound: counter, pulses, raised hands, the blob popping, crossed-out icons, the CEO badge |
| CLARITY | PASS | |
| PREDICTABILITY | FAIL (Sh12) | "Brain model on stand + head-shake" is static and obvious after a second |
| CONTINUITY | PASS | One daytime set; the monitor content keeps a continuous game clock |
| PERFORMANCE | FAIL | Sh13 idle (see above) |
| PAYOFF | PASS | "What is he looking at?" is answered in Sh2–3; "who is the man at the door?" in Sh15 |
| REWATCH | PASS | (1) The tube label "DONOR 001" matches the number on OLDER's badge. (2) In Sh3 the corridor already shows the corner the blob later appears from. (3) MAIN's raised eyebrows open and close the loop |
| PRODUCTION | FAIL (Sh15) | The first draft had OLDER rolling up his sleeve: a hand-cloth contact (top rejected fault) |
| ORIGINALITY | PASS | Original blob, original corridor and HUD, own cast |
| Fault gates | FAIL (Sh15) | Same sleeve contact; everything else passes (logo 1.8 s, SFX all visible sources, no gore, facts sourced) |
| NEG test | FAIL (Sh14) | The tube macro was a near-static texture close-up |

### Fixes applied (already written into section D above)
1. Sh8: the icon chips moved to the **top band** of the monitor, and the crosshair/blob are staged in the upper half of the screen.
2. Sh13: MAIN gets a present-to-lens gesture toward the flasks, and the monitor plays a time-lapse of cells sprouting branches, so the shot has a performance and a motion event.
3. Sh11: the move changed to a **whip down-left** onto the dish from a high 3/4 angle (Sh6 is a low arc left from FG to BG), giving a different direction, height and lens.
4. Sh12: added the dotted brain→dish path with a red ✕ stamped on "never", a 90° arc move, and OLDER's door entrance in the BG for forward pull.
5. Sh15: OLDER's sleeve is **pre-rolled** as costume. He only angles his forearm to the lens and gives a thumbs-up, so there are 0 contacts.
6. Sh14: added a light sweep across the tube and a 3 cm/s push, and the shot is short (1.1 s) before it tilts up to OLDER.

## E. Audit, pass 2
| Test | Result |
|---|---|
| Nine-layer 1–3, 6–9 (all shots) | PASS (4–5 N/A by client rule) |
| MUTE / CLARITY / PREDICTABILITY / CONTINUITY / PERFORMANCE / PAYOFF / REWATCH / ORIGINALITY | PASS |
| PRODUCTION | PASS. Fallback for risk shots: Sh12 OLDER walk-in → if the mocap slides, OLDER is already standing behind the glass and steps through 1 stride; Sh3 cable match-move → if the path clips the bench, the cable is routed over the top of the bench |
| Fault gates (hands 0 contacts, no camera in meshes, logo 1.8 s, visible-source SFX, no gore, facts sourced) | PASS |
| NEG test (no static >1 s, no ball-pit particles, no static texture ending, every named object outlined on its word: brain cells, chip, video game, enemy, signals, groups, character actions, enemies/crosshair, eyes/ears/hands, human brain, blood, CEO) | PASS ("Doom" is named but intentionally not shown, per the client) |
| Studio brief: bright frame 1 with a face mid-action · no dark scenes · no x-ray (cells only on the monitor and as a dish film) · no kneeling/seating · 45%+ CU (52%) · MAIN in a real role (74%) | PASS |
**Verdict: PASS.** Open risks: (1) the CEO-blood fact rests on one secondhand source (Smithsonian citing the Guardian); it is the client's line, so we keep it, with no name on screen. (2) The game monitor content must be checked frame by frame so nothing resembles Doom assets. (3) OLDER's rig availability depends on `cast_nl/READY.md`; build the set and the MAIN shots first.
