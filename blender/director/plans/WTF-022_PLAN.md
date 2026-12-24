# WTF-022 "The Ball Spinning 138 Million Times a Minute": Final Animation Production Plan
VO: `blender/director/vo/WTF-022_VO.mp3`, 33.96 s · Frames 1–2040 @60 fps · 1080×1920 · Cycles CPU · one continuous camera
Plan v1 · Status: **AUDITED (pass 2 PASS)** · Fast plan (one build session, ~90 min)

**Timing caveat:** `WTF-022_v201/vo/words.json` was not there when this plan was written. Phrase boundaries come from
`ffmpeg silencedetect` (n=-35 dB, d=0.18 s). It found pauses at 2.09, 5.50, 9.38, 14.77, 21.43, 24.80, 26.18 and 30.00 s,
and the phrases were fitted to those pauses by word count (~2.5 w/s). The single-word cue times (marked ≈) are interpolated.
The build session must re-key the ≈ cues from words.json: frame = 1 + round(s × 60).

## Phase A: research (minimal)
- The source is the arXiv preprint 2509.24964, "Ultrafast Meissner-Levitated Microrotor" (T. Wang, A. Vinante et al.): https://arxiv.org/abs/2509.24964.
  A rare-earth ferromagnetic microsphere (radius ~24–30 µm, so ~50–60 µm across) was levitated in a lead (type-I)
  superconducting trap at cryogenic temperature and spun by a rotating magnetic field. It reached **2.3 MHz = 138 million rpm**,
  the fastest rotation yet for a magnetically levitated rotor, with extremely low damping. Popular write-up: https://www.techno-science.net/en/news/magnetic-levitation-ultrafast-rotation-dark-matter-29762
- Checks: a human hair is ~50–100 µm wide, so "as wide as a hair" holds. -269 °C ≈ 4 K, the liquid-helium range, and lead
  superconducts below 7.2 K. Surface speed = 2π·r·f = 2π·(24–30 µm)·2.3 MHz ≈ 350–430 m/s, against the speed of sound in air
  (343 m/s at 20 °C), so "roughly the speed of sound" holds. Overlay "~343 m/s" = speed of sound (true). Do NOT label the ball itself "343".
- **Accuracy rules for the build:** the sphere must never touch the disc (Meissner levitation = a visible gap). Lead disc is grey metal.
  Field driven by coils around the trap. The ball never visibly flies off or explodes.
- **Tone:** light wonder, with no comedy beyond MAIN's reactions.
- **Hard sections:** showing 138M rpm at 60 fps (real rotation aliases, so use a streak shader, see notes), "no friction" (abstract),
  and moving between scales with one camera.

## Phase B: approaches
| # | Idea | Orig. | Clarity | Ent. | Retention | Feas. |
|---|---|---|---|---|---|---|
| 1 | Pure lab doc: MAIN operates the chamber, with in-world holograms for every number | 3 | 5 | 3 | 3 | 5 |
| 2 | "Shrink-dive": the camera dives from MAIN's lab into ever-smaller scales (port → trap → microscope view → surface) | 4 | 4 | 5 | 5 | 3 |
| 3 | Race framing: the ball "races" a hologram jet and sound rings the whole film | 4 | 3 | 4 | 4 | 3 |
**Chosen: 2 built on 1's lab.** MAIN drives every step from his panel (character presence, cheap hand contacts). The camera dives
through two lenses (the frosty port, then the microscope eyepiece) and climbs back out, which gives "transitions" that need no cuts. Approach 3's jet and
sound rings are used only as the payoff device in the last line.

## Phase C: architecture
- **Hook (0–1.5 s):** frame 1 is bright and already moving. MAIN (goggles up on his forehead) slams a big green button, the camera whips past his
  shoulder, and a sample tray slides into the glowing frosty chamber, carrying a gold glint ringed by a pulsing orange highlight. Open question: *what is that dot?*
