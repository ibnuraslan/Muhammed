# C31 "A City Replaced Traffic Police With Mimes": MimePolice v101 (Batch 3 HQ v2)

Status: **PREVIEW FOR REVIEW. Do not render the final yet.** No VO yet; timed at 2.5 words/s (see `TIMING.md`).

- Plan (audited): `blender/director/plans/MimePolice_PLAN.md`
- Package: `MimePolice_v101_60fps.blend` (packed, 1080x1920, 60 fps, Cycles, f1-3240), `SETTINGS.md`, `CREDITS.md`, `TIMING.md`,
  `MimePolice_v101.anchors.json` (sentence anchors for retiming to the VO), `captions.ass` (preview captions).
- Preview: `preview/MimePolice_v101_preview.mp4` (540x960, 30 fps, every 2nd film frame, captions burned in).
- Build scripts (re-run to rebuild from the cast GLBs + free assets): `scripts/`
  - `char_rig.py`: Tripo GLB -> decimated (70k verts), scaled, armature + computed skin weights (arm/torso split by normals; hand/thigh contact split), IK hands/feet.
  - `set_build.py`: plaza street from Poly Haven modules/props, approved sky gradient (#5CCFF5 -> #0E8FCF, no clouds).
  - `clib.py`: cast loading, wardrobe recolours (mime white face/gloves and stripes, uniform tints), IK posing, walk/jump generators.
  - `build_film.py`: all 11 shots, cameras, props, chart; texture repack for the <95 MB package.
  - `preview_hq.py`: the 540x960 moving preview; `limb_check_tripo.py`: limb_check adapted to these rigs (+ left/right arm test).

## Cast
Mayor = Leo Hartley (shown from behind/profile: his fixed smile would contradict the head shake). Mimes = Adam Shah and Mia Chen
(white face/neck and gloves done as a texture-region edit in the shader, striped long-sleeve recolour, black beret).
Traffic officers = Cole Maddox (hero), Frank Doyle and Benny Walsh (suit), navy uniform tint + cap. Briber/speeder = Harold Pickett.
Jaywalker = Benny Walsh. Residents = Frank/Benny/Harold colour variants.

## Known limits (honest)
- Faces keep the Tripo fixed expression (no shape keys yet, per brief); emotion is staged with head angle, posture and framing.
- Hands have no finger bones: the bribe note and the paddles sit in the relaxed hand.
- Car wheels do not spin (cars move short distances, mostly with motion blur in the final).
