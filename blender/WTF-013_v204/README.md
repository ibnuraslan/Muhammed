# WTF-013_v203 "The Caterpillar That Wears Its Victims' Body Parts"

Vertical explainer, 1080×1920, 60 fps, Cycles, one camera, built to the client VO from the start (26.59 s; transcript = script,
87 words). Plan: `blender/director/plans/WTF-013_PLAN.md` (audited, pass 2 PASS). Build: `scripts/film.py` (set → critters →
anim → cast → camera, ~20 s), packaging `scripts/package.py`. See SETTINGS.md (frame range 1–1700, render settings) and CREDITS.md.

## Story on screen
- MAIN (our main man, mustard tee) is the field naturalist, the viewer's stand-in: he leans over a magnifier clamped on a gooseneck
  (no hand contact anywhere). Hook f1: his face behind the lens with the case-bearing caterpillar crawling up the dewy web in front.
- Macro: the caterpillar chews through a silk strand (it snaps), reaches a trapped fly and eats it (the fly's abdomen shrinks, no fluids).
- A garden orb-weaver comes down from the hub; the caterpillar pulls its head in; MAIN leans back, wary.
- "builds a protective casing": it swings its head and a new silk sleeve grows from the case mouth (case glows briefly on
  "casing" and "body").
- "attaches the severed heads, wings, and legs": it takes the eaten fly's head, bends back over its case and presses it on; the
  camera slides along the case while heads, wings and legs each glow on their word. MAIN is impressed.
- "Disguised as a pile of the spider's previous victims": side view: the case among silk-wrapped victims; the spider walks down,
  taps the case three times and leaves.
- "remain inside the web and feed": a moth flies in, hits the web (the web bounces) and sticks; the caterpillar crawls over and bites.
- "another caterpillar of its own species": a rival case-bearer crawls in along the strand; the two heads rear up face to face.
- "attack and eat that one too": lunge, both roll around the strand (whip), one case is left chewing while a wing and a leg fall away.
  MAIN aghast, slow head shake; the camera keeps pushing in (v203: no end card; one small credit line over the last 2 s).

## v202 changes (director review)
- Reaction close-ups (f446–505, f800–914): head up as at the end, eye-height camera, softer hair shading in those spans only (no clay look).
- S7 + S8 (f918–1230): pushed in, the disguised case fills about a third of the frame.

## v203 changes (client rule Dec 28 + director full audit)
See STATUS.md: separate macro close-ups with DOF (MAIN only in human-scale shots), web anchored to branches, hedge behind,
clean hook, movement + MAIN cutaway at 15–20 s, the bite shown in macro then MAIN reacts, no end card (one small credit line),
outline-glow highlights only on the VO word, story order (spider/moth never before the VO names them).

## v204 changes (director final review)
Face key/fill/rim lights on MAIN only (light linking); dark brown hair; four different cutaway actions (startled jolt, leans in to
the magnifier, points at the web, disgusted grimace then leans back in); new ending from behind the web with the caterpillars in
the foreground and a focus pull to his face; procedural realistic moth (wing outlines, pattern, fur, feathered antennae). See STATUS.md.

## Checks
- Watched every rendered frame as contact pages (all four ranges and the re-rendered span) and the assembled preview (see STATUS.md).
- Rig limb check (scripts/rig_limb_check.py, every 20th frame): MAIN arms vs torso/legs/each other and vs the magnifier, gooseneck,
  clamp: 0 hits. No seats, no kneeling, no grips.
- v204 preview: style gate PASS 4/5, audio peak −6.9 dBFS, 4 kHz HP mean −42.4 dB, limb check 0 hits at step 4 (checks/).
  Watched start to finish at 4 fps. Credit line only over the last 2 s.

## Known limits
- The critters are procedural (stylised but clean); the moth's wings read flat. The caterpillar case is enlarged (~2.6 cm) for
  readability, no size is stated on screen; no species name on screen (the real one is an undescribed Hawaiian *Hyposmocoma*).
- The ending has the web's silk crossing MAIN's face in the foreground (the camera is behind the web).
