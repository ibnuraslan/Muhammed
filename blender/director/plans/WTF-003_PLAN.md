# WTF-003 "The Clamp Was Inside Him for 18 Years": Production Plan (FAST)
- **VO:** `blender/director/vo/WTF-008_VO.mp3`. Use this file. `WTF-003_VO.mp3` is the tiny-robots script (coordinator correction).
  - Length 30.67 s, speech ends at 30.6 s.
  - Words: `blender/WTF-003_v201/timing/WTF-003_VO.words.json`.
- **Format:** frames 1–1860 @60 fps · 1080×1920 · Cycles · one camera.
- **Plan:** v1.1 · **Status: AUDITED (pass 2): PASS**
- **Build base:** the SUR-001 v201 sets and rigs (branch claude/sur-001-v201).
- **Build target:** folder `blender/WTF-003_v201`, branch claude/wtf-003-v201.
- **Deadline:** 4 h for build plus render, on 4 cores. Every shot reuses an existing set.

## A. Research (facts the pictures must respect)
**The case.** Ma Van Nhat, Vietnam, reported in January 2017.
- **1998:** he had surgery after a car/road accident, at Bac Kan General Hospital.
- **Discovery:** at 54 he had stomach pain. An **ultrasound and X-rays** found the instrument, **partially broken**.
- **Removal:** surgeons from Viet Duc Hospital took **about 3 hours** to remove it.
- **The instrument:** a 15 cm (6 in) pean/hemostat, reported as broken in two. Its rusty handles were stuck to nearby organs.
- **Outcome:** he recovered well.

