# NukeUnderFleet_v002: C02 "They Put a Nuclear Bomb Under a Fleet"

Built from scratch for batch 3 (`blender/briefs/batch3/BATCH3_BRIEF.md`, section C02). The film is 1080×1920 at 60 fps in Cycles. It uses one continuous camera with no cuts and is synced to the client VO `NukeUnderFleet_v002_VO.mp3` (37.9 s, frames 1–2274).

**Status: READY FOR DIRECTOR REVIEW (self-QC PASS on preview 9).** `review/preview.mp4` is a full moving preview of this exact package (37.9 s, VO + SFX; contact pages in `review/pages/`). Every page was watched.

Package md5: `47f6403fddc4c29fb5faa4037a1566d5`.

Director round (3fded06 → this): trimmed, not warped.
- **Opening:**
  - The bomb is on screen alone for about 1.8 s (f1–110), then the camera rises up the cable.
  - It surfaces beside the "60" at about f200, then looks across at the ships.
- **The white wall is gone:**
  - The dome (f850–895) whips out in 0.67 s to the crew's whaleboat.
  - The boat has stopped 1.2 km north-west, outside the surge, and faces ground zero.
- **Reaction (f936–990, 1 s):** the three sailors' faces, close, with brows up and jaws dropped.
- **After the reaction:**
  - The camera circles behind them.
  - The column rises over the sailors' shoulders (f1036–1146), with LSM-60 bursting small in the distance.
  - Then a crane up into the wide (f1263).
- **Empty-water moments:** the pan at f1446–1456 is 0.25 s, and f2081–2086 is 0.15 s.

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
Run on the exact delivered file, `NukeUnderFleet_v002_60fps.blend` (52 MB), opened with `blender --factory-startup -b` (Blender 5.2.2, no add-ons):
- **Opens cleanly:** the only console line is Cycles' "no CUDA library" notice on this GPU-less machine.
- **Packing:**
  - no linked libraries
  - no unpacked or missing images
  - the VO sound is packed, and the VO strip is at frame 1
- **No code:** no drivers and no Python text blocks.
- **Camera and output:**
  - one camera, `CAM_Film`, with no markers
  - 1080 × 1920 at 100 %, 60 fps (fps_base 1.0), frames 1–2274
  - PNG to `//render/NukeUnderFleet_v002_####.png`
- **Look:**
  - AgX Punchy
  - Cycles 10 adaptive samples (threshold 0.12), OIDN
  - bounces 3/1/1/2, transparent 12; persistent data on
  - motion blur on, except the FX cloud instances
- **Test frames** at full resolution with the file's own settings on a 4-core CPU with no GPU. All are within the 120 s budget, and none is black, empty or pink:

| Frame | Shot | Time |
|---|---|---|
| 1 | The bomb under LSM-60 | 55 s |
| 520 | Sailors on deck (faces, hands, hats checked in a full-res crop) | 84 s* |
| 965 | The crew's reaction in the boat (faces, hands, hats checked in a full-res frame) | 45 s |
| 1300 | Column, cap and falling spray (the heaviest frame) | 102 s |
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
