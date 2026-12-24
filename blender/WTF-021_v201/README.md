# WTF-021_v201 "Levitating Objects With Sound" (from-scratch build, Dec 24 2026)

**Status: see the bottom of this file (filled in after the final preview is watched). Nothing has been sent to the client.**

## Files
- `WTF-021_v201_60fps.blend` — packed RenderStreet file (1080×1920, 60 fps, frames 1–2070, factory-startup safe). See `SETTINGS.md`.
- `WTF-021_v201_preview.mp4` — 540×960 30 fps preview (odd film frames) with the client VO, CC0 SFX on visible actions, captions
  in the client's fixed style and the end-card credit line.
- `WTF-021_v201_2K.mp4` — 1440×2560 upscale of that preview.
- `WTF-021_v201_VO.mp3` — the client VO. `CREDITS.md` — every asset (Poly Haven CC0, Freesound CC0). `STATUS.md` — build log.
- `RENDER_READY.md`, `render_range.sh`, `segments/` — the split preview render (4 ranges, lossless FFV1 segments).
- `scripts/` — everything that rebuilds the film: `textures.py` (ruler, keyboard, screen UI, array label, lid sticker) →
  `set.py` (lab, array, props, beam devices, MAIN) → `film.py` (+ `perf.py` performance, `camera.py` framings) → `package.py`
  → `verify.py`; `preview_render.py`, `assemble.sh`, `captions.py`, `mix.py`, `rig_limb_check.py`.
  Plan: `blender/director/plans/WTF-021_PLAN.md` (audited, pass 2).

## The film (VO-locked to the transcribed word times, one camera, ~50 framings)
Hook: a bright teal acoustics lab, MAIN (the studio's main man) leans over the bench, eyes on a white bead floating in front of
his chest → pull back: nothing under the bead but air, the 256-transducer array below → he types and the bead travels left and
forward (the laptop screen dot mirrors it) → both palms flat on the bench: "without touching it" → the first cyan wave rings
rise from the grid → a moving macro over the "hundreds of tiny ultrasonic speakers" with a light ripple across the cans → the
standing-wave node discs fade up: the "invisible beam", the bead sitting in the top node, a gravity arrow balanced by two push
arrows → behind the laptop (DA KRAS FILMS sticker on the lid) as he types → the bead goes up, drops, slides sideways → the ruler
cursor follows the bead to 40 cm → one key press, a motor rail carries a solid block in under the bead → the waves stop under
the block, the bead dips, he leans in, worried → the rings widen and travel around the block's edges → the node discs re-form
above it, the bead snaps back up, a pulse, relief and a fist pump (with the hand away from the bead) → end card: slow pull back,
the bead drifting in a small figure-8, credits line.

## MAIN
The C27/C32 Grafter rig (Tripo 01a29ec3, mustard tee, off-white chinos, moustache; strand hair fix). Lead scientist, on screen
in nearly every frame (absent only in the ~2 s macro over the array and ~1 s on the ruler).
Hand contacts are kept to the minimum: palms flat on the worktop, typing (fingers mostly hidden by the lid), one key press.
The bead is never touched, and no hand is ever staged near it on screen.
