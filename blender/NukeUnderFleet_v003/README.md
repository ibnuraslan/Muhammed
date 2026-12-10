# NukeUnderFleet_v003: C02 "They Put a Nuclear Bomb Under a Fleet"

Built from scratch for batch 3 (`blender/briefs/batch3/BATCH3_BRIEF.md`, section C02). The film is 1080×1920 at 60 fps in Cycles. It uses one continuous camera with no cuts and is synced to the client VO `NukeUnderFleet_v003_VO.mp3` (37.9 s, frames 1–2274).

**Status: READY FOR DIRECTOR REVIEW.** v002 = v001 (9b53623) + the director's crew beats + the finger-scan fix. v001 is kept untouched as delivered.

- Package md5: `a710698630557b316b5d44dab82da078`.
- `review/preview.mp4` is a full moving preview of this exact package (37.9 s, VO + SFX; contact pages in `review/pages/`). Every page was watched.

Changes since v001:
- **Crew beats in the aftermath:**
  - **(a) f1641–1711 (about 1 s):** as the surge reaches the carrier, the sailors shade their eyes, with the column and surge looming behind them. The hand arcs up in front of the chin.
  - **(b) f2191–2274 (1.4 s), the end:** the camera holds on the three sailors' stunned faces, brows up and jaws dropped.
  - The "60" fragment now slips under on "bomb was" (f2167), so "practically erased" plays on the crew's faces.
  - To make room, the fragment-and-ripples shot is trimmed to about 1 s and the carrier-and-surge span is shorter. Nothing is time-warped.
