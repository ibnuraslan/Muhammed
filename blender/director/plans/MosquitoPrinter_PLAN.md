# They Built A 3D Printer Using Part Of A Mosquito (C26): Production Plan (FAST)
Folder: `blender/MosquitoPrinter_v101/` · No VO yet: 2.5 words/s + 0.5 s per sentence break · 60 fps · frame = 1 + round(s×60)
Duration **48.8 s = frames 1–2928** (47.8 s narration + 1.0 s logo tail) · Plan v1 (fast, 20-min cap) · Status: **AUDITED (pass 2), PASS**
Rules applied: HQ_V2_BRIEF.md, STYLE_BIBLE.md, LESSONS_LEARNED.md. No side gags and no background characters (client rule; layers 4–5 skipped).

## Beat table (copy to `blender/MosquitoPrinter_v101/TIMING.md`)
| # | Sentence | Words | Start s | End s | Start f | End f |
|---|---|---|---|---|---|---|
| S1 | Scientists removed the feeding tube from a mosquito and discovered something extremely useful. | 13 | 0.0 | 5.2 | 1 | 312 |
| S2 | The tube was hollow, perfectly straight, and incredibly thin. | 9 | 5.7 | 9.3 | 343 | 558 |
| S3 | The problem was that it was far too fragile to use on its own. | 14 | 9.8 | 15.4 | 589 | 924 |
| S4 | So they coated it in resin to strengthen it, attached it to the end of a needle, and built a tiny printing system around it. | 25 | 15.9 | 25.9 | 955 | 1554 |
| S5 | When ink was pushed through the mosquito tube, the printer could create lines thinner than a grain of sand. | 19 | 26.4 | 34.0 | 1585 | 2040 |
| S6 | That allowed it to build structures far smaller than most normal printers could produce. | 14 | 34.5 | 40.1 | 2071 | 2406 |
| S7 | So one of the smallest feeding tools in nature... ended up becoming the nozzle of a 3D printer. | 18 | 40.6 | 47.8 | 2437 | 2868 |
| tail | logo hold, camera still drifting | | 47.8 | 48.8 | 2869 | 2928 |
Each shot below owns the sentence window plus the 0.5 s gap that follows it.

