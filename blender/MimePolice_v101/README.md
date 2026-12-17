# C31 "A City Replaced Traffic Police With Mimes": MimePolice v101 (Batch 3 HQ v2)

Status: **PREVIEW WATCHED (540x960/30 fps, all 28 contact pages), FOR DIRECTOR REVIEW. Do not render the final until approved.**
Synced to the client VO `C31_VO.mp3` (44.4 s); film f1-2796 (46.6 s incl. bow/logo tail). See `TIMING.md`.

- Plan (audited): `blender/director/plans/MimePolice_PLAN.md`
- Package: `MimePolice_v101_60fps.blend` (packed, 1080x1920, 60 fps, Cycles, f1-3240), `SETTINGS.md`, `CREDITS.md`, `TIMING.md`,
  `MimePolice_v101.anchors.json` (sentence anchors for retiming to the VO), `captions.ass` (preview captions).
- Preview: `preview/MimePolice_v101_preview.mp4` (540x960, 30 fps, every 2nd film frame, 3% crop-zoom hides the frame stamp, VO + SFX + captions).
- Audio: `MimePolice_v101_VO_SFX.mp3` (VO + 24 synced visible-source SFX from the CC0 library; event list `scripts/sfx/events.json`).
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

## Checks on the delivered file (`checks/`)
- style_check on the preview: **PASS 4/5** (bright highlights 0.000 is the low metric).
- clip_scan (step 12): bad range f1-265 = the S01 cash hand-over (Harold's and the cop's hands meeting on the note, intended contact).
- body_prop_cross (step 12): 6 visible frames, all the banknote passing through Harold's gripping hand/wrist in S01 (no finger bones).
- limb_check_tripo (step 12): PROPHEAD = caps/berets worn on heads (intended); ARMARM 3 frames = Adam's two-hand "tear the ticket" mime
  (hands meet, no crossing); ARMBODY/ARMBACK flags appear on every character even in rest/walk poses, consistent with the
  shoulder-root false positive noted in LESSONS (upper-arm axis starts inside the torso). NOT fully cleared: zoom-check before final.

## Known faults (watched)
- S03 (f374-549): high wide, a tree canopy fills the upper left; the three small bribes and gold glints barely read.
- S05-S07 re-staged (director review 01:44): close front cameras, mimes ~60% of frame; the leap now comes ~1.3 s earlier (about 1.8 s of the cap-strewn plaza remains while the banner unrolls).
- S07: now a front-on tracking shot, Adam copying behind Benny; the first ~1 s still starts in the sidewalk tree's shade.
- S08: the bystander shot is in the north-side tree shade.
- Mia's jeans show small dark marks where her hands touched the thighs in the source model (rig hole fill).
- Faces are the fixed Tripo expressions; no finger bones (note and paddles sit in relaxed hands).
- Retime compressed character animation 0.73-1.0x in places (director's instruction to sync the 54 s build to the 44.4 s VO).