- **Finger scan (director's mandatory check):** the scan is `scripts/finger_scan.py`.
  - **Method:** every evaluated hand and finger vertex is tested against the boat, LSM-60, the crate, the hats, the sailor's own outfit and his body away from the arms. Tolerance is 3 mm. The sailor's own sleeves and cuffs are excluded, because a cuff over the wrist is cloth, not a surface contact.
  - **v001 had:** Sailor 2's fingers in the bench, up to 140 mm, on every boat frame from f623.
  - **Fix:** each seated hand's wrist is raised in 4 mm steps until it measurably clears the bench. Sailor 2's hands come up 8.8 cm, onto his knees. The deck pose is held until the off-screen boarding.
  - **Result:** 1087 frames scanned (1–659, 931–1169, 1627–1727, 2187–2274; every frame with a sailor within 40 m of the camera), **0 hits**. The closest contact is the jeans at −1.5 mm.
  - Full-res crops were checked at f965, f1680 and f2240.

## Story beats (frames at 60 fps; from the VO word timings, `beats.json`)
| # | Frames | VO | Action |
|---|---|---|---|
| 1 | 1–220 | "They lowered a nuclear bomb 90 feet underwater…" | Frame 1: the bomb is already dropping under LSM-60, with bubbles streaming. The camera follows it down, then tilts up the cable |
| 2 | 221–412 | "…then positioned military ships directly above it." | **Through-object move:** the camera rises up the cable and through the water surface beside the "60", then over the rail |
| 3 | 413–686 | "The Navy wanted to know…" | The DA KRAS FILMS crate is in the foreground. Three sailors walk the well deck, and Sailor 2 glances up, worried. They leave in the whaleboat, which leaves a wake, then the fleet is revealed |
| 4 | 687–894 | "So in 1946, they detonated it." | A dive to the water line. On "detonated" (f824): an underwater flash, the surface flash and the shock slick |
| 5 | 895–1262 | "…LSM-60, was completely pulverized." | **Whip (speed ramp)** from the dome to the crew's boat 1.2 km out: their faces react (1 s), then the column rises over their shoulders and LSM-60 bursts on "LSM" (f1062). Crane up to the full column and cap |
| 6 | 1263–1427 | "Other ships began sinking almost immediately." | A destroyer rolls and sinks and a battleship capsizes. The column collapses |
| 7 | 1428–1825 | "…extreme radiation… eventually destroyed." | The base surge rolls over the carrier. A subtle green stain spreads, and the light turns gold |
| 8 | 1826–2027 | "The experiment was supposed to test…" | The listing carrier settles while the clouds dissipate |
| 9 | 2028–2274 | "Instead… practically erased." | Ripples over empty water. The "60" fragment slips under on "erased" (f2209) |

Logo: DA KRAS FILMS on the crate on LSM-60's well deck, readable about frames 371–506 (2.2 s).

## Render
- Frames **1–2274** at 60 fps. Join them into a video at **60 fps** and add the mp3 at frame 1.
- Settings: `SETTINGS.md`. Credits (CC-BY lines ready to paste): `CREDITS.md`.
- Optional SFX bed (synthesised, no music, about −12 dB under the VO and ducked under speech): `review/sfx_mix.wav`. VO plus SFX: `review/vo_sfx_mix.wav`.

## Render check: PASS
Run on the exact delivered file, `NukeUnderFleet_v003_60fps.blend` (52 MB), opened with `blender --factory-startup -b` (Blender 5.2.2, no add-ons):
- **Opens cleanly:** the only console line is Cycles' "no CUDA library" notice on this GPU-less machine.
- **Packing:**
  - no linked libraries
  - no unpacked or missing images
  - the VO sound is packed, and the VO strip is at frame 1
- **No code:** no drivers and no Python text blocks.
- **Camera and output:**
  - one camera, `CAM_Film`, with no markers
  - 1080 × 1920 at 100 %, 60 fps (fps_base 1.0), frames 1–2274
  - PNG to `//render/NukeUnderFleet_v003_####.png`
- **Look:**
  - AgX Punchy
  - Cycles 10 adaptive samples (threshold 0.12), OIDN
  - bounces 3/1/1/2, transparent 12; persistent data on
  - motion blur on, except the FX cloud instances
- **Test frames** at full resolution with the file's own settings on a 4-core CPU with no GPU. All are within the 120 s budget, and none is black, empty or pink:

| Frame | Shot | Time |
|---|---|---|
| 1 | The bomb under LSM-60 | 65 s |
| 520 | Sailors on deck (faces, hands, hats checked in a full-res crop) | 84 s* |
| 965 | The crew's reaction in the boat (faces, hands, hats checked in a full-res frame) | 51 s |
| 1300 | Column, cap and falling spray | 106 s |
| 1680 | Crew shading their eyes, the surge and column behind (the heaviest frame) | 109 s |
| 2240 | The ending on the crew's faces | 47 s |
| 1480 | The camera passes over the carrier | 88 s* |
| 1700 | The surge reaches the carrier | 92 s* |
| 2200 | The ending | 47 s* |

  \* These frames were timed on an earlier build of the same package with the same settings; the later changes there were the camera and the counts of cloud instances.

## Known limits
- **Clouds** are stylised puff instances, not volumetrics: volumetrics cost more than 9 minutes per frame. The director accepted this. They are de-cottoned as follows:
  - more, smaller puffs with a churned-spray bump
  - a grey-brown base fading to a white top
  - a translucent mist shell
  - falling spray streaks of varied length

  Up close (frames ~950–1100) and in the destroyer shot (~1350–1440), they still read as puffs.
- **The dome** (frames ~850–910) is a smooth white mound.
- **The base surge** (frames ~1500–1880) is a smooth mist bank, then a ring. It has no fine wisps.
- **Whip-pans:** f1446–1456 and f2081–2086 are brief pans across water (each 0.25 s or less).
- **LSM-60's break-up** on "LSM" (f1062) is seen small, 1.2 km away, behind the crew. The director chose the wide over the close puff wall.
- **Samples:** set to 10 adaptive, below the 14–28 range in `REBUILD_BRIEF.md`, to hold the 120 s/frame budget on the column frames.
- **Ships:** ships are CC-BY models, repainted with flags and markings removed. The carrier has deck markings; the island and the destroyer have no extra modelling. The target fleet was at anchor, so only the whaleboat leaves a wake.