- **Primary line:** load → scale (hair) → seal → freeze → levitate → spin → spin-up → 138M rpm → per second → microscope → surface = sound.
- **Secondary line / background events / DCU:** none (client rule: narrated story only; layers 4–5 skipped). Background life =
  only things that serve the beat: pump flywheel turning, frost spreading, field rings rotating, panel LEDs.
- **Escalation:** the RPM hologram counter climbs from S6 to S8 and peaks at 138,000,000. Spin readability goes from stripe, to blur, to a glowing streak band.
  Final escalation: a tiny dot keeps pace with a jet and a sound ring.
- **Anticipation threads:** gold dot (S1) → revealed at hair scale (S2). Frost creep (S4) → we enter through the frost (S5). Counter
  starts (S6) → peaks (S8). Microscope blur (S10) → snaps sharp on "clearly".
- **Callback / loop:** S12 pulls back out of the eyepiece to MAIN in the same close 3/4 as frame 1, about to reach for the button again. The last frame
  flows into frame 1.
- **Camera route:** E1 lab (MAIN, panel, chamber) → push into the hologram magnifier (E3 aqua, hair) → back out to the lab → push through the frosted
  port (E2 macro trap) → orbit → pull back out of the port to the lab → microscope bench → push into the eyepiece (E3 circular view) →
  equator track → aqua backdrop, sound-ring payoff → pull back out of the eyepiece to MAIN.

### Environments (max 3)
- **E1 Lab:** teal-painted walls (#4FA9B5) and mint ceiling panels, white bench, bright key with practicals. Cylindrical steel cryostat (Ø1.1 m,
  1.6 m tall), round glass port at chest height, frost mask on the lower half, side plate carrying a **DA KRAS FILMS** engraved/printed logo
  (faces the camera in S3–S4 and S12). A big green mushroom button and a large knurled dial (Ø12 cm) sit on a slanted control panel. A microscope on the bench. Warm accents:
  MAIN's mustard tee, an orange hazard stripe on the chamber base, brass fittings.
- **E2 Macro trap (inside the chamber):** bright cool-white/cyan interior, never dark. A grey lead superconductor disc (Ø ~ 8× the sphere) with a
  shallow cup, four copper coils at 90°, a glossy gold-bronze sphere (one dark stripe and one red dot so its spin reads), and three emissive
  field-line rings (cyan, magenta, amber) plus 6 curved field-line loops. Light cold mist cards at the floor edge only.
- **E3 Aqua backdrop:** gradient world #6BB4CD centre → #3FA0C8 edge, no clouds. Used for the hair scale, the microscope circular view and the sound payoff.

## Phase D: beat table (17-field plan in compact form)
Frames = 1 + round(s·60). Lens = full-frame mm equivalent. "HL" = orange emissive inverted-hull outline pulse on the VO word (on 6 f, hold, off 10 f).

