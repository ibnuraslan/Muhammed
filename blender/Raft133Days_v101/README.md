# C23 — He Survived 133 Days At Sea By Turning Everything Into Bait (v101, HQ v2 style)

Vertical 1080×1920, 60 fps, Cycles, one continuous camera, 39.3 s (frames 1–2360), timed to the client VO. Cast: Leo Hartley (the survivor),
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
- Look is AgX High Contrast instead of Punchy: Punchy failed the mandatory style gate on this film (see SETTINGS.md).
- The sky is the approved gradient pushed as close as AgX allows (AgX cannot output #5CCFF5 exactly).

## Preview (watched start to finish, Dec 17 2026)
`preview/Raft133Days_v101_preview.mp4`: 540×960, 30 fps, 39.33 s, client VO + on-screen SFX (`vo/Raft133Days_v101_VO_SFX.mp3`).
- Rendered with `scripts/preview540.py` (Cycles 4 samples + OIDN) from this package in the AgX Punchy look, then graded in post for the
  director's deadline (no full re-render), after the director's review: 4 % top-anchored crop-zoom (removes the frame-number stamp),
  `eq=contrast=1.18:brightness=0.02:saturation=0.80, curves all 0/0.04 0.5/0.53 0.8/0.93 1/1` (eased: lifted shadows, less orange skin).
  Re-cut ending: the last 1.33 s (preview frames 1101–1180) hold the hand clasp in slow motion (frames 1101–1127 stretched) instead of the tilt to the tin;
  the .blend still has the tilt to the torch (frames 2200–2360), so trim or re-time it for the final if the client prefers the preview ending.
  The .blend carries AgX High Contrast for the final render (it passed the gate 4/5 on a 24-frame test); the preview grade is close but not identical.
- `style/style_check.py` on the preview MP4: **PASS 4/5** (sat 0.553, vivid 0.584, contrast 0.182 (low), highlights 0.5 %, brightness 0.433, cool blue 95 %).
- Checks on the package: limb_check: no limb through a body. The remaining ARMBODY hits are 2–6 points of the upper arm next to the
  shoulder/torso, checked by eye as adjacency, not penetration. clip_scan "self" hits are hands resting on the thighs (kneeling, standing).
  body_prop_cross: the right hand around the tin handle is intended contact; the drying line was raised clear of his head and chest.

## Known faults (preview)
- Faces are the cast's fixed smile; no shape keys yet.
- The camera passes close to a pole in two transitions (film ~3.8 s and ~16.8 s); a pole briefly crosses in front of Leo.
- Leo holds still ~1.3 s at "dried the meat in the sun" and ~1.5 s after the shark lands.
- Sky-only frames at the flashback transition last ~0.33 s (rule: 0.25 s).
- Tripo arm textures show a pale seam on the inner forearm in close-ups.
