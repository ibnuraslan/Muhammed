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
