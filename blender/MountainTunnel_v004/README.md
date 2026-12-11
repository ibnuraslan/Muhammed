# MountainTunnel_v004 (B30): Why This Tunnel Exists, animated-style rebuild

**Status: AWAITING DIRECTOR REVIEW**

This is a restyle of `MountainTunnel_v003`. The client never rendered v003, and the v003 folder is untouched. v004 keeps the client's voiceover and timing exactly:

- the same VO, `MountainTunnel_v004_VO.mp3`, which is byte-identical to the v003 mp3 (md5 949bd802…);
- the same 22 VO windows;
- frames **1–1991** at 60 fps.

It moves the film to the approved animated look (STYLE_ANIMATED.md; references HeadsetBullet v004 and PrisonKeyCake v004): bright, clean CGI with a cyan-to-white sky, AgX Punchy and clean materials. It is neither photoreal nor cartoon.

- File: `MountainTunnel_v004_60fps.blend` (78 MB, md5 `be396a59b256cadbcced3badc1dfe3cc`, everything packed, opens with `--factory-startup`)
- Settings: `SETTINGS.md`. Credits: `CREDITS.md`.
- Moving preview watched start to finish: `review/preview.mp4` (every 5th frame at real speed, with the VO)

## Render check: PASS
Measured on the exact package `MountainTunnel_v004_60fps.blend` (`scripts/render_check.py`): full 1080×1920, the file's own settings, **4 CPU threads**, nothing else running.

| Frame | Shot | Time | Black | Pink |
|---|---|---|---|---|
| 1 | 1a passage close-up | 95.8 s | 0 | 0 |
| 250 | 1b wide | 51.2 s | 0 | 0 |
| 420 | 3a villagers + logo | 55.5 s | 0.002 | 0 |
| 875 | 5b cliff edge | 80.7 s | 0.001 | 0 |
| 996 | 5d / 6a start | 70.7 s | 0 | 0 |
| 1050 | 6a crest | 64.2 s | 0 | 0 |
| 1300 | 7b road | 64.3 s | 0 | 0 |
| 1600 | 10a gorge dive | **98.7 s (worst)** | 0 | 0 |
| 1700 | 10c bearded close | 98.1 s | 0 | 0 |
| 1900 | 13c hospital + logo | 62.5 s | 0.011 | 0 |
| 1991 | last frame | 65.4 s | 0.012 | 0 |

- **Worst frame: 98.7 s (f1600), under the 120 s limit.**
- No frame is black or empty.
- Texture check CLEAN: no pink or missing textures, and all 11 frames were viewed (rock, grass, road, building, skin, clothes, both logo crates).
- The file opens with `--factory-startup` with no missing files or libraries. It has one camera, 1080×1920, 60 fps, frames 1–1991, PNG output, and the VO strip at frame 1.
- The first check at 48 samples and 6 bounces failed: 181 s at f1600. `07_render_budget.py` (20 samples, 4/2/2 bounces) gave the same image, side by side, at about 0.4× the time.

## What changed from v003
- **One continuous camera** (`CAM_MAIN`) replaces the 22 shot cameras and hard cuts. Joins between shots are:
  - camera moves through via points;
  - whips of 14 frames or fewer;
  - ten white-flash cards that are non-zero for 8 frames or fewer (149, 218, 275, 463, 575, 817, 894, 1446, 1679, 1747).
  - Nothing is time-warped. All character animation plays at 1×.
- **No empty screen.** The v003 shots 1b, 6a, 7b and 10a had no person on screen. They were restaged:
  - 1b is a wide shot of the passage with the man;
  - 6a flies over the crest, past the arrow and red X, to the hospital and the villagers walking to it;
  - 7b follows the man dragging the stretcher;
  - 10a is a time-lapse dive into the gorge where he works.
  - The longest stretch with no person is **36 frames (0.60 s)**; the limit is 42.
- **Look:**
  - AgX Punchy, exposure +0.3;
  - camera-ray sky gradient with soft clouds;
  - warm sun;
  - bump capped at 0.35, roughness ≥ 0.35, cleaner landscape colours.
- **Staging fixes:**
  - the 7a/7b drag is one continuous 1× drag;
  - the villager V3 keeps his hands beside his thighs;
  - the man's walking hands stay at his sides with a loose fist;
  - the wife's hand in 8a/8b rests flat beside her on the stretcher.
