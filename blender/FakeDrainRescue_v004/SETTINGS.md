# SETTINGS: FakeDrainRescue v004

| Setting | Value |
|---|---|
| File | `FakeDrainRescue_v004_60fps.blend` (all textures and the VO packed) |
| Frame range | **1–1752** (VO 0.00–28.68 s, `frame_end` 0.5 s after the last word, same as v003) |
| Resolution / fps | 1080×1920 at 100 %, 60 fps |
| Engine | Cycles, 24 samples, adaptive threshold 0.05, OpenImageDenoise (albedo + normal), persistent data on |
| Light paths | max 6, diffuse 3, glossy 3, transmission 6, transparent 12, caustics off |
| Simplify | subdivision 2, texture limit 2048 px |
| Colour | AgX, look "AgX - Punchy" |
| Motion blur | off |
| Output | `//render/FakeDrainRescue_v004_` PNG |
| Camera | **One camera, `CAM_Film`**, for the whole film. There are no camera markers. The timeline markers (S01–S25) are labels only. |
| Audio | The VO strip is on channel 1 from frame 1 (`FakeDrainRescue_v004_VO`, packed). |

## Transitions (all on `CAM_Film`, each 0.25 s or less)
- **19 whip-pans**, 12 frames each (0.20 s). Each one is 6 frames out of the beat (easing into a 75° pan) and 6 frames into the next beat (easing out of it). The camera jump sits under a 2-frame white cover card: full strength on the last frame of one beat and the first frame of the next, fading over 2 frames each side. The beat frames are 63, 105, 147, 233, 313, 441, 494, 605, 651, 727, 801, 861, 1074, 1227, 1271, 1305, 1367, 1445 and 1530.
- **2 white flashes**, 13 frames each (0.22 s): into the office at f1019–1031, and out of it at f1118–1130.
- **S23 into S25 (f1530–1752):** one continuous move with no transition. It holds the truck logo, then cranes up over the clean drain.

## DA KRAS FILMS logo
- **Placement:** on the garbage truck's side (`Logo_Truck`, white logo on the green body).
- **When:** flat to camera, sharp and unobstructed from **f1536 to about f1655** (about 2.0 s). After that the truck pulls away.
- **Earlier frames:** it is also in the background of S11 and S22, too small to read there.

## Render time (4-core CPU, no GPU, full 1080×1920 with the package's own settings)
The worst measured frame is f1336 (S20 close-up) at 98.3 s render, 100.7 s including file load. The full table is in README.md, "Render check: PASS".
