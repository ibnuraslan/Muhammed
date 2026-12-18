# What I learned from the tutorial library (VEYR PDF, 66 videos)
Source videos are downloaded on the user's PC (C:\Users\2005j\tutorials\lib\<section>\<id>\: transcript.txt,
frames\, meta.txt). These notes are what carries over between sessions. Each entry: video id, then the lessons
that change how WE work.

## Blue Eye Samurai - Behind the Animation (F0O6yorYfUA, Netflix)
- Goal was "a moving painting": 3D characters made to look 2D, look based on ukiyo-e prints (Hiroshi Yoshida).
  Characters designed after Bunraku puppets (adult, haunting proportions).
- Filmmaking order: BUILD THE SET FIRST, then choose lenses with the director/storyboarders, revise the set when a
  shot needs it. Storyboards focus on how an ACTOR would perform the beat.
- Movement is performed for reference by real people (walks, sitting, standing up in costume, martial arts);
  emotion first: "what is the character facing, how is he feeling" decides the body movement.
- Lesson for us: every shot needs acting reference (the user performing, or chosen mocap), not generic motion.

## Lightning Boy Studio - Arcane Part 2: the Arcane look + camera projection (gG7ZoP3fd1w)
- Arcane backgrounds are PAINTED FROM THE CAMERA per shot and projected (camera projection); close-ups get
  repainted at higher detail. Cast shadows are often painted, not lit.
- There is no single "perfect shader": each shot is assembled; sometimes a real 3D light, sometimes just a
  colour-corrected texture that reads as lighting. Specular highlights (3-point eye highlight, shiny metal) are
  PAINTED on a separate layer and animated by hand; they do not slide like real specular.
- Some character shadows are projected so they move WITH the limb like texture.
- Workflow: Color Management = Standard (not Filmic/AgX) for stylized work so what you paint is what renders.
  Viewport render -> paint over (big shapes first, then edge highlights + scratches at varied angles, slight
  green/blue hue variation, painted contact occlusion, orange bleed at the light/shadow transition) ->
  UV "Project from View" (needs enough subdivision) -> Emission shader with the painted image;
  extension = Extend; second camera projection on a second UV map + Mix by alpha for hidden faces.
- "Bake in EEVEE" trick: Texture Paint > Options > External > Quick Edit / Apply projects the current camera
  render onto an UNWRAPPED texture (transparent image, 4K). Use it to bake shader lighting/AO into a base texture,
  then hand-paint on top. Turn bloom off before projecting. Gaussian-bleed the bake to kill black seams.
- Character texture recipe: flat colour fills per part (edit-mode select linked + paint mask + fill) ->
  layer stack (key-light shadow at ~0.5 opacity, specular tinted from base colour via RGB curves, screen-space AO)
  -> bake by projecting from all sides -> paint details in 2D (sharp vector shapes + soft gradients).
- Shadow colour trick: paint the shadow texture with DARKEN blend using one of the darker colours already in the
  texture, so lit/unlit blend seamlessly (Arcane cheek example).
