# CarWontStop_v002: C01 "His Car Wouldn't Slow Down" (batch 3)

**Status: READY.** The director signed off v002 (commit e71b8a8, md5 `9342c0ab68353e758b298e984d7b59c1`). It is the texture-fix re-package of the signed-off v001. The animation, camera, lighting and sound are the same as the signed-off build: it is re-packaged from the same source file. Only the packager changed.
- **Why v002:** the v001 packager merged different GLB textures that share a base name (`Image_5` / `Image_5.001`, …). This swapped 26 texture slots on the oncoming traffic and the queue box truck. v002 merges only byte-identical images, keyed on size, channels and pixel md5. All 59 image-texture slots now match the source, against 26 wrong in v001.
- **Package:** `CarWontStop_v002_60fps.blend`, 46,991,381 bytes, md5 `9342c0ab68353e758b298e984d7b59c1`.
- **Render check:** PASS on this exact file, opened with `--factory-startup`. The full-res test frames on a 4-core CPU took f1021 101 s, f1781 75 s and f2250 32 s, all under 120 s per frame. None is pink or missing a texture.
- **Preview:** `review/preview.mp4` was rendered from the packed v002 file (every 5th frame at 270×480, with VO and SFX) and watched start to finish. It matches the signed-off preview frame for frame (mean pixel difference at most 0.9/255) and has no pink pixels.
- **Comparison sheet:** `review/texture_compare_v001_top_v002_bottom.jpg` shows full-res f1021, f1781 and f2250, with v001 on top and v002 below.

