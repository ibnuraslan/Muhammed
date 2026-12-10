# WorldWalker_v001: C20, "He Has Been Walking Across Continents For 27 Years" (batch 3)

**Status: IN REVIEW. Not a delivery package.** There is no .blend in this folder yet. It is pushed only after the director's or client's approval of the preview AND the retime to the client VO (not received yet), together with a "Render check: PASS" block.

- Timeline: the 2.4 words/s estimate from 0.3 s (`beats.json`), frames 1–3249 at 60 fps (54.1 s).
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
- on the rucksack back, f72–200 (about 2.1 s);
- on the support boat's side, f2290–2560 (about 4.5 s).

## Sound
`review/sfx_mix.wav` is the SFX bed only (no music), full length, aligned to frame 1.
- Every sound is synthesised by `scripts/06_sfx.py` (numpy noise, sines and chirps), so it is CC0 by construction. No third-party samples are used.
- Peaks are at -18 dBFS, so the bed sits about 12 dB under a voice peaking near -6 dBFS.
- Events sit on the action frames: the slam, gravel and snow steps, whooshes on the flights, jungle birds, machete swish and chop, blizzard, ice crack and splash, the boom clank, the hourglass, ticks, the re-ignite shimmer, sea and boat motor, the underwater plunge, and meadow birds.
- The bed is ducked under the speech when the VO is mixed.

## Build
```
python3 scripts/00_textures.py assets/tex
blender -b --python scripts/01_chars.py -- chars.blend
blender -b chars.blend --python scripts/02_world.py -- <glb_dir> world.blend
blender -b world.blend --python scripts/03_animate.py -- beats.json anim.blend [vo.mp3]
```
`03_animate.py` also runs `04_camera.py` and `05_polish.py`.

## QC
See `review/qc_round1.md` (round 1: FAIL) and `review/qc_round2.md`.