- Per-shot local colour correction = RGB curves masked by a spherical gradient in the material ("compositing
  inside the material").
- Lesson for us: our faces look like mannequins because the texture carries no painted form. The face base texture
  must be baked from lighting + AO and then painted; light only adds/limits on top.

## Martin Klekner - Hand-painted shading workflow (5BXw8jWhtc4)
- Base: Diffuse -> Shader to RGB -> ColorRamp (CONSTANT for hard graphic bands) with coloured tones; one sun lamp.
- Richness: painted mask texture (4K) mixed into the ramp (smudges, dirt), existing textures via Overlay,
  then GREASE PENCIL drawn on the surface (surface mode, parented to the object) for edge highlights, seams,
  scratches - "often the most important layer of detail".

## Martin Klekner - How I make stylized shots (rlzrKsrMIl8)
- Shot process: idea -> quick 2D sketch or 3D blockout for framing/mood/timing -> animation (adjusted stock
  motion or hand-keyed) -> swap in final characters.
- Hand animation ON TWOS/THREES (stepped) gives the traditional-film choppiness.
- Environments: simple geometry rendered from the shot camera, painted over, projected back (only valid from that
  camera - that is fine). Clouds hand-painted 2D cards. Grease pencil for drawn FX.

## Bloop Animation - From script to storyboard (UtUwyU5wEEY)
- Shot breakdown in small THUMBNAILS first (fast, whole-scene view), never straight to final frames.
- Before boarding, answer: point of the scene, what happens, what is said vs SUBTEXT, what changes, what matters
  to each character, how visuals show their feelings, how the audience should feel at start/middle/end, links to
  previous/next scene, and what the production can actually film (only expensive shots the story justifies).
- Establishing: widest first, then closer. Hide boring logistics with a cutaway (time compression).
- Keep screen direction; know the key 180 line of the scene. Mark where dialogue lines break across shots.
- Show a character THINKING through a discovery in steps (sees -> checks -> realises), not one shot.
- Camera moves: green = start frame, red = end frame, A/B labels, arrows.
- After pass 1: read the boards fresh without the script; check for flat compositions, variety of size/angle,
  whether each shot serves the story point; get someone else's eyes; iterate while small.
- Lesson for us: our 67-shot list was cut by a rule (every 1-3 s), not by these questions. Board in thumbnails,
  then review with the user before any 3D.

## BouncyBrain (DreamWorks artist) - Storyboarding in Blender (Xx68qcqMXS4)
- Board directly in Blender with Grease Pencil over a 3D blockout: real camera moves on a rough set.
- Rig: an empty ("cam rig") as parent of BOTH the camera and a grease-pencil "glass" plane -> draw characters on
  the glass so they travel with the camera; orbit by rotating the empty, dolly by moving the camera on its local Z.
- Storyboard at 6 fps, retime in the edit. One Blender scene per shot.

## Pau the Hueman - Blender compositing for NPR, part 1 (bmemiGugZFQ) [Disney lighting/comp artist]
- NPR looks are largely made in COMPOSITING. EEVEE viewport compositor (4.3+) is multipass: light + comp live.
- Everyday nodes: Glare (bloom), vignette = Mix multiply by a heavily blurred Ellipse Mask, Hue/Sat/Value grade.
- Passes (View Layer > Passes): Depth (Z) through Map Range (clamped!) as a mask, e.g. desaturate with distance.
  Masks must be clamped to 0..1.
- Kuwahara ANISOTROPIC (size ~ up to 30) = painterly simplification that respects shapes; blends values across
  neighbouring objects, which shaders cannot do. (We already use Kuwahara; the lesson is to drive it per pass /
  per depth instead of one global strength, and keep it off faces.)

## Sir Wade Neistadt - The secret workflow for animating dialogue (5cIxEZwZmS4)
- Write the line down in phrases first; mark LANDMARKS (sounds with hard rules) and emotional cues you can hear
  (smile, stifled laugh, breath). Find "the moment" in the line (a pause, stutter, lip smack) and build on it.
- Phoneme-shape libraries are only a starting block-in; plugging one shape per sound looks staggered and robotic.
  Speech BLENDS (we plan phrases, not syllables).
- Four components, animated as separate passes:
  1. JAW open/close: groups sounds; no flapping per syllable; moves one direction until an inflection point;
     sudden reversals are attention-grabbing (check each one). Can go past neutral (compress/squash).
     Doesn't have to return to neutral between words. Biggest-stressed syllable = biggest open (contrast).
  2. CORNERS in/out (mouth width): the most important for flow; decided by NEIGHBOURING sounds, not the current
     letter (O/U/R/W/G narrow; E/S often wide but flexible); avoid in-out jitter inside a word.
  3. LIP SHAPE: F/V = upper teeth on lower lip (rule); S = teeth visible, no tongue; R/CH = upper lip flex (sneer);
     never leave the default "football" mouth; dialect/attitude lives here (e.g. talking out of one side).
  4. TONGUE: L/T/D/N touch the ridge behind the upper teeth; the tongue is FAST (no easing, big spacing on the
     release frame); R = tongue floating mid-mouth. No tongue animation = half the words don't read.
- Timing rules: M = lips CLOSED (hold as long as wanted, can close early). B/P = closed BEFORE the sound frame and
  POP OPEN on the sound (plosive). K = release with mouth open, often off-centre.
- Don't build reference by speaking slowly in a mirror (over-articulated); speak at speed.
- Polish: breath (in before lines, shows in neck/body/nose), connectivity/fleshiness (mouth moves cheeks, eyes,
  neck; lips can lag/peel against the jaw on M), appealing graphic shapes with attitude, mouth flow (mouth can
  shift around the face, cheat toward camera in 3/4).
- Lesson for our pipeline: tools/temp_vo.py does exactly the weak thing (one viseme per phoneme, triangular blend).
  Replace with a 4-channel solver: jaw curve from syllable stress (grouped, smoothed), width curve from
  neighbouring-sound targets, lip rules (M/B/P closure timing incl. plosive pop, F/V), tongue flicks for L/T/D/N,
  breath before phrases, then hand-tuned "moment" per line. Face rig needs separate jaw / corner width /
  lip-curl / tongue controls, not only vis_A.. shapes.

## Skill Brew - Facial animation: eyes and brows (jU4ZlWKo2OM)
- Order: body first, then EYES (decide where the character looks at every moment; look at a prop BEFORE grabbing
  it; head turns support big looks), then blinks, then brows, then mouth.
- Eye darts are 1-2 frame jumps (eyes never pan slowly; scanning = series of jumps). Long stares get tiny
  micro-darts (left, up, back) so the eyes read as thinking.
- Blink = open -> 20% closed -> closed -> 20% -> open (~4 keys). Types: passive (time-based), EYE-DART blink
  (always on big darts unless one just happened), reactionary (something comes close), acting blink (rapid =
  nervous/scared). Squints for focus/determination.
- Brows: pick a default brow state for the scene's emotion, then accents: looking left raises that side's brow
  slightly more, looking up raises both, looking down lowers them. Sync brows with darts.
- Tip: parent a camera to the head bone to review the face while it moves.
- For our tools: blinks/darts in s01_face were random-timed; replace with dart-linked blinks + 1-2 frame darts +
  brow accents tied to gaze direction.

## Render Fiction - Faces with shape keys (ySvphRS10ws)
- Control bones with Limit Location (local, one axis, +-range) drive shape keys via drivers (var * k; the
  negative side drives the opposite shape, e.g. jaw open vs. compress). Copy the same driver to teeth/tongue
  shape keys so they follow. Matches our face-bone approach; confirms using bone-driven, ranged controls.

## Mark McKay - Lip syncing in Blender (htSUzvC3drI)  [+ tmAUQVpvgKU, same method, long version]
- Pose-library method: mouth poses (rest, AI, E, O, U, L, M/B/P, F/V, TH, ...) saved as Pose Assets from face
  bones only (hide eye/nose/ear bones so poses never touch them); audio in the sequencer with waveform;
  auto-key + click poses at sound times. Then NLA: separate strips for dialogue, body, blinks (blink action reused).
- This is the BASIC method Sir Wade says to only use as a block-in. Useful parts for us: NLA layering of
  body / mouth / blinks, teeth+tongue bones so L/N read.

## Pierrick Picaut - Full animation tutorial (nxtMs6RN7Xk)
- Work in a shot file that LINKS the character (Library Override "selected & content"), never a copy.
- THE FIRST KEY POSE IS THE MOST IMPORTANT THING: "posing is more important than motion". Balance (not
  falling), clear line of action/directionality, shoulders raised when arms go above ~90 deg, fingers wrapped
  on props; prop parent switch (gun parented to torso) so the body can be re-posed.
- Camera: camera rig add-on (Blender Extensions), passepartout opacity 1.0 (seeing outside the frame tricks you),
  try 5-6 camera positions keyed on separate frames, pick one; rule-of-thirds guide; character looks into the
  open side of frame; then RE-POSE THE CHARACTER FOR THE CAMERA ("what matters is what the camera sees").
- Stepped/constant interpolation for the punchy look; find the PATTERN of an action (recoil: muzzle -> gun ->
  shoulder -> torso, reset in cascade), repeat with variation, never identical cycles.
- NLA tweak mode to edit a repeated action; follow-through on shoulders (offset return).
- Graph editor Alt+D blend "scale average" to scale an action's amplitude live.
- Lighting: HDRI for key direction, WARM rim + COLD rim on opposite sides, top rim on head, soft front fill,
  cold background / warm foreground; practical point light keyed on muzzle flashes (stepped, varied power).
- DOF via focus distance + show limits; camera shake = Noise modifier on camera-root location F-curves,
  strength ~0.05, phase offset per axis.
- 2D FX with Grease Pencil drawn through the camera, 1-frame drawings, guide layer, inner shapes, then glow comp
  (stacked blurs + sharp core).

## Dikko - Free mocap + retargeting in Blender (PG0qli4e82s)
- CMU BVH: import with Scale FPS (source ~120 fps) and scale ~0.01-0.015. Retarget with the free Rokoko plugin
  (bone list auto-build, fix duplicate shoulder/collar mapping), fix arm offsets with AnimAide offset mode,
  convert to an editable control rig (Mixamo control-rig add-on) or retarget onto Rigify FK controls.
- Lesson: mocap is a STARTING layer; the real work is cleanup + offsets on a control rig with IK/FK. Our
  lib/mocap.py bakes straight onto deform bones (no editable control layer) - that is why walks could not be
  polished. Need a control rig (FK/IK) on top of the MPFB rig, and additive offset layers.

## Alan Becker - 12 principles of animation (uDqjIdI4bF4)
1 Squash & stretch (keep volume; faces too). 2 Anticipation (wind-up before every action; eyes/head lead the
audience to where the action happens; multiple levels for big actions). 3 Staging (one clear main action, no
upstaging, let one character finish before the other starts, insert pauses for the audience to process; wide for
big actions, close for expressions; subject on a third with space in the look direction; push the IDEA with
props/camera/acting). 4 Pose to pose (keys -> extremes -> breakdowns -> in-betweens; straight-ahead for
physics like fire, hair, cloth after the body). 5 Follow-through / overlap / drag (elbow leads forearm leads hand;
body overshoots on stops; offset upper/lower body when standing up). 6 Slow in / slow out (but not on impacts).
7 Arcs (head turns dip in an arc; steps bob in arcs). 8 Secondary action supports, never dominates, the primary.
9 Timing = number of frames between poses decides meaning (same head lean: 0 in-betweens = hit,
4 = "move it", 10 = stretching); twos for most, ones for fast scrambles. 10 Exaggeration = make the essence
clearer, not distorted; fast motions need bigger extremes; push until too much, then wind back.
11 Solid drawing: weight & balance, avoid TWINNING (paired limbs doing the same thing). 12 Appeal (clear shape,
proportions that amplify personality, simplicity).
- Our preview failed 2 (no anticipation), 4 (no real key poses), 5 (no overlap), 7 (linear head turns),
  9 (every move same timing), 11 (twinned stances, hands on hips from idle mocap).

## Allen Stark - Characters holding weapons (kcLdfoLG07o)
- Prop on a hand = Child Of constraint (target armature + hand bone, Set Inverse). Pick-up / release / re-grip by
  keying INFLUENCE 0<->1 on adjacent frames, and ALWAYS key the prop's own loc/rot/scale on the switch frame so
  it doesn't snap back. Free flight keys linear; block the body first, add the prop after.
- For S01: spear in guard's hands -> released -> Kaelen's hand = two Child Of constraints with keyed influence.

## CGDive - Rigify Ch2: rigging basics (eoird3MVCNw)
- Deform bones vs control bones (controls: Deform OFF). IK: separate IK control bone (no parent to the chain ->
  avoids cyclic dependency), chain length 2, pole target bone + pole angle tuned so IK on/off match, lock IK Y/Z
  on the shin, foot copies shin tail location then is parented to the IK control. Root bone parents IK + hips.
  .L/.R naming + Symmetrize copies constraints. Bone collections + custom shapes + colours per side.
- Lesson: our MPFB rig is a deform skeleton animated directly; for real animation we need a control layer
  (Rigify on top of MPFB, or our own IK/FK controls: feet IK with poles, hips/COG, chest, head, arm IK/FK,
  hand Child-Of prop sockets).

## CGDive - Rigify Ch4: complex human rig with face (dXElhdXgFD8)
- Model prep: real-world scale, applied transforms, centred, facing -Y front, legs straight, A/T pose, palms down,
  neutral face. Metarig "Human" fitted in edit mode (pose-mode trick + Apply Pose as Rest Pose). Knee slightly
  bent, shoulder bone moved up/deep into the body, spine centred, head pivot below the ear; fingers placed with
  VOLUME snapping (knuckle below the finger, not into it), straight from top, slightly curled from side.
- Face metarig: move the whole face via the face bone (only Y/Z), align centre line from side view first,
  NEVER disconnect face bones (box-select joints and move together), brows on the brow, lid bones aligned
  upper/lower in vertical lines, cheek point for puff, mouth corners mid-lip, JAW PIVOT bone at the jaw hinge
  below the ear (most important), teeth T/B and tongue bones placed on the meshes, eye bone snapped to the
  eyeball centre and scaled to eye size. Press "Upgrade face rig" (modular face) then Generate.
- Weights: auto weights on skin; eyes/teeth/tongue as separate meshes -> parent with EMPTY groups and assign
  100% to DEF-eye / teeth.T / teeth.B, tongue via "assign automatic from bones" limited to tongue bones.
  Weight paint with Auto Normalize, low strength 0.1-0.15, Ctrl=subtract, Shift=blur, isolate eyelid vertices
  + lid bones (Shift+H) and smooth; remove teeth/jaw influence from the skin/collar; neck bone lightly into the
  collar to stop clipping.
- Known Rigify face weaknesses: jaw-open mouth needs corner tweaks; eyelid follow -> set rigify param ~0.3 in
  the METARIG (not on the generated rig); jaw "bottom lip influence" 0.9; inner-mouth bones without spherical
  falloff; B-bone segments 1 on the chin bone to stop distortion; scale eye bone for a farther eye target.
- Takeaway: Rigify gives a proper animator rig (IK/FK limbs, finger curl controls, face controls with lids
  following the eyes). Our MPFB deform rig + one "face" custom-prop bone cannot be animated like this.
  Option for us: MPFB "default" skeleton -> MPFB can add a Rigify metarig ("rigify" rig) for the body;
  face stays shape-key + bone driven (ours) but gets proper controls.

## CG Boost - 8 cinematic fundamentals (C-sAcPM0B6Q)
1 Values/contrast: the highest contrast must sit on the point of interest (check in greyscale).
2 Colour: analogous (mood, monochrome) vs complementary (subject pops; orange/teal, don't overuse).
3 Depth: atmospheric gradient separates planes (e.g. horse vs mountain).
4 Composition: balance (flip the image to check), psychological placement: look-room = open/sympathetic,
  framed against the edge = closed/mysterious; tilt up = loneliness, tilt down = dread; an object between two
  speakers = blocked communication.
5 Lighting: key/fill/rim/top - light what matters for the story, darkness where it doesn't.
6 Aspect & film tools: 2.39/21:9 is not automatically right for intimate drama (16:9 or even 4:3 frames faces
  better); DOF, grain, vignette, bloom as storytelling tools; DOF to force the eye.
7 Camera moves: default ease-in/ease-out screams "3D camera" -> make the start almost instant (shrink the first
  key's bezier handle), a long ease-out at the end, slower overall + subtle shake.
8 The 180 line: never jump across between cuts; cross only deliberately (via a neutral/medium shot or a
  move on camera).

## Polyfjord - Cinematic lighting (si7UAgvBd4Y)
- Mindset: don't add light because it's dark; place light to create SHADOWS that describe form.
- One big soft area light above and slightly BEHIND the subject (on the "outside", between subject and background)
  = the cinema look: shoulder highlight like a cape of light, soft form shadows, bounce from the floor.
  Light from the outside = mysterious/silhouette; light from the camera side ("inside") = flat, everything
  revealed (headlights on a deer). Kill world light for contrast; rotate area lights so their 180-degree edge
  doesn't show on the backdrop.

## David Kohlmann - Realistic camera animation (E2jnT7dUWAM)
- Move types: path (dolly/drone; camera parented to an empty on a Follow Path for an arm), handheld "fake
  cameraman" via walk navigation + auto-key then smooth (Key > Density/Sample/Smooth Gaussian), attached cam,
  freestyle with few keys. Track-To with keyed influence. Long lens compresses, short lens widens/depth.
- Shake: Camera Shakify add-on (free) presets, or Noise modifiers with offset per axis + restricted frame range.
- DOF on the subject, motion blur for speed; comp: lens distortion, ellipse vignette, exposure, grain.

## Julien Kaspar (Blender Studio) - Stylized character workflow (f-mx-Jfx9lA)
- Define WHO the character is (ethnicity, age, period, occupation, attitude), research (actor refs, style refs,
  technical refs, real anatomy/fabric), PureRef board, ideally a 2D concept first.
- Blockout with primitives -> sculpt (dyntopo / voxel remesh, few brushes) -> merge -> vertex-colour preview
  (paint brows/lashes for now) -> body in A/T pose -> clothes extracted from masks with compression/stretch folds.
- Expression test EARLY on a rough retopo/quad-remeshed head with shape keys (closed eyes, open mouth, smile,
  angry shout, extreme stretch/compress) -> it reveals proportion problems (eye shape, brow height, teeth size)
  -> fix the design before final; add asymmetry for appeal; get sign-off.
- Retopology for animation: quads, even sizes on deforming areas, loops follow muscles, poles <= 5 edges,
  3-4 loops on eyelids, >= 3 loops at every joint and at creases you want to show (nasolabial, between brows),
  model inner mouth/eyelids/teeth/tongue; multires + shrinkwrap to recover sculpt detail (exclude inner mouth).
- UVs: few seams, hidden, minimal stretching, consistent texel density, symmetrical layout; clothes as rectangles.
- Texturing: base colours -> secondary -> AO/cavity/noise/painted details (screen/multiply/mix), keep each as a
  separate node, bake the final tree to images. Hair: anisotropic highlight with a tangent UV map.
- Pose test with a quick Rigify rig + silhouette viewport (black shading) to check readability; corrective
  shape keys from a posed state.
- Lesson for us: Tripo meshes skip the whole retopo stage, which is why faces can't deform (no lid loops, no
  mouth loops). Our MakeHuman head graft is the right shortcut (it has animation topology); expression tests
  on it are the gate before rollout - matches what we did, but our texture/shading stage was missing.

## SouthernShotty - Procedural painterly shader (UfSw6428bcc)
- Voronoi texture driven by the NORMAL (texture-coordinate normal, roughened by mixing in object-space noise
  ~0.15) into the BSDF normal = faceted painterly patches; brush-stroke normal map (box projection + blend,
  non-colour) mixed in with Linear Light; Voronoi colour x brush diffuse -> ramp -> mix two hues (warm + cool
  purple) as base colour; same ramp -> roughness variation; Displace modifier with Voronoi at ~0.045 for wobbly
  hand-made silhouettes; inverted-hull outline (Solidify flip normals + material offset) with noise-driven alpha
  for broken, hand-drawn lines.
- For us: the broken-line outline and warm/cool hue split are worth testing on props/sets; the normal-voronoi
  patches are what made our faces "blotchy" - keep them OFF faces.

## Indratu - Hand-paint textures (ItLNOvpkGGY)
- Start from a baked AO map: multiply layer + overlay copy (~70%) over flat base colours per material, then
  hand-paint: brightest areas first, then darks; colour-pick a palette onto the model; LIGHT ALWAYS FROM ABOVE
  (highlight the lower lip of a crack, shadow the upper); paint symmetric first, break symmetry at the end.

## Bread For Today - Arcane look painterly texturing (qH54N1Di4Ak) [music only; learned from frames]
- Sculpt -> UV unwrap each part separately -> paint in Blender with the free UCUPAINT add-on (layers), big
  textured brush strokes in 2-3 values per part (dark / mid / light following form, light from above), then
  HIGHLIGHT DOTS with a dotted stamp texture brush on the lit edges (cap brim, nose, cheekbones), painted lip
  and lid shadows; rendered with a strong coloured rim (green) on a dark background.
- This is exactly the painted-face look we lack: the shading lives in the albedo; lighting adds only rim/colour.

## Exnioc - Stylized painterly environment (2-2fnzKUcwY / G_8WTtZKcc8) [no narration; frames]
- Blockout a room from a single reference photo with simple primitives + edge loops/extrudes; then flat base
  colours per object and painted light shapes (window light patches) with strong complementary lighting
  (orange window light vs blue interior; or blue vs red), i.e. light designed as graphic shapes.

## Arcane - Bridging the Rift, part 1 (Mz4-38d3-AE)
- Story first: Arcane started with an emotional question ("can a monster be forgiven?", siblings who can't
  forgive each other); leadership stopped production when "you don't have the story yet". Character design served
  the arc (Jinx's rig could blend toward her childhood face: rounder, bigger, sadder eyes).
- Fortiche look: 3D animation at 24 fps + 2D FX drawn on 12s (smoke etc. hand-drawn frame by frame);
  "How do you texture it to look like a painting? We paint!"; adult, live-action-like lighting (flares, haze);
  a camera that feels like a human operator (imperfect, organic moves).
- Process: small proof tests first (an acting test in Vi's apartment: "can we even do animation where acting
  feels good?", then a fight test) before scaling. Changes are hugely expensive once a shot is in animation ->
  lock story/boards before animating.

## Blender Studio pipeline talk (IBTEBhAouKc)
- Edit lives in Blender's VSE; a shot list (Kitsu) is synced from the edit (frame ranges, thumbnails) so animators
  never animate the wrong range; contact-sheet add-on lays all shots of a sequence side by side to check lighting
  consistency; assets are LINKED into shot files; task layers (rig / shading / grooming) publish independently and
  a new asset version is made only on breaking rig changes so old shots keep working.
- For us: one shot = one file that links character/set assets; the edit (VSE) is the source of shot frame ranges;
  contact sheets per sequence for look consistency.

## Lightning Boy Studio - Arcane Part 1: stylized hair (FXuReln3XD0)
- Arcane hair = a few large, nearly flat ribbon strands with a gradient + soft specular, plus a handful of
  carefully placed fine strands. Build each strand as a hair particle system on a thin plane: ONE parent hair
  (5 keys) + interpolated children, clump curve for a tapering triangle, B-spline, render as strips, path steps 5.
  Copy-paste (not shift-D) for unique strands; roughness curve to break the tip.
- Shader stack: Hair Info INTERCEPT -> ramp = root-to-tip gradient; UV noise -> ramp to break colour;
  intercept -> alpha for a painted-stroke tip fade (alpha blend); diffuse via Shader-to-RGB with TANGENT NORMAL
  (from Hair Info) so each clump shades as one painted stroke, not tubes; light shadow bias/softness to kill thin
  black lines; soft specular (tangent normal, offset by the noise so it is broken, ADDed as a light colour);
  TRANSLUCENT BSDF lit by a strong point light BEHIND the head (custom distance) = the cold Arcane rim through hair.
- For us: our Tripo hair is a sculpted helmet; restyle it with tangent-normal-like ramp shading (one stroke per
  lock), painted gradient root->tip, broken soft specular and a back-light translucency rim.

## Write for Animation - Piper in 3 acts (WIIAYnFxpbM)
- Setup (likable, flawed protagonist) -> inciting incident -> resistance -> first turning point (no return; the
  central dramatic question) -> midpoint (new path; character adopts a LIE) -> low point -> breakthrough (the TRUTH)
  -> second turning point / climax -> resolution answers the question. We admire characters for TRYING.
- Warning: don't build a story by filling structure slots; build it from the character's journey.
- For our scripts: each scene should push the protagonist's lie/truth arc; the user writes the scripts, but shot
  planning should know which beat each scene serves.

## CrossMind Studio - Animatics in Grease Pencil (PRbxG9afpoE)
- Animatic = storyboard panels in time, WITH SOUND (temp is fine) + extra in-betweens; it's where timing, camera
  and edit are decided before production.
- Know the SET LAYOUT first (floor plan: doors, counters, windows, tables) so every shot's background is
  consistent and shots connect; start with thumbnails; use simple 3D blockout geometry / posed mannequins as
  drawing reference.
- Blender: grease-pencil objects grouped by depth (fg/mg/bg) placed in 3D so a real camera move gives parallax;
  noise modifiers for secondary life; one Blender SCENE per shot (full copies sharing the set) and cut them
  together as scene strips in the VSE; tweaks update live in the edit.
- For us: our pipeline = set first (we have it), then a 3D-blockout animatic: one scene per shot linking the
  set, posed proxies, camera, temp audio, cut in the VSE -> review with the user BEFORE animation.

## YakovlevArt - Cinematic animation full process, part 2 (Z2wTrR6rYQw)
- Each shot has a narrative job (establishing -> closer reverse that REVEALS the severity). Scout the built set
  like a camera operator on location to find angles; try plan B/C framings, then commit.
- Foreground objects passing the lens (barrels, rails) = parallax and a "curtain" reveal; block empty/boring
  areas with set dressing so the eye isn't pulled there; dress props to tell what happened (barricades).
- On a reverse angle you may cheat set dressing - continuity is judged only on what the audience saw.
- Bodies/poses: use reference (game physics, people sleeping deeply: limp, head fallen back); avoid
  awkward foreshortening and TANGENTS (silhouettes just touching); one focal subject - move/obscure anything
  that competes ("stealing the show"); desaturate/darken secondary figures so they read as silhouettes.
- Light last: a narrow-beam spot (spread ~30 deg, low power) on the focal subject, foreground darker, top
  highlights to separate from the background; spinning alarm light = light parented to an empty with linear /
  cyclic extrapolated rotation; volumes (density 0.01-0.05) for atmosphere.
- For S01: reveal shots (Kaelen on the throne seen past pillars / guards in the foreground), keep one focal
  subject per shot, spot-key the faces, foreground darker.

## Proj Prod - Complete camera tutorial, Blender 5 (g_YOqMaoIyE)
- Ctrl+Alt+Numpad0 snaps the ACTIVE camera to the view (set active with Ctrl+Numpad0; enable "object contents"
  in the outliner filter to see which is active). Lock camera to view to "operate" it. Clip end for big sets.
- Lens: low mm = wide/distorted, high mm = compressed portrait; shift X/Y reframes without moving the camera
  (good for keeping verticals straight in architecture); sensor presets to match real cameras; safe areas;
  passepartout ON; viewport "limits" shows clip range + focus point; composition guides (thirds, golden, diagonals).
- DOF = focus distance (or focus object; use an EMPTY placed on the eyes, not the mesh origin) + f-stop
  (lower = blurrier; longer lens = blurrier). Cheat in 3D but avoid extreme values (artifacts).
- Moves: keyed transforms (Bezier ease by default; set Linear where constant speed is needed), turntable via a
  parent empty rotating 360, Follow Path on a curve (camera at origin first; Fixed Position 0..1 offset) +
  Track To an empty for a stable look-at while travelling.

## Pau the Hueman - Start compositing in Blender 5.0 (kAWfjBKcgFC)
- ALWAYS comp renders (3D is "digitally perfect"). Minimum graph: Glare BLOOM + vignette (node-group asset) +
  colour correction to restore punch; order matters (left to right).
- Image editor viewing the Viewer instead of the backdrop; GPU compositor device.
- Passes: AO (multiply in EEVEE, or invert as a mask), CRYPTOMATTE = perfect per-object/material masks that update
  every frame (e.g. brighten only the eyes, then glare makes them glow; grade one character).
- Viewport compositor works with EEVEE passes -> design the look live.
- KEY BUG FIX for us: pixel-based parameters (Kuwahara size, blur) differ between viewport/preview resolution and
  final 1080p/4K -> use the "Relative to Pixel" node (size as a fraction of image width, e.g. 0.03).
- Production: render dry multilayer EXRs (File Output node) and comp in a separate file from an image sequence,
  so look tweaks never need a re-render. Masks via Mask editor; node groups for reusable comp tools; Blender 5
  has a compositor modifier on VSE strips.

## Brandon 3D - Export animation renders the right way (UH-zqJ2Jx64)
- Never render straight to video: render an image sequence (PNG 16-bit / EXR) so a crash loses nothing and
  frames can be inspected and partially re-rendered; overwrite ON; then assemble in the VSE (Sequencer post-
  processing ON, compositor OFF) to MP4 / H.264, quality "perceptually lossless", audio AAC. Resolution % and
  frame step for cheap tests; transparent film + RGBA PNG for overlays.

## Daniel Bystedt - Multiple shots in one file (pxHGY_ZaQuQ)
- One .blend: an "assets" scene with linked/instanced collections, one scene per shot (sequence/shot naming),
  cameras bound to timeline markers for cuts inside a scene, and an EDIT scene where VSE scene strips play the
  shot scenes live (pick any camera per strip, Ctrl+R refreshes) -> render the whole film from the edit.
  "Copy Render Settings" add-on to set preview resolution % on all scenes at once.
- For us: replaces the single 3,618-frame "one performance" file from the rejected preview.

## CG Boost - Weather effects in EEVEE (gd9S7Ln0vB4)
- One particle emitter plane above the camera: normal velocity 0 + random, gravity weight ~0.05 (snow), negative
  frame start (-200) so the air is already full at frame 1, render as a collection of 3 lumpy icospheres
  (size 0.2, random 0.8), WIND field (~1.5) + TURBULENCE field (strength ~6, size 1; bigger size = longer curves),
  bake, motion blur (longer shutter). Sand/snowstorm = children + much stronger fields. Rain = drop meshes,
  rotation by velocity, normal velocity -1, high gravity, glossy+transparent with fresnel emission rim + bloom.
- For us: dust motes in the throne-room shafts, snow/rain/smoke for exteriors (execution square), same rig.

## Aneesh Arts - Cloth simulation (AbyfuW5Aocg)
- Rules: cloth never intersects the body; work at large scale; clean quads; no Solidify BEFORE the sim (jitter),
  add Solidify + Subsurf AFTER; animation must start from a REST/T-pose and blend into the action (preroll);
  limbs must not pass through the body where cloth sits.
- Settings: quality steps up for collisions; speed multiplier for fast moves; vertex mass (light = clings,
  heavy = swings); tension/compression/bending (high = leather/stiff, low = silk); PIN GROUP painted (waistbands,
  straps, collars) + blurred; self-collision with small distance; body Collision modifier ABOVE subsurf/solidify.
- Layered garments: simulate inner to outer (shorts -> shirt -> jacket), each baked then given Collision for the
  next; Surface Deform with a vertex group to glue cloth parts that clip; shape key on the body to shrink skin
  under clothes. Wrinkles without a body: low pin weights painted where folds should form.
- For us: robes/capes/coats (Kaelen, Seraphine's cloak, Aldric's coat) need preroll from rest pose + pin groups +
  inner-to-outer order; that explains the flaring sleeves/cloak and kneel bunching in the preview.

## LevelUp+ VFX - Crowds with Geometry Nodes, Blender 4.1+ (ewql7rmriNM)
- Looping character animation -> joined mesh -> Alembic (face sets on) or Bake node (animation, custom range)
  -> Distribute Points (Poisson disk, min distance ~2 m) -> Instance on Points with "Pick Instance" and
  Instance Index = random value between (#frame - offset) and #frame per point -> every person plays the cycle at a
  different time; Object Info random -> hue on shirts. Renders fast.
- For us: execution-square crowd, Lower Quarter market, background guards/courtiers.

## Facial expression rigging with shape keys (M4WvcVyvzjg) [non-English narration; learned from frames]
- Stylized character: shape keys sculpted per feature (brow angry/sad, lids closed half/full, mouth), each driven
  by a control bone's local location with Limit Location; separate L/R keys for asymmetry; drivers set via the
  driver editor (var * factor); expression tests with both lids closed in steps (half-closed is its own key so
  the blink in-between doesn't cut through the eyeball).

## Zuk3D - How to animate characters (VONl13TuKNs) [Russian narration; learned from frames]
- Walk built from the classic walk-cycle reference sheet (contact / down / passing / up, colour-coded legs) kept
  on screen; keys only the key poses first (Insert Keyframe > Whole Character), checks each pose against the
  sheet, then breakdowns; Individual Origins pivot to rotate several limbs; mirrored pose paste (Ctrl+Shift+V) for
  the opposite step.

## Pierrick Picaut - Stylised 2D VFX with Grease Pencil (jJyP5pLJxqk)
- Arcane / Riot cinematics mix hand-drawn 2D FX with 3D. GP setup: auto-key ON, MATERIAL colour mode (easy recolour
  later), pressure off for solid shapes, draw in STROKE view with onion skin then check FILL (fill alpha 1),
  AUTO-MERGE vertices ON (clean closed shapes), draw on a fixed front/side plane (reusable, survives camera
  changes) except camera-parented FX; disable "Use Lights" on GP (pick solid colours from the environment).
- Design rules: SHARP = fast, ROUND = slow; three detail sizes (big/medium/small, cut big shapes with smaller);
  ODD numbers of branches (3, 5, 7); avoid twinning/symmetry; long confident strokes; warm up 30 min.
- Animation: timing (when; e.g. delay the rock split after the hit) vs spacing (how fast); explosions on ONES
  with big spacing along the direction, then slow down by smaller spacing AND holding longer (twos, threes,
  fours...); fake wind by more spacing on one side.
- Shadow layer masked by the main shape (layer masks; disable onion skin on the masking layer to see it), shadows
  that describe volume inside the shape; HOLDOUT material layer to cut holes; NEGATIVE/FLASH frame (inverted
  silhouette, held 2 frames) on impacts; glow filter in Colour mode with the exact material colour copied (Ctrl+C)
  so it only affects that colour; keep filters subtle; cast shadow = duplicated GP rotated to the floor, black
  colour filter, lattice deform.
- For us: fire/torch flames, smoke, sparks, dust, blood/impact for Film 002 should move toward drawn 2D FX on 12s
  layered over 3D (as in Arcane), with these design rules; our fx_fire is procedural 3D.

## Round Table Animation - Fight scene series (KF4xjq_i6l4)
- Rigify rig, IK legs; reference clip simplified and flipped toward camera; strong readable first pose (balanced,
  guard hands, action hand; fingers curled by scaling all finger controls).
- Key all controls (Whole Character keying set) per pose; dope sheet with "only selected" OFF to move whole poses.
- Robotic = everything arrives together. Fix by OFFSETTING keys bottom-up: centre of gravity leads, the foot
  steps 1-2 frames later, the foot HOLDS while the punch lands, the return is delayed; punches get an
  anticipation key (pull in) then snap; shoulder raises into the punch.
- Combos: each blow has a clear extreme pose with exaggerated twist/stretch (looks odd still, right in motion);
  add an in-between "explanation" pose where the computer's interpolation would take the wrong path (overhead
  hammer needs the arm up first); 1 extra frame can fix a too-fast move; switch IK<->FK per action (kick in FK).
- Lesson for us (Kaelen descending, taking the spear, Aldric kneeling): block clear extremes, then offset
  COG->feet->torso->arms->head, add anticipation and in-between explanation poses; never move all parts at once.

## Crashsune Academy - Graph editor chapter (h-PcfaZVlI8)
- G then X = retime only, G then Y = change values only; scale timing from the PLAYHEAD (pivot = 2D cursor);
  handle types: Aligned (default), Free (bounces/impacts), Automatic (smooth secondary: hair, accessories),
  Vector; interpolation T: Bezier (default ease), Linear (dollies/mechanical), CONSTANT (blocking, stepped);
  "only selected channels" keying; Shift+H isolate a channel; "only selected curve keyframes" for box-select.

## Kenny Praise masterclass - Session 3: face and head (qy-wwP-b9HY, 1:36-2:46)
- Proportions (adjust for stylisation): EYE LINE halfway between top of head and bottom of jaw; hairline->jaw in
  thirds = BROW line and NOSE bottom; ear between brow line and nose bottom; nose bottom->jaw halfway = bottom of
  the lower lip; eyes ONE EYE-WIDTH apart (and one eye-width to the side of the head); mouth corners never past the
  iris centres. Side profile: eye outer corner->front of eye = 1 unit, eye front->nose bridge = 1 unit,
  bridge->nose tip = 1 unit (prevents flat faces).
- Forms: head = cranium + jaw wedge; planes = forehead, temples, brow/eye line, sides of face, chin; eyes sit in
  SOCKETS; lids WRAP the eyeball (three edges: contact edge with the ball, the lid fold, the transition into the
  face); nose = rounded triangular block; lips WRAP the teeth (bulk the muzzle first, upper lip in front of the
  lower, corners pulled back); ear = wedge + "?" rim + "Y" inner shape.
- Workflow: primitives -> remesh (0.05 -> 0.012 -> 0.008) -> crease-polish marks for eye/brow lines -> scrape
  planes -> add nose primitive, join, remesh, blend -> eyeballs (UV sphere) -> draw lids, define the 3 edges ->
  mouth -> ears via lasso mask + grab; vertex-paint iris and dark-grey (not black) brows so forms stay readable;
  eyebrows/lashes as placeholder strips snapped to the face. Compare with references constantly, take breaks.
- Body: observe references rather than memorising anatomy; arms = interlocked chains; legs = straight vs curved
  (thigh front curved/back straight, calf opposite) for rhythm; inner ankle higher than the outer; hands = palm
  block + thumb wedge, palm curved, knuckles on a curve, finger joints halving; feet = right-angle triangles with
  an arch, stepped toes; check the SILHOUETTE often.
- For our MakeHuman-head faces: check these proportions on each character (eye spacing, mouth width vs iris,
  side-profile depth) before painting; Seraphine's "flat" read is partly missing side-profile depth.

## Kenny Praise masterclass - Sessions 9-10: UVs and hair grooming (qy-wwP-b9HY, 11:36-13:00)
- UVs for animation characters: seams where clothes have seams, "minimum stretch" unwrap, UV checker, pin + scale
  to zero to straighten strips, several objects share one UV grid; don't over-optimise space.
- Hair (curves system): analyse the reference first: (1) split the style into separate parts/volumes,
  (2) the FLOW/DIRECTION of each part. Few GUIDE curves control many children ("control many with few").
  Scalp object = duplicated faces of the head, shrinkwrapped, applied, with UVs. Sculpt-mode curve brushes:
  add (length/points), comb (projected for overall shape, sphere for refinement), selection (W), slide, grow/
  shrink, pinch, puff, smooth. Essentials hair assets: Interpolate Hair Curves (surface + UV map, density, MASK
  TEXTURE painted white where hair grows, saved to disk), Clump, Noise/Frizz, Set Hair Curve Profile (strip,
  thinner tip). Workflow: guides -> interpolate -> clump -> noise/frizz. Eyebrows/lashes the same way with
  their own scalp strips.
- For our stylized look, hair stays as sculpted/ribbon masses (Arcane uses ribbons, see Lightning Boy notes);
  curve grooming is for beards (Erwin, Garran, Aldric) and brows/lashes.

## GarageFarm + CG Cookie - Linking assets / library overrides (DyDK7U8jl_I, r7G13NPvXuc)
- Keep sets/props/characters in their own .blend files as COLLECTIONS near the origin; shot files LINK those
  collections (instances); the asset file can be rebuilt (blockout -> final) and every shot updates on reload.
  "Edit Linked Library" add-on jumps into the source file and back. Library Override (outliner) makes a linked
  rig posable/animatable while still receiving upstream changes. Append = independent copy (bigger files).
  Scenes in one file can share objects (Ctrl+L to scene) and be combined in the compositor (different engines).
- For us: characters/rigged/*.blend and the 03_Environments sets should be linked into per-shot files with
  overrides, not appended into one giant scene.

## Dikko - Weight painting techniques (ljW9YJeA79E)
- Automatic weights are very reliable on a single clean mesh; issues come with many separate objects.
- Armature modifier at the TOP of the stack (before subdivision). Each vertex's weights should sum to ~1 (enable
  Auto Normalize). Manual method: parent with Empty Groups, block in absolute 1.0 weights per bone first (leave
  the joint spans empty), then blend across joints with smoothing tools; unweighted vertices stay behind.
- For us: our voxel-proxy weights in tripo_rig are an automated version of this; joints (shoulder, elbow,
  knee kneel) need the "block absolute, then smooth across the joint" pass and corrective checks in extreme
  poses (Aldric's kneel, Kaelen's cheek-on-hand).

## PixelicaCG - Sculpting clothes (8nLT8z7iMKw)
- Retopo-style base garment drawn over the body with Poly Build + face snapping + mirror; collar by extruding
  edges; Solidify + Multires; sculpt BIG folds first at low subdivision (clay strips, inflate for round folds,
  Ctrl-subtract beside a fold to pop it), then seams with the CREASE brush + stabilize stroke (pinch controls
  sharpness), small folds between seams, objects pushing into cloth get surrounding folds; leather folds are
  few and broad, cotton many and small; always from reference. Zippers: array along a curve.

## PixelicaCG - Stylized hair with curves (QocAk6TNKp4)
- Analyse the reference: layers, clumps, flow. Each lock = a path curve bevelled by a custom profile curve
  (wavy cross-section for the painted-lock look; less is more), Alt+S radius per point (taper), Ctrl+T twist
  (curls), extrude points, duplicate+reshape locks; place the biggest chunks first, cover the scalp, keep
  gravity in the flow, ponytail high on the back; a scalp shell under it; a few thin accent strands with a
  simpler profile. Shading: contact shadows ON (EEVEE) for strand separation, gradient-texture colour ramp.
- For our characters: rebuilding Tripo hair helmets as curve-lock hair would give real silhouettes, rim light
  through locks (Lightning Boy) and secondary motion (bones on curve locks).

## JB 3D Studio - Complete animation course, modules 9-10 (IgpUXXg2Vbs)
- Scene-level blocking: decide the story beats per frame range first (idle bob -> look around -> reach up ->
  pick up -> throw -> glass breaks -> step out -> look down at the shards -> look left/right -> look up ->
  look at camera + wink); every action gets HOLD frames before the next one ("if there are no frames between
  actions the viewer can't understand what happened"); duplicate key pairs (Shift+D, Shift+R repeat) for
  cycles; props follow hands by re-keying per frame where they drift, then fix the throw arc in the graph editor
  (rotate handles for a fast start).
- Any property can be keyed (material colour, IOR, shape-key values). Eye expressions via shape keys keyed
  0->1->0 timed to the head turns; reaction looks (looking at falling shards) sell the event.
- Cameras: lock camera to view for framing, numeric values for exact angles, render region for fast previews;
  camera moves keyed and set to LINEAR (he prefers uniform speed for camera); DOF focus-distance pull keyed from
  0.1 m to 10 m as a rack-focus opening.
- (CG Boost's note above prefers asymmetric eases over linear/default for cameras - use per shot.)

## 3D Tudor — Japanese Street (trailer only; full course paid)
- Order of work: references → blockout → modular facades → UVs → stylised materials + decals → foliage → lighting, shaping shadows → compositing.
- Lesson for us: build the antechamber/throne room as a modular kit (walls, pillars, doors) after a grey blockout checked through the shot camera.

## Polygonartist — landscape course: fog, mist, compositing
**Fog (volumetrics)**
- Background fog: one big cube around the far set, displayed as wire. Principled Volume. Density = noise (scale 30, detail 15, roughness 0.5, distortion 1.3) → colour ramp → multiply by a tiny value (0.0003). Keep the fog thin so the set detail still shows.
- Ground mist: a flat cube (300×300×20 m) just above the ground. Volume Scatter + Volume Absorption mixed, same warm colour. Two noise layers (large shapes plus fine detail, distortion 2 and 6) → ramps → density. Mapping Z scale 0.3 flattens the clouds into layers.
- Animate the mist by keyframing the 4D noise W value with linear interpolation. Several duplicate cubes, each with its own material copy and scales, taper from large to fine.
- Keep volumes tight around what the camera sees: volume size costs render time. Put them in a "volumetrics" collection.
- For us (EEVEE): use volume fog for light shafts through the doors; never leave an empty white void.

**Cinematic compositing (all in Blender)**
- Glare node, fog glow (threshold 0.4, size 9) plus a second soft glare → blur 100 → Screen mix at factor about 0.2. Always toggle back to the original render so the effect stays subtle.
- RGB Curves to lift the shadows slightly (haze). Lens Distortion with "Fit" on, distortion and dispersion about 0.01–0.02.
- Light leaks: texture (Musgrave) → coloured ramp (yellow, orange, red) screened with a blurred ellipse mask. Flicker comes from a `noise.random()` driver on the texture offset plus a Noise F-modifier. Multiply at 0.3.
- Grain: noise texture plus a stretched Stucci "dust" texture, inverted, driver `noise.random()` on the offset, Darken mix at 0.3. Keep it very subtle.
- Vignette: ellipse mask (1 × 0.5) → blur 200 → Multiply at 0.5.
- Put each node group in a labelled frame (Ctrl J).
- To add to `lib/style.py`: subtle glare, lifted blacks, a vignette and grain, all as labelled groups.

## Polygonartist — scattering with Geometry Nodes
- If the base object can't have its scale applied (that would break its material mapping), duplicate it in place, apply scale on the duplicate, parent it to the original, and use it only as the hidden "scatter emitter". Give it a red "no texture" material so it shows up if it leaks into a render.
- Node chain: Distribute Points on Faces (Poisson Disk; **always start density at 0** and raise it slowly to avoid a crash) → Instance on Points (instance = Object/Collection Info with Separate Children + Reset Children; Pick Instance on) → Transform. Random Value nodes go to rotation and scale. Expose density to the modifier.
- Minimum distance stops instances intersecting; a Transform offset corrects any shift.
- Duplicate the frame for a second scatter set (rocks), then Join Geometry. Label and colour each frame.
- For us: use this for the palace floor debris, banners and crowd placeholders.

## SharpWind — full compositor course (summary)
- Work order: glare (three outputs) → mist fog (Mist pass mixed with a fog colour, strength set by a Multiply) → grade (Color Balance LGG: lift blue, gain orange; Hue Correct; curves) → fake light bleed (big blurred ellipse, Add pink) → Lens Distortion with Fit and minimal dispersion → vignette → fake DOF (Defocus with Z → Map Range → ramp, Z-scale about 100).
- Passes: Diffuse, Glossy and Transmission, each (Direct + Indirect) × Color. Cryptomatte to recolour without re-rendering; AO multiplied in; light groups to re-light in post.
- Save Multilayer EXR (Half, DWAA) and composite later, so notes from review don't mean a re-render. Indirect-only layers and the denoise node are Cycles-only.
- For us: render beauty + Mist/Z/Crypto/AO to EXR, comp as a second bpy pass; mist fog instead of volumes on CPU; Mix inputs always A = base, B = overlay.

## FlippedNormals — intro to compositing
- Render EXR (HDR values above 1 so Glare fires; 8-bit bands). Half float for most passes; Cryptomatte needs full float. Image sequences survive crashes. File Output paths must be separate.
- Order: background (Alpha Over, check premultiplication) → selective glare through a Cryptomatte mask → tinted mist Added → glows composited with **Add** (keeps brightness) → curves/Hue Correct → vignette (blur about 500, Multiply) → gradient overlay at about 0.01 to lift pure black → lens dirt (Screen, edge-masked) → Lens Distortion (about 0.01) → grain (Color Dodge 0.5).
- Rule: no pure black or pure white; colour the shadows. That suits the Arcane look.
- Put node groups in labelled, coloured frames (Shift+P).

## Blender Studio — editorial workflow
- Folders: svn (the .blend files), shared (big media: playblasts, frames), local (Blender build and add-ons, the same for everyone).
- The edit .blend (VSE) is the master. Metastrip per shot → Kitsu → Shot Builder makes anim files with linked/overridden characters, a camera rig, the previs and an "anim output" collection. The lighting file links only that output collection.
- Playblasts go into versioned folders; the strip's up-arrow switches to the newest version. Final renders go into timestamped folders (EXR + JPEG + MP4) and are promoted into the edit through Render Review.
- Shot numbers go up in 10s; shots start at frame 101 for handles; retimes are pushed back to the shot files. Grading is per shot in comp.
- Delivery: a PNG sequence plus separate audio, muxed with ffmpeg, so a fix only re-renders the frames that changed.
- For us: an edit .blend drives each shot file's frame range; one file per shot per task; versioned render folders; ffmpeg mux.

## CGDive ch3/ch4 + TomCAT — Rigify body, face and hair
- Metarig: Basic Human (no face) or Human (face and fingers). Apply scale (and Apply Pose as Rest after a rough pose).
  - Knees and elbows slightly bent forward; heel bone at the back of the foot, as wide as it.
  - **Drag-select joints and never disconnect them.** The "disjointed" and "mouth corner counts" errors come from bones that have come apart.
- Generate, then parent the mesh to the generated rig with automatic weights. Edit the metarig and regenerate in place. Arms and legs default to IK; IK_FK is a property; pole toggle is available.
- Face:
  - jaw bone head = jaw pivot (critical)
  - lip and lid joints mid-mass
  - eye bone at the eye-sphere centre, tail pointing forward
  - Upgrade Face Rig (modular, cannot be undone)
- Fixes go on the **metarig parameters** so they survive regeneration:
  - eyelids follow 0.3
  - jaw bottom-lip influence 0.9
  - inner-mouth bones 0.4 Ease
  - mouth-corner B-bone segments 1
  - bigger eye bone
- Eyes and teeth: super_copy DEF copies (or DEF-eye/teeth), each part at weight 1 via empty groups; tongue gets auto-from-bones.
- Lock the groups to keep, then Delete Unlocked (lashes, teeth). Paint out jaw influence on the collar.
- Hair: a tail chain per clump, large bones at the root, parented to the head, sideways axis enabled, follow about 0.3–0.6.
- **Range-of-motion test animation** before weight painting (arms, fingers, legs, spine, head, jaw, smile, O, brows, blink). Fix the armpits and pelvis first. Elbows, knees and lips still need corrective shape keys.
- For us:
  - script metarig placement from our joint landmarks plus MPFB vertex anchors (fixed topology)
  - set child.head equal to parent.tail exactly
  - set rigify_parameters in code
  - `pose.rigify_generate`
  - render a range-of-motion contact sheet per character as a regression test

## Dikko — weight painting (cage method)
- Automatic weights fail on multi-part or non-manifold meshes, which is the Tripo case.
- Build a low-poly cage with edge loops at the joints, auto-weight the cage, then use a **Data Transfer** modifier (vertex groups, nearest-face interpolation) onto the real mesh, then apply and smooth.
- Use the same cage for clothes and accessories, and for the MPFB-head/Tripo-neck graft seam, so the weights match and nothing tears.
- Block in absolute weights first, then Smooth. Auto Normalize on. Armature modifier above Subdivision. Lock finished groups.

## Mark McKay — shape-key lip-sync (long version)
- Mouth-chart keys: AEI, CDGKNSTXYZ, E, L, MBP, O, U, QW, FV, TH, rest. Make each one by rotating the jaw-region verts around the hinge and then sculpting.
- The teeth and tongue objects get a key with the same name, driven by the same driver.
- Driver = the slider bone's local Y × 10, with a Limit Location of 0–0.1. Sliders live on a control-panel bone parented to the head. One pose asset per viseme; unlink the action between poses.
- Process: audio in the VSE, Sync to Audio, a rest key at word boundaries, keys at sound changes, invisible sounds (H) borrow a neighbouring shape, shift key columns to fix timing. The Parrot add-on writes an NLA strip aligned to the audio.
- For us:
  - four channel slider bones (jaw, width, lips, tongue) with visemes as channel poses
  - rest keys at silences; merge phonemes shorter than 2 frames
  - lead the audio by 1–2 frames
  - output an NLA strip per line
  - zero the eye and neck weights on the face; teeth and tongue weighted to head or jaw

## Effects batch (Ryan King fire and fluid, Blender Guru glass, CG Boost weather, Aneesh cloth, LevelUp crowds)
- **Fire:** Flow (Fire/Inflow) + a tight Domain (res 60 to preview, 250 final; Adaptive Domain). Shading: Volume Info Flame → ColorRamp → emission × 30, then Fog Glow (threshold about 0). **For us:** skip the volume sim on the CPU; use flame cards or Grease Pencil with the same ramp × emission and glow, and slow, linear noise-offset animation.
- **Fluid:** liquid domain res 200 takes hours. Keyframe Use Flow for pours; viscosity 0.02 = honey. **For us:** Grease Pencil, displaced planes, or a low-res sim with toon shading; time splash sound effects in the animatic.
- **Glass smash:** Cell Fracture driven by **hand-drawn Grease Pencil crack strokes**, no recursion, rigid bodies with breakable constraints, an animated bullet handing off velocity, debris particles and dust. Swap intact → broken at the impact frame. **For us:** 3D chunks plus drawn 2D debris and dust.
- **Weather (EEVEE):**
  - Snow: particle frame start −200, gravity weight 0.05, Wind + Turbulence fields (strength 6).
  - Rain: drops aligned to velocity.
  - Sandstorm: children particles + strong turbulence.
  - **For us:** painted alpha cards, render as their own view layer.
- **Cloth:** gap from the body, Solidify after the sim, rest-pose preroll, pin group ~0.5, simulate inside → out. **For us:** skin the clothes to the rig, then a light, heavily pinned cloth pass or corrective shape keys.
- **Crowds:** bake an animated character in a GN Bake node, Instance on Points with Pick Instance, index = random(frame − offset), hue from Object Info Random (quantise it to our palette).

## Grease Pencil basics (Micah Buzan, tuat555)
- A Noise modifier (position ~0.1–0.15) gives automatic line boil; limit it to an FX layer.
- Separate Grease Pencil objects at different depths give parallax.
- Keys on twos at 12 fps; the Interpolate tool for inbetweens; Time Offset modifier (custom range) for looping FX.
- Duplicate Empty Keyframes makes a fill layer; fills unlit (Use Lights off) so the colours stay exact.
- Fill guides (Alt-drag) split cel-shade areas.

## Krita — complete tutorial (sociamix)
- Quick concept work: lasso + Backspace fill; Ctrl+T perspective/warp/liquify; assistants with snapping; H to mirror-check the view.
- Painting: greyscale → Color-mode layers → **Gradient Map** for a mood palette; low-opacity Overlay colour noise; textured brushes sampled from the underlying colour; textured-eraser edges; Mean Removal grain.
- Light rules: the light side is brighter than the reflected light; core shadow, contact (occlusion) shadow, cast shadow. Shape language: circle (cute), square (stable), triangle (aggressive).
- For us: Krita for storyboards, value thumbnails and painted albedo; Grease Pencil, not Krita, for animation.

## Kenny Praise — shading, lighting, clothing, retopology, rigging
- **Shading.**
  - Work in three passes: flat colour blockout → texture maps → combine in the shader.
  - **Pointiness bake.** Bake a curvature mask in Cycles to a 4K Non-Color image; it drives painted edge wear and crease darkening. EEVEE has no Pointiness, so it must be baked.
  - **Redness mask.** Paint it for nose, ears, cheeks and lips.
  - **Eyes and teeth.** Radial-gradient iris with a dark limbal ring and a Coat highlight; teeth get Coat plus a hint of subsurface.
  - Colour maps sRGB, data maps Non-Color.
- **Lighting.** HDRI for ambient only (0.2–0.4). Large area key with the shadow on the far side of the face. Fill at 1/4–1/6 of the key, large. Warm rim at 2–4× the key, **light-linked to exclude the set**. Re-light after every camera change. Motion blur at shutter 0.5 (stops strobing). Subtle Noise F-modifier on the camera.
- **Clothing.** Keep sculpted folds subtle on anything that deforms. Rigid parts and messy meshes follow a clean weighted **proxy through Surface Deform**.
- **Retopology.** Loops at the eyes, mouth and nasolabial fold, plus the shoulders, elbows, knees and hips; keep poles away from bending zones. For us: QuadriFlow or a remeshed proxy instead of skinning raw Tripo topology.
- **Rigging and posing.** Automatic weights are only a first guess. Corrective shape keys driven by bone rotation. Line of action → balance → asymmetry → exaggerate beyond the reference.

## JB Module 4 + Crashsune — principles applied to our mocap
- Anticipation needs at least 6–10 frames (shorter reads as a glitch). Arcs, slow in/out, follow-through, one focal action per shot.
- Feet in IK (pinned contacts), arms in FK. Cycles modifier for loops (first key = last key). Stepped modifier for blocking.
- **Walk fix plan, in order:**
  1. Deformation proxy.
  2. Motion blur.
  3. Additive layer:
     - overlap: head, chest and arms lag the hips by 2–4 frames
     - hip bob on a smooth arc; jitter smoothed
     - motion paths checked on the wrists and head
     - eyes lead the head (2–4 frames), the head leads the body
     - moving holds instead of dead stops
     - key poses exaggerated 10–20% beyond the mocap