**CC-BY credits** (also in `CREDITS.md`; paste these into the video description):
- "Kiri '86 - Low poly model" by Daniel Zhabotinsky (https://sketchfab.com/3d-models/5c17c582ef9549798f694b660feea42a), CC BY 4.0
- "Generic passenger car pack" by Comrade1280 (https://sketchfab.com/3d-models/20f9af9b8a404d5cb022ac6fe87f21f5), CC BY 4.0
- "LCT 3000 '95 - Low poly model" by Daniel Zhabotinsky (https://sketchfab.com/3d-models/663a0953c038434a918cb85725c88ffa), CC BY 4.0

The film is built from scratch: one continuous camera, a night freeway, a deep-red sedan whose brakes fail, and four passengers (one MPFB model each, in real MakeHuman garments). It is built to the client's VO: the word timings are in `scripts/vo_beats.json` and the beat frames in `beats.json`, frames **1–2281**. The ending is a hard cut to black at f2261, right after "hold on" (no crash is shown).

## Files
- **`CarWontStop_v002_60fps.blend`:** the package, all packed, about 46.6 MB.
- **`CarWontStop_v002_VO.mp3`:** the client VO.
- **`review/sfx_mix.wav`:** the SFX only, full length, aligned to frame 1, with peaks 12 dB under the voice.
- **`review/preview.mp4`:** the preview with VO + SFX.
- **`review/pages/`:** contact pages of every preview frame.
- **`review/hands_fullres_crops.jpg` and `review/fullres_*.jpg`:** hand and face checks at full resolution.
- **`review/render_check_f1021_f1781_f2250.jpg`:** the render-check frames.
- **`review/scene_plan.md`:** the scene plan, written on the blocking timeline. The VO frames are in `beats.json`.
- **`review/self_qc.md`**
- **`scripts/`:**
  - `00_textures`: signs, gauge, road paint
  - `01_build`: set, car, traffic, people
  - `02_animate`: `02a` world, sparks, traffic; `02b` passengers; `02c` the camera
  - `03_package`
  - `sfx.py`
  - `hand_crops.py`
  - `render_check.py`
  - `timing.py`, which sets every beat's frames

## The film (VO timeline)
| Beat | Frames | Picture |
|---|---|---|
| B1 | 1–392 | The sedan blasts past a ground-level lens, sparks pouring off its glowing brakes. A chase follows: the FREEWAY ENDS ½ MILE gantry, then the **DA KRAS FILMS billboard together with the car (f200–300)**. Then a swing round to the front. |
| B2 | 392–612 | Through the windshield into the cabin. Mark at the wheel ("Mark Saylor was driving…"), his hands on the wheel, the wife, then the daughter and the brother-in-law in the back. |
| B3 | 612–799 | The speedometer pinned at 120, then down into the footwell: the brake pedal stamped to the floor three times. |
| B4 | 799–1158 | Along the roof: the brother-in-law (older, heavier) shouting into the phone, a slow orbit, the daughter scared. |
| B5 | 1158–1269 | "Mark kept trying the brakes": a push-in on his strained face. |
| B6 | 1269–1494 | The camera pulls back out through the windshield (their faces seen through the glass), rises over the roof, then a long lens past the roof down the road to the intersection lights. |
| B7 | 1494–1818 | The car rushes at the lens, then a swoop over it to ride the hood while the "0.5 → 0.1 MI" countdown rushes under. |
| B8 | 1818–2082 | Back in through the windshield: the brother-in-law shouting into the phone, then forward over the heads to the road ahead. |
| B9 | 2082–2261 | The daughter throws her hands onto the seat backs, terrified, and Mark braces. The rush ends a few metres from the queue's red brake lights, then black. |

## Fix round 1 (director-approved)
- Every frame shows the car or a person (the empty road stretches are gone). Interior moves run along the roof centre, above the headrests.
- The brother-in-law is rebuilt older and heavier, with different hair (no hairline gap).
- The pedal is visibly stamped to the floor (34°). Mark's right hand is at 3 o'clock on the rim.
- The final rush fills the frame with the brake lights. The shop windows are dimmed.
- Render time is under budget (16 adaptive samples): see below.

## Known minor issues
- **The B9 hand grab was re-staged.** "The daughter grabs her mother's hand" failed twice in full-resolution crops: the hands passed inside the seat backs, and once her hand went to her own forehead. Following LESSONS rule 15, she now throws both hands onto the front seat backs and holds on, while the mother braces on the dash.
- **A few short motion-blurred passes** (each 0.1–0.2 s) at whips inside the cabin: about f506, f816, f1171–1181, f2111, f2161–2176.
- **A small stub of the rear-view-mirror mount** is still visible at the top of the windshield in the B8/B9 forward views. The mirror itself was removed.
- **Max camera turn is 26.3°/frame** (the limit is 60).

## Render check: PASS
Run on the exact delivered file, `CarWontStop_v002_60fps.blend`, opened with `blender --factory-startup -b` (Blender 5.2.2, no add-ons):
- **Packing:** no linked libraries and no unpacked or missing images. The VO sound is packed, and the VO strip starts at frame 1.
- **No code:** no drivers and no text blocks.
- **Camera and output:**
  - one camera, `CAM_Film`, with no markers
  - 1080 × 1920 at 100 %, 60 fps (fps_base 1.0), frames 1–2281
  - PNG to `//render/CarWontStop_v002_####.png`
- **Look and sampling:** AgX Punchy. Cycles 16 adaptive samples (threshold 0.05), OIDN, persistent data on, motion blur on.
- **Test frames** at full resolution, with the file's own settings, on a 4-core CPU with no GPU. None is black, empty or pink, and the noise is clean after OIDN (`review/render_check_f1021_f1781_f2250.jpg`):

| Frame | Time | Content |
|---|---|---|
| 1021 | 101 s | the brother-in-law on the phone, an oncoming car outside (the first frame, including scene sync) |
| 1781 | 75 s | between the front seats: the dash, the hood, the countdown paint and oncoming traffic |
| 2250 | 32 s | the rush at the queue's brake lights, with the box truck |

## Fix round 2 (director notes)
1. f1706–1826 countdown ride: the camera goes over the roof, in through the rear window and settles between the front seats. Mark, the wife, the dash, the hood and the countdown paint are all in frame.
2. f1346 and f1526: B6 ends on a high chase that keeps the whole car in frame, and B7 swoops down from it, so there are no dark or smeared frames.
3. f506 and B2: the front headrests are flattened onto the seat backs, so no headrest fills the frame. The B2 pan runs at eye height from Mark's face to the wife's.
4. Brother-in-law: old skin, grey hair, an older and heavier body, and thin dark glasses.
5. f2006–2066 forward views: the camera sits over Mark's right side. Both his hands are on the wheel, with his arm and shoulder, the dash, the hood and the road in frame.
