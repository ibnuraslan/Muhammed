# WorldWalker_v002: C20, "He Has Been Walking Across Continents For 27 Years" (batch 3)

**Status: READY.** Signed off by the director on commit c964fbc (.blend md5 e7a9c42bbee4be8d3c38c054f62cffc9). Texture fix of v001, Render check: PASS. v002 re-packs the exact v001 animation (same scripts and same anim build) with a fixed packager. In v001, the name-based image de-dup merged 10 DIFFERENT GLB textures (Image_0/1/2 on the ferns, tropical plants, hourglass, houses, rucksack and machete). v002 de-dups only pixel-identical images (just the two DaKrasFilms logo copies).

- File: `WorldWalker_v002_60fps.blend` (70.3 MB, everything packed, opens with `--factory-startup`).
- Timeline: the client VO `WorldWalker_v002_VO.mp3` (43.5 s), beats from its pauses (`beats.json`), frames 1–2641 at 60 fps (44.0 s).
- Every action is keyed from its beat's start frame, so `scripts/03_animate.py` rebuilds the film to the VO beat frames. Character actions keep their real speed; only the waits change.

## The film
One continuous camera on one small walkable Earth (radius 60 m, real continent shapes). A glowing red route line runs from Chile north, over the Bering ice, across Russia, over the Caspian and on to Europe. A dashed pale line marks the planned route ahead. Each story place has a human-scale set piece; between places the camera chases the tip of the line over the curve of the planet.

Beats:
1. The boot slams onto the start of the line (red shock ring, pebbles, dust).
2. The back view shows the rucksack logo; the camera rockets up to the whole planet; the ghost route races round it; the camera dives to the jungle.
3. Machete chops through vines (the vines fall, leaves burst).
4. Blizzard on the Bering ice; he leaps from the last floe to the shore (the edge cracks off and splashes).
5. The barrier boom drops; two guards grip his upper arms.
6. They lead him off. His last footprint glows at the line end; an hourglass rises from the snow and the sun races round (time-lapse).
7. Years later he walks back and sets his boot in the print; the line flashes; he strides on.
8. Caspian swim (wetsuit, goggles, cap, front crawl) beside the support boat. The camera dives through the surface, passes under him from ahead and comes up on his other side with the boat and logo behind.
9. A pull-back to the whole globe and the one line.
10. A dive to Europe: he stands at the line tip, and the dashed last stretch leads to home in a small village. A woman comes out of the house and waves, he smiles, and it ends on the two of them (no contact).

People: the walker in four outfits (one model each, never two visible at once), two border guards with their own faces, builds, skin tones and hair, plus fitted peaked caps (Child Of the head bone), and the greeter. All are MPFB with CC0 MakeHuman assets.

## Logo
DA KRAS FILMS:
- on the rucksack back, readable f91–181 (1.5 s; partly visible from f51);
- on the support boat's side, f1851–2046 (3.3 s).

## Sound
`review/sfx_mix.wav` is the SFX bed only (no music), full length, aligned to frame 1. It is a placeholder: the director will replace it with real recorded SFX at the final stage.
- Every sound is synthesised by `scripts/06_sfx.py` (numpy noise, sines and chirps), so it is CC0 by construction. No third-party samples are used.
- `scripts/07_mix.py` ducks the bed by 6 dB under speech and sets its peak 12 dB under the voice peak (voice -1.5 dBFS, SFX -13.5 dBFS).
- Events sit on the action frames: the slam, gravel and snow steps, whooshes on the flights, jungle birds, machete swish and chop, blizzard, ice crack and splash, the boom clank, the hourglass, ticks, the re-ignite shimmer, sea and boat motor, the underwater plunge, and meadow birds.

## Build
```
python3 scripts/00_textures.py assets/tex
blender -b --python scripts/01_chars.py -- chars.blend
blender -b chars.blend --python scripts/02_world.py -- <glb_dir> world.blend
blender -b world.blend --python scripts/03_animate.py -- beats.json anim.blend [vo.mp3]
```
`03_animate.py` also runs `04_camera.py` and `05_polish.py`. Then:
```
python3 scripts/06_sfx.py anim_log.json sfx_raw.wav 2641 beats.json && python3 -I scripts/07_mix.py sfx_raw.wav vo48.wav review/sfx_mix.wav vo_sfx.wav
blender -b anim.blend --python scripts/08_package.py -- <this folder>
```

## Render check: PASS
Run on the delivered file: `blender --factory-startup -b WorldWalker_v002_60fps.blend --python scripts/render_check.py -- out 14,852,1740,2620`
- libraries 0, unpacked images none, drivers 0, texts none; VO packed, VO strip at frame 1.
- Camera CAM_Film (the only one), no markers; 1080×1920 at 100%, 60 fps, frames 1–2641.
- Output `//render/WorldWalker_v001_####.png`, Cycles 20 samples, adaptive 0.06, OIDN, AgX Punchy, persistent data.
- Full-res test frames on a 4-core CPU: f14 69 s, f416 79 s, f1130 40 s, f1740 56 s, f2340 35 s, f2620 37 s (all ≤120 s). No black, pink or empty frames. Side by side with v001: `review/texture_fix_v001_vs_v002_f416_f1130_f2340.jpg` (the v001 houses show the wrong texture; v002 shows the correct siding and roof).
- Finger scan (every 2nd frame, 7 rigs): no fingertip below the ground (lowest 0.57 m, swimmer excluded) and no fingertip inside any of 38 prop meshes; contacts checked at full res (f416 machete grip, f852 guards' grab).
- Moving preview from this exact file, watched start to finish: `review/preview.mp4` (VO + SFX).

## QC
See `review/qc_round1.md` (round 1: FAIL) and `review/qc_round2.md`. VO build: the Europe ending was restaged (side two-shot cropped both people) to a two-shot from behind him toward the waving greeter, then a swing round to end on his smile.
Known minors: foliage passes near the lens on the jungle exit (f506, brief); the route line refracts into a zigzag in the underwater shot (f1761–1821); he stands still f2451–2570 under the VO line before the last steps.

Round 3 (director): the stretches with no person in frame were cut.
- Opening globe: about 0.9 s without him (f250–300), and the dive lands on him in the jungle.
- Jungle to Bering flight: about 0.8 s (f520–566).
- Hourglass: the guards lead him off along the route in frame, then the hourglass rises and the time-lapse runs. About 1 s later he walks back in behind it (f1082–1145).
- Ice to swim: he stays in shot to about f1556, then a 0.4 s route flight, and the camera drops onto the swimmer (visible from about f1581).
- End globe: about 1.3 s (f2100–2178). He then lands in Europe early and walks the last stretch of the line to the village.
