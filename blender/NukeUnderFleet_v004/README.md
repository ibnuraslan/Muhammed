# NukeUnderFleet_v004: C02 "They Put a Nuclear Bomb Under a Fleet"

Built from scratch for batch 3 (`blender/briefs/batch3/BATCH3_BRIEF.md`, section C02). The film is 1080×1920 at 60 fps in Cycles. It uses one continuous camera with no cuts and is synced to the client VO `NukeUnderFleet_v004_VO.mp3` (37.9 s, frames 1–2274).

**Status: READY FOR DIRECTOR REVIEW.** v004 = v003 (33724df, notes 1–4 accepted) + the smoke fix. v003 is kept untouched.

- Package md5: `ed0221809a4704a0af99d51b7136c7e4` (`NukeUnderFleet_v004_60fps.blend`, 61 MB).
- `review/preview.mp4` is a full moving preview of this exact package (37.9 s, VO + SFX). The contact pages are in `review/pages/`, and every page was watched.

## v004: the blast column, dome and base surge read as smoke and spray
The client's note: the column, dome and surge read as stacked white balls and smooth mounds. Everything here is shaded meshes with soft alpha. There are no volumes, so render times stay within budget (see the render check).
- **Column (`FX_ColumnCloud`):** still a fused points→volume→mesh shell, but the source puffs are melted away (30 blur iterations) before a large, slow, rising noise churns the silhouette. A second pass adds fine detail. No ball shapes remain: it reads as a streaky, rising water-and-steam column.
- **Smoke shader (column, cap, dome, surge, spray):**
  - grey-white density variation from two world-space noises, with the fine one stretched vertically into falling-spray streaks
  - a billow bump and translucency
  - alpha that fades toward the silhouette and is broken up by noise, giving soft, wispy edges
  - on the column, a wide edge band (0.12–0.95) so the outline feathers into the sky
- **Dome (`FX_DomeMesh`):** finer subdivision and a soft, low-frequency displacement under a translucent, veil-like smoke shader, so it reads as a rising mist dome rather than a white mound.
- **Spray jets:** their own very soft material and longer, thinner jets: mist streaks, not shards.
- **Flashes:** the surface flash is now a flat, dim glow on the water that fades out at its rim (it was a bright 55 m hemisphere). The core flash is dim and partly transparent. Neither shows a ball or a white disk.
- **Old shells** (`FX_ColumnShell`, `FX_CapShell`) are hidden for the whole film.
- **Transparent bounces 12 → 32:** at 12, overlapping spray cards at the column base rendered as black spikes (f1060–1300). At 32 they are gone. This costs some render time; the heaviest frame is 97 s (under 120 s).
- **Unchanged:** camera, timing, people, boat, logo and ending (person-visibility gaps are identical to v003: `review/person_visibility_v004.json`).
- **Re-run on this exact package:**
  - finger scan: 2242 frames, 0 hits (`review/finger_scan_v004.json`)
  - texture check: CLEAN (`review/texcheck/`)
  - render check: PASS (below)

