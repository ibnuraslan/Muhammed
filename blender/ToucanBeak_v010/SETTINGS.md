# ToucanBeak_v010: farm render sheet

| Item | Value |
|---|---|
| File | `ToucanBeak_v010_60fps.blend`, 74 MB, compressed. Everything packed (images and the VO); no linked libraries, no drivers, no Python. Opens with `blender --factory-startup`. Regular git file (no LFS). |
| Blender | 5.2.2 |
| Engine | Cycles, device saved as CPU (GPU works too) |
| Resolution | 1080 × 1920 at 100 % |
| Frame rate | 60 fps (fps_base 1.0) |
| Frame range | **1–1932**, step 1 (32.2 s). Built to the client's VO (the v009 timing), no retime. |
| Camera | One camera, `CAM_Film`, keyed on every frame, **one continuous move, no cuts, no camera markers**. DOF off. Clip start 1 cm. |
| Samples | 18 max, adaptive on, noise threshold 0.06, min 8 |
| Denoising | OpenImageDenoise |
| Light paths | Max 6, diffuse 2, glossy 2, transmission 6, transparent 16, caustics off. Persistent data on. Simplify: subdivision 2, child particles 45 %, texture limit 2048. |
| Motion blur | Off |
| Colour | AgX, look "AgX - Punchy" |
| Output | PNG RGB 8-bit to `//render/ToucanBeak_v010_####.png` |
| Audio | `ToucanBeak_v010_VO.mp3` packed as the one sound strip `VO` at frame 1 (the same mp3 sits next to the .blend for encoding) |
| Sims / caches | None. All motion is keyframes plus geometry-nodes clip modifiers on the explainer objects (`GN_Grow`, `GN_Print`, `GN_PrintHC`), which read the keyed empties `V_GrowCtl` and `V_PrintCtl` (never the scene clock). Do not delete those empties. |
| Animated visibility | Constant `hide_render` keys switch the sets: JUNGLE renders 1–503 and 1640–1932, CLINIC + explainer room 504–1639. Both switches happen inside a short full-frame flash (frames 499–509 and 1635–1645). Do not use any "render visible only" override. |

## The one move
| Frames | What the camera sees |
|---|---|
| 1–128 | Rainforest: the keel-billed toucan on its branch, a fig hanging in front. A stick comes down from above the frame in slow motion. |
| 128–266 | It smashes the upper beak: the tip and pieces fly (no blood); the bird flinches, wings up, blinks. The stick goes back up out of frame. |
| 266–503 | It reaches for the fig; the stump can't close, the fig swings away; frustrated head shakes; push in to the stump. Flash. |
| 504–675 | Clinic, same stump framing: the vet scans the stump with a handheld scanner (red laser line); pull back to the vet, the bird on its perch, the DA KRAS FILMS sign above the wall display. |
| 675–913 | Through the wall display into the blue explainer room: the scan (cyan) above another toucan's whole beak, which slides up behind it; the missing half grows out of the scanned stump in white. |
| 913–1110 | Weight demo: a toucan with a heavy dark metal beak; its head is pulled forward and down; a red arrow pushes down. |
| 1110–1340 | The 3D printer (DA KRAS FILMS on its base) prints the full-size new beak layer by layer; the cut face shows the thin shell and the yellow honeycomb inside. |
| 1340–1394 | Back out through the display into the clinic. |
| 1394–1640 | A positioning rig holds the new beak by a soft clip on its top, lines it up on the stump and presses it on (the glue squeezes out along the join); a pin driver pushes a pin in; the vet works the rig's knobs. Push in to the fitted beak. Flash. |
| 1640–1932 | The same branch: the toucan with its fitted beak reaches the fig, takes it, tosses it and swallows; slow move round it to the end. |

## Logo
DA KRAS FILMS: the sign above the clinic's wall display, readable about **f596–671** (1.25 s), and on the printer base about **f686–846** and **f1129–1250** (2.7 s and 2 s).

## Measured render time (exact packed file, full resolution, 4-core CPU, no GPU)
f300 **98.2 s** · f1250 **46.2 s** · f1900 **91.1 s** (all ≤ 120 s).

## Test frames before the full job
300 (jungle, feeding attempt), 600 (clinic wide + logo), 1250 (printer), 1520 (the fit), 1900 (the toucan eats again).
