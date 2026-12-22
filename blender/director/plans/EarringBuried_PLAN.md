# Earring Buried: Final Animation Production Plan
VO: client to record (proposed script below; the timings are estimated at 2.75 words/s, so retime every key to the real VO) · target 24.0 s ·
frames 1–1440 @60 fps · Plan v1 · **Status: AUDITED (pass 2), pending the VO**
Reference: `blender/director/reference/earring/BREAKDOWN.md` (competitor, 12M views; remakes allowed).

## Phase A: research & comprehension
- **Facts and sources**
  - Embedded earring backs are a documented complication, linked with spring-loaded piercing guns and tight backs: [PubMed 2341236](https://pubmed.ncbi.nlm.nih.gov/2341236/).
  - The lobe is compressed between the stud and the backing, and that pressure causes the embedding: [Turhan-Haktanir & Demir, Indian J Plast Surg](https://www.thieme-connect.de/products/ejournals/pdf/10.1055/s-0039-1697229.pdf).
  - Pressure necrosis from studs is reported, though rare: [ECAJS case series](https://ajol.info/index.php/ecajs/article/view/268975/262656).
  - It presents with redness, swelling and drainage, and a retained backing shows on x-ray: [Radiopaedia 80772](https://radiopaedia.org/cases/80772).
  - Accuracy rules: keep "can". It is not inevitable. No pus, no blood: the inflamed halo is a clean pink-red tint only.
    A clean butterfly back has **two curled loops** (correct to show). The lobe is fat-rich dermis with no cartilage (correct: the section has no cartilage).
- **Needed:** one earlobe and lower ear (macro), a neck and jaw edge, hair, a gold stud (our design: round **teal-green** cabochon, NOT their blue
  faceted gem), a gold butterfly back, an interior section (epidermis, dermis, fat, vessels) and the aqua backdrop.
- **Beats:** the curiosity hook (metal vanishing into skin) → "wider than the hole?" paradox → the cause (too tight) → the slow sinking → swelling seals it → the stud comes out and the back is LEFT behind (the payoff) → the tip (loop).
- **Visually hard:** believable macro skin, the skin closing over metal (deformation), and a clean peel cutaway with thickness.
- **Tone:** body-horror-lite, factual. Uncomfortable but clean. No gore.
- **Beyond the VO:** a one-line prevention tip ending, which the reference lacks. It is useful, accurate, and it loops back to frame 1.

## Proposed script (same structure, tighter, plus a payoff tip). About 66 words, about 24 s
> Your earring back can get buried inside your earlobe, even though it's much wider than the hole.
> Push it too far up the post, and it pinches your lobe between the back and the stud.
> Over time, that pressure can break the skin, and the back starts sinking in.
> As your lobe swells, it can close right over both gold loops.
> Then, when you pull the stud out, the whole back can stay trapped under your skin.
> So always leave a little gap.

(Fallback: the verbatim reference transcript in the BREAKDOWN, section 1, is allowed by the client.)

## Phase B: creative exploration
| Approach | Idea | Orig. | Clarity | Ent. | Ret. | Emo. | Feas. | 2nd-story |
|---|---|---|---|---|---|---|---|---|
| 1 Faithful macro | Reference structure, our design, one continuous camera; the peel replaces both hard cuts | 3 | 5 | 4 | 5 | 4 | 4 | n/a (banned) |
| 2 X-ray glass lobe | The skin turns translucent instead of peeling | 4 | 3 | 3 | 3 | 3 | 3 | n/a |
| 3 Wide person to macro | Open on a whole woman, then crash-zoom into the ear | 3 | 4 | 3 | 2 (slow hook) | 3 | 2 (character) | n/a |
**Chosen: 1.** The client asked for the reference's structure and quality. We add: no hard cuts (the peel, a whip and a lens wipe by
a hair strand), our aqua palette, our stud design, a constant 0.5–0.8 s "state change" cadence, and the tip ending.

## Phase C: visual narrative architecture
- **Hook (0–1.5 s):** frame 1 is a bright 3/4 macro of the lobe with the back already pulsing with a yellow outline. By 0.6 s the camera whips
  behind the lobe and the back is visibly sinking into a puckered pit. The question: *how is that getting inside?*
- **Primary line:** the paradox → the cause → the sinking → the sealing → the trap → the tip.
- **Secondary line / background / DCU:** NONE (client rule: the narrated story only). Hair sway and skin micro-motion only.
- **Escalation:** pressure rings (mild) → the skin breaks and the back sinks (medium) → the swelling closes over the loops (strong) → the stud leaves without the back (climax).
- **Reveals:** the cross-section, 1st open at 3.4 s (the paradox) and 2nd at 11.2 s (the mechanism). The final pocket reveal at 19.6 s.
- **Anticipation:** "wider than the hole?" opens at 3.4 s and pays off at 13.5–15.5 s (the skin breaks, so it does not pass through the hole). "Will it come out with the stud?" opens at 19.6 s and pays off at 21.5 s (no).
- **Callbacks:** the yellow outline on the back at 0.2 s returns on the trapped back at 22.0 s. Frame 1440 matches frame 1's framing (with the back correctly
  seated, a visible gap, and a green outline) for a loop.
- **Camera route:** one camera, always moving: front 3/4 → behind the lobe (whip) → section side (peel) → rear 3/4 → wide side → section
  → rear macro → section → front 3/4. Every relocation is masked by a whip (motion blur), a peel wipe or a hair strand crossing the lens.

## Global build spec (applies to every shot)
**Scene:** 1080×1920, 60 fps, Cycles CPU, 128 spp + OIDN, adaptive threshold 0.02, light paths 6/4/0 (glossy 4), motion blur 0.5.
Colour management: AgX, look "Medium High Contrast", exposure tuned so that style_check passes.
Preview: 540×960, 30 fps (frame_step 2), 32 spp.
**Scale:** real-world, with the lobe about 18 mm tall. Camera 85 mm macro equivalent, sensor 36 mm. **Depth of field ON**: f/4 at
scene scale ×10 (model at 10× real size to avoid tiny-unit DOF and SSS issues: lobe 180 mm, so f/2.8–4 gives a macro falloff).

**Backdrop (client rule: OUR aqua, not their #2B6F7B):** a large emissive-plus-diffuse curved card 1.5 m behind, with a radial gradient
**#B8D8E0 glow centre behind the subject → #2CD3D9 edges**, strength 1.0. It is out of focus, so it reads as a soft aqua field. Argument recorded:
their darker teal gives more skin contrast, so we recover it with a dark vignette ring (multiply by 0.8 at the frame corners in the compositor) and
a warm key light, NOT by darkening the backdrop.

**Ear/lobe model:** base mesh from **MPFB2 (CC0 makehuman base)**, a female head, keeping only the ear, jaw edge and upper neck
(delete the rest; the camera never sees beyond them). Alternative: the Sketchfab "Human Ear" CC-BY (verify the licence at download; credit it).
Remesh the lobe region and sculpt (Multires level 3 for detail, then apply at level 2): a thick, rounded, fleshy lobe, about 4 mm thick at real scale, with its
**piercing channel as real geometry** (a 1.0 mm cylinder hole through the lobe, edge-looped, 24 segments, with 3 rings around each opening for the
deformation).
**Skin shader (Principled BSDF):** base #E8A07A (map to hue 18–22°), Subsurface weight 1.0, radius (1.0, 0.35, 0.18) × scale 4 mm,
SSS method Random Walk (Skin), Roughness 0.42 with ±0.08 noise, Coat 0.15 (roughness 0.3) for the sheen, IOR 1.4.
**Pore normal:** a Voronoi (F1, scale 900, smoothness 0) plus Noise (scale 300) mix into a Bump (strength 0.25, distance 0.02 mm). Fine wrinkles: a
Wave texture (bands, scale 60, distortion 6) stretched along the lobe curve via an object-space mapping at 0.08 strength.
Vellus hair: a particle hair system (2 000 strands, length 0.6 mm, Principled Hair, melanin 0.3, near-transparent) only on the visible lobe rim.
**Inflamed halo:** a vertex-colour attribute `redness` (painted radial falloff around the piercing) multiplied by the driver value `Halo`, mixing the base to #D85A50.
Keyed per shot. It is never wet and never shows blood.

**Hair:** Blender 4+/5 **hair curves** (Geometry Nodes "Interpolate Hair Curves"): 120 guides → 18 000 children, length 30–40 cm at real scale,
hanging behind the lobe. Principled Hair (Huang model), melanin 0.65, redness 0.4 (#5A3520 warm brown), roughness 0.3. Wind via a
Geometry Nodes "Noise deform" (amplitude 2 mm, speed 0.3), so it is always gently alive. No hair touches the lobe front.

**Stud (our design):** a gold disc setting, 6 mm, with 4 claw prongs holding a **round teal-green cabochon** (Glass/Principled transmission 1.0, IOR 1.57,
#1BAF9A), plus a post (cylinder r 0.4 mm, length 11 mm, with a groove notch near the tip).
**Butterfly back:** model it from scratch (the director has no CC0 asset to name; Poly Haven has none). A 5×5 mm plate (0.3 mm) with a
centre tube, and **two scroll loops** curled from the plate's sides toward the centre (a curve with circle bevel, r 0.25 mm, 1.5 turns),
mirrored. Gold: Principled metallic 1.0, base #F2B544, roughness 0.18, with an anisotropic 0.3 brushed look.
Parent it to an Empty `BackCtrl`. Its position along the post is a single animated float `depth` (0 = loose gap, 1 = touching the skin, 2 = embedded flush, 3 = buried).

**Deformation rig (the sinking and the swelling):**
1. **Shape keys** on the lobe (sculpted, relative to the basis):
   - `Press`: the skin dimples 1.0 mm inward in a 5 mm disc around the rear hole, with 3 concentric ripple rings (sculpt them with a Layer brush on the rings).
   - `Crater`: the rear hole opens into a 6 mm-wide pit, 2.5 mm deep, with radial pucker folds (8 folds, sculpted with a Crease brush).
   - `Swell`: the whole lobe inflates by +12% thickness (Inflate), with a rounded rim building up around the crater lip.
   - `Seal`: the crater lip closes to a 1 mm pinhole over the pit (the lip grows inward). Combined with `Crater`, the back looks covered.
2. **Shrinkwrap contact:** a `Displace`-free setup in which a Shrinkwrap modifier (target: the back's low-poly proxy, mode "Outside Surface", offset 0.05 mm, vertex group
   `rearRing` weighted at 1 near the hole and 0 at 6 mm) runs **after** the shape keys, then Corrective Smooth (factor 0.5, 6 repeats, "Only Smooth"
   off, rest = original coords). The skin therefore always wraps the metal edge and the back never clips through.
3. **Drivers:** the `Press` value = clamp(depth−0.6); `Crater` = clamp(depth−1.2); `Seal` = clamp(depth−2.2). `Swell` is keyed separately.
   One float drives the whole story.
4. **Fallback (if Shrinkwrap flickers):** a Lattice (4×4×3) around the rear lobe, animated, with Corrective Smooth only.

**Cross-section cutaway (the peel):**
- A duplicate lobe `Lobe_Section`, made solid by a Boolean (Exact, Difference) with a box `CutPlane` through the lobe centre plane (along the post axis),
  plus Solidify on the cap faces. The cap gets the interior shader: a 0.25 mm rim of **epidermis** (#F4B8A0), then the **dermis** (#E85A70, with a
  Voronoi "papillae" bump along the rim), and **fat lobules**: a Geometry Nodes "Distribute Points on Faces" on the cap (Poisson, min 0.6 mm),
  instancing ico spheres r 0.3–0.7 mm, squashed 0.3 on the section normal, shaded #F5B060 with SSS. **Vessels**: 6 bezier curves
  branching (bevel 0.08–0.2 mm, #B02030, emission 0.2), laid on the cap ±0.1 mm. The post channel is a tube cut through everything (a pale lining).
  NOT their layout: our vessels run in the upper third and fan, our papillae are a wavy line (not dots), and the fat is denser toward the centre.
- **Peel transition (a hard diagonal wipe with a flap):** the full-skin lobe and `Lobe_Section` sit at the same transform. The full lobe's material has
  an alpha mask from a **Gradient texture rotated 35°**, driven by `Peel` (0→1 over 24 frames, ease-in-out). At the mask edge, a
  **flap**: a thin copy of the skin strip (2 mm wide, `Lobe_Flap`) that is hinged on the wipe line with a Simple Deform Bend (−120°) whose origin
  rides the wipe edge (driven by the same `Peel`), so the skin is seen curling away with its pink underside (#F0A090) showing. A whoosh-and-skin SFX plays.
- The peel replaces BOTH of the reference's hard cuts. The camera keeps moving through it.

**Yellow outline highlight:** an **inverted hull** on the target object (Solidify, offset +1, thickness 0.12 mm, flip normals, material
index 1 = Emission #FFE53A strength 8, backface culling ON), plus a **compositor Glare (Fog Glow, threshold 1.0, size 7)** on a
dedicated view layer / light group so that only the hull blooms. An inner tint: mix the object's base toward #FFE060 by 30% while it is on.
Animate the Solidify modifier `show_render` and an emission strength: 0 → 8 in 3 frames (pop), hold, then 8 → 0 in 8 frames.
Ends glow without a bloom "smear" over the skin: if the skin catches the glow, restrict the glare to a light-group pass.
(Freestyle is the fallback if a hull gap shows, but it is slower on CPU.)

**Captions:** Montserrat ExtraBold, lowercase, white, with a 6 px dark shadow, 2–4 words, centred, at **y = H·0.765**. The key action is kept above
y = 0.70H (the safe zone): the lobe subject sits in the 0.25–0.65H band in every framing. **Logo** DA KRAS FILMS from 22.2 s to the end (≥1.8 s), top
band y = 0.10H, clear of the captions.

**Lighting:** a warm key (area 0.3 m, 4300 K, from 45° upper front), a cool aqua rim from behind (#7FE8F0, so the lobe edge gets a teal fresnel, which matches the reference's
"warm subject / cool world"), and a soft fill at 0.3. An SSS backlight through the lobe is visible on the rear shots (a red-orange glow at the thin rim: a free realism win).

**Camera cadence rule:** never static. Base drift is 4–8% scale per second plus a 1–3° orbit per second. A new framing or move direction every 0.75–2.0 s.
A "state change" (outline / peel / deformation step / whip) at least every 0.8 s. Whip relocations: 10–12 frames, with an ease and 0.5 shutter
motion blur, and they must not pass through the mesh (the camera path stays ≥ 40 mm (10× scale) from the skin; check with a bounding-sphere constraint).

## Phase D: shot plan (times are estimated; retime to the VO)
Common fields for all shots: **5 expressions** = n/a (no face on screen), **6 secondary** = none (client rule), **7 background characters** = none,
**8 environment** = hair sway via GN noise, backdrop static, slow skin micro-breath (`Swell` ±1% sine 0.25 Hz), **15 required** = Lobe, Lobe_Section,
Lobe_Flap, Stud, Back, Hair, Backdrop, **17 continuity** = the stud is always in front and the back always behind, `depth` is monotonic (never rises back out),
the halo only grows, and the hair never crosses the piercing.

### S1 · 0.00–1.00 s (f1–60) · "your earring back"
1 S1 · 2 0–1.0 · 3 "Your earring back" · 4 Bright front-3/4 macro: the lobe fills 55% of the frame height, the stud at left, the back's loops peeking past the lobe at right; the back pops a **yellow outline** at f8.
9 3/4 front, lobe centred at 0.45H · 10 push-in 1.0→1.12× plus a 4° orbit right · 11 DOF on the back; the outline pulls the eye · 12 The hook: a bright, glowing object in frame 1
13 At f48, a **whip-orbit 100°** behind the lobe (12 f) · 14 f8 a soft "tink" glint (the outline pop is a visible event); f48 a whoosh · 16 `depth` = 1.6 at the start (already pressing, but the stud and back are both visible)

### S2 · 1.00–3.30 s (f60–198) · "can get buried inside your earlobe"
4 Rear macro, dead-on: the back sits in a pit. `depth` goes 1.6→2.6: the **crater opens, puckers, then the lip creeps over the loops** and the halo rises 0→0.6.
9 rear, the hole at 0.42H, the back filling 25% of the width → 10 a push-in of 1.0→1.6× plus a 6° roll · 11 the closing lip · 12 Uncomfortable motion: skin moving over metal
13 At f186 the camera slides left along the lobe edge into a side view; at f192 a hair strand crosses the lens (a lens wipe), revealing the side view · 14 f80, f130 and f170 a soft wet-free "skin creak" (low, subtle); f186 a whoosh
16 `depth` keys f60 = 1.6, f190 = 2.6, with an ease-in (slow start). The Shrinkwrap is active.

### S3 · 3.30–5.40 s (f198–324) · "even though it's much wider than the hole"
4 **Rewind of state** for the explanation: the camera is now on the side profile; resetting `depth` is NOT allowed (continuity), so the paradox is shown with a SECOND
"ghost" state: the side view shows the lobe with the back seated (`depth` 1.0 on a **separate explainer duplicate set** `Explain_*` that we fade to via the hair-strand wipe).
At f204 the **peel opens** (24 f): the cross-section with the post through the channel; at f250 two thin white measure lines (an emissive 0.05 mm curve) span the back's
width (5 mm) against the channel (1 mm) and the back gets an outline.
9 side, the section at 0.25–0.65H · 10 a slow push of 1.05×/s plus a tilt down of 3° · 11 the measure lines · 12 Paradox: a visual comparison
13 At f300 the **peel closes** (24 f) · 14 f204 a skin-peel "fffp" plus a whoosh; f250 two soft ticks as the lines draw; f300 the reverse peel
16 The measure lines extend via a curve `bevel_factor_end` 0→1 over 10 f.
17 Note: the S1–S2 set (`depth` 2.6) is hidden from here until S8, where we return to it; the explainer set narrates the cause chronologically from loose to buried (it is the same objects duplicated, which keeps continuity per timeline).

### S4 · 5.40–7.80 s (f324–468) · "push it too far up the post"
4 Rear 3/4 on the explainer set: the back **slides up the post** (`depth` 0.2→1.0), then presses on: the **ripple rings** spread (`Press`).
9 rear 3/4, back at 0.45H · 10 a 35° orbit to near-frontal of the back plus a push of 1.0→1.3× · 11 the moving back · 12 action plus rings
13 A pull-back and orbit into the wide side (S5), with no cut · 14 f340–400 a metal "zzk" slide along the post; f420 a soft press "thup"
16 `depth` ease-in-out; a ring ripple shape key overshoot of 1.1 then settling to 1.0 (6 f).

### S5 · 7.80–10.30 s (f468–618) · "and it pinches your lobe between the back and the stud"
4 Wide side profile: the lobe is visibly **squeezed** (a lattice pinch where the thickness at the post goes 100→75% over 40 f), and the stud gets an **outline** at the word "stud" (f590).
9 a wide side, the whole lobe 0.25–0.62H · 10 a pull-back to 0.8× then a slight push · 11 the pinch, then the stud outline · 12 squash plus the second highlight
13 A push toward the lobe centre · 14 f500 a squeeze "creak"; f590 a glint tink
16 Lattice `Pinch` keyed; the stud outline lasts 45 f.

### S6 · 10.30–12.40 s (f618–744) · "over time, that pressure can break the skin"
4 The **peel opens** (f630) into the section. The pressure zone at the rear rim turns redder; then at f720 the **rim layer splits** (the epidermis cap separates under the back: a shape key `Break` on the section cap opening a 1.5 mm notch with a soft rounded edge, no blood).
9 side section, centred · 10 a slow push 1.0→1.25× plus a 5° orbit left · 11 the notch · 12 the second x-ray plus the break
13 continues · 14 f630 a peel; f720 a tiny "tk" split
16 `Halo` on the section dermis rim 0→0.5.

### S7 · 12.40–14.60 s (f744–876) · "and the back starts sinking in"
4 In the section, the back gets an **outline** (f750) and **moves INTO the dermis** (`depth` 1.0→2.4 on the explainer). The section cap deforms (Shrinkwrap on the cap rim) and the fat lobules displace (GN: points pushed away from the back proxy with a falloff of 2 mm).
9 side section, the back at 0.45H · 10 a small pan following the back plus a push of 1.0→1.15× · 11 the outline on the moving back · 12 the payoff of the paradox (it breaks in, not through the hole)
13 At f850 the **peel closes** (24 f) · 14 f760–860 a slow "sink" low rub; f850 a peel
16 The GN fat displacement uses a Proximity node to the `BackProxy`.

### S8 · 14.60–17.40 s (f876–1044) · "as your lobe swells, it can close right over both gold loops"
4 We are back on the **main set** in the rear macro (the explainer and main sets now match at `depth` 2.6). `Swell` 0→1 and `Halo` 0.6→0.9; `Seal` closes the lip so the **two loops disappear one after the other** (left at f960, right at f1010: animate the lip shape key with a vertex-group split into two halves).
9 rear macro · 10 a push-in of 1.0→1.7× plus a 4° roll · 11 the loops vanishing · 12 a countdown: two loops, one, none
13 A fast pull-back-and-orbit to the side (12 f), then a peel · 14 f960 and f1010 two soft skin "closes"; f1030 a whoosh
16 Both lip halves `Seal_L` and `Seal_R`.

### S9 · 17.40–21.40 s (f1044–1284) · "then, when you pull the stud out, the whole back can stay trapped under your skin"
4 The peel opens (f1050) on the main-set section: the back fully enclosed in a darker pink pocket (#C04060, a capsule around it). **The stud withdraws** frame-left (f1120–1190, with easing): the post slides out of the channel, and the back STAYS. At f1230 the back gets an **outline** (the callback to S1).
9 side section, pocket at 0.45H · 10 a push of 1.0→1.3× plus a 6° orbit · 11 the post leaves while the back stays · 12 the climax reveal
13 continues · 14 f1050 a peel; f1120–1190 a metal slide "shhk"; f1230 a tink
16 The stud translation is −X 14 mm; nothing is deformed by it except the channel lining (a short `Shrinkwrap` release).

### S10 · 21.40–24.00 s (f1284–1440) · "so always leave a little gap" (+ logo)
4 The **peel closes** (f1290), and the camera orbits to the frame-1 front 3/4. A clean, healthy lobe: we fade to the "loose" state of the explainer set (a hair-strand lens wipe at f1300 masks the swap), with the back seated at `depth` 0.3 with a visible **2 mm gap**, a **GREEN outline** (#5CFF8A) on the gap, and a measure line.
9 front 3/4, matching frame 1 (loop) · 10 settle a push of 1.0→1.08× · 11 the gap · 12 the answer plus the loop · logo from f1332 (1.8 s)
13 The last frame matches f1's framing so the loop is seamless · 14 f1300 a whoosh; f1350 a tink · 16 `depth` held at 0.3; hair keeps moving so there is no frozen hold.

## Phase E: audit
**Pass 1**
- MUTE: PASS (deformation, outlines and peels carry the story).
- CLARITY: **FAIL**: v0 kept the reference's "rewind" without explaining why the lobe is suddenly healthy again at S3. → Fix: introduced the
  explicit explainer set entered through a hair-strand lens wipe plus the measure lines, and the main set returns at S8 at the matching `depth`.
- PREDICTABILITY: **FAIL**: S8 was one long push (2.8 s). → Fix: split the seal into a two-loop countdown plus a roll change mid-shot.
- CONTINUITY: PASS after the explainer/main split is documented (field 17).
- PERFORMANCE: n/a (no characters); the skin breath plus hair motion prevents a "dead" feel. PASS.
- PAYOFF: **FAIL**: the "wider than the hole" question was not explicitly paid off. → Fix: S7 framed as "it breaks in, not through the hole," with an outline on the moving back.
- REWATCH: PASS: (1) the loops vanish one at a time, (2) the measure lines in S3 return as the green gap in S10, (3) the SSS backlight reddens as the halo grows.
- PRODUCTION: **FAIL**: v0 whips passed through the lobe. → Fix: camera clearance ≥ 40 mm with a constraint, and whips route around the lobe edge. Fat GN instancing
  is capped at 1 500 instances. Pass 1 render estimate: 140 s/frame (SSS + hair). → Fix: hair at 18k children (not 40k), SSS on the section fat OFF (diffuse plus a fake glow),
  and the backdrop is an emission card with no light bounce. Estimate after the fixes: about 85–110 s/frame.
- ORIGINALITY: PASS: our stud, the aqua world, the wavy papillae, the green tip ending, and no hard cuts.
- Fault gates: no hands (no hand risk), no gore (no blood/pus), logo 1.8 s, SFX all visible-source, no black frames (the peel never shows empty space: the section is always behind the mask).
**Pass 2** (after the fixes): MUTE PASS · CLARITY PASS · PREDICTABILITY PASS (largest unchanged stretch ≤ 0.8 s) · CONTINUITY PASS · PERFORMANCE PASS ·
PAYOFF PASS · REWATCH PASS · PRODUCTION PASS (risks below) · ORIGINALITY PASS. Status: **AUDITED**.

## Production notes for the build session
- **Assets:** MPFB2 base (CC0) for the ear; everything else procedural (the stud, back, section, backdrop). Hair is procedural GN curves. **No Tripo.**
  If the Sketchfab "Human Ear" CC-BY is used: add a credit line to the delivery.
- **Risks and fallbacks:**
  1. Macro skin reading as plastic → test frames early, against the reference's skin #CC7F5C at S≈0.6. Raise the pore bump and add a Voronoi roughness breakup. Fallback: bake a 4k displacement from a Poly Haven / 3D-scan CC0 skin texture if one is available.
  2. Shrinkwrap flicker at the metal contact → fall back to the Lattice plus Corrective Smooth.
  3. Peel-flap seam pops → keep the flap behind the mask edge by 0.1 mm; test frames at Peel = 0.25/0.5/0.75.
  4. Inverted-hull gaps on the thin loops → Solidify thickness 0.08 mm on the loops; fallback: Freestyle on that object only.
  5. Hair render time → 18k children, with simplify children at 0.5 in previews.
  6. The VO is not recorded yet → every key in this plan is estimated: retime all keys from the real VO word timings (whisper) before the build.
- `style_check.py` must PASS on the test frames: S1 f1, S3 f260, S8 f1000 and S9 f1240.

## Phase E addendum: NEGATIVE-REFERENCE test (client, Dec 22 2026)
Source: `blender/director/reference/negative/` (PimpleSqueeze, "the definition of low quality"). New test **NEG**: no shot may show its symptoms.
**Pass 1 against NEG**
| Symptom | Result in v1 | Fix |
|---|---|---|
| Static camera or framing held for more than about 1 s (theirs: 7 s) | PASS: every shot has a push or orbit, and the framing or move direction changes every 0.75–2.0 s. **FAIL** for S9 (4.0 s on one section framing) | S9 is split at f1160: the camera orbits 20° and pushes in on the empty channel as the post exits, so no framing lasts over 2 s with motion, and no static camera lasts over 1 s anywhere |
| Ball-pit particle clutter | **RISK**: S6–S9 GN fat globules could read as loose spheres | Fat is packed into **lobules bounded by thin septa** (cells meet, flattened 0.3 on the normal, Poisson min distance = radius, so no gaps or floating). There is NO jitter or idle motion on instances: they only move when the back displaces them. Max 1 500, single hue family. There are no free-floating cells, bacteria or capsules anywhere |
| Waxy doll skin / painted-dot detail | **RISK** | Gate: on the test frames, pores must be visible at preview scale, roughness breakup ≥ ±0.08, SSS backlight visible on the rim, and skin hue 18–22° at S 0.55–0.65 (the reference measured #CC7F5C). A flat, uniform specular sheen fails |
| Static end texture | PASS: S10 ends on a moving front 3/4 with hair motion, a push, the green gap outline and the logo. It is not a texture close-up | none |
| A named object without an outline | **FAIL**: v1 outlined only the back (S1, S7, S9), the stud (S5) and the gap (S10) | Outlines now land on every named object, on its word: **earlobe** S2 f150 (a rim-only hull on the lobe silhouette, 30 f) · **hole** S3 f240 (a ring hull on the channel opening) · **post** S4 f340 (the post hull, 30 f) · **lobe** S5 f500 (rim, 24 f) · **stud** S5 f590 · **skin** S6 f720 (an outline on the split epidermis edge) · **back** S7 f750 · **gold loops** S8 f930 (both loops outlined just BEFORE each vanishes, so the eye watches them disappear) · **stud** S9 f1110 (as it starts to withdraw) · **back** S9 f1230 · **gap** S10 f1350 (green). Duration 0.5–0.9 s each, never two at once |
**Pass 2 against NEG:** static holds PASS · clutter PASS (lobule packing, no idle jitter) · skin PASS (gated at the test frames) · end PASS ·
outlines PASS (11 outlines, one per named object). Status stays **AUDITED**. The build session must re-check NEG on the moving preview, not on stills.
