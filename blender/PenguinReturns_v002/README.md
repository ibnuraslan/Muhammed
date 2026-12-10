# PenguinReturns_v002: C06 "The Penguin That Kept Coming Back" (batch 3)

**Status: ON HOLD.** The director's last approved pass failed the independent review. The film is not delivered and the `.blend` is not pushed.
- **Package:** `PenguinReturns_v002_60fps.blend`, 94 MB, md5 `bbb3db794ef42fd85bd2e510ca520e2b` (kept local).
- **Source:** v001 is untouched. v002 = v001 + `scripts/05_fixes.py` (cuts, reframes, arms, feed, hair) + `scripts/06_contacts.py` (hand/surface contacts), applied to the VO-timed file.
- **`review/preview.mp4`:** preview 9 of the exact package (every 5th frame, 270×480, VO + SFX, 31.25 s). Pages are in `review/pages`.
- **`review/QC_preview9.md`:** the verdict and the frames still open.

**Render check: PASS.**
- Times: frame 1 66 s, frame 430 94 s, frame 940 81 s, frame 1873 109 s (budget 120 s).
- Libraries 0, unpacked images 0, one camera, no markers. The VO is packed at frame 1.

**Texture check: CLEAN.** I checked four full-res frames of the packed file (`review/texture_check_fullres_f1_430_940_1873.jpg`). The packager has no name-based image de-duplication.

**Finger scan** (`scripts/finger_scan.py`: hand skin vs every surface, every frame, with ray-parity confirmation):
- **Table:** clean (no penetration).
- **Cooler:** clean (+1.0 mm).
- **Basin:** −0.9 mm contact remains at 337–533, where his right hand rests against the inner wall while washing. The director accepted it only because the hand is fully hidden behind the penguin and the basin wall (`review/basin_contact_fullres_crops_345_352_463_373.jpg`).

One man, one penguin, one beach, and one continuous camera that dives under the water and comes back up with the penguin. The film is blocked at 2.4 words/s from 0.3 s (frames 1–2525, 42.1 s at 60 fps). Each beat is keyed in its own block (`beats.json`), ready to retime to the VO.

## The film (beat, frames, picture)
1. **1–244: "He found a penguin covered in thick black oil".** It opens tight on an oil-black, glossy penguin slipping and flapping on a surf rock, with spray exploding behind it. The man runs in, crouches, and his palms settle on its sides. He lifts it to his chest.
2. **244–444: "so he took it home, cleaned its feathers".** A sky whip lands on the yard table. The penguin stands in a blue wash basin of black water, and his hands scrub its flanks in foam. The oil wipes off top-down to reveal the white chest, and the water clears from black to blue.
3. **444–769: "and fed it until it was healthy enough to return to the ocean".** A sardine comes out of the blue cooler (the **DA KRAS FILMS** logo is on its front, about f444–560). He offers it at beak height, side-on; the penguin snaps it, throws its head back to gulp, then flaps hard and hops. The camera rises to the ocean.
4. **769–1069: "But when he finally released it, the penguin followed him back home".** At the water line he lets go, stands, and gestures to the sea. He walks home, the penguin waddles after him (low tracking shot), and he turns round and laughs.
5. **1069–1219: "Eventually it disappeared into the sea".** The penguin waddles past the lens into the surf, hops, and dives (splash).
6. **1219–1444: "and he assumed that was the end of it".** A sunset time-lapse. He stands alone, his face drops, and he turns home with one look back.
7. **1444–1669: "Then a few months later, the same penguin returned".** Time-lapse to morning. The penguin bursts out of the surf toward the lens and waddles up the beach to him; he crouches with his arms open.
8. **1669–1869: "And it kept coming back year after year".** It waddles back into the sea and dives, and the camera follows it **through the water surface**.
9. **1869–2219: "For the next eight years, it would swim thousands of miles through the ocean".** The underwater oner: the penguin torpedoes with a bubble trail past fish schools, a turtle and rocks. The water colour cycles through the seasons.
10. **2219–2525: "just to return to the man who had saved its life".** It breaches (**through the surface again**) and waddles up the beach to the man, now grey-haired, kneeling on one knee. His hand rests on its back, and the camera orbits low to both faces.

