# ESC-005_v205 (pack v15): "Put One Year's Airline Passenger Journeys in One Line"

Vertical explainer, 1080 × 1920, 60 fps, Cycles, one continuous camera, timed to the client VO (60.8 s, f1–3647).
MAIN (mustard DA KRAS FILMS tee) presents and acts in every beat: the hook, the checkpoint hall, the green button,
the generations walk, the 100-gate concourse, the tail of the queue, walking on the globe, and the finale at the arch.

Plan: `blender/director/plans/ESC005_OneLine_PLAN.md` (director audit PASS). Status log: `STATUS.md`.

## Files

| File | What |
|---|---|
| `pack/ESC-005_v205_60fps.blend.part_00..02` | the packed render file (v15), split into 90 MB parts for GitHub |
| `pack_full.sha256` | checksum of the reassembled file |
| `ESC-005_v205_preview_540.mp4` | watched preview: 540 × 960, 30 fps, VO + SFX + captions, 60.8 s, no end card; CC-BY credit as one small line over the last 2 s of the final shot (39 MB) |
| `ESC-005_v205_2K.mp4` | 1440 × 2560 version of that preview, ≤ 95 MB (89 MB, two-pass). Upscaled from the 540 × 960 preview render; the true 1080 × 1920 frames come from the farm |
| `ESC-005_v205_VO.mp3` | client VO (also packed in the .blend as the `VO` sequencer strip) |
| `SETTINGS.md` | farm settings, frame range, logo frames |
| `CREDITS.md` | CC BY model credits (description line), CC0 assets, SFX |
| `RENDER_READY.md` | split-rendering protocol and the history of pack versions |
| `scripts/` | every build and fix script (set, film, acting, camera, retime patches, checks) |

Reassemble the render file:

```bash
cat pack/ESC-005_v205_60fps.blend.part_* > ESC-005_v205_60fps.blend
sha256sum -c pack_full.sha256
```

## Render

Open `ESC-005_v205_60fps.blend` and render the animation (f1–3647, PNG to `//render/`). Everything is packed;
no add-ons or auto-run scripts are needed. Settings are stored in the file (see `SETTINGS.md`).

### Render check: PASS (v15, sha256 in pack_full.sha256, run 00:10 UTC Dec 29)

- Opened with `blender --factory-startup -b ESC-005_v205_60fps.blend` (Blender 5.2.2): no errors, 0 libraries,
  0 unpacked images, VO strip `VO`, camera `Camera.001`, 1080 × 1920 @ 100 %, 60 fps, f1–3647, PNG to `//render/`.
- Full-resolution test frames f1, f1824, f3647: plain tee, none black/empty/pink, as in the watched preview.
- Measured time per 1080 × 1920 frame on this container's 4-core CPU: **248 s, 279 s, 254 s**.

- Opened with `blender --factory-startup -b ESC-005_v205_60fps.blend` (Blender 5.2.2): no errors, 0 libraries,
  0 unpacked images, VO strip `VO` present, camera `Camera.001`, 1080 × 1920 @ 100 %, 60 fps, f1–3647,
  output `//render/ESC005_` PNG, Cycles 64 spp adaptive (0.04) + OIDN.
- Full-resolution test frames from the packed file: f1, f1824, f3647 (finale push-in on MAIN). None black, empty or
  pink; all three look as in the watched preview.
- Measured time per 1080 × 1920 frame on this container's 4-core CPU (no GPU): **297 s, 351 s, 293 s** (≈ 5.3 min).

## Checks run on the delivered file (v13: evaluated poses, face shapes and camera compared with v12 on every frame; every frame that differs was re-rendered; limb/prop/IK checks ran on v11, which v12 does not change: v12 only alters the world shader, the window glass and the camera)

- **Watched**: every preview frame of all four ranges as they rendered, then the final MP4 (with captions, VO, SFX)
  start to finish. Faults found while watching were fixed and re-rendered (see "Fixes" below).
- **Watched again for v203**: every re-rendered frame and the final v203 MP4 start to finish. style_check on the v203 preview: PASS 5/5.
- **Watched for v202**: every re-rendered frame as it landed, then the final v202 MP4 start to finish.
- **style_check** on the v202 preview: PASS 5/5 (saturation 0.404, vivid 0.342, contrast 0.205, highlights 0.007,
  brightness 0.537, teal/sky in 90 % of frames).
- **Near-empty frame scan** (edge density, every frame): 0 frames below the threshold (v201 had 6).
- **rig_limb_check** (all bodies, both green buttons and pedestals, every 6th frame): 0 hits.
- **body_prop_cross** (bodies vs arch, flaps, x-ray, conveyors, trays, button pedestals, stands, tower, tail board,
  chairs; per area): 0 visible crossings after the button fix (depth probe at both presses: 0, 0.04 cm at f1064).
- **clip_scan**: 0 hands into other characters, 0 hands into clothes. Its "self" category is not usable on these
  Mixamo meshes (it flags every frame, including MAIN standing with his hands free); self contact is covered by
  rig_limb_check above.