- **Skirt:** the wife's thigh skin poked through her long skirt in long strides (seen in the preview at 5b, frames 846–886). Those faces are now transparent under the cloth (`08_skirt_poke.py`). The skirt's drape is unchanged.
- **Logo:** DA KRAS FILMS on the village crate (3a, 386–456) and on the crate at the hospital (13c, 1896–1991).

## Checks (all on the delivered file or its exact pre-package source)
- **FINGER SCAN** (`scripts/finger_scan.py`, every frame 1–1991, all 5 characters, every fingertip vs every nearby surface):
  - **0 inside**;
  - 2091 contact-frames at 0.4–3.0 mm;
  - 1447 near-frames at 3–10 mm, which are near, not touching. This includes the chisel hand, whose thumb is about 9.5 mm off the shaft.
- **Hand crops** (`scripts/hand_crops.py`): 26 full-resolution close-up crops of every contact group, at first, middle and late frames, all clean:
  - hammer grip;
  - villagers' and the man's hands beside their thighs;
  - the wife's hand flat on the stretcher.
  - Her hand at 1470/1500 is off screen.
- **Camera** (`scripts/check_camera.py`, every frame):
  - never inside geometry;
  - no lens blockers;
  - longest run without a visible person is 36 frames.
- **Preview** (`pipeline/preview.py` + `watch_pages.sh`): all 8 pages (399 frames) of the preview rendered from this exact package were watched start to finish. The skirt fault was found this way and fixed, and the preview was re-rendered and re-watched. It is in `review/preview.mp4` (33.0 s, with the VO).

## Shots (VO windows unchanged from v003)
| Shot | Frames | VO words | v004 staging |
|---|---|---|---|
| 1a | 1–148 | He swung a hammer into a chisel | close side view, hammer on chisel, chips |
| 4c | 149–217 | slowly breaking pieces | flash, front of the rock face |
| 1b | 218–274 | the mountain | wide shot of the passage with the man |
| 2a | 275–379 | strike at a time | push in to the man at the wall |
| 3a | 380–462 | Villagers laughed at him | three villagers laughing, logo crate |
| 4a | 463–574 | but he returned every single day | walking past the village |
| 4b | 575–720 | with the same simple tools | striking in the passage |
| 5a | 721–816 | Years earlier, his wife | the wife walking on the ledge |
| 5b | 817–893 | had fallen from a cliff | front view at the cliff edge |
| 5d | 894–985 | was badly injured | lying in the grass |
| 6a | 986–1150 | The nearest hospital… other side of the mountain | crest fly-over: arrow, red X, hospital, villagers |
| 7a | 1151–1231 | and the only route around it | the man drags her on the stretcher |
| 7b | 1232–1378 | stretched more than 40 miles | camera follows the long road |
| 8a | 1379–1445 | She died before | he kneels beside her |
| 8b | 1446–1501 | help | his face |
| 9a | 1502–1561 | So, he spent | he faces the mountain |
| 10a | 1562–1627 | 22 years | time-lapse dive into the gorge |
| 10b | 1628–1678 | cutting straight through | striking in the gorge |
| 10c | 1679–1746 | the mountain himself | old man, bearded, striking |
| 11c | 1747–1824 | creating a shortcut | walks out through the finished passage |
| 13a | 1825–1888 | so nobody else | villagers walk through it |
| 13c | 1889–1991 | would suffer the same fate | old man at the hospital, logo crate |

## Rebuild (scripts/, Blender 5.2.2, headless)
1. `01_look.py`: ../MountainTunnel_v003/MountainTunnel_v003_60fps.blend → s1_look.blend
2. `02_restage.py`: s1_look → s2_restage
3. `02b_drag.py -- v001_03_shots.py`: s2_restage → s2b_drag
4. `02c_v3_hands.py -- v001_03_shots.py`: → s2c_v3
5. `03_camera.py`: → s3d_cam
6. `04_fix_hands.py -- scan.json out.blend Wife:R:1370:1510` three times. Each run uses a fresh `finger_scan.py` scan (450–1830).
7. `settle_hands.sh`: `04c_clear_hands.py`, then up to 4 × (scan → `04_fix_hands.py` with no skip). It keeps the best scanned file.
8. `04d_last_fingers.py` → `05_finalize.py` → `06_vo_name.py` → `08_skirt_poke.py` (scan 721–1501, step 2)
9. `pipeline/package_for_farm.py` → set the sound path to `//MountainTunnel_v004_VO.mp3` (save with `relative_remap=False`) → `07_render_budget.py`