## How it is built
`scripts/` (run in order; `beats_blocking.json` holds the beat frames):
- `00_textures.py`: the man's coral-red tee, with the MakeHuman print removed.
- `01_build.py`: the sets, the sea, the underwater world, the man, the penguin, the props and the look.
- `02_animate.py`: all acting, props and FX, keyed per beat. Hidden relocations use `hold_cut`.
- `02c_camera.py`: the one camera, the focus pull, and a frustum check for every relocation.
- `03_package.py`: packs the file.
- `04_sfx.py`: the synthesised SFX bed.
- `render_check.py`: renders the test frames from the packed file.

**Penguin:** the CC-BY "Penguin" mesh by Matt LeMoine, baked and **re-rigged** with a clean skeleton (body, chest, neck, head, 2-bone flippers, feet, tail), with procedural weights.
- The waddle (planted feet, body roll), the swim (flipper beat, trailing feet) and the head acting are keyed by script.
- The oil is a keyed material wipe on rest-pose coordinates: glossy black, wiping off from the top down.
- It has glossy eye domes for catchlights and a stylized feather bump.

**Man:** MPFB with real CC0 MakeHuman garments (tee + jeans, solidified) and the eye fix.
- Hands use the `hand_poses` presets, placed by ray cast on the penguin's feathers (palm skin 6–8 mm).
- The elbow poles sit below and outside the shoulders.
- The fish is a Child Of his wrist and is driven so its head reaches the beak tip (measured error 2–3 mm), then hands over to the penguin's head bone.

**Look:** AgX Punchy and a bright stylized sky with a keyed time of day (day, sunset, dusk, morning, golden).
- Sun, cool rim light and sky fill.
- Shallow depth of field, with focus keyed on the subject nearest the frame centre (f/2.8 close, f/3.5–4.5 wide), and motion blur on.

**Water:** an ocean modifier plus a `ShoreCalm` geometry-node clamp, so the water never climbs onto the sand where people stand.
- Underwater: a camera-only fog dome and fog group (colour keyed per season) and animated caustics on the sand.
- Spray and bubbles are keyed ballistic geometry nodes, so they are retime-safe (no Scene Time, no particles).

**SFX** (`review/sfx_mix.wav`, no music) is fully synthesised in numpy, with no third-party samples:
- surf and wind beds, rock spray, flutters, footsteps on sand, tub sloshing and fizz;
- the fish snap, splashes and dives, whooshes on the whips and surface crossings;
- an underwater rumble with bubbles.

Peaks sit at −18 dBFS, about 12 dB under a −6 dBFS voice.

## Checks so far
- **Hidden relocations:** every one is checked against the camera frustum at the jump frames (7 jumps, 0 visible).
- **Camera turn:** at most 29.2° per frame.
- **Previews:** preview 1 (pre-quality-bar) and preview 2 (partial) were watched page by page. Their faults were fixed:
  - a packaging texture swap;
  - shore water riding over the sand;
  - a feeding pose pressing the penguin's head into his face;
  - empty swing frames;
  - mannequin arms;
  - the seabed above the swim path;
  - light-shaft quads.
- **Logo:** the cooler front at about f444–560 (full, flat-on), and the boat hull at about f780–900.

## Render check: PASS (technical only; the picture QC is FAIL)
- Packed file, `--factory-startup`, at full 1080×1920 with 16 adaptive samples.
- Times: frame 1 66 s, frame 940 81 s, frame 1873 98 s (budget 120 s).
- Libraries 0, unpacked images 0, drivers 0, texts none.
- One camera (`CAM_Film`), no markers. The VO sound strip is packed at frame 1. Frames 1–1873 at 60 fps.

## Open (final round)
See `review/QC_preview5.md`. The severe faults still open:
- the penguin reads as standing on the water at the surf entries and exits;
- empty swing frames;
- his head is cut on two beats;
- several intersections and crotch reads;
- straight arms.

This was the last approved fix round, so per the director the work stops here with the frame list.
