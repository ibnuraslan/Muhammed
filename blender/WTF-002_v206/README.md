# WTF-002_v204 "Scientists Turned Cockroaches Into Paramedics"

Vertical explainer, 1080×1920, 60 fps, Cycles, one continuous camera, timed to the client VO (43.0 s; transcript = script).
Plan: `blender/director/plans/WTF-002_PLAN.md` (audited). Build: `scripts/film.py` (set → roach → cast → camera), packaging
`scripts/package.py`. See SETTINGS.md (frame range 1–2590, render settings, logo frames) and CREDITS.md.

## Story on screen
- MAIN (our main man) is "you": trapped on his back in a collapsed-building pocket, shins under a slab, a daylight gap overhead.
  He pushes the slab (hook, frame 1 bright), turns to the crack, watches the roaches come, relaxes after the drug.
- Roach #1 (camera + electronics + needle backpack) crawls out of a tiny crack; macros on its camera, board, LED and needle.
- The camera pushes into roach #1's camera lens and comes out of the operator's monitor in a separate aqua lab (live feed of MAIN):
  an electrode roach on a specimen stand, SECOND steering with the controller.
- Back down: roach #1 finds his hand (LED blink); roach #2 (vial + spring injector) climbs his forearm, cocks and fires; glow,
  vial level drops, he relaxes.
- Lab test course: four checkpoints light in turn; close-range gel-pad shot; the screen reads 95%.
- Through the monitor back to the rubble: above the collapsed roof, down the gap to MAIN; a rescuer on the roof can't reach him;
  slow push-in on roach #2 on his forearm as he smiles (one small CC-BY line over the last 2 s).

## Checks (on the packed file)
- Limb check (scripts/rig_limb_check.py): MAIN arms vs torso/legs/each other 0, MAIN vs leg slab/blocks/chest slab/arm chip 0
  (after the fix); SECOND vs bench/stand/logo board 0.
- Camera clearance ray check (6 directions, 8 cm, every 2nd frame): 0.
- Style gate (blender/style/style_check.py) on the full preview: PASS 5/5 (saturation, vivid share, contrast, highlights, teal presence).
- Render check: opens with `--factory-startup`, all files packed, FilmCam set, 1080×1920 100 %, 60 fps, 1–2590, PNG path set,
  VO strip present; preview frames rendered from the packed file across the whole range (no black/pink frames).

## Preview
`WTF-002_v204_preview.mp4` (540×960, 30 fps, 45.17 s = film 43.17 s + 2 s CC-BY end card; VO + SFX + captions; audio peak −7.5 dBFS, no room tone), `WTF-002_v204_2K.mp4` (1440×2560).
Split rendering: `render_range.sh`, `RENDER_READY.md`, lossless segments in `segments/` (Git LFS).

## Render check: PASS
Packed file opened with `--factory-startup`; all 1295 odd frames of 1–2590 rendered from it at 540×960 (no black, empty or pink frames).

## Known limits
- Faces: the rigs' expression keys are used (fear/hope/relief), at medium distance; no face macro.
- The roach is the free CK model (an American-cockroach shape, tinted dark glossy brown); the real study used giant burrowing roaches.
- Checkpoint LEDs read as bright white-green when lit (emission blooms).
- f300–470 the roach is small in frame at the crack; the rescuer above the gap reads small; ≤0.13 s of white set geometry on the portal rises.
