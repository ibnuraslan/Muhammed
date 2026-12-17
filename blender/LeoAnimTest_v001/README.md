# LeoAnimTest_v001: Leo Hartley 10 s animation test

A test of the new character pipeline: rigged Leo (`characters/cast/rigged/leo_rigged.blend`), face shape keys and
retargeted CMU mocap. 600 frames at 60 fps (10.0 s), 1080x1920 scene (preview rendered at 540x960), Cycles, one
continuous camera. No VO, no SFX, no logo (a test clip, not a film).

## Files
- `preview/LeoAnimTest_v001_preview_540x960.mp4`: every frame, 60 fps, Cycles 8 samples + OIDN, rendered from the scene below.
- `LeoAnimTest_v001_60fps.blend.part*` + `.sha256`: the scene, all textures packed. Rebuild with
  `cat LeoAnimTest_v001_60fps.blend.part* > LeoAnimTest_v001_60fps.blend && sha256sum -c LeoAnimTest_v001_60fps.blend.sha256`.
- `scripts/make_leo_test.py`: builds the scene from `leo_rigged.blend`, the CMU BVH folder and the Poly Haven assets.

## Beats (frame numbers in the 60 fps timeline)
| Frames | Action | Source |
|---|---|---|
| 1-140 | Walks 4 steps toward camera at natural speed, stops | CMU 16_33 (slow walk, stop), feet locked by IK |
| 120-245 | Settles his weight, breathing, micro-sway | CMU 111_28 (standing still) + chest breathing layer |
| 173-215 | Notices the apple: head turns first (f173), shoulders follow (f185), hips last (f245, with the mocap turn) | look-at layer on Head/Neck, spine lead layer, then CMU 144_24 |
| 183-230 | Reaction: brows up, eyes widen, a small "oh", then a small smile | face shape keys |
| 245-316 | Turns and reaches over the table; the hand opens (f282-306) before contact | CMU 144_24 (turn + forward-right reach) |
| 316-326 | Contact and grip (fingers and thumb close on the apple) | finger poses on the rig's curl axes |
| 332-408 | Lifts the apple up to his chest and turns his palm up | right-arm IK on top of the mocap body |
| 408-600 | Looks at the apple, blinks (f438), smile grows, breathing, idle sway | CMU 144_25 standing + IK hold |

## Rules applied
- Body motion is mocap (4 CMU clips, crossfaded over 18 frames after heading/position alignment, per-clip ground
  offset). Nothing on the body is hand-keyed; layers only add look-at, the hold IK and breathing.
- Feet: contacts detected from ankle height + speed, pinned with leg IK (`FootLock` bones) and the foot's world
  rotation copied from the mocap.
- Prop: the apple sits on the table until the grip frame, then it is baked to the evaluated hand bone (no gap, no float).
- Fingers: never touch the apple before contact; pre-shape (open + spread) during the reach, then curl.
- Style: sky-blue screen gradient `#5CCFF5` (top) to `#0E8FCF` (bottom), no clouds, exact hex (Standard view
  transform), front key light, soft fills, rim; shadow-catcher floor so the feet and table are grounded.

## Checks done
- Moving preview watched as contact pages (every frame) before delivery; close-ups of hands at pre-shape, contact,
  lift, hold; face close-ups at 10 beats.
- Fixed during review: CMU 113_21 removed (its subject's neck is bent ~50 deg, the head drooped); shape keys defaulting
  to 1.0 (open mouth); hand weights tearing on the grip; thigh skin dragged by the hand; shirt hem following the arm;
  right foot not locked while standing; over-exposure after switching to the Standard view.
- `blender/director/references/REFERENCE_BATCH_02_MOTION_60FPS.md` and branch `claude/ref-motion-60fps` do not exist
  (checked Dec 17 2026), so no extra rules from it.

## Known limits
- The Tripo face keeps a faint smirk fold and painted eyes (no eyeballs): the eyes cannot look around, so the head
  does the looking. Blink squeezes the painted eye into a lash line.
- Clothes are fused to the body (Tripo); follow-through comes from the mocap, finger lag and breathing, there is no
  cloth simulation (cast README rule: never cloth-simulate these meshes).
- The reach clip squats a little while it leans over the table (that is how the captured subject reached).

## Credits
- Motion: CMU Graphics Lab Motion Capture Database (mocap.cs.cmu.edu), created with funding from NSF EIA-0196217
  (via the MocapNET BVH conversion). Free to use; the data itself may not be resold.
- Food Apple 01 (Oliver Harries) and Round Wooden Table 01 (Ulan Cabanilla), CC0, polyhaven.com.
