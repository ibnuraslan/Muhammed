# NukeUnderFleet_v001: C02 "They Put a Nuclear Bomb Under a Fleet"

Built from scratch for batch 3 (`blender/briefs/batch3/BATCH3_BRIEF.md`, section C02). The film is 1080×1920 at 60 fps in Cycles. It uses one continuous camera with no cuts and is synced to the client VO `NukeUnderFleet_v001_VO.mp3` (37.9 s, frames 1–2274).

**Status: SELF-QC FAIL (preview 6), fixing.** The .blend is not delivered. The moving preview of the current package is `review/preview.mp4` (contact pages: `review/pages/`).

Self-QC faults in preview 6:
1. f921–1066: the column fills the frame as a puff wall, with LSM-60 small above it.
2. f1341–1446: at the destroyer, giant puffs and snow-like foam patches.
3. f1651–1866: the base surge reads as a translucent sheet or ice shelf.
4. f1501–1650: a static carrier shot.
5. f2091–2096: the camera swings across empty water.
6. The reef band is bright on the horizon in the late shots.

## Story beats (frames at 60 fps; from the VO word timings, `beats.json`)
| # | Frames | VO | Action |
|---|---|---|---|
| 1 | 1–220 | "They lowered a nuclear bomb 90 feet underwater…" | Frame 1: the bomb is already dropping under LSM-60, with bubbles streaming. The camera follows it down, then tilts up the cable |
| 2 | 221–412 | "…then positioned military ships directly above it." | **Through-object move:** the camera rises up the cable and through the water surface beside the "60", then over the rail |
| 3 | 413–686 | "The Navy wanted to know…" | The DA KRAS FILMS crate is in the foreground. Three sailors walk the well deck, and Sailor 2 glances up, worried. They leave in the whaleboat, which leaves a wake, then the fleet is revealed |
| 4 | 687–894 | "So in 1946, they detonated it." | A dive to the water line. On "detonated" (f824): an underwater flash, the surface flash and the shock slick |
| 5 | 895–1262 | "…LSM-60, was completely pulverized." | **Speed ramp:** the dome lifts LSM-60 and the camera rides up with it. On "LSM" (f1062) it breaks apart. Then a fast pull back to the full column and cap |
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
Run on the exact delivered file, `NukeUnderFleet_v001_60fps.blend` (52 MB), opened with `blender --factory-startup -b` (Blender 5.2.2, no add-ons):
- **Opens cleanly:** the only console line is Cycles' "no CUDA library" notice on this GPU-less machine.
- **Packing:**
  - no linked libraries
  - no unpacked or missing images
  - the VO sound is packed, and the VO strip is at frame 1
- **No code:** no drivers and no Python text blocks.
- **Camera and output:**
  - one camera, `CAM_Film`, with no markers
  - 1080 × 1920 at 100 %, 60 fps (fps_base 1.0), frames 1–2274
  - PNG to `//render/NukeUnderFleet_v001_####.png`
- **Look:**
  - AgX Punchy
  - Cycles 10 adaptive samples (threshold 0.12), OIDN
  - bounces 3/1/1/2, transparent 12; persistent data on
  - motion blur on, except the FX cloud instances
- **Test frames** at full resolution with the file's own settings on a 4-core CPU with no GPU. All are within the 120 s budget, and none is black, empty or pink:

| Frame | Shot | Time |
|---|---|---|
| 1 | The bomb under LSM-60 | 52 s |
| 520 | Sailors on deck (faces, hands, hats checked in a full-res crop) | 84 s |
| 1060 | LSM-60 on the dome | 100 s |
| 1300 | Column, cap and falling spray (the heaviest frame) | 113 s |
| 2200 | The ending | 47 s |

  The 520 and 1060 times are from the build before the final cloud fix.

## Known limits
- **Clouds** are stylised puff instances, not volumetrics: volumetrics cost more than 9 minutes per frame. The director accepted this. They are de-cottoned as follows:
  - more, smaller puffs with a churned-spray bump
  - a grey-brown base fading to a white top
  - a translucent mist shell
  - falling spray streaks of varied length

  Up close (frames ~990–1070) they still read as puffs.
- **The dome** (frames ~860–960) is a smooth white mound.
- **Samples:** set to 10 adaptive, below the 14–28 range in `REBUILD_BRIEF.md`, to hold the 120 s/frame budget on the column frames.
- **Ships:** ships are CC-BY models, repainted with flags and markings removed. The carrier has deck markings; the island and the destroyer have no extra modelling. The target fleet was at anchor, so only the whaleboat leaves a wake.