## Changes in v003 (accepted by the director)
- **People in frame throughout (note 1).** Measured per frame on the packed file (`review/person_visibility_v004.json`): after the bomb-only opening (f24–114, allowed up to about f200), the longest stretch with no person in frame is 33 frames (0.55 s, the ship's side at f600–632).
  - **f26–566:** two deck hands in white hats work the winch at the rail, seen over the "60" while the bomb is lowered, and the three sailors walk the deck to the DA KRAS FILMS crate.
  - **f566–935:** the whaleboat now stops 175 m from ground zero. The crew stay in frame through the run-out, the flash and the dome, with their faces in medium-close on "detonated it" (f864–882).
  - **f935–2274:** at the far stop, the camera alternates between over-the-shoulder shots (the crew in the foreground, each event behind them) and medium-close shots of their reacting faces, timed to each event: LSM-60 (f1062), pulverized (f1184), sinking (f1271–1406), radiation (f1431–1500), the surge reaching the carrier (f1536–1611), destroyed (f1711–1776 and faces f1816–1896), the carrier going over (f1926–2001, faces f2031–2061), and the ripples and the "60" (f2088–2163).
- **Shading-eyes beat (note 2):** f1631–1686, medium-close from the front at 3/4, with the hands rising to the brow. The column is behind the camera here, because the sailors are facing it. The over-the-shoulder shots right before and after (f1536–1611 and f1711–1776) show the column and surge behind them.
- **Ending (note 3):** from f2186 the camera pushes in to a medium-close of the three faces (brows up, jaws dropped) and ends on them at f2274.
- **Whips (note 4):** every swing that crosses open water with no person in frame lasts 13 frames or less (≤0.22 s).
- **Self-QC fault fixed: the boat under the sea (f1588–1606).** The shock-ring wave was still about 4.3 m high when it reached the boat, so the hull vanished under the water surface. The ring's height now fades to 0.3 m by f1528 and to 0 by f1668, and the water at the boat stays within ±0.3 m.
- **Whaleboat heading:** the boat was in quaternion rotation mode, so its heading keys never applied, and it ran stern-first or sideways. It now uses Euler rotation and points along its path.
- **Hand moves:** the shading lift now rises straight up from the thighs, so it no longer brushes the gunwale or the chest.
- **Packaging:** duplicate images are merged by a pixel hash (24 merged).
- **Motion blur:** off, per the director, to stay inside the 120 s budget.
- **Finger scan:** `scripts/finger_scan.py`. **2242 frames scanned** (f1–897 and f930–2274: every frame with a sailor or deck hand within 40 m of the camera), **0 hits**. Output: `review/finger_scan_v004.json`.
  - **v003 change to the test:** a probe counts as inside only if its nearest surface point lies along that surface's normal.
  - **Why:** next to a thin edge (the thwart's top edge), the nearest point can be on the edge's far side, which made a finger behind the plank read as −4.7 mm "inside". That case was checked in stills and is not a contact.
  - Hidden rigs are skipped, and each rig is classified on a frame where it is visible (fixes a crash on the deck hands).
- **Texture check: CLEAN.** f281, f864, f1395 and f2060 were rendered at full resolution from the packed file with `--factory-startup` and compared with the unpacked build. Textures are identical: no pink or missing images (`review/texcheck/`). The only differences are render noise.

## Story beats (frames at 60 fps; from the VO word timings, `beats.json`)
| # | Frames | VO | Action |
|---|---|---|---|
| 1 | 1–220 | "They lowered a nuclear bomb 90 feet underwater…" | Frame 1: the bomb is already dropping under LSM-60, with bubbles streaming. The camera follows it down, then tilts up the cable |
| 2 | 221–412 | "…then positioned military ships directly above it." | **Through-object move:** the camera rises up the cable and through the water surface beside the "60", then over the rail |
| 3 | 413–686 | "The Navy wanted to know…" | The DA KRAS FILMS crate is in the foreground. Three sailors walk the well deck toward the camera, then leave in the whaleboat, which leaves a wake, past the "60" |
| 4 | 687–894 | "So in 1946, they detonated it." | The crew in the boat with the fleet behind them. On "detonated" (f824): the surface flash and the dome over their shoulders, then their faces |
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
Run on the exact delivered file, `NukeUnderFleet_v004_60fps.blend` (61 MB, md5 `ed022180…`), opened with `blender --factory-startup -b` (Blender 5.2.2, no add-ons):
- **Opens cleanly:** the only console line is Cycles' "no CUDA library" notice on this GPU-less machine.
- **Packing:**
  - no linked libraries
  - no unpacked or missing images
  - the VO sound is packed, and the VO strip is at frame 1
- **No code:** no drivers and no Python text blocks.
- **Camera and output:**
  - one camera, `CAM_Film`, with no markers
  - 1080 × 1920 at 100 %, 60 fps (fps_base 1.0), frames 1–2274
  - PNG to `//render/NukeUnderFleet_v004_####.png`
- **Look:**
  - AgX Punchy
  - Cycles 10 adaptive samples (threshold 0.12), OIDN
  - bounces 3/1/1/2, transparent 32; persistent data on
  - motion blur off (render budget)
- **Test frames** at full resolution with the file's own settings on a 4-core CPU with no GPU. All are within the 120 s budget, and none is black, empty or pink:

| Frame | Shot | Time |
|---|---|---|
| 1 | The bomb under LSM-60 | 54 s |
| 281 | The "60" with the deck hands at the winch | 35 s |
| 830 | The surface flash over the crew's shoulders | 36 s |
| 965 | The crew at the far stop | 38 s |
| 1100 | The column rising behind the crew | 39 s |
| 1300 | Column, cap and spray over their shoulders | 73 s |
| 1400 | The column collapsing | 75 s |
| 1560 | The base surge behind the crew | 79 s |
| 1680 | Crew shading their eyes | 47 s |
| 1760 | The surge close over the boat (the heaviest frame) | 97 s |
| 1990 | The column dissipating | 49 s |
| 2240 | The ending on the crew's faces | 38 s |

## Known limits
- **Clouds** are stylised puff instances, not volumetrics: volumetrics cost more than 9 minutes per frame. The director accepted this. They are de-cottoned as follows:
  - more, smaller puffs with a churned-spray bump
  - a grey-brown base fading to a white top
  - a translucent mist shell
  - falling spray streaks of varied length

  Up close (frames ~950–1100) and in the destroyer shot (~1350–1440), they still read as puffs.
- **Smoke is surface-shaded, not volumetric** (volumes cost minutes per frame). Edges are soft and wispy, but at mid-distance (f1000–1170) the column still reads as one tall pillar of spray with a rounded top rather than a turbulent plume.
- **The flash** is now subtle: a brief bright band on the water at f826–840 rather than a big bloom.
- **Whip-pans:** the swings round the boat (for example f1609–1620, f1909–1921, f2010–2021 and f2069–2079) cross open water for 0.22 s or less each.
- **Shading beat:** the faces and the column cannot share the frame, because the sailors face the column.
- **LSM-60's break-up** on "LSM" (f1062) is seen small, 1.2 km away, behind the crew. The director chose the wide over the close puff wall.
- **Samples:** set to 10 adaptive, below the 14–28 range in `REBUILD_BRIEF.md`, to hold the 120 s/frame budget on the column frames.
- **Ships:** ships are CC-BY models, repainted with flags and markings removed. The carrier has deck markings; the island and the destroyer have no extra modelling. The target fleet was at anchor, so only the whaleboat leaves a wake.