## Phase A: research (facts the film must keep)
- Study: "3D necroprinting", *Science Advances* (DOI 10.1126/sciadv.adw9953), McGill (Changhong Cao lab) with Drexel; news Dec 2025 and Jan 2026.
  Sources: [McGill](https://www.mcgill.ca/mecheng/node/1756), [Drexel](https://drexel.edu/news/archive/2026/january/mosquito-proboscis-3d-printing), [engineering.com](https://www.engineering.com/using-mosquitos-for-ultrafine-3d-printing/).
- The proboscis of **female** mosquitoes (from **dead** lab mosquitoes) was removed under a microscope, fixed with a small amount of **resin**
  and mounted on a **standard plastic dispenser tip** (a blunt dispensing needle with a coloured luer hub) on a pressure-driven printer.
- It printed lines down to **about 20 µm**, roughly twice as fine as comparable commercial dispensing tips (about 40 µm). A fine sand grain is
  about 60 µm or more, so "thinner than a grain of sand" holds. Demo prints: a **honeycomb**, a **maple leaf**, and cell-laden bio-scaffolds.
- **Accuracy rules for the build:** the specimen on the lab slide is a dead mosquito (no live insect in the lab). The opening bite is the tube's
  natural job, shown on a stylised forearm, clean, with no blood. Our nozzle hub is a plain blunt dispenser needle, not a medical syringe. The
  demo print is a honeycomb. No numbers on screen except an optional "20 µm" label.
- **Needed:** Mia Chen (microscope), Adam Shah (printer screen); free mosquito model (Sketchfab CC0/CC-BY, credit in CREDITS.md, recoloured to
  amber body with teal-iridescent wings); free microscope and lab-bench models (Sketchfab CC); a free desktop 3D printer model (Sketchfab CC,
  repainted orange/teal, logo plate added). Procedural: forearm skin, proboscis tube (hollow, with wall thickness), resin coat, dispenser needle
  plus luer hub, cartridge, ink curve, sand grain, honeycomb, glass slide, stand-mounted tweezers and probe, backdrop gradient. **No Tripo.**

## Phase B: approaches (1–5: clarity / entertainment / retention / feasibility)
| Approach | Idea | Cl | En | Re | Fe |
|---|---|---|---|---|---|
| 1 Literal brief | bite macro, lab extraction, cross-section, coat, gantry, lattice, pull-out | 5 | 3 | 3 | 4 |
| 2 "Ride the tube" | the camera never leaves the tube: from the bite, along it, through its bore, out its tip as ink | 4 | 4 | 5 | 3 |
| 3 "Scale ladder" | each beat jumps a power of ten (skin → slide → bore → sand → lab) | 4 | 4 | 4 | 3 |
**Chosen: 2 as the spine with 1's beats and 3's scale contrasts.** The tube stays the hero object in every frame, so the camera route follows the
fact. The cross-section is replaced by a fly-through of the bore (allowed, no x-ray) and a clean cut end facing the lens.

## Phase C: architecture
- **Hook (0–1.5 s):** a bright amber-and-teal mosquito, in macro on a warm forearm against the sky-blue gradient. Its tube plunges into the skin
  as the camera rides down it. Open question: why are we this close to a mosquito's mouth?
- **Primary line:** the tube's natural job → taken out in the lab → why it's special (hollow, straight, thin) → its flaw (fragile) →
  the fix (resin, needle, printer) → it prints finer than sand → tiny structures → nature's tool becomes the nozzle.
- **Secondary line / background:** none (client rule). The only "second thread" is the **tube's glint**: a crisp specular sparkle that
  travels along the tube at 4.6 s (discovery), 19.0 s (cure), 41.0 s (payoff). It's a visual rhyme, not a story.
- **Escalation:** one tube → a fragile tube → an armoured tube → a machine → a printed line → a whole structure → the full lab.
- **Reveals:** 2.2 s the bite was a live demo; we're now in a lab. 7.0 s inside the bore. 23–25 s the printer builds around the tube.
  31.5 s the sand grain dwarfs the line. 44–46 s the full machine and the logo.
- **Anticipation:** the probe slowly lowers onto the tube (S3: will it break?). The plunger descends before the ink appears (S5).
- **Callback / loop:** the final frame drifts toward the printer screen, which shows a live macro of the nozzle tip in the same diagonal
  composition as frame 1, so the cut back to frame 1 loops.
- **Camera route:** bite macro → ride up off the skin with the departing mosquito → whip across empty sky gradient → lab, past Mia's shoulder
  down to the slide → along the extracted tube → fly into the cut end of the bore → exit the far end into the void → orbit (fragile) → track
  the resin wave → follow to the needle → pull back up the needle as the printer assembles → drop down the cartridge to the tip → track the
  ink line past the sand grain → crane-orbit the honeycomb → long pull-out up the nozzle to the lab and the logo.

## Phase D: shot plan (compact fields: frames · VO · picture · camera · transition · cast/hands · light/colour · SFX@frame · risk)
**Globals:** lens 35–50 mm; macros at **f/8+** (DOF on with f/8, or off); AgX Punchy; sky gradient #5CCFF5 centre → #0E8FCF edge for
macro/void scenes; lab walls teal #2E9AA8 with mint bench and warm practical lamps. Warm subjects: amber tube, orange ink, gold sand, warm skin.
The caption band is y 55–70 % of frame: keep the hero object in the upper 15–50 %. Motion blur is on for whips.

**SH1 · f1–342 (0–5.7 s) · S1 · Hook bite → lab extraction**
- Picture: f1 is a bright forearm macro (warm skin SSS, fine pore normal map) diagonally across the frame on the sky gradient. The mosquito is
  already landed, with its tube 1/3 in from the upper left. f1–90: the labium sheath bows back and the stylet tube slides into the skin, which
  dimples softly (shape key, no blood, no wound). f90–130: the tube withdraws and the mosquito lifts off.
- Camera: starts on the tube's axis behind the head and rides down the tube to 2 cm off the skin (f1–90), then rises with the insect (f90–130).
  It whips right across empty gradient (f130–160, motion blur) and match-moves into the lab: the backdrop blue becomes the teal lab wall.
- Lab f160–342: Mia, side-on, leans to the microscope eyepiece, both hands resting flat on the bench (no grip). The camera glides past her shoulder
  and down the microscope body to the stage (f160–240), clearing the mesh by ≥5 cm. Macro on the glass slide: a dead mosquito specimen.
  Stand-mounted micro-tweezers (on a manipulator arm, no hand) draw the tube free (f240–300). The glint sweeps along the tube at f276 ("discovered").
- Cast/hands: Mia's face is in profile at the eyepiece, so the smile isn't readable. Hands lie flat, palms down, next to the base, with ≥1 cm gap.
- SFX: f3 soft wing hum (fades by f130), f60 tiny skin-press tick, f130 whoosh (whip), f170 cloth rustle (Mia leans), f245 tweezers metal tick,
  f276 glass shimmer (glint).
- Risk: the bite reading as gore → no red anywhere and a soft dimple only. Fallback: skip the withdrawal and whip as the insect lifts.

**SH2 · f343–588 (5.7–9.8 s) · S2 · Hollow, straight, thin**
- Picture: the tube on the slide; the slide's backlight blooms and wipes to the sky-gradient void (light-wipe transition, f343–370). The tube
  floats horizontally, amber and glossy, with a clean flat cut end facing the lens showing a dark-orange ring and a bright bore.
- Camera: push straight into the bore (f370–430, "hollow"), fly the bore's axis (f430–500): orange glossy inner wall, a far pin of daylight
  dead-centre, rings of specular streaking past ("perfectly straight"). Exit the far end (f500) and pull back fast (f500–588): the tube
  shrinks to a hairline beside the stand tweezer tip, which looks huge ("incredibly thin").
- Light/colour: the bore is lit from the far end and by a cyan rim, so the wall never goes dark.
- SFX: f370 airy whoosh into the bore, f430–500 a soft rising wind tone (camera motion), f500 pop-out whoosh.
- Risk: camera-inside-mesh flag → the tube is an open cylinder with wall thickness, bore radius ≥ 3× the camera clip distance, camera locked to
  the axis (follow-path), clip start 0.001. Check with clip_scan. Fallback: stop at the cut end and slide a clean cross-section slice off the end.

**SH3 · f589–954 (9.8–15.9 s) · S3 · Too fragile**
- Picture: void. A rounded steel probe on a stand lowers toward the tube's midpoint (f589–700, anticipation). It touches (f700), the tube bows
  and the bend glows a warning orange-red gradient (f700–800), and fine white stress lines appear (no break). The probe lifts (f820) and the
  tube springs back, trembling (f820–954).
- Camera: slow 70° orbit from the side to 3/4 above (f589–954), keeping the bend upper-centre.
- SFX: f600 soft servo whirr (probe), f700 tiny creak, f760 thin crackle, f820 spring "twang".
- Risk: bend deformation → a simple-deform bend modifier keyed, plus an emission ramp mask. Low risk.

**SH4 · f955–1584 (15.9–26.4 s) · S4 · Resin, needle, printer builds round it**
- f955–1170 "coated in resin": a glossy clear-amber resin sleeve flows along the tube from left to right as a wave (a gradient-mask mix plus a
  0.3 mm bulge at the front edge). The camera tracks alongside at the wave's front. f1140 is a cyan UV-cure flash and the glint travels the tube.
- f1170–1320 "attached to a needle": a steel blunt dispenser needle with a blue luer hub descends on its stand. The tube's base seats into the
  needle tip and a resin bead closes the joint. The camera tilts up to keep both in the upper half.
- f1320–1584 "printing system around it": pull-out straight up the needle (f1320–1450) while the printer parts (cartridge, Z-carriage, gantry
  rails, bed) fly in and click into place around the camera path (staggered 8-frame eased moves). The void gradient becomes the teal lab wall
  behind the machine. f1470–1584: over Adam's shoulder (back 3/4, face not visible) as he watches the printer's screen. His hands rest on the
  bench edge.
- SFX: f960 viscous glossy slide (continuous, low), f1140 UV "zap" hum, f1200 servo descent, f1260 tiny click seat, f1330–1450 a click for each
  part that lands (6 clicks, spaced), f1440 whoosh pull-out, f1480 stool creak/cloth (Adam shifts).
- Risk: the build-up reading as chaotic → fly-ins come from off-frame along their own axis only, none crossing the needle.

**SH5 · f1585–2070 (26.4–34.5 s) · S5 · Ink through the tube, thinner than sand**
- Picture: the printer's front. The camera drops down the cartridge as the plunger/piston steps down (f1585–1700) and follows the needle to the
  mosquito tip (macro, f/8). Bright orange ink extrudes onto a teal glass substrate (f1700) and draws a straight line (curve grow).
- f1820–2070: the camera tracks low along the line. A gold quartz sand grain (displaced icosphere, glossy facets) enters frame right and towers
  over the line as it passes beside the grain (f1880–1980: "thinner than a grain of sand"). An optional small label "20 µm" sits upper frame.
- SFX: f1590 stepper motor tick-tick (in rhythm with the plunger steps), f1700 soft wet extrusion (continuous, low), f1900 gantry slide whirr.
- Risk: the line reading as too small → line width = 1/5 of the grain diameter, emission-boosted orange for contrast.

**SH6 · f2071–2436 (34.5–40.6 s) · S6 · Far smaller structures**
- Picture: next to the same grain, a honeycomb rises layer by layer (geometry nodes, Z-reveal), with the nozzle tracing the top layer.
  f2250: a regular brass printer nozzle slides in at the top on its own stand and lays one fat bead beside it. The bead is wider than a whole
  honeycomb cell (scale contrast, "most normal printers").
- Camera: crane up from bead level into a 3/4 top orbit (100°) so the honeycomb's hexagons read, with the sand grain still in frame for scale.
- SFX: f2075–2400 rhythmic soft extrusion ticks per layer, f2250 heavier metal slide (brass nozzle), f2280 thick glop.
- Risk: the brass nozzle reading as a gag → it's a measured comparison, plain and quick (≤1.5 s), and it exits on the same axis.

**SH7 · f2437–2928 (40.6–48.8 s) · S7 · Payoff, pull-out to the lab and logo**
- Picture/camera: from the honeycomb, the camera rises up the mosquito nozzle and the glint sweeps it (f2460, "smallest feeding tools in nature").
  It keeps pulling back up the needle, the hub and the machine (f2500–2700), out to the bench: Mia (left) at the microscope eyepiece in profile,
  Adam (right) watching the screen, both with hands resting. The printer is centre-upper, with the **DA KRAS FILMS** logo plate on its front panel
  lit by the key light. It's readable **f2700–2928 (3.8 s)**, above the caption band.
- f2780–2928: a slow push toward the printer screen, which shows the nozzle-tip macro in frame 1's diagonal composition (loop).
- SFX: f2460 glass shimmer, f2500 long smooth whoosh (pull-out), f2700 soft printer hum bed, f2800 Mia cloth rustle (small lean).
- Risk: the logo and captions overlapping → the logo plate's centre is at y≈40 % of frame. Check on the preview.

## Phase E: audit
**Pass 1 (first-time viewer, then rewatcher)**
- Nine layers: 1 PASS; 2 PASS; 3 **FAIL**: Mia and Adam are static mannequins at the bench; 4–5 skipped by client rule; 6 PASS (probe, plunger);
  7 **FAIL**: SH2's pull-back and SH7's pull-back are the same move; 8 **FAIL**: SH4's resin wave plus the tracking stretch risks a slow 3.5 s; 9 PASS (glint rhyme, loop).
- MUTE PASS · CLARITY PASS · PREDICTABILITY **FAIL** (SH4 resin reads as "done" after 1 s) · CONTINUITY PASS (the same tube, needle and grain
  throughout) · PERFORMANCE **FAIL** (see layer 3) · PAYOFF PASS · REWATCH PASS (the far pin of light in the bore is the printer room's lamp;
  the glint rhyme ×3) · PRODUCTION **FLAG**: bore fly-through (fallback given) · ORIGINALITY PASS.
- Fault gates: hands PASS (no grips at all; manipulators on stands) · no camera in meshes FLAG (SH2 bore, SH1 microscope pass) · logo 3.8 s PASS
  · SFX all visible sources PASS (no buzz-alarm or heartbeat) · no gore PASS · facts PASS (dead specimen, resin, dispenser tip, ~20 µm, honeycomb).

**Fixes applied**
1. Performance: Mia makes a small lean in (f170) and a focus-knob turn with the fingertip *resting* on the knob (no grip); Adam's head tracks the
   gantry left to right (f1480–1584) and he leans in once at f2600. Bodies breathe (a 0.5 % chest scale loop). No face close-ups.
2. Cinematography: SH2's exit is now a **rack-to-scale lateral slide** (the camera slides sideways while widening, not backward), and SH7 keeps the
   only vertical pull-out. No repeated move.
3. SH4 resin: the camera rides the wave front at a slight roll (8°), and the UV flash lands mid-beat (f1140), so each 1.5 s window has a new change.
4. Microscope pass (SH1): the camera passes outside the body, never through the eyepiece. Keep a 5 cm clearance, verify with clip_scan.

**Pass 2:** nine layers 1, 2, 3, 6, 7, 8 and 9 PASS; all nine tests PASS; PRODUCTION PASS with the SH2 fallback noted; all fault gates PASS.
**Result: PASS. Cleared for build.**

## Open risks (builder)
- Bore fly-through clipping or dark wall: test-render 3 frames first (f400, f460, f500). If it fails, use the SH2 fallback.
- The free mosquito model's licence and quality: if no good CC model exists, build one procedurally (body capsules, 6 thin legs, 2 glass wings, tube).
- The free printer model: it must take a flat front plate for the logo. If none is clean, assemble from bevelled kit parts (no primitive-box look,
  Poly Haven metal/plastic textures).
- Render budget: the bore and resin are glossy glass. Cap transmission bounces at 6, use denoise, and target ≤90 s/frame.
- style_check: SH3 and SH5 voids must keep 30 %+ vivid pixels. Push gradient saturation and the orange accents, then verify on the preview.