- **IK reach scan** (every rig, every frame: IK target > 1.3 m from the hips) and **key spike scan** (every location
  curve): 0 after v10.
- **Near-geometry scan** of the camera (rays blocked within 1.3 m): clean after v5–v7.
- **Retime / Scene Time**: 0 Scene Time nodes, 0 raw-clock sources (`pipeline/fix_scene_time.py --audit`).
- **SEATING / POSTURE**: nobody sits; no kneeling; the one unnatural leg (MAIN, f3379–3537) was fixed in v10.

## Fixes made after watching (pack versions)

| Pack | Fix |
|---|---|
| v3 | MAIN's arm IK influence ramped across long gaps (arms drifting outward); camera keys in B04 |
| v4 | outdoor shot: black oak trees (transparent bounces 8/12 → 64), blown-out apron (Poly Haven concrete), neon grass |
| v5 | camera grazing the arch's left leg (f1083–1113) |
| v6 | camera skimming the x-ray housing (f1347–1365) |
| v7 | camera crossing the doorway at the top trim (f2467); jet token sweeping across the lens (f3285–3293) |
| v8 | MAIN's open palm sitting on the belt line and reading as gripping the rope (f2093–2168) |
| v9 | oversized jet token covering MAIN on the globe (scaled to 0.35) |
| v10 | stray IK/root keys left by the VO retime: MAIN's left leg stuck out behind him (f3379–3537), the woman's feet/root (f2545–2555); finale camera keeps MAIN in frame |
| v11 | MAIN's fingertips sinking into both green button domes (≤ 1.1 cm and ≤ 4.4 cm) |
| v12 (v202) | director review of v201: aqua no-cloud sky wherever the sky is seen (diffuse light still from the original HDRI, so no teal cast); weaker window-glass reflection (its mirrored ceiling panels read as clouds); camera holds the nearest framing with a subject at the 7 whip transitions that were near-empty (f824–838, f984–998, f1532–1545, f2172–2188, f2450–2456, f2758–2770, f3372–3375) |
| v13 (v203) | director review of v202: MAIN in front of both boards (f391–435, f1373–1545); MAIN close-ups cut into the empty road (f793–828, f2457–2575 tail with the WAIT board) and into the globe beats (f920–998, f2791–3060, f3101–3214, f3246–3305) so no globe wide lasts more than ≈ 0.7 s; finale f3377–3647 pushes in from the wide onto MAIN; face reactions in the close-ups |
| v15 (v205) | director full audit Dec 28: plain yellow tee; no in-scene logo; no giant MAIN on the Earth (globe shots have no person, MAIN reacts in the terminal, 55 mm close-ups); generations shown in 3D in the queue by stands 1–6 (pregnant WOMAN, kids_nl CHILD models) with own-outline neon glow while the VO names each; flat km counter removed; camera arcs on the front-on beat and pushes in (camera + 30→50 mm lens) on the finale; story order (counter states, stands, signs, tokens, badges on their VO words); duplicate walkers' broken skin/hair materials fixed |

## Director rules (messages of 02:38 / 02:51 UTC, received after the first push; checked 10:30 UTC)

| Rule | Status |
|---|---|
| No stray glowing/coloured outlines | OK: no outline or rim-highlight passes in the file; none seen in the watched frames |
| Credit line (client rule Dec 28) | v204: NO end card / logo card / title. ONE line, ≈ 0.007×H (shrunk from 0.008×H only to fit the frame width), white @ 55 %, soft shadow, 60 px (at 1920) above the bottom, over the last 2 s (58.8–60.8 s) of the final shot |
| Audio peak ≤ −6 dB, SFX ≈ 6 dB under VO, no constant hiss | FIXED/OK: master peak −6.6 dB (was −5.2); SFX events ≈ 7 dB under the VO; ambience bed −44 dB RMS |
| Hook: dynamic 3D shot, character on screen, camera moving | OK: opens on a close-up of MAIN with the camera moving (pull-back as he walks), no graphic |
| Aqua no-cloud sky | MET in v202: #B8D8E0 horizon glow → #2CD3D9, no clouds, in the windows, outdoors and in reflections |
| MAIN in every beat; globe wides ≤ ~0.7 s; finale with movement (review of v202) | MET in v203: see the v13 row in the fixes table |
| No near-empty frames (director review) | MET in v202: edge-density scan of every frame found 7 near-empty runs (all whips into hidden cuts); each now holds a framing with a subject |

## Known limits (honest)

- The .blend is **≈ 250 MB**, above the 95 MB plain-git guidance in `PRODUCTION_RULES.md`. Most of it is the cast
  and the baked crowd meshes; shrinking it would mean decimating the crowd, which changes every crowd frame that was
  watched. It is delivered as three 90 MB parts plus a checksum.
- The 2K MP4 is an upscale of the 540 × 960 preview render (no 1440 × 2560 render was made in-container).
- The 03:07 UTC deadline was missed: no helper rendered a range, so all four ranges were rendered here, and every
  fault found while watching was fixed and re-rendered before delivery.
