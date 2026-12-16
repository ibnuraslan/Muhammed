# C23 — He Survived 133 Days At Sea By Turning Everything Into Bait (v101, HQ v2 style)

Vertical 1080×1920, 60 fps, Cycles, one continuous camera, 57.5 s (frames 1–3450). Cast: Leo Hartley (the survivor),
Adam Shah (the fisherman on the rescue boat). Plan: `blender/director/plans/Raft133Days_PLAN.md`. Beat table: `TIMING.md`.

## Files
- `Raft133Days_v101_60fps.blend`: the film (textures packed). Render with Cycles at the saved settings.
- `TIMING.md`: sentence → frame table (no VO yet; 2.5 words/s + 0.5 s per break). Retime with `pipeline/retime_to_vo.py`.
- `SETTINGS.md`, `CREDITS.md`.
- `scripts/`: the build (`01_rig_leo.py` rig, `02_set.py` set, `03_anim.py` + `leo_lib.py`, `props_lib.py`,
  `props_beats.py`, `fx_cam.py` animation/props/FX/camera; `preview540.py` the 540×960 review preview).
- `assets/`: rigged Leo and Adam (`leo_rig.blend`, `adam_rig.blend`) and the CC-BY models (`models/`).

## Rebuild
```
B=/opt/blender/blender-5.2.2-linux-x64/blender
$B -b --factory-startup --python scripts/02_set.py -- set.blend
$B -b set.blend --python scripts/03_anim.py -- Raft133Days_v101_60fps.blend
```

## Story beats (one oner)
1. ECU: the spring comes out of the torch, straightens and is bent into a J-hook.
2. Underarm cast; a small fish bites; hand-over-hand pull; the fish dangles.
3. The small fish goes back down as bait; a tuna rises out of the teal and strikes; he hauls it aboard.
4. Knife cuts strips; he hangs them on the rope line between two poles at the front of the raft.
5. A gull glides in, perches on the line, pecks; both hands close round it from below.
6. Whip pan to a dorsal fin circling; he casts bait, hauls the shark onto the raft; it lunges, he recoils.
7. He grabs the red water tin and strikes three blows; the shark goes still; he eats a strip.
8. Tilt to the sky → flashback (daylight, per the historical record): a torpedo wake and fireball, the ship sinks; crane to top-down: one raft, almost nothing.
9. Top-down time-lapse, the sun spinning, poses jumping, the line filling and emptying, "DAY 1 → DAY 133";
   a boat's bow slides in, Leo stands, Adam leans over the bow and their hands clasp; the camera settles on the torch.

## Known limits
- Faces are the cast's fixed expression (no shape keys yet); emotion is carried by posture and framing.
- The sky is the approved gradient pushed as close as AgX Punchy allows (AgX cannot output #5CCFF5 exactly; see SETTINGS.md).