| S | s (frames) | VO | Camera (lens, distance, move) | On-screen action | Highlight device | MAIN | SFX (frame) |
|---|---|---|---|---|---|---|---|
| 1 | 0.00–2.20 (1–132) | "Scientists placed a magnetic ball" | 35 mm, 1.1 m, close 3/4 on MAIN; f1 already drifting in. Whip-arc left past his right shoulder (f40–70) to the port at 0.6 m | Tray slides through a side slot into the chamber carrying a gold glint on a needle tip, and a round hologram magnifier pops up above the port showing the gold sphere big | HL ring on the glint at "magnetic ball" ≈0.9 s (f55) | Leans in, slams green button with flat palm (f20), eyes follow tray, brows up | button thunk f20 · whoosh f45 · tray servo whir f50–115 · hologram pop f60 |
| 2 | 2.20–4.30 (133–258) | "barely as wide as a human hair" | Push-through: the camera dives into the hologram lens (f133–160); it fills the frame and becomes E3 aqua. 50 mm, low lateral dolly along the hair | A dark-brown hair strand (cuticle scales, tapered tip; same colour as MAIN's hair) lies horizontal; the gold sphere floats beside it, same diameter; a thin double-arrow measure line spans both | HL on the hair at "human hair" ≈3.3 s (f199), then on the sphere | – (off screen 1.6 s) | whoosh f140 · soft measure-line tick f210 |
| 3 | 4.30–5.60 (259–336) | "inside a vacuum chamber" | Pull back out of the hologram into E1: 28 mm, 2.4 m, low wide that tilts up the chamber | Tray retracts, port shutter seals, lid clamps snap, vacuum pump flywheel spins up; the **logo plate** reads clearly on the chamber side (4.3–6.6 s = 2.3 s) | HL on the chamber at "vacuum chamber" ≈4.9 s (f295) | Steps back half a pace, gives a short pleased nod | clamp clacks f270/f282 · pump whir up f285–336 · seal hiss f300 |
| 4 | 5.60–9.60 (337–576) | "and cooled it to nearly minus 269 degrees Celsius" | 35 mm, 1.3 m, medium on the hand side (his right), slow push-in toward the dial, then rise to the frosted port | Frost creeps up the steel (animated noise mask), 3 vapour cards curl from the vents, and a hologram number above the panel counts down **20 °C → -269°C** (lands ≈8.9 s, f534) | Number hologram + HL on frost edge | Turns the big dial with a full fist round it, 3 ratchet steps (f360/f400/f440), then pulls goggles down (palm push on the frame, f500) and gives a mock shiver | dial ratchet ×3 · frost crackle f420–540 · vent hiss f460 · goggle snap f505 |
| 5 | 9.60–12.60 (577–756) | "They suspended it using a superconductor" | Push straight into the frosty port; a frost card wipes the lens (f600–620, ≤0.3 s; port glass hidden at crossing) → E2. 50 mm, 0.5 m scene scale, slow descending arc | The needle tip lowers; the sphere lifts off and hovers above the grey lead disc with a clear bright gap. The disc gets a cold blue rim glow | HL on disc at "superconductor" ≈11.4 s (f685) | – | whoosh f605 · soft levitation "lift" tone f640 (the sphere rising) |
| 6 | 12.60–15.10 (757–906) | "and used a rotating magnetic field to make it spin." | 40 mm, orbit 40° clockwise around the trap at sphere height | The 4 coils glow in sequence (a rotating chase), the 3 field rings fade in and spin around the sphere, and on "spin" (≈14.3 s, f859) the sphere starts turning (stripe visible) | HL on coils/rings at "magnetic field" ≈13.4 s (f805); RPM hologram ring appears around the sphere, starting at 0 | – | coil hum swell f770–906 (visible glow) · ring whoosh f805 · spin-up whir f860 |
| 7 | 15.10–18.00 (907–1080) | "With almost no friction slowing it down," | 85 mm, dips low to disc level, tracking sideways | The sphere accelerates (stripe → blur), and the camera at disc level shows the clean cyan light gap under it: nothing touches. The RPM ring counter climbs fast | Light gap is the device (lit cyan sliver), with a HL on the gap edge | – | rising spin whine f907–1080 (from the sphere, kept low) |
| 8 | 18.00–21.60 (1081–1296) | "the ball reached 138 million rotations per minute." | Pull straight back out through the port (f1081–1120) to E1: 35 mm, 1.4 m, MAIN + chamber in one 9:16 frame, slow arc right | A big in-world hologram over the chamber rolls up to **138,000,000 RPM** and locks with a pulse (≈20.9 s, f1255). The sphere's glow streak shows in the port | Number hologram lock-pulse | Leans close to the port (hands on the panel edge), eyes widen, then straightens and points at the number (f1260) | whoosh f1090 · counter rolling ticks f1150–1250 · lock "thunk" f1255 |
| 9 | 21.60–26.30 (1297–1578) | "That's around 2.3 million / complete rotations every single second." | 24 mm, low hero angle on MAIN; whip-pan up (f1490) to the hologram; drift back down | A hologram dial ring around the chamber port sweeps ONE full second (f1500–1560) while the counter reads **2,300,000 / s** | Sweep ring + number | Raises one finger for "one second" (simple index point, no snap), follows the sweep with his head, mouths "wow" | whoosh f1490 · sweep ring tick at start f1500 and end f1560 |
| 10 | 26.30–30.10 (1579–1806) | "And despite being so small that you'd need a microscope to see it clearly," | 35 mm, side 3/4 on the bench. MAIN leans to the eyepiece; the camera pushes over his shoulder into the eyepiece (f1700–1740) → E3 circular view on aqua | The circle view starts soft (≤0.5 s), and the focus snaps sharp on "clearly" (≈29.6 s, f1777): a glowing gold sphere with streak band | HL on microscope at "microscope" ≈27.8 s (f1669) | Walks 2 steps to the bench, puts both hands flat on the bench, leans eye to eyepiece (no face contact: 2 cm gap) | footsteps ×2 f1600/f1630 · hands on bench f1665 · focus click f1777 |
| 11 | 30.10–32.40 (1807–1944) | "its outer surface was moving at roughly the speed of sound" | 50 mm, the camera tracks along the sphere's equator (streak band racing past), then pulls wide on aqua | A bright marker dot rides the equator; beside it a stylised jet (no livery) and expanding sound-wave rings (white-cyan) keep exact pace; the overlay **~343 m/s** appears | HL on the surface band at "outer surface" ≈30.8 s (f1849); rings | – | surface whoosh f1815 · jet whoosh f1880 (visible jet) · ring pulses f1900/f1930 |
| 12 | 32.40–34.00 (1945–2040) | "in air." + tail | Continuous pull-back out of the eyepiece to MAIN, ending in the frame-1 composition (35 mm, 1.1 m, close 3/4), still drifting at f2040 | MAIN lifts his goggles and grins at the camera, then turns back toward the green button (hand rising); the logo plate is visible again behind him | – | Goggles up (f1980), grin, hand rises toward button at f2030 (loop) | goggle lift f1980 · cloth rustle f2025 |

**Shot fields not covered in the table (apply to all shots):**
- (5) MAIN's face reads in every MAIN beat: eyes open, irises visible, brows active. He blinks every 2–4 s and breathes on idle.
- (6–7) No secondary or background characters.
- (8) Environmental life serves only the beat: pump flywheel, frost, coil chase, field rings, panel LEDs blinking.
- (11) The key action stays in the upper 55% of the frame. Captions sit at mid-lower, ~62–74% of the height. Hologram numbers sit at 18–35% height.
- (12) Retention: a new move every ≤1 s. Each shot changes lens, height or direction, and no composition repeats except the deliberate S1/S12 loop.
- (13) Every transition is a motivated move: whip, push into a lens (hologram, port, eyepiece) or pull back out.
- (17) Continuity: goggles stay up S1–S4 (f1–500), down S4 (f500)–S12, up at f1980. Frost stays on the chamber from S4 onward. The sphere spins from f859 to the end.
- **Credits:** a small CC-BY line at the bottom margin, below the caption band, at 23.96–28.96 s (f1439–1739). No other text apart from the 4 number holograms and the logo.

## Phase E: audit
**Pass 1**
| Test | Result |
|---|---|
| MUTE | PASS. The dive-through-lenses route and the climbing counter carry it. |
| CLARITY | PASS. One subject per beat. |
| PREDICTABILITY | **FAIL** S7: "no friction" was only a faster spin (abstract, reads like S6 again). |
| CONTINUITY | PASS (goggle and frost timeline recorded). |
| PERFORMANCE | **FAIL** S9: MAIN stood watching a 4.7 s counter, a near-static risk (>2 s). |
| PAYOFF | PASS. Gold-dot reveal, counter peak and focus snap are all paid off. |
| REWATCH | PASS. The hair colour matches MAIN's hair, and the S12 frame matches frame 1. |
| PRODUCTION | **FAIL** S2: a dark cylinder can read as a cable. S4: dial grip at risk if the camera is on the far side. Spin aliasing at real rpm. |
| ORIGINALITY | PASS. The lens-dive route is ours, and no reference shots are copied. |
| NEG | **FAIL** S9 hologram hold close to a static texture; "magnetic field" needed its HL on its word. |
| Fault gates | Logo 2.3 s PASS. SFX all from visible sources PASS. No gore PASS. Facts PASS. |

**Fixes:** S7 now drops to disc level and shows the lit gap under the sphere (no contact = no friction). S9 now has a whip-pan up and back, a moving sweep ring,
MAIN's finger-point and head-follow, and continuous camera drift. S2 hair has cuticle scales, a tapered tip and MAIN's hair colour. S4 camera stays fixed on
MAIN's right (dial) side, with a full fist and the thumb visible. Spin is done with a streak shader (below). HL added on coils/rings at "magnetic field".

**Pass 2:** MUTE, CLARITY, PREDICTABILITY, CONTINUITY, PERFORMANCE, PAYOFF, REWATCH, PRODUCTION, ORIGINALITY, NEG and the fault gates all **PASS**.
MAIN's screen share is ≈19.5 s / 34 s ≈ **57%** (S1, S3, S4, S8, S9, S10 part, S12), above the 35% minimum.

## Production notes for the build session
- **Assets:** MAIN = Tripo 01a29ec3 rig (branch claude/c27-fortyfruit-v201 + hair/skin fix from claude/c32-highway-v201) plus a goggles
  prop (procedural: torus frame + thin clear lens, parented to the head bone). No new Tripo. Chamber, panel, button, dial, coils, disc, rings, hair strand,
  stylised jet and sound rings are all procedural. Microscope: a free model (Sketchfab CC0/CC-BY, "microscope" filter) or procedural (base + arm + tube); record
  it in CREDITS.md and put any CC-BY line in the credit window above. Lab dressing: Poly Haven CC0 textures (brushed metal, painted plaster).
- **Spin at 60 fps:** animate real rotation only up to ~2 rev/s (f859–950). After that, keep a slow rotation and blend in an emissive
  latitude-streak shader (stripe smeared into a band) with a value that ramps to full by f1080. Never show the stripe stepping backwards (aliasing).
- **Frost / mist:** an animated noise mask in the chamber material (keyed threshold) plus 3–4 alpha mist cards. No fluid or smoke sims.
- **Lens dives:** at each push-through (hologram f133–160, port f600–620, eyepiece f1700–1740) hide the glass and hologram planes on the crossing
  frames (camera never inside a mesh), and place the target set so it fills the frame before the lens edge leaves frame. No black frames, no blends.
- **Glass:** thin, no refraction (Transparent + Glossy mix) to keep ≤120 s/frame. The E2 interior is lit bright, never dark.
- **Hands:** only the button (flat palm), the dial (full fist, camera on his right side), the goggles (palm push on the frame), the bench (flat palms), and
  index points. Run body_prop_cross on the dial and goggles, and check first/middle/last frames per shot.
- **Style gate:** teal lab + aqua backdrop vs. warm MAIN/gold sphere/copper coils. AgX Punchy, saturation ×1.4, specular glints on the sphere
  and steel. Run `style_check.py` on test frames and the preview.
- **Risky shots and fallbacks:** S2 (hair readability) → fallback adds a MAIN-coloured "hair" root bulb at the strand end. S10 eyepiece dive → fallback is a whip
  from MAIN's eye to a hologram circle above the microscope showing the same view. S11 jet → fallback uses sound rings only plus the "~343 m/s" overlay.