Sources: [UPI](https://www.upi.com/Odd_News/2017/01/03/Surgical-scissors-removed-from-mans-body-after-18-years/8131483471125/), [VnExpress](https://e.vnexpress.net/news/news/vietnamese-doctors-recover-forgotten-scissors-from-abdomen-after-18-years-3522082.html), [Washington Times/AP](https://m.washingtontimes.com/news/2017/jan/3/vietnam-doctors-pull-6-inch-scissors-from-mans-sto/), [Global News](https://globalnews.ca/news/3157207/man-has-surgical-scissors-removed-18-years-after-being-left-inside-stomach/), [Sunday Guardian](https://www.pressreader.com/india/the-sunday-guardian/20170108/282312499752057).

**Accuracy rules:**
1. **The clamp** is a ring-handled hemostat, 15 cm long.
2. **"Broken apart" = 2 pieces.** The box lock (hinge) is cracked, and one jaw-and-handle half is separated. Never 3 pieces.
3. **The scan reads as a radiograph.** The boom monitor shows a frontal grey X-ray-style image, built top to bottom, with the clamp bright white. No CT slices. The gantry is just "the scanner".
4. **Two different teams.**
   - 1998: SECOND is the lead, in a navy cap.
   - 2016: OLDER is the lead. SECOND assists in a teal patterned cap and blue gloves, masked, so he reads as a different person.
5. **No gore.** In the late cross-sections the handles get a clean orange-brown tarnish ("rusty").

**What the build needs:**
- **Sets:** the OR, the ward and the cross-section stage are reused. Add a cheap kitchen from Poly Haven (counter, cabinets, window, plant, mug, fruit bowl, daylight HDRI) with a window tree card that changes season.
- **Props:**
  - the hero clamp, procedural, with a whole state and a split state
  - a steel kidney dish
  - a needle holder
  - a car diorama card (Quaternius CC0 car with a bonnet-dent shape key, plus a lamppost)
- **Devices:**
  - a yellow outline hull
  - a red pain ring
  - a red laser line
  - a dimension bracket with ticks and no numbers
  - a progress halo
- **MAIN age float:** 0 = 36, 1 = 54. It drives grey temples and a grey moustache.
- **Tripo: none.**

## B. Approaches (scored /10: retention · clarity · buildability)
1. **"Sealed in" body-cutaway spine.** The clamp is seen in 4 cross-section visits, and its state changes each time: whole, then cracked, then broken, then in the dish. MAIN's life frames those visits. Score: 9 · 9 · 8.
2. **Ageing time-lapse first.** Score: 8 · 7 · 9. It under-shows the clamp.
3. **Monitor-portal chain.** Score: 7 · 8 · 9. Repetitive.

**Pick: approach 1.** It borrows the seasons and greying device from approach 2, and uses portals from approach 3 for 3 transitions only.

## C. Architecture
- **Hook (f1):** a bright teal OR. A macro on SECOND's gloved fist pulling the last stitch tight on MAIN's abdomen. A glowing clamp-shaped empty slot sits on the tray behind.
- **Primary line:**
  1. He is stitched shut.
  2. The clamp is revealed inside him.
  3. He lives a normal life and ages.
  4. A crack appears in the clamp, unseen.
  5. Pain.
  6. The scan.
  7. The clamp is broken.
  8. The removal.
  9. MAIN at 54, then the loop.
- **Spine prop:** the clamp (VI-100). It gets an outline on every naming.
- **Anticipation (VI-002):** a hairline crack appears in shot 6 and pays off as the break in shot 9.
- **Time device:** the window tree goes green, orange, snow, then green, while MAIN greys from f576 to f970. The numbers "54" and "18" appear only in captions.
- **Secondary line / DCU:** none (client rule).
- **Loop (VI-113):** f1860 matches the f1 composition.
- **Caption band:** y 55–72% stays clear. Hero subjects sit in y 20–52%.

## D. Shot table (frame = 1 + round(s×60), from words.json)
| # | Frames (s) | VO | Set · cast | Action / performance | Camera (≈1 new framing per s) | Highlight device | SFX (frame: visible source) |
|---|---|---|---|---|---|---|---|
| 1 | 1–215 (0–3.57) | When surgeons stitched his abdomen back up after a car accident, | OR · MAIN (asleep, mustard tee rolled up, nasal cannula), SECOND (1998 lead, navy cap) | f1: SECOND's right fist on the needle holder pulls the last stitch taut. The incision line closes by shape key, with no needle in skin. f60: he snips the suture and lifts his hand. f110: MAIN's sleeping face, chest breathing. f140–215: a white-bordered sticker card pops above MAIN's head (6 f overshoot) holding a mini diorama: a red car with a dented bonnet against a lamppost, steam. | f1 macro 3/4 top-down on the fist (hand side). f55 pull up to SECOND's masked eyes. f100 slide along the body to MAIN's face. f140 rise to the card. | f35–75 cyan glow on the stitch line ("abdomen"). f144–200 yellow outline on the car. | f1 suture zip; f58 snip; f70 glove snap; f115 vitals beep (in frame); f140 card pop; f150 metal crunch (diorama); f170 steam hiss |
| 2 | 216–277 (3.58–4.6) | they accidentally left… | OR · SECOND, MAIN | SECOND steps back and lifts both open palms ("done"). The camera finds the tray: the empty clamp slot pulses red. f255: SECOND's left fist pulls the white drape over the belly. | f216 low dolly from SECOND to the tray macro (f/8). f255 push down as the drape sweeps across the lens (object wipe, textured, ≤8 f). | f216–260 red pulse on the empty slot | f218 footstep; f230 whoosh (dolly); f240 tray clink; f258 cloth whoosh |
| 3 | 278–467 (4.62–7.77) | …a six-inch surgical clamp inside his body. | Cross-section stage · MAIN's abdomen slice | We emerge from the drape onto a clean colour-coded slice on sky-blue: peach skin, yellow fat, red muscle, pink intestine coils (gentle peristalsis). The steel clamp lies beside the coils. The stitch line on top cinches shut overhead. | f278 match-framed to the drape exit. f290 lateral track along the clamp (macro VI-114, f/8). f347 slow push on the rings. f410 pull back to the whole slice. | f278–340 white dimension bracket with ticks spans the clamp ("six-inch"). f347–410 yellow outline pop. f415–460 peach rim on the body outline ("body"). | f280 soft whoosh; f347 metallic ting; f420 low organ creak (very soft) |
| 4 | 468–575 (7.78–9.57) | The man recovered | Ward · MAIN (age 0; bed with frame, mattress, pillow, blanket) | MAIN sits up, stretches both arms overhead with a big grin (elbows bent, clear of his head), then gives a thumbs-up. The monitor shows a steady green trace. | f468 whip up out of the slice (motion blur), landing medium-close. f500 arc to 3/4 at the grin. f550 drift toward the bright window. | f487–530 warm rim pulse on MAIN | f468 whip whoosh; f480 blanket rustle; f495 bed creak; f530 monitor beep |
| 5 | 576–648 (9.58–10.79) | and went back to living a normal life, | Kitchen (Poly Haven) · MAIN (age 0 to 0.25) | Window portal: the camera passes through the ward window and exits through the kitchen window. MAIN at the counter laughs, lifts a mug (full-fist grip round its body, Child Of hand), and sips. The tree outside goes green, then orange. | f576 push through the window (frame ≥0.3 m clear). f600 pull out to medium. f630 arc to the 3/4 face. | f590–645 warm glow on the tree as the season flips | f578 whoosh; f605 mug lift; f620 sip; f640 leaf rustle (visible tree) |
| 6 | 649–828 (10.80–13.79) | completely unaware of what was sitting beside his intestines. | Kitchen → cross-section · MAIN (age 0.25 to 0.6) | MAIN sets the mug down and pats his belly with a flat palm, content. The camera pushes into the tee (weave fill ≤6 f) and emerges on the slice. The coils move. The clamp still lies beside them, and a **hairline crack** forms at the box lock. | f649 medium. f670 push to the belly and palm. f690 tee wipe. f700 slice from a new LOW angle. f740 30° orbit around the clamp. f762 tilt to the coils. | f705–755 yellow outline on the clamp ("sitting beside"). f762–825 pink rim on the intestines. | f652 mug clunk; f675 two cloth pats; f690 fabric whoosh; f745 faint tick (the crack) |
| 7 | 829–970 (13.80–16.15) | But when he eventually developed stomach pains, | Tee → kitchen · MAIN (age 0.6 to 1.0: grey temples and moustache) | Reverse tee wipe back out. MAIN is now 54. The snow outside turns to spring. He bends at the hips (no kneel): right palm on his belly, left palm flat on the counter top (contact measured). Brow knots, teeth clench. Caricature peak at f899 (1.3×, 18 f). | f829 pull out to medium from the opposite side of the counter. f860 dolly in. f899 close-up on the face. f930 tilt to the hand on the belly. | f899–970 red pain ring pulsing on the belly | f832 fabric whoosh; f870 counter thump (palm); f900 cloth stretch; f905 sharp exhale (visible mouth). NO heartbeat. |
| 8 | 971–1056 (16.16–17.59) | doctors scanned his abdomen | OR scanner · MAIN (age 1, on the hinged table), OLDER (2016 lead, teal cap) at the boom monitor | Ring match: the camera pushes into the pain ring, which becomes the gantry ring, and emerges through the gantry. The gantry glides on its rails over MAIN's abdomen. A red laser line sweeps his belly. | f971 through the ring, looking down at MAIN. f1010 low slide along the rails, following the gantry. | f985–1050 red laser line ("scanned"). f1009 cyan rim on the abdomen. | f973 whoosh; f990 rail hum; f1015 scanner whirr |
| 9 | 1057–1313 (17.60–21.87) | and discovered that the metal clamp had already partially broken apart inside him. | Boom monitor → cross-section · OLDER, then the slice | OLDER leans in. His glasses glint, eyes widen, brows shoot up (peak f1057, 1.4×). The monitor builds a grey radiograph from top to bottom, and the bright white clamp appears at f1097. Portal: the camera enters the monitor and emerges on the slice. The clamp is **broken in two** at the cracked lock, handles tarnished. At f1200 the two pieces ease 2 cm apart and the outline splits in two. | f1057 over-shoulder on OLDER. f1080 push to the monitor. f1130 into the portal. f1150 emerge on the slice. f1180 macro track on the break (f/8). f1248 pull back to both pieces beside the coils. | f1097–1140 red outline on the monitor clamp. f1190–1313 yellow outline that splits at f1200. | f1058 cloth rustle (the lean); f1080 monitor ticks per image band; f1132 whoosh; f1200 dull metallic crack |
| 10 | 1314–1476 (21.88–24.59) | It took surgeons three hours to remove it. | OR · OLDER (lead) + SECOND (2016 assistant: teal patterned cap, blue gloves), MAIN under the drape | Wide: both surgeons work under bright lights, hands below the drape edge. A cyan **progress halo** around the surgical lamp fills (no numbers), while the surgeons' motion runs smoothly in fast-forward. From f1400, a kidney-dish macro: OLDER's fist on forceps (arm visible to his body) lowers piece 1 at f1424, then piece 2 at f1450. Tilt up: OLDER exhales and his eyes crinkle. | f1314 emerge through the boom monitor (portal) to a high wide. f1340 slow orbit. f1357 rise to the lamp halo. f1400 drop to the dish macro. f1460 tilt to OLDER's eyes. | f1357–1400 halo sweep fills. f1424–1476 yellow outline on each piece as it lands. | f1316 whoosh; f1340 instrument clinks (visible); f1424 clink in dish; f1450 second clink; f1468 mask exhale |
| 11 | 1477–1860 (24.60–31.0) | He was 54 years old by then, and the accident that put him on the operating table had happened 18 years earlier. | Ward → OR · MAIN (age 1), then MAIN (age 0) on the 1998 table, SECOND (navy cap) | f1477: MAIN at 54 sits up in bed and looks at the kidney dish with its 2 pieces on the bed tray. Brows rise, a rueful exhale, a flat palm on his belly. **LOGO:** "DA KRAS FILMS" on the ward vitals-monitor bezel plate, upper third, readable f1490–1605 (1.9 s). f1609 ("accident"): portal into that monitor, emerging in the 1998 OR, high. f1669 ("operating table"): young dark-haired MAIN lies on the table, and the whole clamp sits in its tray slot. f1745–1860: descent to the abdomen as SECOND's fist enters on the needle holder. **f1860 = the f1 framing (loop).** | f1477 medium-close. f1521 push to the face (grey temples). f1560 arc that keeps the bezel in frame. f1609 into the portal. f1630 emerge high in the OR. f1669 slide over the table. f1745 descend. f1860 = f1 framing. | f1477–1530 silver shimmer sweeps his grey temples ("54"). f1669–1720 yellow outline on the table edge. f1745–1800 yellow outline on the whole clamp in the tray. f1802–1840 the stitch line glows (matches f35). | f1480 blanket rustle; f1500 dish rattle (his knee nudges the tray, visible); f1540 exhale; f1611 portal whoosh; f1680 OR vitals beep (in frame); f1830 glove snap; f1850 suture zip (matches f1) |

**MAIN (THE MAN): lead in all 11 shots.**
- **As a person:** shots 1, 4, 5, 6, 7, 8 and 11, about 15.5 s (≈50%).
- **As his own anatomy:** shots 3, 6 and 9, about 7 s.
- **Total:** ≈73% of the runtime.
- **Look:** the same mustard tee throughout. The age float greys his temples and moustache from f576 to f970. He is age 1 from shot 7, and back to age 0 in the 1998 loop.

**Hand contacts (each staged on the camera-side hand):**
1. the needle holder (shots 1 and 11)
2. the drape edge
3. the mug (full-fist)
4. the belly pat
5. the belly palm plus a palm on the counter top
6. the forceps over the dish
7. the belly palm (shot 11)

## Fallbacks (risky shots)
- **S1/S11 stitch:** if it isn't clean after one retry, frame the hand out. The needle holder exits the top of the frame along the arm line, and the stitch closes by shape key.
- **S5 mug:** MAIN leans on the window frame and laughs, with no prop.
- **S7 counter palm:** the left arm hangs relaxed, elbow bent about 20°.
- **S10 forceps:** a dish macro where the pieces settle into the dish from just above frame with the clink, then tilt up to OLDER. No floating hand.
- **Kitchen over budget:** put the window, counter and tree on the sky-blue stage as a 3-wall vignette.
- **Portals, whips and wipes:**
  - ray clearance ≥0.3 m
  - wipes ≤8 f, on textured surfaces only, never flat or black
- **Render:**
  - 64 samples + OIDN
  - target ≤60 s/f for the 540×960 preview
  - full-res budget ≤120 s/f

## E. Audit (AUDIT_CHECKLIST)
**Pass 1**

| Test | Result |
|---|---|
| MUTE | PASS |
| CLARITY | PASS (no side story) |
| PREDICTABILITY | **FAIL**: shot 6 reused shot 3's slice framing |
| CONTINUITY / FACTS | **FAIL**: the draft had 3 pieces and CT slices |
| PERFORMANCE | PASS (peaks at recovered / pains / discovered / 54) |
| PAYOFF | PASS (empty slot → clamp → crack → break → dish → loop) |
| REWATCH | PASS. (1) The empty tray slot in f1 is the clamp's. (2) The hairline crack in shot 6. (3) The 1998 OR at the end is the frame-1 shot. |
| PRODUCTION | PASS with fallbacks |
| ORIGINALITY | PASS |
| NEG | **FAIL**: no outline on "intestines" or "operating table" |
| Gates | PASS. The logo shows for 1.9 s in the upper third. SFX are visible-source only: the heartbeat was removed from shot 7. No dark frames. No holds >2 s. No readable text except the logo. |

**Fixes:**
- Shot 6 now uses a low-angle orbit.
- The clamp breaks into 2 pieces, the scan shows a radiograph, and the second team is distinguished by caps and gloves.
- Outlines added at f762 (intestines) and f1669 (operating table).

**Pass 2:** all nine tests PASS, NEG PASS, studio gates PASS.

**Open risks:**
1. The scanner is a generic CT-style gantry, but reports say ultrasound + X-ray. The radiograph display keeps it truthful.
2. The kitchen is a new set (there is a fallback).
3. SECOND appears in both teams, separated only by cap and gloves.
4. The logo shows for 1.9 s, so keep the monitor bezel sharp and clear of the caption band.
