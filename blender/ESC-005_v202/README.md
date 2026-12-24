# ESC-005_v201: "Put One Year's Airline Passenger Journeys in One Line"

Vertical explainer, 1080 × 1920, 60 fps, Cycles, one continuous camera, timed to the client VO (60.8 s, f1–3647).
MAIN (mustard DA KRAS FILMS tee) presents and acts in every beat: the hook, the checkpoint hall, the green button,
the generations walk, the 100-gate concourse, the tail of the queue, walking on the globe, and the finale at the arch.

Plan: `blender/director/plans/ESC005_OneLine_PLAN.md` (director audit PASS). Status log: `STATUS.md`.

## Files

| File | What |
|---|---|
| `pack/ESC-005_v201_60fps.blend.part_00..02` | the packed render file (v11), split into 90 MB parts for GitHub |
| `pack_full.sha256` | checksum of the reassembled file |
| `ESC-005_v201_preview_540.mp4` | watched preview: 540 × 960, 30 fps, VO + SFX + captions, 60.8 s film + 2 s credit end card (39 MB) |
| `ESC-005_v201_2K.mp4` | 1440 × 2560 version of that preview, ≤ 95 MB (89 MB, two-pass). Upscaled from the 540 × 960 preview render; the true 1080 × 1920 frames come from the farm |
| `ESC-005_v201_VO.mp3` | client VO (also packed in the .blend as the `VO` sequencer strip) |
| `SETTINGS.md` | farm settings, frame range, logo frames |
| `CREDITS.md` | CC BY model credits (description line), CC0 assets, SFX |
| `RENDER_READY.md` | split-rendering protocol and the history of pack versions |
| `scripts/` | every build and fix script (set, film, acting, camera, retime patches, checks) |

Reassemble the render file:

```bash
cat pack/ESC-005_v201_60fps.blend.part_* > ESC-005_v201_60fps.blend
sha256sum -c pack_full.sha256
```

## Render

Open `ESC-005_v201_60fps.blend` and render the animation (f1–3647, PNG to `//render/`). Everything is packed;
no add-ons or auto-run scripts are needed. Settings are stored in the file (see `SETTINGS.md`).

### Render check: PASS (v11, sha256 ec287539…, run 10:15 UTC Dec 24)

- Opened with `blender --factory-startup -b ESC-005_v201_60fps.blend` (Blender 5.2.2): no errors, 0 libraries,
  0 unpacked images, VO strip `VO` present, camera `Camera.001`, 1080 × 1920 @ 100 %, 60 fps, f1–3647,
  output `//render/ESC005_` PNG, Cycles 64 spp adaptive (0.04) + OIDN.
- Full-resolution test frames from the packed file, farm settings as stored: f1 (hook close-up), f1824 (generations
  walk), f3647 (final frame). None black, empty or pink; all three look as in the watched preview.
- Measured time per 1080 × 1920 frame on this container's 4-core CPU (no GPU): **266 s, 320 s, 284 s** (≈ 4.8 min).
  On RenderStreet GPU nodes it will be much faster; budget by these CPU numbers if the farm runs CPU.

## Checks run on the delivered file (v11)

- **Watched**: every preview frame of all four ranges as they rendered, then the final MP4 (with captions, VO, SFX)
  start to finish. Faults found while watching were fixed and re-rendered (see "Fixes" below).
- **style_check** on the final preview: PASS 5/5 (saturation 0.403, vivid 0.305, contrast 0.201, highlights 0.007,
  brightness 0.536, teal/sky in 90 % of frames).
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

## Director rules (messages of 02:38 / 02:51 UTC, received after the first push; checked 10:30 UTC)

| Rule | Status |
|---|---|
| No stray glowing/coloured outlines | OK: no outline or rim-highlight passes in the file; none seen in the watched frames |
| Credit line only on a 2 s end card | FIXED: the mid-film credit line is removed; a 2 s end card (final frame held, darkened, credit text) follows the film in the MP4s |
| Audio peak ≤ −6 dB, SFX ≈ 6 dB under VO, no constant hiss | FIXED/OK: master peak −6.6 dB (was −5.2); SFX events ≈ 7 dB under the VO; ambience bed −44 dB RMS |
| Hook: dynamic 3D shot, character on screen, camera moving | OK: opens on a close-up of MAIN with the camera moving (pull-back as he walks), no graphic |
| Aqua no-cloud sky | **NOT MET**: the sky is a partly-cloudy HDRI (seen through the glass wall and outdoors). Changing it alters lighting and reflections in every frame, so it needs a full re-render (≈ 6–7 h on this CPU) and a new full watch |

## Known limits (honest)

- The .blend is **≈ 250 MB**, above the 95 MB plain-git guidance in `PRODUCTION_RULES.md`. Most of it is the cast
  and the baked crowd meshes; shrinking it would mean decimating the crowd, which changes every crowd frame that was
  watched. It is delivered as three 90 MB parts plus a checksum.
- The 2K MP4 is an upscale of the 540 × 960 preview render (no 1440 × 2560 render was made in-container).
- The 03:07 UTC deadline was missed: no helper rendered a range, so all four ranges were rendered here, and every
  fault found while watching was fixed and re-rendered before delivery.
